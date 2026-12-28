# Combat behavior tree: nodes, blocking a node, movement choice, combat areas

Skyrim's combat AI is a tree of small nodes: attack, cast, flank, flee, equip. This page says how the engine runs a node, how to stop one
without crashing the game, how the AI picks a movement, and how to keep a fighter near a point. Addresses of all 95 node vtables:
[addresses-behavior-tree.md](addresses-behavior-tree.md). Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104. Trust words:
[addresses-by-version.md](addresses-by-version.md#trust-words).

## Block a node: the one safe way

Trust: PROVEN on AE (three crash logs explained, the fix ran in the field), READ on SE and 1.7.

**Hook slot 0x02 (`act`) AND slot 0x03 (`pop`) of the node's vtable, always both.**

1. In your `act`: to block, remember {node, thread} in a thread-local variable, then call the `act` of `CombatBehaviorForceFail` with (node,
   thread) instead of the original, and return `thread`.
2. In your `pop`: if the pair matches, clear it FIRST, then call ForceFail's `pop`. If another node pops while a pair is remembered, clear it and
   call the original. Else call the original. A stale pair would give the node's next normal run ForceFail's 4-byte pop: the stack drifts.
3. Never block unless both slots are hooked and both ForceFail functions were found.
4. Never block at the equip or at a context node what you can refuse earlier. See [what gates what](#what-gates-what).

| ForceFail | AE | SE | 1.7 |
|---|---|---|---|
| act / pop | 0x8B9D90 / 0x8B9E50 | 0x8218A0 / 0x821950 | 0x8CF370 / 0x8CF430 |

**Why both:** `act` pushes bytes on the thread's data stack, and the engine calls `pop` of the same node, which removes exactly that number of bytes.

| bytes | nodes |
|---|---|
| 4 | Attack, Bash, AttackLow, SpecialAttack, CastShout, PrepareDualCast, the selectors, ForceFail |
| 0xC | CastImmediateSpell, CastConcentrationSpell, RangedAttack |
| 0x18 / 0x30 | GroundAttack / FlyingAttack |
| 0x20 + 0x10 | the node that creates the magic context; its pop also releases two pointers and restores the context |

If you replace only `act`, a 4-byte node works by accident. With another node the stack drifts, and the game crashes minutes later in a place that has nothing to do
with your hook (`call [rax+0x28]`, rax = 0, SkyrimSE+0x85DC80 on AE).

### End a node that is already running

Blocking `act` does not stop a node that runs: a movement node runs its whole path inside itself. In slot 0x04 (`update`), only if
`curNode == node && phase == 1`, call the engine's `SetFailed(thread, true)` and then `Ascend(thread)`. Push and pop nothing yourself: the engine calls the
node's own `pop`. Never set "failed" without ascending.

| function | AE | SE | 1.7 |
|---|---|---|---|
| `SetFailed(thread, bool)` | 47496 0x85E0A0 | 46240 0x7C6D30 | 0x8732D0 |
| `Ascend(thread)` | 47484 0x85DD70 | 46229 0x7C69D0 | 0x872FA0 |
| runner | 47483 0x85DBA0 | 46228 0x7C6800 | 0x872DD0 |

### Dead ends

- Replacing only `act`: see above.
- Calling SetFailed from `act` by an address read out of ForceFail's body: crashed inside it, although the address was right. Calling ForceFail's own `act` worked. If an
  engine object already does what you need, call its method.
- AE 33171 0x5572A0 is the data push (`top += align4(size)`). It was once taken for SetFailed and crashed.
- Failing one movement node by force: the "Movement Parallel" node (AE 47425 0x85B150, SE 46169 0x7C42F0, 1.7 0x870380) fails as a whole when one
  child failed, and interrupts every other child. All movement of that branch stops, and with it the action half.

## How a node runs

Trust: READ on all builds.

| slot | function | called |
|---|---|---|
| 0x02 | `act(node, thread)` | once, at the start |
| 0x04 | `update(node, thread)` | while the node runs and `(wait & 3) == 0` |
| 0x05 | `interrupted(node, thread)` | when the result is 2 |
| 0x03 | `pop(node, thread)` | at the end. A node that ascends in `act` gets it in the same step |

Return values are ignored.

| thread field | offset | meaning |
|---|---|---|
| data stack | base +0x00, top u32 +0x0C, frame of the running node u32 +0x120, context +0x128 / +0x130 | |
| current node / last node | +0x138 / +0x140 | parent = node +0x10 |
| result | +0x148 | 0 ok, 1 failed, 2 interrupted |
| phase / wait bits | +0x14C / +0x150 | phase 2 act, 1 update, 0 pop |
| owner | +0x158 | `[owner+0x20]` is the CombatController |
| parent thread | +0x160 | for SpawnParallel |

To find the actor from a thread use +0x158, then +0x20. A second path that is published elsewhere (+0x28) exists in neither exe: it gave null on 1.6.1170 and can
name the wrong actor.

Tree hooks run on the combat threads, several at once. Read ids and atomic copies there, never actor lists
([engine-threads.md](engine-threads.md)).

## What gates what

Trust: READ; the order of magic, melee and ranged branch is PROVEN by field logs.

- 70 nodes without parameters, 4 search nodes, 21 with parameters. The same 95 names exist on every build.
- Selectors, Sequence, Parallel, SpawnParallel, Repeat, ForceFail, ForceSuccess and Idle hold the tree together. Block them and nothing runs.
- The action branch (AE builder 47687, SE 46460): Repeat -> `AcquireResource<2>` named "Action" (the other instance is "Movement", same vtable, name at node +0x28)
  -> SpawnParallel -> selector by item type (AE 47688, SE 46461):
  - magic: EquipSpell, then the cast nodes;
  - melee: EquipObject, then the melee context, Attack, SpecialAttack;
  - ranged: EquipRangedWeapon (AE 48126, SE 46957), then RangedAttack.
- **The equip comes BEFORE the context node.** Blocking a context node stops the attacks, not the weapon change.
- EquipSpell (AE 48127, SE 46958) chooses nothing. It equips what the combat inventory selected and draws both hands. The choice is made at item slot
  0x0F: [npc-equipment-choice.md](npc-equipment-choice.md).
- DrinkPotion and CheckUnreachableTarget are nodes too.
- The name of a node is not its job description. Moves toward the foe: Advance, Chase, Stalk, Flank, FlankDistant, PursueTarget, Surround, Reposition,
  MaintainOptimalRange, FindAttackLocation. `Search*` nodes move to the group's search center (group +0x100, space +0x110, target handle +0xFC; setter AE 44767
  0x809B20, SE 43541 0x76FEB0, 1.7 0x81EA00).

### When a melee fighter cannot reach his foe

Trust: READ on SE and AE.

CheckUnreachableTarget (update AE 49240, SE 48214) paths to the target from time to time and keeps the gap in the combat blackboard: 0 = reachable. A failed path
writes nothing. The range test of the Melee item uses that value, so an NPC without a path changes to a ranged plan. If you only refuse him the bow at the
equip, he stands there with the ranged plan.

## Movement: the first node that wants to run

Trust: READ on three builds.

One selector (pick function AE 0x85AEE0, SE 0x7C4080, 1.7 0x870110) asks its children every 0.25 s in this order and takes the first "yes" (link node, slot 0x0A):

Essential Down, Flight, Flee, Hide, Return To Combat Area, Exit Water, Search, Ranged, Flanking, Close.

- Dodge is not in the list. It has a branch of its own beside it.
- Essential Down is a plain timed wait. Return To Combat Area walks to the area's center. If you want to hold or send an actor, change the PICK, not the nodes.
- Every node that moves the body starts a path through one function (AE 0x8C3A00, 51 call sites). Path status at +0x14: 1 requested, 2 following, 3 waiting, 4 complete,
  5 failed, 6 queued. Attack, bash, block and cast nodes start none.
- Speed values: 0 walk, 1 fast walk, 2 jog, 3 run, 4 sprint (path SetSpeed AE 0x8C3FE0, value at +0x1C). Return To Combat Area runs.
- To list all movers on a new game version: find the callers of the path start function and map each to its node vtable (slots 0x02 and 0x04).

## Combat areas: how far an NPC may move in a fight

Trust: PROVEN on AE (a radius written there moves the actor), READ on SE and 1.7.

`CombatArea`: +0x10 controller, +0x20 / +0x24 timer, +0x28 priority, +0x2C active, +0x2D enabled, +0x30 center (3 floats), +0x40 cell or worldspace, +0x48 radius.
The current area is at controller +0x98 (SE +0x90). The standard area has priority 1 and is centered on the actor at each Update. The area of a Hold Position
package has priority 3 and wins.

| function | AE | SE | 1.7 |
|---|---|---|---|
| `CombatAreaStandard` slot 0x05 is inside (location) / 0x06 (point) / 0x0B Update | 0x7F9B90 / 0x7F9B40 / 0x7FA510 | 0x7605E0 / 0x760590 / 0x760D70 | 0x80E8E0 / 0x80E890 / 0x80F270 |
| `CombatController::IsInCombatArea` | 33261 0x55B310 | 32512 0x4FFA60 | 0x563180 |
| `CombatController::UpdateAreas` | 0x55BF50 | | 0x563DC0 |
| clamp to the area (area slot 0x07) | 0x55B340 | | |
| Return To Combat Area, update | 0x8AD2C0 | 0x816470 | 0x8C2830 |

**To make an NPC fight near a point:** after the area's own Update write your center and radius. Put the engine's values back before its next Update.

### Four different tests use the area

Trust: READ on AE; "rides the edge" PROVEN in field logs (236 of 256 units, 142 of 150).

| test | AE | rule |
|---|---|---|
| does Return To Combat Area want to run | 0x8AE710 | inside when distance < radius + the body's own radius |
| short moves (circle, strafe, back off, fall back, keep range, dodge) | 0x55B340 | a goal outside is moved to the edge of the sphere |
| path building | 0x8C4ED0 | goal outside: the path fails (status 5), unless the request has flag +0x82 & 2 or +0xBA & 1 |
| place test | 0x55B310 | surround, ally attack spot, search center, find weapon, some flee nodes, and the END POINT of a melee attack (0x8A3186) |

So a small area gives an edge, never a point. The return node walks toward the center, but the selector takes it away as soon as he counts as inside.
With radius 90 two followers ran in at 130 to 320 units per second and then stayed 19 to 87 units from the point, still taking short steps (field log).

Traps:

- A small area also stops attacks (end point test), costs targets 2000 points ([the score](combat-target-selection.md#the-score)) and touches the invisibility and
  bound item test (AE 0x55B6D0).
- When the return path fails, the node clears the area's active byte (+0x2C, at AE 0x8AD2F2). From then on there is no area. An unreachable point is dropped after about
  3 s.
- The standard Update switches the area off while the actor flees.
- A combat style cannot hold anybody in place. It only changes the mix of nodes inside the close, ranged and flanking branches (flanking needs style flag 2).

## Combat style: write it on the actor, not on the controller

Trust: READ on three builds, SHIPPED places on AE.

| function | AE | SE | 1.7 |
|---|---|---|---|
| `Actor::GetCombatStyle` (27 callers) | 38536 0x6B5580 | 37586 0x623E60 | 0x6C8000 |
| `ExtraDataList::GetCombatStyle` (one caller, +0xD of the row above) | 12017 0x16BFC0 | 11878 0x1246E0 | 0x171550 |
| `CombatController::UpdateCombatStyle` | 33239 0x559BD0 | 32492 0x4FE5B0 | 0x561A40 |
| `Actor::SetCombatStyle` | 38537 0x6B55E0 | 37587 0x623EC0 | 0x6C8060 |

Order: the reference's ExtraCombatStyle, else the style of the running package, else the base record's (virtual 0x54).

**Dead end:** writing a style into controller +0x38. That field is a copy, refreshed only at construction, on a package change and by SetCombatStyle. Only the item
scores read it (magic, shout, staff multipliers). Movement, block, bash and dodge read the ACTOR's style. Use SetCombatStyle, or answer the
extra-data call.

Dodge: node DodgeThreat, test AE 47801 0x868930, chance AE 50706 0x8DDC00: style +0x44 (avoid threat chance) of the actor's style. With 0 he never side-steps.
