# Linux-Native-Tools: Bethesda modding from Linux

Engine facts, methods, tools and dead ends for Skyrim SE (1.5.97, 1.6.1170, 1.6.1179 GOG, 1.7.104) and Starfield, collected while building released mods **entirely
on Linux**: no Creation Kit, no xEdit, no Windows. It is also a handbook for AIs that mod. Public domain; take what you need.

**Every fact says how it is known:** PROVEN (seen running), SHIPPED (in a released mod, used by thousands without a report), READ (from the disassembly or source),
CLAIMED (only stated). SHIPPED speaks for 1.6.1170; 1.5.97 is READ unless marked PROVEN. [What the words cover](handbook/how-to-work.md#the-four-trust-words).

## The handbook, first

| Page | For |
|---|---|
| [Start here](handbook/start-here.md) | one page: what to read for which task, and how to record a finding |
| [How to think](handbook/how-to-think.md) | the loop of cause, prediction and check. Short enough for the system prompt of a small local model |
| [How to work](handbook/how-to-work.md) | scope, proof, review by risk, handing over |
| [Engine thinking](handbook/engine-thinking.md) | principles for changing a game from the inside, each with the case that paid for it |
| [Before you call it "not possible"](research-method.md) | the list to work through first |
| [Dead ends](dead-ends.md) | tried, disproven, and by what |

## I want to ... / I see ...

### Build and ship

| Task or symptom | Go to |
|---|---|
| build a DLL on this PC (MSVC under Wine) | [local build](native-dll-via-github-actions.md#procedure-local-build-with-msvc-under-wine) |
| build a DLL in CI and prove that the green run is mine | [CI build](native-dll-via-github-actions.md#procedure-compile-a-dll-and-prove-the-green-run-is-yours) |
| set up a new plugin project | [building a DLL](native-dll-via-github-actions.md#repo-layout-everything-under-native) |
| get or update CommonLib, check whether a symbol exists | [where CommonLib comes from](native-dll-via-github-actions.md#procedure-where-commonlibsse-ng-comes-from-and-verifying-a-symbol) |
| what the CommonLib fork changes, code that no longer compiles | [the MIT fork](commonlib-mit-fork.md) |
| `error C1001`, `C1085`, an old version string in a new DLL | [traps of the local build](native-dll-via-github-actions.md#procedure-local-build-with-msvc-under-wine) |
| `Unsupported address library format: 5` | [which build has what](commonlib-mit-fork.md#which-build-has-what) |
| new to SKSE plugins: events, threads, messages, logs, form lookup returns null | [plugin basics](skse-plugin-basics.md) |
| release, changelog, manifest | [releasing](releasing.md) |
| merge, review a branch, conflict markers | [git and review](git-review-hygiene.md) |
| prove that a refactor or file split changed nothing | [proving a refactor](proving-a-refactor.md) |
| test or tune without playing | [testing without the game](testing-without-the-game.md) |

### Install, run, read logs

| Task or symptom | Go to |
|---|---|
| install a build on another machine or a Steam Deck, keep two in sync | [deploy](deploy-and-logs.md#deploy) |
| my fix does nothing: is the new build running at all? | [verify the build](deploy-and-logs.md#verify-the-build-is-the-one-running) |
| find a plugin's log | [read logs](deploy-and-logs.md#read-logs) |
| the game hangs without a crash log | [frozen, not crashed](deploy-and-logs.md#the-game-is-frozen-not-crashed) |
| frozen for good after a load or a cell change | [leaked face morph lock](frozen-game-face-morph-lock.md) |
| a fault of a mod list on Linux | [mod lists on Linux](modlist-on-linux.md) |
| a plugin's web request under Proton | [networking](networking-under-proton.md) |
| what loading at startup costs, which threads load | [startup load](startup-data-load.md) |
| switch on the Papyrus log | [read logs](deploy-and-logs.md#read-logs) |
| turn a crash address into a line of code | [symbolize a crash frame](deploy-and-logs.md#symbolize-a-crash-frame) |
| MO2, Pandora, xLODGen, INI and prefix traps | [traps of MO2 on Linux](deploy-and-logs.md#traps-of-mo2-instances-on-linux) |
| slow launch, slow loads, launch options, a frame limit that won't go away | [performance under Proton](performance-under-proton.md) |

### Plugin files, scripts, menus, saves

| Task or symptom | Go to |
|---|---|
| write an ESP or ESL without xEdit | [ESP from Python](esp-without-xedit.md) |
| who wins this record or file, which script calls this function | [tools/lodebug](tools/lodebug/README.md) |
| look into one plugin | [tools/esp_query.py](tools/esp_query.py), [how](resaver-headless-save-inspection.md#plugin-side-espesm-record-queries--toolsesp_querypy) |
| perk trees | [perk trees](perk-trees-avif.md) |
| record byte layouts, copying records | [record layouts](record-layouts.md) |
| what spell and effect records say; effects with the same name | [magic effect records](magic-effect-records.md) |
| write a Mutagen patcher, load order by hand | [Mutagen](mutagen-patching.md) |
| make a mod work on any load order | [load-order agnostic](load-order-agnostic-esp.md) |
| Synthesis: `Compiled git patcher executable not found`, empty lists | [Synthesis on Linux](synthesis-on-linux.md) |
| compile Papyrus | [Papyrus](papyrus-on-linux.md) |
| a Papyrus event never comes, call scripts from a plugin | [Papyrus at runtime](papyrus-at-runtime.md) |
| an MCM shows old tabs or an old title | [Papyrus, MCM section](papyrus-on-linux.md#an-mcm-shows-its-old-title-or-tabs-on-an-existing-save) |
| an MCM is missing, or a new option is dead | [MCM Helper](mcm-helper-config.md#rules-that-fail-silently) |
| change the text of a finished MCM | [MCM editor](stubs/mcm-pex-editor.md) (tool: github.com/marthofdoom/MCM-Editor) |
| save data of a plugin (co-save), FormIDs in it, order of load events | [co-save](cosave-and-loading.md) |
| which of my runtime changes get into the save | [runtime state](saving-runtime-state.md) |
| change flags, save limits, a sick save | [save file facts](save-file-facts.md) |
| look into a `.ess`, an NPC's inventory | [save inspection](resaver-headless-save-inspection.md) |
| clean a save without the ReSaver window | [clean a save](resaver-headless-save-inspection.md#clean-a-save-without-the-resaver-window) |
| where can one walk: navmesh of Skyrim and Starfield | [navmesh](navmesh-format.md) |

### Addresses and hooks

| Task or symptom | Go to |
|---|---|
| read the exe offline (unpack, ids, vtables) | [tools/steamstub-rtti](tools/steamstub-rtti/README.md), then [tools/disasm](tools/disasm/README.md) |
| address of X on 1.6.1170, 1.5.97, GOG, 1.7.104 (large tables: search, don't read) | [functions](addresses-by-version.md), [vtables](addresses-vtables.md), [behavior tree nodes](addresses-behavior-tree.md) |
| which thread runs my code, what may a worker read | [engine threads](engine-threads.md) |
| prove an address, a slot or a signature | [checklist](hook-site-verification.md#procedure-checklist-verify-an-address-vfunc-or-hook-site) |
| let the DLL check its own addresses | [verified-address table](hook-site-verification.md#a-verified-address-table-generated-from-your-own-exe-checked-at-start) |
| does my hook ever run? | [passive probes](hook-site-verification.md#passive-observation-probes-the-rules-that-keep-them-passive) |
| is there a known hook for this | [known hooks](known-hooks.md) |
| port to another game build | [porting](porting-between-runtimes.md); ids in bulk: [tools/idmap](tools/idmap/README.md) |
| crash at MY offset with odd small pointers | [CommonLib traps](commonlibsse-ng-traps.md) |

### Engine behavior (Skyrim)

**Combat**

| Question | Go to |
|---|---|
| who does an NPC attack, and how to change that | [target choice](combat-target-selection.md) |
| start, refuse or end a fight; allies join; combat music and lines | [starting and ending](starting-and-ending-combat.md) |
| forbid single combat actions; hold a fighter near a point; crash at +0x85DC80 | [behavior tree](combat-behavior-tree.md) |
| my NPC never casts the spell; which spells the AI can't use | [NPC spellcasting](npc-spellcasting.md) |
| an NPC keeps changing weapons; forbid or prefer an item; torches, potions | [equipment choice](npc-equipment-choice.md) |
| which swing an NPC picks; an archer shoots once and stops; scatter | [attacks and bows](npc-attacks-and-bows.md) |
| who a melee swing hits, turning, walking backward | [melee](melee-hit-and-aim.md) |
| damage, armor, spell cost, block formulas, HitData | [combat numbers](combat-numbers.md) |

**NPCs**

| Question | Go to |
|---|---|
| give an NPC a package, make him stand still, travel, play an idle | [packages and aliases](actor-ai-and-packages.md) |
| the player is thrown out of chairs; empty a quest alias | [furniture and alias packages](furniture-and-alias-packages.md) |
| who is a follower now | [follower detection](follower-detection.md) |
| does an NPC see or hear somebody; make an NPC sneak | [stealth detection](stealth-detection.md) |
| theft, trespass, why the player pays for a follower | [crime and theft](crime-and-theft-alarms.md) |

**Items and magic**

| Question | Go to |
|---|---|
| tell items apart, rename them, give one its own data | [item instances](instance-data-and-events.md) |
| put an enchantment on one item and keep it after a load | [enchantments](enchantments-on-items.md) |
| equip or unequip from code; an invisible weapon | [equip from code](equip-from-code.md) |
| read or change inventories, chests, vendor stock, the barter menu | [inventories and vendors](inventory-containers-and-vendors.md) |
| cast a spell from code, heal somebody else, cast at a place, summons | [casting from code](casting-from-code.md) |
| a constant effect on another actor, one-handed master spells, armor rating | [magic effects from code](magic-effects-from-code.md) |
| potions and poisons | [alchemy](alchemy-and-potions.md) |
| replace a crafting menu, which station, a skill-up banner | [crafting stations and menus](crafting-stations-and-menus.md) |
| barter, tempering, lockpicking formulas | [economy and crafting](economy-and-crafting.md) |
| which perk entry points work for NPCs | [perk entry points](perk-entry-points.md) |

**Sound and other mods**

| Question | Go to |
|---|---|
| play or silence sounds | [sound](sound-engine.md) |
| music | [music](music-engine.md) |
| Custom Skills Framework, Seasons | [framework APIs](framework-apis.md) |

<!-- New engine pages: add a row above, worded as the question a reader has. tools/check_index.py fails until a page is linked. -->

### On screen

| Task or symptom | Go to |
|---|---|
| my own window or HUD in the game | [ImGui overlay](imgui-overlay-and-input.md) |
| a page in SKSE Menu Framework | [SKSE Menu Framework](skse-menu-framework.md) |
| controls lock but no window, B closes twice, the cursor jumps, wrong letters | [its symptom table](imgui-overlay-and-input.md#symptoms) |

### Starfield

Own index: [starfield/README.md](starfield/README.md). Tools for both games are above: [navmesh](navmesh-format.md) and the skills below.

## Other games

Unreal and rally games have their own index: [other-games/README.md](other-games/README.md).

## Tools in this repository

Python 3 unless noted. Tools that need game files take the paths from environment variables, see [tools/lnt_env.py](tools/lnt_env.py).

| Tool | Does |
|---|---|
| [lodebug](tools/lodebug/README.md) | read-only debugger for an MO2 load order: winners, files, script calls, BSA |
| [esp_query.py](tools/esp_query.py) | reads one plugin |
| [steamstub-rtti](tools/steamstub-rtti/README.md) | unpacks the exe, decodes Address Library ids, walks vtables |
| [disasm](tools/disasm/README.md) | annotated disassembly |
| [idmap](tools/idmap/README.md) | maps ids from one Skyrim build to another |
| [DumpNPCInventory.java](tools/DumpNPCInventory.java), [DumpOutfitState.java](tools/DumpOutfitState.java), [HeadlessClean.java](tools/HeadlessClean.java) | saves: inventory, outfit and race changes, cleaning |
| [build_site.py](tools/build_site.py), [its page parts](tools/site/README.md) | the website of these pages, with search: [marthofdoom.github.io/Linux-Native-Tools](https://marthofdoom.github.io/Linux-Native-Tools/). It builds itself after every change on `main` |
| [check_index.py](tools/check_index.py), [its test](tools/test_check_index.py) | this repository: unlinked pages, dead links, some private data (read the diff yourself) |

## Related repositories

| Repository (github.com/marthofdoom/...) | Holds |
|---|---|
| [MFO](https://github.com/marthofdoom/MFO) | followers: AI, overlay, address table, refactor proof, simulator |
| [APMF](https://github.com/marthofdoom/APMF) (Harbinger) | framework that takes over single facets of an NPC |
| [MEO](https://github.com/marthofdoom/MEO), [MAO](https://github.com/marthofdoom/MAO), [MRO](https://github.com/marthofdoom/MRO) | enchanting (item instances), alchemy (any load order, Synthesis), Requiem changes (ESP, Papyrus, hooks) |
| [CommonLibSSE-NG](https://github.com/marthofdoom/CommonLibSSE-NG), [vcpkg-registry](https://github.com/marthofdoom/vcpkg-registry) | the MIT fork and how builds get it |
| [claude-modding-skills](https://github.com/marthofdoom/claude-modding-skills) | six skills for AIs: briefs, local builds, verified addresses, Deck installs, Starfield game data, navmesh |
| [usvfs](https://github.com/marthofdoom/usvfs) | MO2's file system with read caches |
| [MCM-Editor](https://github.com/marthofdoom/MCM-Editor) | edits the text of finished MCMs |

When a page says "`tools/foo.py` in github.com/marthofdoom/MRO", read the real code there; the pages explain the why and the traps.
Not built: a visual [perk tree editor](stubs/perk-tree-editor.md). Looked at and not used: [houseCARL](housecarl-mcp-evaluation.md), an MCP server for load orders.

## Rules that hold everywhere

1. **Never trust format docs: dump a working record.** The engine rejects malformed records *silently*. Dump a vanilla record that already does what you want
   and match its subrecords, their order and their bytes.
2. **Verify against ground truth, not the manual.** Addresses against the exe, the Address Library file against a known id, plugins against the scripts.
3. **Take facts, not code.** Which hook site, which function, which layout: published by others, checked by you, written yourself. Nothing from GPL code goes into an
   MIT mod.
4. **ASCII only in Papyrus sources and the text they show.** Native UI may use Unicode, with a fallback font.
