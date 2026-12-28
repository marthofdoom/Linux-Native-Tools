# Dead ends: tried, disproven, and by what

Look here before you spend a day. One line each; the link holds the rest. A dead end stays closed unless something new speaks for it.

| Tried | Why it does not work | Trust | More |
|---|---|---|---|
| **Building** | | | |
| CommonLibSSE-NG 3.7.0 on Skyrim 1.7.x | `Unsupported address library format: 5`, fatal in `SKSE::Init` | READ | [the fork](commonlib-mit-fork.md#which-build-has-what) |
| comparing two DLLs of the same source at `/O2` | MSVC inlines differently per file; about 2 of 10,136 functions differ anyway | PROVEN | [refactor](proving-a-refactor.md) |
| reading code from the Steam exe on disk | encrypted; unpack it once instead | PROVEN | [hook sites](hook-site-verification.md) |
| **Scripts, records, menus** | | | |
| `setstage SKI_ConfigManagerInstance 1`, `GetVersion()`, `OnGameReload` to refresh an MCM's title or tabs | SkyUI keeps both in the save; assign them in `OnConfigOpen()` | PROVEN | [Papyrus](papyrus-on-linux.md#an-mcm-shows-its-old-title-or-tabs-on-an-existing-save) |
| removing `RegisterForActorAction` from the script to stop its cost | the registration is in the save; unregister on load | PROVEN | [Papyrus](papyrus-on-linux.md#event-registrations-live-in-the-save) |
| Caprica in place of the Papyrus compiler | imports from `.psc` only, other defaults and folder layout | tried | [Papyrus](papyrus-on-linux.md#procedure-compile-verify-ship-how-mfo-and-meo-run-it) |
| MCM Helper's upstream JSON schema as a gate | it targets a newer version; good configs fail it | PROVEN | [MCM Helper](mcm-helper-config.md#validate-before-shipping) |
| houseCARL on Linux | refuses to start outside Windows; use lodebug | READ | [evaluation](housecarl-mcp-evaluation.md) |
| ReSaver's own parser for an NPC's inventory | wrong lengths of extra data on modded saves | PROVEN | [save inspection](resaver-headless-save-inspection.md) |
| **On screen** | | | |
| an input event sink plus `ControlMap` flags to lock the game's controls | the sink can't stop the event and the flags don't cover everything | PROVEN | [overlay](imgui-overlay-and-input.md#5-blocking-game-input-only-emptying-the-event-array-is-complete) |
| the ImGui backend as the only source of the B button | goes deaf when Steam Input switches the controller mode | PROVEN | [overlay](imgui-overlay-and-input.md#6-gamepad) |
| `io.DisplaySize` for the layout | wrong under Proton with an upscaler | PROVEN | [overlay](imgui-overlay-and-input.md#3-iodisplaysize-lies-under-protonupscalers-linux-specific) |
| **Speed** | | | |
| asynchronous BSA reads through a storage DLL | the game maps the archives, the hook never fires | PROVEN | [performance](performance-under-proton.md#dead-ends) |
| warming the file cache before the launch | 3 to 5 % slower | PROVEN | [performance](performance-under-proton.md#dead-ends) |
| **NPCs, combat, items, sound, loading** | | | |
| replacing only `act` of a combat node | stack drifts, crash minutes later | PROVEN | [page](combat-behavior-tree.md) |
| refusing a weapon only at the equip | AI chooses it again every 2 s and stands idle | PROVEN | [page](npc-equipment-choice.md) |
| adding a big constant to an item score | real scores reach 1320; scores never exclude | PROVEN | [page](npc-equipment-choice.md) |
| hooking the rescore function AE 0x811A10 | no callers | READ | [page](npc-equipment-choice.md) |
| writing a combat style to controller +0x38 | a copy; movement and dodge read the actor | READ | [page](combat-behavior-tree.md) |
| getting a cast animation from CastSpellImmediate | never, with any of the four sources | PROVEN | [page](casting-from-code.md) |
| letting an NPC heal others through his combat AI | no data row for such a spell | READ | [page](npc-spellcasting.md) |
| `SneakStart` to hide an NPC | he only crouches; detection sees him standing | PROVEN | [page](stealth-detection.md) |
| clearing a quest alias with null, ResetQuest or Clear | keeps the actor; force an XMarker in | PROVEN | [page](actor-ai-and-packages.md) |
| package "to coordinates" | no such location type | READ | [page](actor-ai-and-packages.md) |
| patching the attack call that SCAR patches | crash | PROVEN | [page](npc-attacks-and-bows.md) |
| StopCombat on the wrong thread as the cause of the freeze | fixed, freeze stayed; it was a leaked lock | PROVEN | [page](frozen-game-face-morph-lock.md) |
| "blinkless" re-enchant: strip the extra, Update*Ability, rebuild next task | effect active twice; use an equip cycle | PROVEN | [page](enchantments-on-items.md) |
| reviving instance enchantments after a load with Update*Ability | only a real equip does it | PROVEN | [page](enchantments-on-items.md) |
| `area` on a weapon enchantment | does nothing | PROVEN | [page](enchantments-on-items.md) |
| charge 0xFFFF as "free" marker | the item costs 20,000+ gold | PROVEN | [page](enchantments-on-items.md) |
| placeholder reference + AddObjectToContainer + delete the reference | the container keeps a freed list | PROVEN (crash) | [page](instance-data-and-events.md) |
| entry detours on sound functions; finding who plays the hum after a load | crash; nine attempts | PROVEN | [page](sound-engine.md) |
| forcing the player into an alias to empty it | he inherits its package | PROVEN | [page](furniture-and-alias-packages.md) |
| inflating records ahead, loading records in parallel | 0.7 % of the time; shared state | READ, cost PROVEN | [page](startup-data-load.md) |
| music files created during the session | never played | PROVEN | [page](music-engine.md) |
| `GetPermanentActorValue` for armor without spells | drops constant abilities too | PROVEN | [page](magic-effects-from-code.md) |
| magnitude calculated back from MGEF base cost | errors to the 10th power | READ | [page](magic-effect-records.md) |
| casing of Pandora's OUTPUT; updating Community Shaders against the shadow crash | no effect | PROVEN | [page](modlist-on-linux.md) |
| OCTREEVOXEL_*.SVO as terrain (WRC Generations) | a voxel copy | READ | [page](other-games/README.md) |

<!-- Engine and Starfield dead ends: add a bold row for the topic and one line each, in the same form. -->
