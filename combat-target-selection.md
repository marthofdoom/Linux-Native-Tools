# Who does an NPC fight? Target selection, target steering, lost targets

How Skyrim's combat AI picks its target, what the score is made of, where a plugin can change the answer, and why an NPC forgets a
foe. Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104. Trust words:
[addresses-by-version.md](addresses-by-version.md#trust-words).

## The short answer

- **There is no aggro value.** No damage memory, no threat table, no perk, no keyword and no actor value goes into the choice. The
  score is: sight, distance, "is he my target already", weapon class, crowding, and penalties for a target that is out of reach, dead or
  fleeing.
- **To steer the target,** hook slot 0x06 (`SelectTarget`) of the two selector classes and change the answer. See
  [Changing the target](#changing-the-target-from-a-plugin).
- **To keep an NPC from choosing somebody,** make the validity test say no for that candidate.
- **An NPC who has not detected his foe gives up within a second.** See [Lost targets](#lost-targets-one-function-decides-for-the-whole-group).

## Who calls what

`Character::UpdateCombat` (slot 0xE4) -> `CombatController::UpdateTarget` -> `SelectTarget` (slot 0x06) of each active selector
-> the first answer goes to `CombatController::SetTarget`.

| function | AE id, RVA | SE id, RVA | 1.7 RVA |
|---|---|---|---|
| `CombatController::UpdateTarget` (only caller: UpdateCombat) | 0x559930 | 0x4FE300 | |
| `CombatController::SetTarget` | 33235 0x559630 | 32488 0x4FDFE0 | 0x5614A0 |
| `CombatTargetSelectorStandard::SelectTarget`, slot 0x06 | 47191 0x84CFE0 | 45918 0x7B5E50 | 0x862040 |
| `CombatTargetSelectorFixed::SelectTarget`, slot 0x06 | 0x84DAF0 | 0x7B6920 | 0x862B50 |
| the scorer, `FindBest(selector*, ActorHandle* out)` | 47195 0x84D280 | 45922 0x7B5FF0 | 0x8622E0 |
| `IsValidTarget(selector*, Actor* attacker, Actor* candidate, zone)` | 47196 0x84D940 | inline in the scorer | 0x8629A0 |
| `LookupActorByHandle(const ActorHandle*, NiPointer<Actor>* out)` | 17201 0x261E40 | 16828 0x2130F0 | 0x2676C0 |

Vtables: Standard AE 212096, SE 265605; Fixed AE 212098, SE 265607 ([addresses-vtables.md](addresses-vtables.md#other-classes)).
Trust: SHIPPED on AE (Harbinger v0.20.5), READ on SE and 1.7. That slot 0x06 decides the target is PROVEN on AE by field logs.

- `SelectTarget` is `ActorHandle* (CombatTargetSelector* this, ActorHandle* out)`.
- Selector fields: +0x10 its CombatController, +0x18 cached handle, +0x28 time of the pick, +0x2C interval.
- The Fixed selector returns the handle it was made with.
- The lookup is the Actor version. It is not CommonLib's `LookupReferenceByHandle` (AE id 12332).

**The cache.** The Standard selector keeps its answer while the group still holds that target: 3 s after a change
(`fCombatSelectTargetSwitchUpdateTime`), 1 s after an unchanged pick (`fCombatSelectTargetUpdateTime`).

## The score

Trust: READ on all three builds; the terms for distance, current target and penalties were read twice, independently. Game setting values are
defaults in the exe: a plugin can change them, so read them by name.

**Who is scored.** The scorer walks `combatGroup->targets` (group = controller +0x00; array +0x08, count +0x18, stride 0xA8). An entry counts
when `detectLevel` (+0x04) > 0, `stealthPoints` (+0x08) <= 0 and the "lost" flag (+0xA6 bit 1) is clear. The current target also counts when it
has the "known" flag (+0xA6 bit 0). Then the validity test: not null, the encounter zone rule (`bEncounterZoneTargetRestrict`), one actor flag.
A group with one target scores it 0. The best score wins.

| term | value | when |
|---|---|---|
| sight | +1000 | the attacker had a clear eye ray to him in the last detection pass, less than 2 s ago; for the current target also "in sight less than 2 s ago" |
| view cone | +100 | he stood in the attacker's view cone in that pass |
| current target | +100 | he is the target already |
| same weapon class | +100 | AE 0x853D80 gives the same answer for both ("melee weapon or bare hands") |
| distance | up to +1000 | 1000 x (1 - min(distance, 2048) / 2048). Another cell counts as 2048, except for the current target |
| crowding | a runtime number (AE 0x31AB8C8) | others attack him already. The number is 0 in the file; what sets it was not read |
| out of reach | -2000 | the combat area test fails. Not asked for a ranged attacker (reach of 1024 or more) in the same cell |
| other cell, no path | -2500 | the path test fails |
| dead | -500 | slot 0x99 `IsDead(false)`: life state dead, dying, essential down or recycle |
| fleeing | -500 | `IsFleeing` |

So in the open an NPC changes to a visible foe only if that foe is about 205 units nearer (plus or minus 100 points for cone and weapon class).
Penalties never exclude anybody: the "best" target can be unreachable, dead or fleeing.

**If nobody is scored,** a fallback list sorted by the age of `lastKnownTimeStamp` (+0x90) gives the first entry that passes the validity test.
The gate of this fallback is a test of the "best so far" handle after the walk (`cmp dword [out],0` / `jne`): AE and 1.7 scorer +0x4C4, SE +0x53B.

The scorer writes only its own stack, `*out` and reference counts. It can be called twice in a row with the same result.

### The penalty tests can be called on their own

Trust: SHIPPED on AE, READ on SE and 1.7.

| test | signature | AE | SE | 1.7 | call in FindBest (AE and 1.7 / SE) |
|---|---|---|---|---|---|
| place of a reference | `BGSWorldLocation*(TESObjectREFR*, BGSWorldLocation* out)`: position +0x00, worldspace or cell +0x10 | 19784 0x2EA5E0 | 19357 0x2964A0 | 0x2F0B70 | +0x35E / +0x3C9 |
| in the combat area | `bool(CombatController*, const BGSWorldLocation*, float radius)`, radius in xmm2 | 33261 0x55B310 | 32512 0x4FFA60 | 0x563180 | +0x3EF / +0x465 |
| path into another cell | `bool(Actor* attacker, const BGSWorldLocation*)` | 47307 0x853F10 | 46043 0x7BCCD0 | 0x868F80 | +0x40C / +0x482 |
| dead | candidate slot 0x99, edx = 0 | | | | +0x41D / +0x493 |
| fleeing | `bool(Actor*)` | 37577 0x67EFE0 | 36575 0x5ECB70 | 0x691AA0 | +0x43A / +0x4B0 |

- The radius is the float at `[[controller+0x10]+0x1B8]` (combat inventory). Below 1024.0, or for a candidate in another space, the area is asked.
- `IsFleeing` reads `CombatState::isFleeing` (`[[actor+0x160]+0x08]+0x04`) with an active controller, else the middle-high process byte +0x32B.

## Changing the target from a plugin

### Slot 0x06 of the selectors: the best place

Trust: PROVEN on AE (field logs), READ on SE and 1.7.

The engine asks this function, so an answer you change does not have to be written again and again. Rules that kept it stable:

1. Call the original first. Replace only an answer the engine gave. If it gave none, leave it.
2. Answer only a target that is in `combatGroup->targets` (read it under the group lock, +0x160) and is not flagged lost.
3. Compare the object's vtable pointer with the two selector vtables before you read +0x10.
4. The very first target of a new controller is set before any selector is asked.
5. A plugin that writes the target AFTER the update still wins over you. The "Aggro Management" mod (SmartNPCTargetSelector.dll) does this for every
   NPC, from slot 0xE4. Detect it at start-up and say so in your log. True Directional Movement, SCAR, Valhalla Combat and Precision only read the
   target.

### Writing the target after UpdateCombat (slot 0xE4)

Trust: SHIPPED on AE (MFO v2.11.9), READ on SE.

After the original, write `Actor::currentCombatTarget`, `CombatController::targetHandle` (+0x2C) and `previousTargetHandle` (+0x30), under a read
guard on the group lock. Write only when a target exists already, and only for actors you own. The engine picks again at every update, so
compare and write at each call. Never use StopCombat plus StartCombat for a target change: the NPC stutters and does not attack.

### Leaving one candidate out

Trust: SHIPPED on AE, READ on SE and 1.7. The sites sit in the scorer.

| place | AE | SE | 1.7 | use |
|---|---|---|---|---|
| call of the scorer in slot 0x06 | +0x68 (0x84D048) | +0x68 (0x7B5EB8) | +0x68 (0x8620A8) | run the scorer, and run it again with a candidate left out |
| per candidate, before scoring | +0x2AC (0x84D52C), the `IsValidTarget` call | +0x2C9 (0x7B62B9), the lookup call | +0x2AC (0x86258C) | AE, 1.7: answer false. SE: let the lookup give the null handle |
| the lookup in the fallback walk | +0x52E (0x84D7AE) | +0x5EF (0x7B65DF) | +0x52E (0x86280E) | notice that the fallback was used |

Bytes to test before you patch (lead, the E8, tail):

- scorer call, all three: `48 8D 54 24 50 48 8B CF` | E8 | `8B 44 24 50 3B 47 18`
- candidate, AE and 1.7: `4C 8B C3 49 8B D6 48 8B 8D C0 04 00 00` | E8 | `84 C0 0F 84`
- candidate, SE: `48 8D 54 24 58 48 8D 4C 24 38` | E8 | `90 48 8B 5C 24 58 48 85 DB 0F 84`
- fallback, AE and 1.7: `48 8D 54 24 70 48 8D 4C 24 40` | E8 | `90 48 8B 5C 24 70 48 85 DB 74`
- fallback, SE: `48 8D 54 24 78 48 8D 4C 24 40` | E8 | `90 48 8B 5C 24 78 48 85 DB 74`

SE has no `IsValidTarget` function, and scorer +0x2AC is in the middle of an instruction there. For a null handle the lookup clears `*out` and
returns false, and the SE skip label handles a null pointer.

## Lost targets: one function decides for the whole group

Trust: PROVEN on AE (27 of 29 forced fights lost their target after about 260 ms; keeping the flag clear fixed it), READ on SE and 1.7.

`CombatGroup::UpdateTargetDetection` (AE 44725 0x805090, SE 43501 0x76B5D0, 1.7 0x819EF0) sets the "lost" flag. Two callers:

| caller | AE | SE | lock |
|---|---|---|---|
| the detection listener | 44699 0x803140 +0x85 | 43477 0x769CF0 +0x85 | none |
| the group pass, member by member | 44804 0x80CE00 +0x143 | 43572 0x772CD0 +0x143 | the group's write lock; only members that are not high process |

`CombatTarget` (0xA8 bytes): handle +0x00, detectLevel +0x04, stealthPoints +0x08, last known place +0x10 (space +0x20), last known time +0x90, lost
stamp +0x94, attacker count +0xA4, flags u16 +0xA6 (bit 0 known, bit 1 lost).

A target becomes lost when:

- he is detected below the threshold, or the detection level is negative;
- the last known time is older than 10 s (`fCombatDetectionLostTimeLimit`);
- a member stands at the last known place and does not see him.

More on the detection level itself: [stealth-detection.md](stealth-detection.md).

What follows from it:

- `StartCombat` on a foe the NPC has not detected is not enough: he gives up in under a second and searches.
- To un-lose a target, do what the engine does (AE 0x805483): clear the bit, set +0x94 to -FLT_MAX, give +0x90 and the last known place real values.
- **Knowledge belongs to the group.** Writing it for one member writes it for all.
- `CombatGroup::RemoveTarget` (AE 44705 0x803D70, SE 43483 0x76A560, 1.7 0x818BD0) takes no lock itself. Hold the group's write lock.

## Is he hostile? What `IsHostileToActor` means

Trust: READ for the meaning (AE id 37537 0x679F10; faction reaction 0x689F30), SHIPPED for the address on AE, READ on SE.

It answers "would attack": aggression times faction reaction. With a bounty, or as a vampire or werewolf, every guard and townsman counts.
Before you start a fight by code, rule out: actors commanded by the player or a teammate, actors with a crime faction, restrained and
bleeding-out actors, actors on a package with Ignore Combat. `GetCrimeFaction` is null for EVERY commanded actor: ask their commander.

Faction reaction alone: the actor's own factions with rank >= 0 and their relation lists; Ally or Friend beats Enemy; no entry means neutral.
The engine looks at the relationship rank first.

## Dead ends

| believed | disproved by |
|---|---|
| "CommonLib knows the selector only by name, so it cannot be hooked" | the vtable, its RTTI and the slot were verified on every build, and the hook runs |
| "+1000 is a two-second combat memory" or "being hit raises the score" | newer reading of both images: the byte is the eye ray of the detection pass. Only the detection job writes it regularly |
| "AE 0x67EFE0 tests for down" | it is IsFleeing |
| "The target stays when I write it once" | the engine picks again at every update |
| "Papyrus can set a combat target" | no such function in vanilla, SKSE or powerofthree's extender |
