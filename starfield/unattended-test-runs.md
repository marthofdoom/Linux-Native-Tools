# Test runs without a person, and reproducible builds

> Seen with Starfield **1.16.244** under GE-Proton 11, Mod Organizer 2 and SFSE 0.2.21. Trust: PROVEN in many runs, unless a
> line says otherwise. See [trust words](README.md#trust-words).

## Start and staging

- `coc QASmoke` from the main menu makes a new character without the intro. A save made there is a good base for repeated runs.
- The start lines can sit in a batch file in `Data`, run with `bat "Data\<name>"` as the start command. The run ends itself with
  `qqq`.
- Drive everything through the [console queue](console-from-native-code.md) and **poll the state with a timeout**. Never assume
  that a step is done after N seconds.
- A kill, a 3D load and an equip take several frames. The state right after the line is the old state.
- Tell PASS, FAIL and INVALID (the staging failed) apart.
- After a load let the world settle before the next world change. Else the game can hang:
  [deadlock](main-loop-threads-and-locks.md#vanilla-deadlock-a-second-world-change-right-after-a-load).

## Keep the player alive

- Use `tgm`, `tcai` and `tdetect` for the run, else the player dies unattended.
- They are toggles. Switch them back only when every spawned actor is gone (seen: two late pirates killed the player after
  `tgm` had been switched back).
- With `tcai` a body can stay in the "dying" state for the whole test.

## Moving around

- `player.setpos x` leaves z alone, and large moves (2 km) are unreliable. A second landing is the reliable way to load other
  land.
- `setgs` changes game settings at run time. `TimeScale` as a global cannot be changed for long
  ([why](time-and-calendar.md#changing-timescale-does-not-last)).

## Linux, Proton, Mod Organizer 2

- A private display keeps the desktop free:
  `kwin_wayland --virtual --xwayland --socket <name> --width 1600 --height 900 --exit-with-session <start script>`. Send
  screenshots and keys to that Xwayland's `DISPLAY`.
- **Wine scans all mounts.** When a network share hangs, the game freezes at start. Start it in its own user and mount
  namespace (`unshare -Urm`) that holds only the game's disk.
- Steam must run. The window class is `steam_app_1716740`, even when the game is started through a shortcut's prefix.
- MO2 writes back late. Read or restore `plugins.txt`, saves and inis about 20 s after the game has closed.
- Deleting saves from inside the game under MO2 is unreliable.

## Reproducible DLL builds with MSVC under Wine

Trust: PROVEN, byte-identical over two builds. Setup:
[windows-mod-build-on-linux](https://github.com/marthofdoom/claude-modding-skills/tree/main/skills/windows-mod-build-on-linux).

- `/Brepro` for compiler **and** linker removes the time stamps. Two clean builds **in the same folder** are then identical.
- From another folder the stamp places still differ (56 bytes), because the build path goes into them. Rebuild at the same path
  before you compare hashes.
- With an own include folder on `-I`, a header called `Limits.h` is found instead of `<limits.h>` on a case-insensitive file
  system. Symptom: `CHAR_MIN` undefined in `<limits>`.
- The static CRT imports `VirtualProtect` by itself. "Imports `VirtualProtect`" says nothing about whether a DLL patches code;
  check your own object files.
- When a test loads the exe into a stand-in process, do not run the game's TLS callbacks.
