# What is in a save file: change flags, limits, and signs of a sick save

Which bits of a change form tell what the save overrides, the hard limits of saves and sessions, and the checks ReSaver uses. Skyrim SE/AE.
Reading a save without a GUI: [resaver-headless-save-inspection.md](resaver-headless-save-inspection.md). Your own data in a save: [cosave-and-loading.md](cosave-and-loading.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## The save hides the plugin

Data of an NPC in the save hides the plugin's record for the rest of the playthrough. So "I changed the ESP and nothing happened" on an old save is expected. Save Unbaker shows that single fields can be cleared at load (NPC weight, opposite-gender animation flag, transforms of immovable
persistent references).

## Change flags: what a change form overrides

Each change form has a u32 of flags, and the meaning depends on the record type. **A flag that is not set proves that the running game never touched that field.** Bit 0 = form flags, for all types.
CLAIMED: from the UESP wiki, documented for 1.5.97, not checked again against a save by us.

| Type | Bits |
|---|---|
| NPC_ | 1 base data, 2 attributes, 3 AI data, 4 spell list, 5 full name, 6 factions, 9 skills, 10 class, 11 face, 12 default outfit, 13 sleep outfit, 24 gender, 25 race |
| REFR family, with ACHR | 1 move, 2 havok move, 3 cell changed, 4 scale, 5 inventory, 6 ownership, 7 base object, 25 promoted, 26 activating children, 27 leveled inventory, 28 animation, 29 encounter zone, 30 created only, 31 game only |
| ACHR only | 10 life state, 11 package data, 12 merchant container, 17 dismembered limbs, 18 leveled actor, 19 disposition, modifiers: 20 temporary, 21 damage, 22 override, 23 permanent |
| REFR, not ACHR | 10 item data, 11 ammo, 12 lock, 21 empty, 22 open default state, 23 open state |
| QUST | 1 flags, 2 script delay, 26 already run, 27 instances, 28 run data, 29 objectives, 30 script, 31 stages |
| CELL | 1 flags, 2 full name, 3 ownership, 28 exterior short, 29 exterior char, 30 detach time, 31 seen data |
| FACT | 1 flags, 2 reactions, 31 crime counts |
| BOOK | 5 teaches, 6 read |
| LVLN, LVLI, LVSP | 31 added object |
| FLST | 31 added form |
| ECZN | 1, 31 |
| LCTN | 30 keyword data, 31 cleared |
| PACK | 30 waiting, 31 never run |
| INFO | 31 said once |
| SCEN | 31 active |
| INGR, NOTE, SMQN | 31 |
| DOOR | 17 |

Initial data of the REFR family, the first match wins: created form (id >= FF000000) -> type 5, 31 bytes; promoted or cell changed -> type 6, 34 bytes; havok move or move -> type 4, 27 bytes; otherwise none.
CELL: no detach time -> 0; else exterior char -> 1; else exterior short -> 2; else 3.

## Hard limits

| Limit | Value | Trust |
|---|---|---|
| reference handles | about 1.05 million; SSE Engine Fixes 7.0 only WARNS, at 800,000 in the main menu and 1,000,000 after a load | limit CLAIMED, warning READ |
| uncompressed save size | 64 MB in the engine; `iSaveGameMaxSize` raises it | CLAIMED |
| created forms | 0xFF ids are never freed; the ceiling is quoted as FF3F0000 | CLAIMED |
| open files (stdio) | 512. Past it the game reports a healthy save as damaged; `bMaxStdIO` in Engine Fixes cures it | setting READ, effect CLAIMED |

Load faults that others have already fixed; look here first (from the mods' settings and pages, not tested by us):
- NPC perks applied twice on load: `bDoublePerkApply` in Engine Fixes.
- Climate data missing when loading in an interior: `bClimateLoad` in Engine Fixes.
- Never saved by the engine: power cooldowns, harvested flags, charge and value of player-made enchantments (all covered by Scrambled Bugs), food effects.

## When does ReSaver call a save sick?

Read from its source (`Worrier.java`, FallrimTools).

- **Fatal:** file broken or truncated; exactly 255 or 256 plugins; no Papyrus block; truncated string table; a form id 0 in the id array.
- **Warnings:** any unattached instance; any undefined element or thread; more than 50 stacks or 150 frames (above 200 / 1000 it names the two most frequent scripts); a thread of 100 frames or more; Papyrus data more than 5 % smaller than in the previous save (previous = same character,
  save number less than 10 lower); a "canary" value that became 0.

The jar can be used as a library without its window; the sources are in the jar next to it. Check the FallrimTools license before you copy code.
