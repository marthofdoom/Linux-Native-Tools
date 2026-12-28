# Controlling an NPC you do not own: packages, quest aliases, travel, holding still

How to give any NPC a package at runtime, take it away again, make him walk, wait, cast or stop, without touching his base record.
Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104. Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words).

Neighbor pages: [npc-spellcasting.md](npc-spellcasting.md) (combat AI casts), [casting-from-code.md](casting-from-code.md),
[combat-target-selection.md](combat-target-selection.md), [starting-and-ending-combat.md](starting-and-ending-combat.md),
[combat-behavior-tree.md](combat-behavior-tree.md), [npc-equipment-choice.md](npc-equipment-choice.md),
[npc-attacks-and-bows.md](npc-attacks-and-bows.md).

Fill aliases, equip and move actors on the main thread only: [engine-threads.md](engine-threads.md).

**The basic idea:** there is no "do this now" call that works for an actor. Arrange what the engine asks for (a package on the reference, a spell and a target in
combat) and let the actor's own AI act.

## Give a package to any NPC

Trust: PROVEN on AE, READ on SE.

1. Make a quest with a reference alias. Put your package on the alias (ALPC).
2. Fill the alias at runtime: `TESQuest::ForceRefTo(aliasID, ref)`, AE 25052, SE 24523, 1.7 0x3D4FA0. Main thread.
3. Call `Actor::EvaluatePackage(true, false)`. Without it the engine looks again after about 10 s.
4. To release him, fill the alias with something else ([below](#take-the-package-away-again)), then EvaluatePackage again.

- It works on this one reference. The base record and other copies of the NPC stay untouched.
- It adds. Aliases of a follower framework stay on the actor beside yours.
- It works without any plugin code: a filled alias in an ESP is enough.
- Do not use the package lists of the base record (DPLT, PKID) for an NPC you do not own: every copy of that NPC shares them.
- Do not build frame-exact behavior on packages. A cast package takes a few seconds to start.

At runtime the packages are in `ExtraAliasInstanceArray` on the reference: entries `{ TESQuest* quest; alias; packages }`. The engine reads them in
`Actor::CheckForCurrentAliasPackage` (Character slot 0x49).

### What an alias fill changes

Trust: READ on three builds.

`ForceRefTo` returns at once if the alias already holds that reference. Otherwise the old occupant loses the alias's factions, spells and instance. The new one gets: a persistent reference,
the alias entry with its packages, factions, `AddSpell` for alias spells, `EndInterruptPackage(false)`, three calls on the AI process, items, display name. The quest's lock (+0xD0) protects
only the quest's maps. So a fill from a worker thread races with the actor's own update: fill and evict on the main thread.
Inner calls: old occupant out AE 25051 0x3CDB00, SE 0x374B20; new one in AE 24011 0x398D20, SE 0x340500.

Conditions on the alias fill are tested when the quest starts, not all the time. They cannot claim an actor on demand.

## Which quest owns the actor

Trust: PROVEN on AE.

The engine does not take "the best quest with a valid package". It takes the quest with the highest priority whose alias holds the actor, then asks that quest. Vanilla priorities: default 30,
DialogueFollower 50, scenes 80 to 96.

- **A quest that holds the actor and offers no valid package freezes him.** Never "release" by a condition that turns the package off.
- **The priority is read when the alias is filled.** A later write to `quest->data.priority` does not move the actor.
- So: fixed priority, and switch by filling and evicting.
- A package that owns the actor while nothing happens and nothing is spent means that an input could not be resolved. It does not mean the package did not arrive.

## Take the package away again

Trust: PROVEN on AE.

`ForceRefTo(alias, marker)` with an XMarker (base 0x0000003B) pushes the actor out. Make the marker once per session at kPostLoadGame and kNewGame. Use a marker, **never an actor and never the player**: an actor in an alias with packages is thrown out of
chairs, benches and ore veins, about once a second, even if no package runs. Aliases without packages are harmless.
More about the player: [furniture-and-alias-packages.md](furniture-and-alias-packages.md).

The fill is saved. A fixed plugin still finds the old state in old saves: on load, move every actor INCLUDING the player out of such aliases.

| tried | result |
|---|---|
| `ForceRefTo(alias, null)` | does not empty the alias |
| `TESQuest::ResetQuest` (AE 25014) | does not drop a forced reference |
| Papyrus `ReferenceAlias.Clear` through the VM | returns false for an alias without a script |
| lower the quest priority at runtime | the actor stays |
| turn the package off by a global in its condition | the actor freezes |

## The package is offered but he does not take it

Trust: PROVEN on AE (16 of 16 taken after the call, 0 in about 75 s without it), READ on SE.

- Slot 0x49 is asked rarely. After your answer changed call `EvaluatePackage` once (AE 37401 0x66CCF0, SE 36407 0x5DB310, 1.7 0x67F7B0). It only sets two bits; the actor's own update does the work.
- Call it AFTER your answer can be seen by the hook. One step too early gave 0 of 6.
- The same package again does nothing. To change the target of a running package, offer a DIFFERENT package form.
- `EvaluatePackage(x, true)` (reset AI) in combat clears the combat group, and the next hit does no damage.
- PapyrusUtil's package overrides sit above slot 0x49. Packages the engine creates at runtime never ask it.
- `ClearPackageOverride` (PapyrusUtil) removes overrides of OTHER mods too, and its overrides stay in the save.

### In combat another package replaces yours

Trust: PROVEN on AE (12 of 12), READ on SE.

The package selector (AE 37172 0x65DE90, SE 36193 0x5CD930, 1.7 0x670880) asks slot 0x49 first and then, for an actor with a combat controller and a package without Ignore Combat, takes the
"enter combat override" package: from the alias, then from the NPC's list. `GetEnterCombatOverridePackage(npc, actor)`: AE 24673, SE 24169, called at AE +0xF3, SE +0xEA. Every vanilla
follower alias has one (0x00109124). Give your package the flag Ignore Combat (0x00100000).
`AIProcess +0x139` is the "ignoring combat" bit. The engine writes it again at every package start (AE 39434, 39181) and at procedure nodes (AE 29290).

### Dead ends in package selection

- Slot 0xDF `PutCreatedPackage(package, true, false)` replaces the current package, fires OnPackageEnd on it, and the framework that owned it tears down its state. Use it only to watch.
- `GetCurrentPackage` is not virtual. `AIProcess::currentPackage` is plain data without a setter.
- The virtual functions 0x01 to 0x10 of `BGSProcedureTreeProcedure` have no known names.

## When a package ends

Trust: READ on three builds, agrees with field use.

A finished package STAYS the current one, and the actor stands there. The engine sends one OnPackageEnd and sets AIProcess +0x136 bit 0x20. So OnPackageEnd does not mean "he has another
package now", and a travel package can end short of a target that moves. General flag bit 11 changes this to "clear and start again"; bit 14 makes a forced evaluation return early.
Procedure advance: AE 0x6D6FC0, SE 0x644600, 1.7 0x6E9B70.

Event sources in `ScriptEventSourceHolder` (AE 14298, SE 14108): package +0x948 (reference +0x00, package id +0x08, type +0x0C: 0 start, 1 end, 2 change), activate +0x58, open / close +0x8F0.

## Where a package can send him

Trust: READ on SE and AE; types 0 and 1 PROVEN.

`PackageLocation` is 0x18 bytes: type +0x08, radius +0x0C, one 8-byte value +0x10.

| type | value | can be written at runtime |
|---|---|---|
| 0 near a reference | u32 handle | yes |
| 1 in a cell | `TESObjectCELL*` | yes |
| 2 package start, 3 editor location, 12 self | none | nothing to write |
| 4, 5, 7, 10 | not implemented in this function | no |
| 6 linked reference | keyword, resolved on the ACTOR | per actor |
| 8, 9 alias | alias index in the owning quest | needs that quest |

**There is no "go to these coordinates".** No type reads a position. Place an XMarker, move it, and use type 0. Use type 12 for "where he stands", not type 0 with a null reference.

In packages made from a template the value of an input is at `IPackageData* + 0x10`. Preferred speed counts only with flag 0x2000. Flag and speed (+0x26) are copied into the running package when
it STARTS: write them before.

### Doors, moving, other cells

- `ActivateRef(door, npc)` on an unlocked load door takes the NPC through (AE 19796, SE 19369; SHIPPED). In high process the first call starts the fade and RETURNS FALSE; about one second later
  he is moved. Otherwise he moves at once. There is no distance test. Refused: mounted or interacting actors, a locked door without the key, an actor without a process.
- An NPC who activates a locked door may unlock it, with crime alarms: [crime-and-theft-alarms.md](crime-and-theft-alarms.md).
- Moving an actor who is not loaded: `TESObjectREFR::MoveTo_Impl` (AE 56626 0xA447F0, SE 56227 0x9AE5C0, 1.7 0xA5D370) with parent cell, worldspace, point, rotation, main thread. Papyrus `MoveTo` queues the
  same call (AE 56101, SE 55572). For NPCs it ends furniture use first. The unloaded case was not seen running.
- Papyrus `PathToReference` blocks its script until the walk ends.

### Find a point he can reach

Trust: PROVEN on AE (self-test build).

Main thread. Copy the list `cell->navMeshes->navMeshes` under the cell's spin lock. Find the triangle under the actor (height difference up to 150), then search outward from triangle to triangle.
For edge e of a triangle:

- `triangleFlags & (1 << e)` clear: `triangles[e]` is the neighbor in the same mesh, 0xFFFF = none.
- set: `triangles[e]` is an index into `extraEdgeInfo`. Type kPortal gives `portal.otherMeshID` (a NAVM form id) and `portal.triangle`. Other types (ledges, enable / disable) are not plain walking.

Skip triangles with `kDeleted`. `BSNavmesh`: vertices +0x10 (12 bytes each), triangles +0x28 (0x10 bytes: 3 vertices, 3 neighbors, flags +0x0C), door portals +0x58, closed doors +0x70, obstacles +0xD0,
triangle-to-obstacle map +0xE8. For the nearest reachable point take the closest point on a triangle. This is good enough to rank places by walking distance. The engine's own path decides.

## Make him stand still

Trust: PROVEN on AE, READ on SE. Two calls, both needed; the package stays current and no package event fires.

| call | AE | SE | 1.7 |
|---|---|---|---|
| `SetDontMove(actor, true)` stops translation | 37489 0x6750D0 | 36490 0x5E3330 | 0x687BA0 |
| `KeepOffsetFromActor(actor, himself, 0...)` removes the goal | 37894 0x697110 | 36870 0x603990 | 0x6A9C90 |
| undo: `ClearKeepOffsetFromActor` | 37895 0x697250 | 36871 0x603AC0 | 0x6A9DD0 |

None of the three is bound in CommonLibSSE-NG. When somebody stands in an NPC's way, a runtime package of kind 36 "Movement Blocked" runs.
To hold him near a point in a fight: [combat areas](combat-behavior-tree.md#combat-areas-how-far-an-npc-may-move-in-a-fight).

## Bystanders and retreating followers stand and stare

Trust: PROVEN on AE, READ on SE and 1.7.

An actor out of combat who notices a fight gets a runtime Spectator package (procedure 24) through Character slot 0xDC `InitiateSpectator(threat)` (AE 0x7270E0, SE 0x6932D0, 1.7 0x739C10).
It is put on with slot 0xDF, so slot 0x49 never sees it. Refuse in slot 0xDC before the original runs. In 0xDF the package exists already.

## UseMagic packages

Trust: PROVEN on AE (8 probes on one NPC), counts READ from 5,857 packages in Skyrim.esm.

A UseMagic package means "stand and cast". It holds the actor in place, also in a fight, and **it costs no magicka** (a spell of cost 343 left the pool at 1000). Vanilla mages who move and cast run combat AI.

| spell | target input | result |
|---|---|---|
| fire and forget, aimed | type 0 a reference; type 4 ANOTHER alias | casts, with animation |
| fire and forget, Self | type 0, also the caster himself | casts |
| concentration, Self | type 6 (self), without QNAM | casts |
| concentration, Self | type 0 | nothing |
| concentration, target actor | type 0 | casts |
| any | type 4 with the alias that delivers the package | hangs silently and holds him |

Start (procedure vtable AE 0x1857C50, update 0x487CB0, start 0x4888AD): parameter 10 bit 1 = dual cast, else `MagicCaster::CastSpell`. The target must be inside `fAIAimBlockedToleranceDegrees` of the
actor's facing. Parameters 4 / 5 give the cast time.

## Writing PACK records

More on writing records: [esp-without-xedit.md](esp-without-xedit.md). Trust: READ from Skyrim.esm by count, unless marked.

You do not write templates. Skyrim.esm has 104 (PACK type 19). Point `PKCU` at one and give only your inputs.

| template | form |
|---|---|
| UseMagic / UseMagicRepeat | 000504F5 / 000F5842 |
| UseWeapon | 0001C338 |
| Travel | 00016FAA (inputs: 0 Location, 2 RideHorseIfPossible, 4 PreferPreferredPath) |
| HoldPosition | 000503D0 |
| Activate | 00019B2D |

UseMagic inputs by uid: 0 Place to Travel, 1 Destination, 2 Location, 3 Spell, 4 Target, 5 HoldWhenBlocked, 6 / 7 CastTime min / max, 8 / 9 CooldownTime, 10 / 11 NumToCast, 12 DualCast.

- **`QNAM` (owner quest) is needed when an input names an alias**, and stands directly before `PKCU`. 626 of 626 packages with an alias input have it, 0 of 2,109 have it after PKCU.
  Without an alias input leave it out (611 vanilla packages have it anyway).
- Target types: 0 a reference (`ObjectRefHandle`), 4 another alias, 6 self.
- For a package that must run in a fight: Ignore Combat (0x00100000), not Must Complete.
- Preferred speed (PKDT byte 6: 0 walk, 1 jog, 2 run, 3 fast walk) does nothing without general flag 0x00002000.
- Quest record: DNAM = flags u16, priority u8, pad, delay float, type u32. ANAM (next alias id) stands before the aliases in all 1,607 quests that have some.
- Good originals to copy: `TG08BMercerCombatOverrideCastAtBrynjolf` 000FCC26 (UseMagic, QNAM, alias target), `VC01FalionAtSummoningCircle` 0010FF16 (travel to an alias, radius 128 is about arm's length),
  `CWFinaleLeaderExecuteEnemyLeader` 000D1E21 (UseWeapon on an alias).

**Changing an input at runtime** (PROVEN trap): the name map of a runtime package holds TYPE names ("TargetSelector", "Bool"), not input names ("Spell", "Target"). Those are only on the vanilla template.
Look in the template's map when the name is missing, not only when the map is null.

## Animations and head tracking

### `PlayIdle` returned true and nothing plays

Trust: PROVEN on SE and AE field use, READ for the rest.

`AIProcess::SetupSpecialIdle` (AE 39256 0x6DDE70, SE 38290 0x64B140) as (process, actor, 0x40, idle, true, false, target). Papyrus `PlayIdle` does the same.

- False at once without a high process. The 5th argument tests the idle's own conditions with actor and target: IdleActivatePickUpLow needs something to carry, so it is refused on a container.
- **True means accepted or queued.** Proof that it plays is an entry event of the target state (IdleLockPick: IdleOffsetStop or OffsetStop; IdleGive: IdleOffsetStop).
- `IdleStop` marks the end of a clip. Combat graphs send it too: ignore one that comes before the entry event.
- You cannot ask for the current idle: `IsIdlePlaying` (AE 21514) always says 0, `lastIdlePlayed` is the last one, `currentProcessIdle` is cleared on success.
- End a looping idle with `NotifyAnimationGraph("IdleForceDefaultState")`, never while he sits or sleeps: it throws him out of the furniture.
- `NotifyAnimationGraph` returning true also means only "queued".

### Head tracking

Trust: PROVEN on AE. Dead end. `AIProcess::SetHeadtrackTarget(actor, point)` owns only one of five writers (default, combat, dialogue, procedure, script). An NPC with a running package takes his head
back at once. Writing every frame gives a visible fight. No clean place to block the others was found.

## Followers: skills and perks jump by themselves

Trust: PROVEN on AE (armor skills went from 46 to 100).

- An NPC with the auto-calc flag (ACBS 0x10) gets ABSOLUTE skill, health, magicka and stamina from class and level again at level-up and on load. What you added to the base is lost. Keep your own baseline and
  write it again. Never add a difference on top of the present value.
- `Actor::ApplyPerksFromBase` applies all base perks once more without clearing: every call doubles the entry point perks.
- `TESNPC::AddPerk` is not saved, but it stays in memory over a load in the same session.
- `AddBaseSpell` changes the base record for everybody.

## Dead ends for "attack this now"

| tried | result |
|---|---|
| a combat target setter in Papyrus | does not exist in vanilla, SKSE or powerofthree's extender |
| StartCombat on a far actor he is not fighting | returns, no fight |
| base record package lists for a foreign NPC | changes every copy of him |

For casts see [casting-from-code.md](casting-from-code.md#dead-ends-for-cast-now).

## Timers in AI code

Trust: PROVEN. "Not refreshed for 2 s, so let it go", measured with a wall clock, fires after every menu and load screen: the refresh stops there, the clock does not. Use game time, count ticks, or release on an event. "Not before"
is safe with both clocks.
