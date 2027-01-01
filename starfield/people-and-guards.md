# People in vanilla places: who stands where, and what makes a guard patrol

> Read from the records of `Starfield.esm` **1.16.244** (people of the Terran Armada: `SFBGS050.esm`). Trust: READ, unless a line says
> otherwise. Nothing here was watched in the running game. `00......` are form ids in `Starfield.esm`. Units are meters.
> See [trust words](README.md#trust-words). How enemies see and fight: [combat-ai-data.md](combat-ai-data.md).

## A guard's job is a link, not a package

- The generic hostile humans (`LvlHumanHostile_*`, `LvlCrimsonFleet_*`, `LvlSpacer_*`, `LvlEcliptic_*` and so on) all name the same
  default package list in `DPLT`: `DefaultMasterPackageList_Human` 002C55CA. This holds for all 558 people counted below.
- Its packages, in order: alert to a landing ship, ambush, travel after an ambush, alarm, shoot target, follow, suspicious
  patrol, **patrol, sandbox, fallback**. Conditions on the actor's links decide which one fits.
- So you place the actor and give it links (`XLKR` on the `ACHR`: keyword, target). No package of your own is needed.

| Link on the actor | Package | Effect, from the package's data |
|---|---|---|
| without keyword (0), or `DMP_Patrol_Jog` 000421FA, `DMP_Patrol_WeaponOut` 0003F76F, `DMP_Patrol_WeaponOut_Jog` 000421FF, `DMP_Suspicious_Patrol` 000421F5 | `DefaultMaster_PatrolPackage` 000301C3 | walks the chain of markers; each marker links to the next without keyword |
| `DMP_Sandbox` 001CA8CF, `DMP_Sandbox_WeaponOut` 001D025A, or a room with `DMP_Room_SandboxKeyword` 002888B0 | `DefaultMaster_SandboxPackage` 000301C7 | uses the furniture around |
| `DMP_AmbushMarker` 0002BCFA | `DefaultMaster_AmbushPackage` | waits in the marker |
| `DMP_Combat_HoldPosition` 000102EB, `..._HoldPreferredPosition` 0005FE26, `..._HoldUntilEngagedPosition` 0005FE27 | not in this list | by their names for combat only (CLAIMED) |
| none | `DefaultMaster_FallbackPackage` 0004FB2B | stays within 10 of where it was placed |

- **One plain link to a single marker or piece of furniture is a post:** lean on a rail, arms crossed, kneel, inspect, repair.
- Robots, turrets, creatures and pilots have lists of their own (`DefaultMasterPackageList_Robot`, `_Turret`, `_Creature`, `_Pilot`).
  A turret's list has only ambush and shoot target.

### What vanilla does with 558 people

Counted: placed actors whose base is a generic hostile human and no corpse, in the cells of `Starfield.esm` whose editor id starts with
`DR` or `RL` and a digit: 558 in 89 cells, interior and exterior. 23 are disabled at the start, 56 have an enable parent.

| Job | People |
|---|---|
| no link that gives a job (fallback) | 258 |
| plain link, chain of 2 to 9 markers (2: 65, 3: 52, 4: 28, longer: 10) | 155 |
| plain link to one spot: furniture 77, a plain marker 9 | 86 |
| a patrol keyword | 50 |
| a hold keyword | 9 |

None of the 558 has the sandbox keyword; 52 placed actors in the whole file have it.

## Who warns first and who attacks at once

- A reaction area is a trigger box linked **from the actor**: `LinkReactionPrimitiveAttack` 000F0E7E,
  `LinkReactionPrimitiveWarnAttack` 000F0EF4, `LinkReactionPrimitiveWarn` 000F0EAF. The boxes are `Guard_ReactionAttack` 003D0C23,
  `Guard_ReactionWarnAttack` 003D0C22 or an `EmptyTrigger`.
- By the names: step into the outer box and be warned, then attacked; step into the inner one and be attacked at once (CLAIMED).
- **Two kinds of base go with it.** Of the 558, 285 have a plain base, and 150 of those have a reaction area, 128 of them both "attack" and
  "warn, then attack". 273 have a base ending in `_Aggro`, and only 1 of those has an area.
- Reason in the data: the `_Aggro` bases do not take their AI data from the template, and the first byte of their `AIDT` is 2. Most plain
  ones take it from the template; plain Ecliptic ones have 1. That this byte is the aggression is inferred from older games (CLAIMED).
- Exception: `LvlHumanHostile_Boss_Aggro` does take its AI data from the template, so its name promises more than its own record does.

## Beds and sleep

- `DefaultSleepLinkedRefNoLock24x8` 003CEEEF: sleep near the linked reference (radius 3), from hour 0 for 8 hours.
- The default human list has no sleep package. The keywords `DMP_SleepDay` 00190CB1 and `DMP_SleepNight` 00190CB2 exist, but no placed
  reference uses them as a link keyword.

## How many people

Generic hostile humans, no corpses, without those that are disabled at the start or have an enable parent:

| Set | Count |
|---|---|
| the 20 `DR`/`RL` **interior** cells that hold any, switched ones included | median 10, quartiles 5 and 12, from 0 to 18 |
| the same with robots and turrets | median 10.5, quartiles 5 and 16.5 |

Several rows have more people waiting behind a switch (`DR007ListeningPost`: 0 now, 17 switched).

Four places with a name:

| Cell | People |
|---|---|
| `LC176World` (exterior) | 26 Ecliptic, 9 more disabled at the start |
| `LC099NovaShipyard` | 21 Ecliptic and 8 Spacers, all there from the start |
| `StationTheKeyInterior` | in peace about 40, mostly named or quest people. Disabled at the start: 27 Crimson Fleet, 3 officer replacements, 4 robots, 2 turrets. Also switched: 17 marines |
| `LC071OutpostU309` | 3 Spacers from the start, 33 more by quest steps, 55 corpses |

- **A placed corpse has flag 0x200 on the `ACHR`** (2,283 in `Starfield.esm`; all 2,176 whose base is named a corpse have it). Leave them
  out when you count people.
- Names cannot tell whether two groups of a place are ever there together. Read the switches.

## Roles: who has people that are not fighters

- **Generic leveled bases of hostile groups have fighting roles only:** Assault, Charger, Sniper, Support, Recruit, Heavy, Boss, Officer.
  This holds for Crimson Fleet, Ecliptic, Spacers, Syndicate and Va'ruun (by editor id of every `Lvl*` base).
- Generic workers are rare: `LvlTechnician_Generdyne` (38 placed) beside `LvlSecurity_Generdyne` (13). No placed
  actor has an `Lvl*` base named scientist, worker, miner or engineer.
- The Key has Fleet people by workplace (`CF_TheKey_GenericFleet_Engineering`, `_Depot`, `_Bunks` and so on), made for that one station.

## Terran Armada (`SFBGS050.esm`)

- Robots are the bulk. Placed in the file: 423 Terran robots, 111 Terran humans; 204 corpses and 139 others besides.
- Robots: Scout, Soldier, Devastator. Humans: Grunt, Officer. Base names `SFTER_LvlTerranRobot_*`, `SFTER_LvlTerranHuman_*`, again with
  `_Aggro`, `_Boss` and `_Unaggressive` forms.
- Own records: 22 worldspaces, 17 factions, 379 `NPC_`, 731 pack-ins. Without this add-on a mod has none of them.
