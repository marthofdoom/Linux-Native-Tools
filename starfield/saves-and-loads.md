# Saves and loads

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## Notice a load without SFSE messages

SFSE 0.2.21 sends none. Two ways work:

1. **No patch** (PROVEN, SHIPPED in marth Loot Fix 1.0.0): the save/load manager is `[0x5E6D6E8]` (883588). Poll, once per
   frame, its request bits (+0x50) `& 0x40D4` and its start time (+0x950). A load request arms your watch; the start time
   moving while armed means that the load has run. Two traps:
   - The start time is stamped by every load (0x184150D) **and every save** (0x183C5FD), so a change alone is not a load.
   - A load may show **no request bits** at your poll, when it is requested and run inside one pass (inferred). marth Loot Fix
     takes a start time that moved with no request of any kind seen, after a main-loop stop of 2 seconds or more, as a load.
2. **Two call sites** (PROVEN): 0x184177A before the save is read, 0x18417EF after the load is done. See
   [known-hooks.md](known-hooks.md#frame-console-save-and-load). They run on the load's **worker** thread.

## Tell which save or campaign it is

Trust: PROVEN.

Keep an identity number in a **non-constant global** of your own plugin. The save stores it, and the load brings it back
before the first frame. Write your own state to your own file under that identity: there is no co-save.

## What a save keeps, and what a reset undoes

Trust: READ. Globals over a load are PROVEN.

- Every non-constant global (form id and value). **Constant ones (form flag 0x40) never.** So an override plugin for constant
  globals works on an old save and leaves nothing behind.
- A gameplay option only when it was changed (one float, change flag 0x10000).
- `PerformGameReset` 0x1896280 (99468) runs for every load, new game, quit to menu and New Game Plus. All game settings go to
  the defaults in the exe, plugin `GLOB` records are read again (0x1827960), planet and site tables are emptied.
- **Plugin `GMST` records are in force again after a load; values that a DLL wrote are gone.** PROVEN, see
  [settings](settings-globals-options.md#after-a-load).
- During the reset the calendar and galaxy pointers are null. Test with 0x187FDD0 (99355).
- New Game Plus: `Game.CreateStarbornGame()` 0x200FA50 (request 0x86). The reset comes first, then the restore 0x1401CA0. Never
  run by us.
- After a load the clock is less than 0.02 game minutes ahead of the save (PROVEN).

## The save path

Trust: READ. The save by script is PROVEN on the main thread.

Request bits at manager +0x50 (+0x54 is a frame countdown):

| Bits | Request |
|---|---|
| 1, 2 | autosave, save by script (`RequestAutosave`, `RequestSave`, `RequestSaveByName` only set these) |
| 0x100, 0x200 | autosave run |
| 0x1000, 0x2000 | save and leave |
| 4, 0x10, 0x40, 0x80, 0x4000 (mask 0x40D4) | loads; 0x4000 = console |

1. The handler 0x18501B0 (98691) runs on the main thread. It ends with "all bits = 0", so a request that a script makes during
   a load is lost.
2. Every save: 0x183C590 (98622) asks "may it be made?" 0x1846EF0 (98657), then 0x183C830 (98623) runs part 1 0x18425D0, the
   serializer 0x1814050 and part 2 0x1842C50.
3. **A save from the system menu** calls 0x183C590 from the UI tick (0x2542320). That this is a frame-job worker in normal
   play is CLAIMED (inferred, not seen). Do not rely on a fixed thread in a save hook.

## The load path

Trust: READ; the worker is PROVEN.

1. 0x1841460 on the main thread posts the work to a worker. 0x1840F50 waits and draws the loading screen.
2. 0x1841610 (98642) on that worker reads the save (0x1815620), then runs the after-load work (0x1844B30).
3. Inside the read, the revert 0x18278C0 comes **before** the globals are restored.

Do no long work here: see the
[deadlock after a load](main-loop-threads-and-locks.md#vanilla-deadlock-a-second-world-change-right-after-a-load).

## Block saves for a moment

Trust: READ, **not run**.

Bit 0 of the player's byte +0xF64 makes 0x1846EF0 answer no for every kind of save. `Game.SetInChargen(true, ..)` 0x20149C0
(117497) sets it. The byte itself is saved, comes back from the save (0x1A491F0), and is cleared by a reset (0x1A4C151).

## Save folder, also under Mod Organizer 2

Trust: PROVEN.

- The folder is My Games + `sLocalSavePath`, joined by 0x183A740 (98614). My Games is a text buffer **at** 0x5FD4260 (937452;
  0x104 bytes, UTF-8, ends with a backslash), not a pointer. `[0x5904168]` (820576) is a pointer to the `sLocalSavePath` text.
- With profile-local saves MO2 sets `sLocalSavePath=__MO_Saves\`. A tool that looks in
  `Documents\My Games\Starfield\Saves` then looks in the wrong place.
- The save list is one `FindFirstFile` on `*.sfs`. Subfolders are ignored (READ).

The file header is on [file-formats.md](file-formats.md#save-file-header-sfs).
