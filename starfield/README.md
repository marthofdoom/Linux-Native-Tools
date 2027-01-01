# Starfield: engine and data facts for modding

Everything here is for **Starfield 1.16.244.0** (Steam build 23518663, SFSE 0.2.21). It says nothing about Skyrim, Fallout 4
or another Starfield version. Facts from the Skyrim pages of this repository do not carry over either: see
[what is different from Skyrim](#what-is-different-from-skyrim).

## Which page for which task

| I want to ... | Page |
|---|---|
| write an SFSE plugin: address library, tasks, messages, no co-save | [sfse-and-address-library.md](sfse-and-address-library.md) |
| run code once per frame on the main thread; take an engine lock; understand a hang after a load | [main-loop-threads-and-locks.md](main-loop-threads-and-locks.md) |
| hook something: which places are known, and which have been seen running | [known-hooks.md](known-hooks.md) |
| check that an address is right, or re-check after a game update | [address-table-1.16.244.md](address-table-1.16.244.md) (about 70 KB: search it for the RVA or id, do not read it whole) and [check_addresses.py](check_addresses.py) |
| read the exe myself without fooling myself | [reading-method.md](reading-method.md) |
| list, take, equip or remove items; loot worn armor; fix headless bodies; change prices | [inventory-death-and-worn-gear.md](inventory-death-and-worn-gear.md) |
| change how many sites (points of interest) a planet gets, and which; where Starborn temples come from | [planet-sites-creation.md](planet-sites-creation.md) |
| stop the game from deleting a site, or recognize a site after a load | [planet-sites-deletion-and-identity.md](planet-sites-deletion-and-identity.md) |
| read or set map markers, "discovered", "scanned" | [map-markers-and-scans.md](map-markers-and-scans.md) |
| listen to an engine event, or show a HUD message | [events.md](events.md) |
| put the player on any planet; follow the star map's fast-travel rules | [travel-and-landing.md](travel-and-landing.md) |
| move the clock, read the time, understand local days | [time-and-calendar.md](time-and-calendar.md) |
| notice saves and loads; know what a save keeps; find the save folder | [saves-and-loads.md](saves-and-loads.md) |
| change a game setting or a global; add an option to the game's own settings page | [settings-globals-options.md](settings-globals-options.md) |
| turn form ids into file + local id; form type numbers; override rules; quest flags | [forms-files-and-ids.md](forms-files-and-ids.md) |
| read planets, stars, systems, distances, faction ownership | [planet-and-star-data.md](planet-and-star-data.md) |
| read or write ESM, BA2, NIF, `.mesh`, materials, strings, `.sfs`, `.biom` files | [file-formats.md](file-formats.md) |
| read navmesh, or let the engine build or cut it at run time | [navmesh.md](navmesh.md) |
| build or measure interiors from the vanilla kits; windows and see-through doors; wall finishes | [kit-geometry.md](kit-geometry.md) |
| lay out an interior the way vanilla does: room sizes, hubs, halls, locks, furniture | [interior-design.md](interior-design.md) |
| read or write lights; understand recolored ground decals; tell whose place it is | [lights-decals-and-swaps.md](lights-decals-and-swaps.md) |
| tell load doors, airlocks, lifts, Cutter barriers apart; read locks and keys; doors in the navmesh | [doors.md](doors.md) |
| make a vendor, doctor, inn or bounty service; mission boards and supply jobs; research projects; add loot without overriding lists | [vendors-services-and-jobs.md](vendors-services-and-jobs.md) |
| slide a wall or move a reference | [moving-references.md](moving-references.md) |
| place or spawn an object or actor | [forms-files-and-ids.md](forms-files-and-ids.md#create-a-reference-from-native-code) and [console-from-native-code.md](console-from-native-code.md) |
| put names and numbers into slates, books, terminals | [text-and-terminals.md](text-and-terminals.md) |
| know the vanilla enemy AI's numbers | [combat-ai-data.md](combat-ai-data.md) |
| place guards, patrols and reaction areas; know how many people a place has and which roles exist | [people-and-guards.md](people-and-guards.md) |
| know what counts as a crime, who is a witness, how to switch it off; how vanilla stages a fight | [crime-and-factions.md](crime-and-factions.md) |
| run console commands from a DLL; know which commands are stubs | [console-from-native-code.md](console-from-native-code.md) |
| test in game without a person at the keyboard; reproducible DLL builds | [unattended-test-runs.md](unattended-test-runs.md) |
| know what other installed mods touch | [other-mods.md](other-mods.md) |
| check whether an idea has already failed | [dead-ends.md](dead-ends.md) |
| know what nobody has settled yet, and where two readings disagree | [open-questions.md](open-questions.md) |

## Trust words

Every fact carries one of four words. They are about **this** game version.

| Word | Means | What you may do with it |
|---|---|---|
| **PROVEN** | seen running: a log line, a test or an effect in the game | build on it |
| **SHIPPED** | an address, offset, id or signature used by the code of a published release for this version, with no report against it. Here that is always [marth Loot Fix](https://github.com/marthofdoom/marth-Loot-Fix) 1.0.0, released 22 December 2026, so its time in the field is short | use the address. It does **not** say that a statement about behavior is right, nor that a hook there ever fires |
| **READ** | taken from the disassembly, a record dump or a file; not seen running | use it with a check and a test. Disassembly proves that a path exists, not that it runs |
| **CLAIMED** | only stated or inferred | find out first |

Two more words, for hook sites only: **installed** means that the bytes matched and the call was patched in the running
game, but no log line of a hit exists yet. **Not seen to ask** means that it was installed in a run that watched for a hit
and none came.

How the pages write things:

- `0x18425D0 (98647)`: RVA and Address Library id. The image base is 0x140000000.
- `0005B625`: eight hex digits without `0x` are a form id, for files other than add-ons in `Starfield.esm`.
- `[0x5E71700]`: the value stored at that address. `+0x54`: an offset in the object named before it.
- Function names describe what the reader saw. They are not engine symbols, unless a string, an RTTI name or a console or
  Papyrus registration in the exe carries the name.

**Where it comes from:** own disassembly of the exe, own readers for the data files, own logs. No header, name or signature
from CommonLibSF (GPL-3.0) was used. Please do not complete these pages from it.

## What is different from Skyrim

| Subject | Starfield 1.16.244 | Page |
|---|---|---|
| Address Library | "format 5": a plain array of RVAs. Skyrim ids, offsets and decoders are useless here | [sfse](sfse-and-address-library.md) |
| Exe on disk | not packed, can be disassembled as it is. No SteamStub step | [reading method](reading-method.md) |
| Script extender tasks | run several times per frame, on several threads | [sfse](sfse-and-address-library.md) |
| Script extender messages | SFSE 0.2.21 sends none for save, load or new game, and has **no co-save** | [saves](saves-and-loads.md) |
| Units | meters. An exterior cell is 100 x 100 m | [kits](kit-geometry.md) |
| Form ids | three kinds of plugin: full, medium (`FD`), small (`FE`), each numbered on its own | [forms](forms-files-and-ids.md) |
| Overrides | record flag 0x4000 is a partial override: only the changed fields are in it | [forms](forms-files-and-ids.md) |
| Outdoor places | the worldspace in the plugin is a template. Each placed site is a run-time copy whose form id changes | [sites](planet-sites-deletion-and-identity.md) |
| Loot | a dead NPC's worn suit is hidden from every loot menu | [inventory](inventory-death-and-worn-gear.md) |
| Clock | `TimeScale` is overwritten on every arrival. Changing the global has no lasting effect | [time](time-and-calendar.md) |
| Planet and star data | in a run-time component database, not in the form | [planets](planet-and-star-data.md) |
| Navmesh | version 17, triangles of 21 bytes, almost no door links | [navmesh](navmesh.md) |
| Materials | one compiled database, no loose material files | [formats](file-formats.md) |

The same as in Skyrim: `REFR` rotation is clockwise around z (a compass heading), and plugins can be written from a script
without xEdit or the Creation Kit.

## Tools

All are MIT-licensed skills with plain Python scripts, usable without an AI:

- [game-data](https://github.com/marthofdoom/claude-modding-skills/tree/main/skills/game-data): reads records, strings, BA2,
  NIF, `.mesh`, materials and the load order in a save.
- [navmesh](https://github.com/marthofdoom/claude-modding-skills/tree/main/skills/navmesh): reads and checks navmesh, paths,
  doors, pictures.
- [verified-game-addresses](https://github.com/marthofdoom/claude-modding-skills/tree/main/skills/verified-game-addresses):
  the method for hooks that refuse to run on a mismatch.
- [windows-mod-build-on-linux](https://github.com/marthofdoom/claude-modding-skills/tree/main/skills/windows-mod-build-on-linux):
  MSVC under Wine.
- [check_addresses.py](check_addresses.py) in this folder: compares the address table with your exe.
