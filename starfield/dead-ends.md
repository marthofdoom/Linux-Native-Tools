# Dead ends: believed, tried, disproven

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

Read this before you plan. Each row was believed by somebody and then disproven by the thing named in the third column.
"Game" = seen in the running game or its log. "Reading" = disassembly or data.

## SFSE, threads, saves

| Believed or tried | Truth | Disproved by | More |
|---|---|---|---|
| an SFSE permanent task runs once per frame on the main thread | it runs after every command-queue run, on several threads | game (counters) | [sfse](sfse-and-address-library.md) |
| SFSE sends messages for save and load | this version never does | reading of the DLL | [sfse](sfse-and-address-library.md) |
| `[0x5F43DC8]` is the main thread id | it is the owner of the drain lock. Use `[0x5E71700]` | game (test run) | [main loop](main-loop-threads-and-locks.md) |
| `ExecuteConsoleLine` runs the line at once | it only queues it | game (an unchanged list after the call) | [console](console-from-native-code.md) |
| the game hangs after `coc` because the save is damaged | lock inversion in the planet content code | reading, thread dump | [main loop](main-loop-threads-and-locks.md) |
| 0x166C190 is the Papyrus save | it is the save button of the system menu | reading (RTTI) | [saves](saves-and-loads.md) |
| `PerformGameReset` runs for every load | an ordinary load never calls it; only reset requests do | reading | [saves](saves-and-loads.md#full-reset-every-form-is-released) |
| form pointers stay valid until the game exits | every quit to the main menu releases all forms (request 0x82, default setting) | reading | [saves](saves-and-loads.md#full-reset-every-form-is-released) |
| compare the galaxy or calendar pointer to notice a reset | both are static objects, the address never changes (0x59AD34, 0x95190A) | reading | [saves](saves-and-loads.md#full-reset-every-form-is-released) |
| a reset keeps the forms and re-reads the records in place | the records are re-read for every request, but only after request 1 do those forms stay | reading | [saves](saves-and-loads.md#full-reset-every-form-is-released) |

## Items and loot

| Believed or tried | Truth | Disproved by | More |
|---|---|---|---|
| 0x19A20C0 unequips and 0x19A2780 equips | the other way round | game (added clothes were never worn) | [inventory](inventory-death-and-worn-gear.md) |
| a perk condition on the item at entry point 0x3C changes its price | the price function has no item argument | reading | [inventory](inventory-death-and-worn-gear.md) |
| container menu mode 1 is pickpocketing (inferred) | withdrawn. A separate `PickpocketMenu` exists, and a corpse opens in mode 0. What mode 1 is stays open | reading, game | [open](open-questions.md) |
| quick loot has a vanilla "take all" | the game's own HUD file has no such button. StarUI HUD adds it and sends one "item pressed" event per row | reading of the HUD files | [hooks](known-hooks.md) |

## Sites on planets

| Believed or tried | Truth | Disproved by | More |
|---|---|---|---|
| raising `uPlanetContentMaxSavedOverlays` keeps sites | an age rule without a count deletes them anyway | reading, game | [deletion](planet-sites-deletion-and-identity.md) |
| `iHoursToRespawnCell` only resets cells | it also deletes sites (168 h) | reading, game | [deletion](planet-sites-deletion-and-identity.md) |
| more requests per block give more sites | the branch quota `NAM9` is the limit | game: 10 to 32 requests on one planet gave 29, 29, 26 at every step | [creation](planet-sites-creation.md) |
| a smaller `PCM_BlockCreationMinDensity_*` gives more sites | a minimum of 300 m is in the code, and the global works only inside one branch | game (four steps, the same result) | [creation](planet-sites-creation.md) |
| the density globals are a density | they are meters | reading | [creation](planet-sites-creation.md) |
| site record byte +0x30 means "scanned" | it is also set at creation (34 of 49 records had 0). Ask 0x1306E80 for the marker | game, reading | [markers](map-markers-and-scans.md) |
| form ids of placed sites are stable | they are new after a restart | game | [deletion](planet-sites-deletion-and-identity.md) |

## Markers and scans

| Believed or tried | Truth | Disproved by | More |
|---|---|---|---|
| marker flag bit 8 means scanned | only Papyrus `AddToMap` sets it | reading (all writers searched) | [markers](map-markers-and-scans.md) |
| a scan discovers the marker | it sets no flag and sends no discovery event | reading | [markers](map-markers-and-scans.md) |
| 0x159A470 completes a marker scan | it runs for plants and animals only | reading | [events](events.md) |
| 0x1A1C890 fills the list of markers | it only sends the refresh event | reading | [markers](map-markers-and-scans.md) |

## Travel, time, planets

| Believed or tried | Truth | Disproved by | More |
|---|---|---|---|
| `[planet state + 0x80]` is where the player is | it is the last loaded surface. Use 0x17E2710 | reading | [travel](travel-and-landing.md) |
| 0x18778E0 takes game hours | it takes real seconds, multiplied by `TimeScale` | reading | [time](time-and-calendar.md) |
| a star-map trip has a target reference and a distance | only trips inside the loaded area have | reading | [travel](travel-and-landing.md) |
| `ENAM` +52 is the day length | it is turns per 24 h (Earth 1.0, Mars 0.96) | data | [planets](planet-and-star-data.md) |
| `lop`, `lopb`, `lopa`, `lapm`, `fcff` do something | stub handler | reading | [console](console-from-native-code.md) |

## Enemy AI

| Believed or tried | Truth | Disproved by | More |
|---|---|---|---|
| enemies see 64 m far | 64 is the exe's default of `fSneakMaxDistance`. The data sets 60, and sight multiplies it by 1.5 | reading | [AI](combat-ai-data.md#seeing-hearing-losing-the-player) |

## Quests, doors, navmesh

| Believed or tried | Truth | Disproved by | More |
|---|---|---|---|
| quest flag bit 1 means succeeded | failed quests have it as well | reading | [forms](forms-files-and-ids.md) |
| a door record moves its wall | it only plays an animation | reading | [moving](moving-references.md) |
| doorways can be read from the navmesh's door links | there are 1,266 rows in the whole game | data | [navmesh](navmesh.md) |
| navmesh is never made at run time | a Recast generator ships in the exe | reading | [navmesh](navmesh.md) |
