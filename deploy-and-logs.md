# Deploy a build to a test machine, then read its logs and crashes

The game runs under Proton (Steam or umu) with MO2's virtual file system. The
test machine is often a Steam Deck reached over ssh. These steps get a CI-built
DLL onto it, prove it landed, and read what it did.

---

## Deploy

**When:** after a green CI run you have verified is yours
([native-dll-via-github-actions.md](native-dll-via-github-actions.md#procedure-compile-a-dll-and-prove-the-green-run-is-yours)),
or after a release.

**Prerequisites:** the artifact (`gh run download <id> -n <Mod>-dll -D <dir>`)
or the release zip, the MO2 instance path on the target, and ssh access if the
target is remote.

### Where files go in MO2

```
<instance>/mods/<ModFolder>/SKSE/Plugins/<Mod>.dll   # the DLL
<instance>/mods/<ModFolder>/SKSE/Plugins/<Mod>.ini   # the plugin INI
<instance>/mods/<ModFolder>/<Mod>.esp                # plugin (zip root = Data/)
<instance>/mods/<ModFolder>/meta.ini                 # MO2 metadata, never in the zip
<instance>/overwrite/                                # runtime writes land here
```

### Steps (DLL-only dev deploy)

```bash
MOD="<instance>/mods/MFO/SKSE/Plugins"
cp "$MOD/MFO.dll" "$MOD/MFO.dll.bak-$(date +%Y%m%d-%H%M%S)"   # keep the previous build
cp /tmp/mfo-dll/MFO.dll "$MOD/"
sha256sum /tmp/mfo-dll/MFO.dll "$MOD/MFO.dll"                  # must match
```

Copy only the DLL for a code-only change. That leaves the local `MFO.ini`,
the MCM settings and `meta.ini` untouched. Deploy the ESP (or add-on ESL) too
when the change touched it.

### Steps (full release zip)

The zip carries a default `SKSE/Plugins/<Mod>.ini`. Unzipping over the mod
folder replaces the tester's INI. Exclude it to keep local settings:

```bash
unzip -o MFO-vX.Y.Z.zip -d "<instance>/mods/MFO" -x 'SKSE/Plugins/MFO.ini'
```

Drop the `-x` only when the release changed INI keys and the tester wants the
new defaults. MCM Helper's live user store is the copy in
`<instance>/overwrite/MCM/Settings/<Mod>.ini`, which shadows the zip's seed
copy. Unzipping keeps the MCM values only if the live copy is in `overwrite/`;
otherwise also exclude the user store (`-x 'SKSE/Plugins/MFO.ini' 'MCM/Settings/*'`).

### Steam Deck (or any remote box) over ssh

```bash
HOST=deck@<deck-host>
DEST='Games/<instance>/mods/MFO/SKSE/Plugins'     # relative to the home folder on the Deck
scp /tmp/mfo-dll/MFO.dll "$HOST:/tmp/MFO.dll"
# $(date) expands here, on this PC: inside the remote single quotes it would stay literal text. && copies only after a good backup.
ssh "$HOST" "cp '$DEST/MFO.dll' '$DEST/MFO.dll.bak-$(date +%s)' && cp /tmp/MFO.dll '$DEST/'"
ssh "$HOST" "sha256sum '$DEST/MFO.dll'"; sha256sum /tmp/mfo-dll/MFO.dll
```

- **Paths with spaces** (MO2 folder names often have them) break plain `scp`
  targets. Quote the remote path inside the ssh command, or stream it:
  `cat file | ssh "$HOST" 'cat > "/path/with space/file"'`.
- **ssh times out:** a sleeping Deck. Wake it and retry. It is not a deploy
  failure.
- **Credentials:** use an ssh key in your agent. Never put a password, token or
  API key in a script, a doc or a commit.
- **Swap a DLL only while the game is closed:** upload to `<name>.new`, compare the sha256, check the process, back up, `mv`, compare again. The public
  skill [deck-install-and-logs](https://github.com/marthofdoom/claude-modding-skills) does all of it: `deck.sh install` and `deck.sh logs`.
- **Is the game running?** Match the file name in argv[0] only. `pgrep -f SkyrimSE.exe` also finds your own ssh and grep commands. Under Wine
  `/proc/<pid>/cmdline` is rebuilt.
- **Paired DLLs** (MFO + APMF) that were built against each other deploy
  together in one pass. A half-updated pair tests nothing.

### Instances synced by syncthing

If the MO2 instance is shared with the test box by syncthing, write the files
on the source side only. Do not also scp them. syncthing can miss the write
and report both sides "idle" while they hold different DLLs. After the copy,
force a rescan of just that subpath through syncthing's local REST API and
poll the remote hash until it matches:

```bash
CFG=~/.local/state/syncthing/config.xml
KEY=$(grep -oPm1 '(?<=<apikey>)[^<]+' "$CFG")        # read locally, never paste it anywhere
curl -sk -X POST -H "X-API-Key: $KEY" \
  "https://127.0.0.1:8384/rest/db/scan?folder=<folder-id>&sub=mods/MFO"
ssh "$HOST" "sha256sum '<remote-instance>/mods/MFO/SKSE/Plugins/MFO.dll'"
```

More traps with syncthing (PROVEN):

- `*.sync-conflict-*.esp` files are taken by MO2 as plugins. Look for them after every sync. A conflict copy keeps the original's change time, so "newest file" does not find it.
- MO2 left open on the second machine writes its old profile back when it exits, and that syncs. Close MO2 there first.
- `.stignore` itself is not synced: set it on both sides. `needDeletes` that never reaches zero means files that are ignored on one side only.
- Large LOD outputs stalled (syncthing issue 10777, from v2.1.0): exclude them and use rsync.

Check which instance the tester actually plays before deploying. The freshest
plugin log mtime tells you (`stat -c %y <instance>/overwrite/SKSE/Plugins/MFO.log`).

### Verify the build is the one running

1. The target's DLL sha256 equals the artifact's (or the `dll:` line in the
   release `MANIFEST.txt`).
2. The tester **quits the game executable** and relaunches. SKSE loads DLLs
   only at process start. Loading a save keeps the old DLL.
3. The plugin log's first lines show the new build. A dev deploy that did not
   bump the version prints the old version string, so the sha is the proof, not
   the banner.
4. A list reinstall (Wabbajack, Jackify) puts every DLL you updated by hand back to the list's version. Check the sha256 again after one.
5. Installing a zip that holds only the DLL with MO2's "replace" removes the mod's plugin and scripts. Install the full set.
6. MO2 has two checkboxes: the mod (left pane) and the plugin (right pane).
   `profiles/<P>/plugins.txt` needs the `*` prefix on the ESP line, or it is
   not loaded.

---

## Traps of MO2 instances on Linux

MO2 2.5.x under Proton, also on a Steam Deck. PROVEN.

- **Several Proton prefixes and instances exist: the one in use is the one with the newest log.** Check before you install and before you read a log.
- Two spellings of an INI (`Skyrim.ini`, `skyrim.ini`) in one profile: Wine and MO2 used the lowercase one. Delete the other.
- **Pandora** (behavior engine) looks paths up with their exact case on Linux: `Missing animation file ... SKIPPED` in Engine.log, and the result is incomplete. Normalize
  the case of the INPUT folders before you build; the case of the output does not matter.
- xLODGen writes `Occlusion.esp` into overwrite only when it exits. "Occlusion.esp is not the last plugin" is harmless.
- **Files a script has to read:** `ModOrganizer.ini` stores arguments Qt-escaped (`\\`) and `selected_profile` as `@ByteArray(...)`. `modlist.txt` lists the highest priority
  FIRST and may have CRLF line ends. Plugins from `Skyrim.ccc` are active without a `*`. [lodebug](tools/lodebug/README.md) reads all of this.
- A download folder with 17,000 archives makes MO2 hang at start.
- On the Deck start MO2 in Desktop Mode: in Gaming Mode the session restarts (gamescope).

Slow launch, launch options and frame limits: [performance-under-proton.md](performance-under-proton.md).

---

## Read logs

| Log | Where | Notes |
|---|---|---|
| `skse64.log` | `<prefix>/drive_c/users/steamuser/Documents/My Games/Skyrim Special Edition/SKSE/` | shows `plugin <Mod>.dll ... loaded correctly` |
| MFO.log, APMF.log | `<instance>/overwrite/SKSE/Plugins/` | they open `Data/SKSE/Plugins/<Mod>.log`, which MO2 redirects into overwrite |
| MEO.log | the prefix `SKSE/` folder above | MEO uses `SKSE::log::log_directory()` |
| `MCMHelper.log` | the prefix `SKSE/` folder | why an MCM did or did not register |
| CrashLogger | the prefix `SKSE/` folder, `crash-YYYY-MM-DD-HH-MM-SS.log` | one file per crash |

`<prefix>` is `~/.local/share/Steam/steamapps/compatdata/<appid>/pfx` for a
Steam or non-Steam-shortcut launch, or `~/Games/umu/<appid>` for a umu launch.
Several prefixes can exist and some are empty. Find the live one instead of
guessing:

```bash
find ~ -iname 'skse64.log' -printf '%T@ %p\n' 2>/dev/null | sort -rn | head -3
find ~ -iname 'crash-*.log' -printf '%T@ %p\n' 2>/dev/null | sort -rn | head -5
```

Plugins built with the old CommonLib (3.7.0) write under `My Games/Skyrim.INI/` in some
prefixes; builds with [the fork](commonlib-mit-fork.md) use `My Games/Skyrim Special Edition/`.
After such a change the old file stays there and looks current: check the version line in
the log. The `find` catches both. Background on the
two log destinations: [instance-data-and-events.md](instance-data-and-events.md) §22.

**Plugin logs truncate on every launch.** Pull the log before the tester
relaunches, or the session is gone.

**The Papyrus log** (`bEnableLogging`, `bEnableTrace`): there are up to three INI files, the MO2 profile's `skyrim.ini`, the prefix's `My Games/Skyrim Special Edition/Skyrim.INI`
and the game folder's. On one setup the prefix copy decided and edits in the profile did nothing (PROVEN, third attempt). Set both in all of them, and switch them off
afterwards.

**Reading it right** (PROVEN, each cost hours):

- Search for the ABSENCE of events too: "zero evictions, still broken" proved that the fault was in the save.
- A path that logs only on success looks dead when it runs and finds nothing. Log the zero case.
- "Fires but invisible": print the ACTUAL item first. It may be the wrong one.
- For a crash without a trace: write a short line before every engine call on the suspect road and flush it. The last line names the call.
- A vectored exception handler sees first-chance faults. A fatal line is the crash only if it is the LAST line.

---

## The game is frozen, not crashed

A crash logger writes nothing for a hang. PROVEN: this found a freeze that a guess from the logs had blamed on the wrong thing.

1. Leave the game frozen.
2. With the SAME Proton build and prefix, attach that Proton's `winedbg` to the game's Wine process id, run `bt all`, then `detach`. The game stays alive. Put the plugins'
   PDB files beside their DLLs first.
3. Sort the threads: which one waits without a wait frame (busy wait), which waits in a `BSSpinLock` (0x1AF7D0 on 1.6.1170), what the main thread joins (0x5FC210 is the job
   join).
4. A `BSSpinLock` is `{ u32 owner thread id, u32 count }`; read it with `x`. An owner with no frame inside the locked region means a LEAKED lock: look for an early
   return between lock and unlock.
5. Walk from the object to its reference (`NiAVObject` user data +0xF8 on the actor's root, FormID +0x14).

---

## Symbolize a crash frame

**When:** a CrashLogger log shows your DLL in the stack, for example
`[ 0][P] 0x6FFFE2840EC4        MFO.dll+0050EC4`.

**Prerequisites:** `llvm-symbolizer` (LLVM 19 verified), and the DLL **and PDB
from the same CI run** that was deployed. The release `MANIFEST.txt` records the
run id (`ci run:`).

```bash
gh run download <ci-run> -n MFO-dll -D /tmp/sym     # MFO.dll + MFO.pdb side by side
llvm-objdump -p /tmp/sym/MFO.dll | grep ImageBase    # 0000000180000000
llvm-symbolizer --obj=/tmp/sym/MFO.dll 0x180050EC4   # base + RVA
llvm-symbolizer --obj=/tmp/sym/MFO.dll --relative-address 0x50EC4   # same thing
```

The number after `MFO.dll+` is the RVA in hex. Add the preferred base
`0x180000000`, or pass it as is with `--relative-address`. Output is the
function and `file:line` (the file path is the CI runner's `D:\a\...`, so read
the line number against the same commit). Worked check on MFO main `72787d4`:
`SKSEPlugin_Load` exports at RVA `0x1d5c0`, and
`llvm-symbolizer --obj=MFO.dll 0x18001d5f0` prints
`SKSEPlugin_Load` / `plugin.cpp:495`.

**Failures**

| Symptom | Cause | Fix |
|---|---|---|
| `error: ... 'D:\a\...\MFO.pdb': No such file or directory` | no PDB beside the DLL | put `MFO.pdb` in the same directory as `MFO.dll` |
| plausible but wrong function | DLL/PDB from a different run than the crashed build | download the run named in the MANIFEST, or match the deployed DLL's sha256 |
| `??:0:0` | address outside any function (wrong base, or not your DLL) | recheck the arithmetic, use `--relative-address` |

**Engine frames** (`SkyrimSE.exe+089F4AE`) are already annotated by
CrashLogger with an Address Library id and offset (`-> 49090+0xEE`). To go from
an RVA to an id yourself, see
[hook-site-verification.md](hook-site-verification.md#procedure-checklist-verify-an-address-vfunc-or-hook-site).

**Is this build that source?** Equal tree ids mean equal code: `git rev-parse <commit>:native` of both commits.

Your DLL absent from the stack does not clear it. A lifetime bug can hand a
bad pointer to the engine and crash there later.
