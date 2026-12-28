# NPC attacks: choosing a swing, blocking, power attacks, bows and scatter

How an NPC's attack is chosen and started, how to make one single attack the engine's way, why an archer shoots once and stops, and where arrows get
their scatter. Who a swing hits: [melee-hit-and-aim.md](melee-hit-and-aim.md). Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104. Trust words:
[addresses-by-version.md](addresses-by-version.md#trust-words).

## How the AI picks an attack entry

Trust: READ; PROVEN on AE that 42 of 44 picks of a follower under SCAR passed here. Weight call SHIPPED on AE, READ on SE.

| function | AE | SE | 1.7 |
|---|---|---|---|
| `StartAttack` (only from the Attack and Bash nodes) | 49170 0x8A28B0 | 48139 0x80C020 | 0x8B7D60 |
| gather the entries | 49176 0x8A3960 | | |
| weight of one entry | 50675 0x8DCD30 | 49748 0x845B30 | 0x8F2830 |
| its call in StartAttack | +0x28D | +0x2AE | +0x28D |

1. Gather EVERY entry of the class: 0 right hand, 1 bash, 2 left hand. No weapon filter.
2. Weigh each entry with one call. **A weight of 0 leaves it out.** That call is the place to steer.
3. Draw one, roll the weight as a chance, test the angle, start the action. On a "no", remove it and draw again.

So the engine tries entries until the behavior graph accepts one. Fewer entries mean more failed rolls: the attack rate falls.

- `BGSAttackData::attackChance` is at +0x04.
- DefaultRace has 8 entries, none left-handed or dual. Playable races have 27, among them attackStartLeftHand, attackStartDualWield, attackPowerStartDualWield.
- Chances of the NordRace power attacks: H2H combo, dual wield and forward H2H 1.0; forward 0.5; in place, left, right 0.2; backward 0.1; sprint 0.0.

### Do not patch the attack call

Trust: PROVEN (crash in ordinary combat).

The action call in StartAttack (AE +0x435, SE +0x4D7) and the angle call (AE +0x493, SE +0x3F1) are patched by SCAR, the action call also by Valhalla Combat. A second `write_call<5>`
there jumped into garbage. Hooking the callee has the same conflict (`CombatAnimation::Execute`, AE 44440 0x7F9470, SE 43239 0x75FF10, only jumps to slot 5 of the
action). Use the vtables of the tree nodes, which chain ([combat-behavior-tree.md](combat-behavior-tree.md)), or the weight call.
All these frameworks end in `NotifyAnimationGraph` with a vanilla attack event name. That is the common point to watch.

| node | AE act / pop / update | SE |
|---|---|---|
| Attack | 49199 / 49202 / 49213 | 48171 / 48174 / 48188 |
| SpecialAttack | 49200 / 49203 / 49214 | 48172 / 48175 / 48189 |
| Bash | 47861 / 47865 / 47881 | 46660 / 46664 / 46685 |
| BlockAttack | 47863 / 47867 / 47883 | 46662 / 46666 / 46687 |

SE has functions of its own that AE has inline: CheckAttack 48140, CheckAttackRange 48141, FinishedAttack 48142, GatherAttackData 48145, CalculateAnimationData 48146.

## One attack, bash or block from code

Trust: READ. Constructor and vtable are SHIPPED on AE, READ on SE (combat moves are refused on 1.7). No field proof of bash and block was found in the notes.

Build a `TESActionData` {priority 2, source actor, action = a default object, optional animation event} and call its `Process` (slot 5). Class: AE 188603, SE 232777.
`BGSActionData` constructor: AE 41558, SE 15916. The engine's own `DoAction(actor, index)` (AE 44446 0x7F9770) uses these default object indexes:

| action | index |
|---|---|
| right attack / release | 49 / 51 |
| right power attack | 70 |
| left attack / release | 45 / 47 |

- **Block = left attack with NO event.** The graph answers "blockStart", and a later step (AE 39004 0x6CF760, SE 38048 0x63D0F0) sets "wants to block": bit 0x100 of actor state dword 2
  (AE +0xCC, SE +0xC4). Left release with "blockStop" clears it. With a weapon or a spell in the left hand it is an attack or a cast.
- The engine clears "wants to block" when a hit finds stamina 0 (AE 40447 +0xCF6), and in two other places (AE 38696 +0x3D5, 29383 +0x1B2E).
- After an accepted attack the attack data of the actor (high process +0x258) is the entry. Attack state 6 = bash, 8 = bow, else 1.
- The action step (AE 39002) refuses a right attack without a message when the bow is drawn and no ammo is current.

**Dead end:** sending only the animation event of the attack. The swing plays, but the hit reads old attack data.

## An archer shoots one arrow and stops

Trust: PROVEN on AE (both stalls in the log came after an equip with count 1).

`EquipObject` for AMMO needs the number he carries. With count 1 the worn stack is empty after one shot, and every later attack is refused silently. The engine's own node (AE 48126) passes the
inventory count.

The RangedAttack node (body AE 33144 0x556130) also asks four things and logs none (READ):

1. actor +0x204 (SE +0x1FC) bit 20 is clear and the graph variable `IsAttackReady` is set (AE 38597 0x6B9030);
2. the target was seen within `fCombatTargetEngagedLastSeenTime` (3 s) (AE 46950 0x841850);
3. the aim controller agrees (AE 44385 0x7F6D40);
4. the right attack is accepted.

## Where scatter comes from

Trust: READ on three builds. In Harbinger v0.20.6 this hook refused itself at start-up (a wrong self-check), so no release has run it.

`TESObjectWEAP::Fire` builds LaunchData and calls `Projectile::Launch`. Two things push the shot off on purpose:

1. **Aim offset:** the aim solve adds a random offset per axis (+0x8C, +0x90, +0x94), radius `aimController +0xA0` x `fCombatAimProjectileRandomOffset`. +0xA0 is copied once per controller
   from `fCombatRangedAimVariance`, so it can be changed for one actor. Drawn again at each solve.
2. **Bow cone:** `fBowNPCSpreadAngle` x (100 - Archery) / 100, for NPCs.

| function | AE | SE | 1.7 |
|---|---|---|---|
| `TESObjectWEAP::Fire` | 18102 0x286C90 | 17693 0x235240 | 0x28C450 |
| its call of Launch | +0xE60 | +0xE82 | +0xE70 |
| `Projectile::Launch` | 44108 0x7E46C0 | 42928 0x74B170 | 0x7F9300 |
| aim solve (`iCombatAimMaxIterations` steps) | 44396 0x7F7C40 | 43174 0x75D7B0 | 0x80C980 |
| gravity read in it | +0x2A6 | +0x2E5 | +0x2A6 |
| making of the aim controller | 33135 0x5557E0 | 32385 0x4FA040 | |

- `CombatProjectileAimController`: +0x28 CombatController, +0x30 target override (handle, read first, 0 = none), +0x3C bit 0x40 released, +0x50 speed, +0x74 lead point without the random part.
- LaunchData (0xA8): shooter +0x28, angles +0x48 / +0x4C, desired target +0x58, always hit +0x9C, auto aim +0x9E.
- The gravity `mulss xmm10,[rip+d]` exists twice on AE and 1.7, 0x14 bytes apart. The right one is followed by `EB 04`.
- An older model of "one aim cone" for NPC archers was wrong.

## Combat idles (taunts)

Trust: READ from Skyrim.esm.

| idle | event | for |
|---|---|---|
| CombatIdleRegular 0x0B8C71 | IdleCombatStart | no shield |
| CombatIdleABC 0x0B8C73 (parent 0x0B8C72) | IdleCombatStart | shield, one-handed weapon |
| CombatIdleShield 0x0B8C74 | IdleCombatShieldStart | shield, 70 % |

Conditions of the parent 0x01BA8B: 11 races, not pathing, target farther than 250, right hand type 1 to 6. Root 0x0B8C70: weapon out, not attacking, casting, staggered or fleeing.
Bows, staves and spells have no humanoid combat idle. The `1HMTaunt*` idles are for draugr.
