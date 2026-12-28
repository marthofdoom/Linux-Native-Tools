# Slow launch, slow loads, launch options: Skyrim under Proton and MO2

## Where the time goes (measured)

PROVEN with system call and disk traces: Skyrim 1.6.1170, an MO2 load order of about 3,500 plugins, GE-Proton10, bcachefs.

- **Loading a save:** about 72,000 `read()` calls a second of about 3 KB each, on one thread, all from the page cache. 68 % of the time is spent in the kernel. **A faster disk does
  not help.**
- **Launch:** dominated by directory listings and attribute queries through usvfs, MO2's virtual file system (`getdents`, `getxattr`). `NtQueryInformationFile` costs an `fstat`
  and an `fgetxattr` under Wine.
- The game keeps all plugin files open (about 3,500 handles).
- **BSAs are memory mapped by the game:** a hook on ReadFile or in usvfs never sees archive reads.
- ENB reads 122 weather INIs with `GetPrivateProfileString`: about 172,000 times open, read, close, about 27 s of the launch.
- Wine reports ordinary files as device type 0x8 (disk file system), not 0x7: code that tests for FILE_DEVICE_DISK fails.

## A caching usvfs

Drop-in `usvfs_x64.dll`, release v0.5.7.2-readcache.3 of github.com/marthofdoom/usvfs (GPL-3, like usvfs). Measured on the setup above:

| Case | Before | After |
|---|---|---|
| **a whole real launch** | 6:50 to 6:57 | 6:39 |
| save load | 86 s | 70 s |
| walking through a door | 26.7 s | 21.1 s |
| fast travel | | no gain |
| replay of the first 120 s of a launch | stock 199 s, Omni-guides build 103 s | 64 s |

The replay gains are large, the real launch gained about 15 s. Always quote both.

Settings: environment variable, then the INI named by `USVFS_CONFIG` (or `usvfs-cache.ini` next to the DLL), then the default. The metadata cache is on only in
SkyrimSE.exe and assumes that no other process changes the mod folders while the game runs.

## Launch options and settings that solved real problems

Skyrim SE with MO2 as a non-Steam shortcut.

| Option | Why | Trust |
|---|---|---|
| `PROTON_LOG=1`, `STEAM_LINUX_RUNTIME_LOG=1` | first step when the game does not start | PROVEN |
| `STEAM_COMPAT_MOUNTS="/path1:/path2"` | makes other drives visible inside the Steam Linux Runtime container | PROVEN |
| `DISABLE_VK_LAYER_VALVE_steam_overlay_1=1` | the game crashed with the Steam overlay's Vulkan layer | PROVEN on one setup |
| `LD_PRELOAD=libgamemodeauto...` **removed** | with a hung `gamemoded` EVERY process of the chain waits 30 s and the launch looks dead. Test: `time LD_PRELOAD=... /bin/true` | PROVEN |
| `PROTON_ENABLE_WAYLAND=1` | native Wayland window. GE-Proton carries a fix for "Skyrim SE never exits on Wine-Wayland" (GE issue 1023). An effect on frame pacing with ENB is suspected, never measured | READ |
| SSE Display Tweaks `[HAVOK] MinimumFramerate` 60 -> 30 on a Steam Deck | below that frame rate game time runs slow | PROVEN per one source, CLAIMED per another (no measurement kept) |
| `PULSE_PROP=pulse.min.req=48/48000` | audio period under winepulse 26.7 ms -> 10 ms | PROVEN by an isolated measurement, not in a game |

- **A wrong frame limit hides in three places at once:** `dxvk.conf` (`dxgi.syncInterval`), SSE Display Tweaks (`EnableVSync`, `FramerateLimit`) and the game's
  `iVSyncPresentInterval`.
- Skyrim SE uses XAudio2_7 and X3DAudio1_7: an audio device with more than 8 channels breaks its speaker mask (READ). Stay at 7.1 or below.

## Disk and kernel (bcachefs)

- **Buffered reads:** `init_on_alloc=0` on the kernel command line raised a single thread from 525 to 1,742 MB/s (PROVEN on one machine, Linux 7.0). With
  CONFIG_INIT_ON_ALLOC_DEFAULT_ON 48 % of the CPU time during reads was `kernel_init_pages`. The option gives up zeroing of fresh memory pages, a hardening measure: it
  is a choice.
- **Compression for a game folder:** the lz4 family reads at least as fast as uncompressed. lz4:9 is the best size for the effort (0.590 of the size, the same as lz4:12, 3 times faster
  to write). Every zstd level is slow on small loose files (about 250 against 615 MB/s).
- `bcachefs set-file-option` on a folder affects only new files. Existing data is rewritten only after the option is set on each file.

## Dead ends

- **Asynchronous BSA reads through a storage DLL:** the archives are memory mapped, the hook never fires (PROVEN by trace).
- **"The save-load storm went from 30 s to 3 s":** a measuring error, withdrawn. The cache removed the reads, but the phase stayed at 30 to 35 s.
- **Warming the front cache in advance** made the replay 3 to 5 % slower.
