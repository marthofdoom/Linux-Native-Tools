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
- `PerformGameReset` 0x1896280 (99468) does **not** run for an ordinary load: that goes 0x18501B0 -> 0x1898210 (99474) ->
  0x1841460. It has two callers, 0x187FB9B (worker, posted by 0x187FEA0) and 0x18961D9 (inline), both behind the request byte
  `u8 [[0x5E71710] + 0x2E]`. When it runs, all game settings go to the defaults in the exe, plugin `GLOB` records are read
  again (0x181D060, called at 0x1896B50 for every request), planet and site tables are emptied. See
  [full reset](#full-reset-every-form-is-released).
- **Plugin `GMST` records are in force again after a load; values that a DLL wrote are gone.** PROVEN, see
  [settings](settings-globals-options.md#after-a-load).
- During the reset the calendar and galaxy pointers are null. Test with 0x187FDD0 (99355).
- New Game Plus: `Game.CreateStarbornGame()` 0x200FA50 (request 0x86). The reset comes first, then the restore 0x1401CA0. Never
  run by us.
- After a load the clock is less than 0.02 game minutes ahead of the save (PROVEN).

## Full reset: every form is released

Trust: READ (exe), checked by a second, independent reading. **PROVEN in game (2026-12-30, SFSE plugin seats at 0x1897535 and
0x1897B19 logging the request byte):** `savequit` from a loaded save runs request 0x82 through both calls; `hotload` runs request
0x85 through both, inline, with no load behind it; a non-constant global (a plugin's form) sits at a new address after the 0x82
reset, so the forms really are new. Not seen: 0x84, 0x86 (`cgf "Game.CreateStarbornGame"` typed in the console on a normal
save did nothing: no reset request at all).

- Requests of **0x80 and up** (test at 0x1897167) release every form and load all plugins again: 0x1897535 calls 0x593680
  (46352; per type 0x592380, 46339). A form's release 0x384600 (38742) drops one reference and the form goes at zero; forms with
  bit 13 of `u16 [form + 0x2C]` set are kept. Then 0x1897B19 calls 0x5994A0 (46376), the start-up plugin loader. The planet
  content tree is linked before the loader returns. The data handler object stays. SFSE does not send its data-loaded message
  again.
- Request values: **0x82 quit to the main menu** when `iForceLoadGameFreshStart:SaveGame` (`[0x5F42700]`, 922582, **default
  2**) is not 0, else 1. **0x84** a save with another plugin list (the Creations menu's `ConfirmResetCallback` 0x13C50D0 and the
  load-order callbacks). **0x86** New Game Plus (0x1388D97), and before a load at 0x185025B when
  `bLoadGameFreshStartWhenLowOnFormIDs:SaveGame` (`[0x5F42720]`, default 1) is set and `iForceLoadGameFreshStart` is 2 (that
  this means "form ids run low" is CLAIMED, from the setting's name). **0x83** is the console command `ForceReset` (handler
  0xC74960). **0x85** is the console command `HotloadPlugin` (`hotload`, handler 0x17C6D20): it resets inline and puts the
  player back.
- 0x187FDD0 (99355) is true only for a posted reset (0x82, 0x83, 0x84 and 1), never for 0x85 and 0x86, which run inside the
  dispatcher 0x1896020.
- **So a form pointer kept by a plugin is dead after every quit to the main menu** (at the default setting, unless bit 13 is
  set). Keep form ids, or drop pointers at the call 0x1897535 and look them up again behind the call 0x1897B19. Ask for a
  plugin's compile index again behind 0x1897B19 too: the loader runs again and the save's plugin list is handed over before it
  (0x1840EC6).
- Console lines for tests: `savequit` (quit to menu), `cgf "Game.CreateStarbornGame"` (New Game Plus), `hotload` (inline reset
  without New Game Plus).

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
