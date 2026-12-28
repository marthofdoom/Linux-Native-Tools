# Melee: who a swing hits, when an attacker can still turn, who controls an NPC's facing

How the engine decides who a melee swing hits, when an attacker can no longer turn, and why an NPC in combat walks
backwards instead of turning to run. Addresses are 1.6.1170 (AE) with the library id in brackets; the other builds are in the
[last table](#other-builds). Trust: READ, from the unpacked exe. Nothing here was watched in a running game. LIKELY marks a conclusion.
Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words). Setting values are defaults in the exe: read them by name at runtime.
How an attack is chosen and started: [npc-attacks-and-bows.md](npc-attacks-and-bows.md).

## The short answer

- One test per `HitFrame` animation event, at the positions of that moment. No sweep of the weapon, no time window.
- An NPC with a combat target can hit ONLY that target.
- Turning is locked while the graph says `bAnimationDriven` and not `bAllowRotation`.
- An aimed NPC who can strafe backpedals, because the aim outranks the path.

## The hit test

One test per `HitFrame` animation event, on live positions. No weapon collision sweep in this path, no time window.

- `HitFrameHandler` slot 1 0x7B81B0 -> hit function 0x6B9460 [38603] `(Actor*, bool leftHand, bool)`. On the wrong thread it
  queues itself and runs again from the task queue.
- **Pick** 0x851180 [47272] `(attacker, reach, BGSAttackData*)`. If the attacker has a current combat target, that actor is the
  ONLY candidate. Otherwise the smallest angle error among loaded high-process actors. NPC attackers get no line of
  sight test here, the player does.
- **Reach** 0x6B5630 [38538]: bash `fCombatBashReach` 128, or right-hand weapon reach x `fCombatDistance` 128, or race unarmed
  reach (`fHandReachDefault` 64). Times reference scale. Mounted attackers use `fMountedAttackRange:Combat` 135.
  The right-hand weapon is used for left-hand swings too. `fCombatGiantCreatureReachMult` has no code reference.
- **Distance** 0x851520 [47273]: center to center minus both body radii (bound max Y x scale, fallback 16). 3D, or 2D when the
  bodies overlap in height and a slope rule applies (`fAICombatSlopeDifference` 48).
- **Cone** 0x852C30 [47297]: `|body yaw + attackAngle - bearing| <= strikeAngle`. strikeAngle is a half angle. No attack data:
  `fCombatHitConeAngle` 35. The rotating-attack flag drops attackAngle. Corpses x2. Height is ignored.
- **Second chance**, no victim: a ray along the eye vector, 0x6BADD0 [38628], 150 / 112 (two-handers) / 64 (fists). An NPC
  accepts only his own combat target.
- **Several targets**: only through perk entry point 50 (Set Sweep Attack), with the cone x `fMeleeSweepViewAngleMult` 2.

## Commitment: when he can no longer turn

`Actor` update 0x669760 [37355] reads graph variables `bAnimationDriven` and `bAllowRotation` and swaps the movement
controller's agent set. The interface is `IMovementMotionDrivenControl`, MovementControllerNPC +0x128 on AE.

| bAnimationDriven | bAllowRotation | set | turning | translation |
|---|---|---|---|---|
| 0 | 0 | motion driven | Angle Controller | path |
| 1 | 0 | animation driven | clip only, no AI turning, no path follower | clip root motion |
| any | 1 | rotation allowed | Angle Controller | clip root motion |

Both are readable with GetGraphVariableBool. No game setting controls commitment: it is authored in the behavior graph.

## Facing while a path runs

- The combat controller holds a list of `CombatAimController` objects at +0x50. The current one is at +0x70 on AE and 1.7.104, +0x68 on SE. (An older
  reading said +0x78. The +0x70 comes from the functions that write it: AE 0x55BC7D and 0x55BD9F, SE 0x5002D3, 1.7 0x563AED and 0x563C0F.) Selector 0x55BCE0 [33274] calls
  set-aim 0x693FA0 [37834] or clear-aim 0x694110 [37839].
- Movement planner agents offer a heading with a weight and the highest wins (arbiter 0x1208670 [92401]):
  - the aim (`MovementAgentActorState`, 0x11AE090) offers 1.0 if the movement type can strafe in all four directions, or if
    the aim is `fBackPedalAngle:Pathfinding` 160 degrees or more off the travel direction, else 0.1.
  - the path (`PathFollowerStateFollowPathToParameter`, 0x1228830) offers 0.5.
- So an aimed NPC that can strafe backpedals. With the aim cleared the path wins and he turns and runs (LIKELY, watch it run
  before building on it).
- The engine's own switch is `CombatDisableAimController` (vtable 0x18C5A08), used by the Flank behaviors at priority 2.
  Melee aim is priority 3, or 5 when near. A projectile aim with flag 0x40 outranks any priority.
- Package procedures (use magic, use weapon) call set-aim directly and bypass the combat list.

## Other builds

| Function | 1.5.97 | 1.7.104 |
|---|---|---|
| hit function | 0x627930 | 0x6CBEE0 |
| pick / reach | 0x7BA290 / 0x623F10 | 0x866260 / 0x6C80B0 |
| distance / cone | 0x7BA630 / 0x7BBB50 | 0x866600 / 0x867CA0 |
| graph booleans | 0x5D8680 | 0x67C210 |
| aim selector | 0x500310 | 0x563B50 |
| aim offer / path offer | 0x10B8AE0 / 0x112E090 | 0x11CA920 / 0x1245E80 |

Same rule and same defaults on all three. The actor's combat target handle is +0xFC on 1.5.97 and +0x104 on AE.

## Attack reach per animation cannot be read from the game

Dead end. Trust: READ, and PROVEN that event sinks never see the inputs.

- `BGSAttackData` has no reach field.
- A combo framework (MCO style) chooses clips itself, and the clip's name is no graph event.
- A graph event sink sees what the graph RAISES (weaponSwing, weaponLeftSwing, HitFrame, MCO_WinOpen, attackStop). It never sees the inputs (attackStart, bashStart, attackPowerStart*).
- MCO_PowerWinOpen is a combo window, not a power attack.
- Precision's API gives a weapon length from the hand, not a reach between body centers.
