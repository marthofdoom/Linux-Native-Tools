# Numbers of the vanilla enemy AI

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

Trust: the values are READ from records and exe. How they **combine** at run time is partly CLAIMED (inferred). Nothing here
was measured in the running game.

## When they attack

- Spacers, Crimson Fleet and Ecliptic do **not** shoot on sight by default. They warn at 20 m, then attack at 10 m, and at once
  at 4 m.
- Security, marines, turrets and the "aggressive" variants attack on sight.

## Seeing, hearing, losing the player

- Vision: total cone 190 degrees, full strength within 30 degrees, falling to 0.2 at 70.
- **Sight range: 90 m indoors, 103.5 m outdoors,** not 64 m as this page said before (READ, read twice). The
  sum is `fSneakMaxDistance` x `fSneakMaxDistanceVisualMult` (0x194123F in 0x1940C10), outdoors also x
  `fSneakExteriorDistanceMult`. `Starfield.esm` sets 60 and 1.15; no official plugin sets the visual factor, so the 1.5 in the exe
  holds. 64 is the exe's default for `fSneakMaxDistance`, which the data replaces. The base comes from 0xD7DE10, with further
  factors for flying and very large targets.
- It is an outer limit: a target beyond it is not looked at further (0x194155A). The angle and light factors then shrink it, so
  do not expect to be seen at 90 m. Never measured in the game.
- Height counts a quarter in that distance (`fDetectionDistanceHeightMult` 0.25, 0x194140C). For a target other than the player,
  one branch multiplies the range by 0.75 (`fDetectionCombatNonTargetDistanceMult`).
- `fDetectionMaxDistance` (default 64) is a different setting. No instruction that reads its value directly was found.
- Hearing: 60 m, x0.4 without line of sight.
- Detection pool: 100 per NPC. It empties at once with a visual value above 25 (standing) or 70 (crouched).
- The pool refills after 10 s, 12.5 s after a detect event, 20 s after a hit.
- `fDetectionVisualDistanceMultInterior` / `...Exterior` (0.2) are not a shorter sight indoors: they are the factor the range
  falls to at the edge of the view (READ: 0x194208B in 0x1940C10).
- A target counts as lost after 10 s. The search ends after 30 s.

## How many, how far

- At most `iNumberActorsInCombatPlayer` actors fight the player at once, default 20 (READ: the default at 0xF4FD4; the check at
  0x1A01EE0 turns down anyone past it). No official plugin changes it.
- The game has a switch for updating actors less often by distance (`bUseHighProcessDynamicRates:General`, default on), with
  squared distance steps of 2500 (50 m) and, off screen, 900 (30 m) (READ: defaults at 0x1C2F24, 0x1C2F84, 0x1C2FB4). What
  exactly slows down is not read.

## Fighting

- **Taking turns:** aggression is `offense x groupOffense^(attackers - 1)`, but only for attackers the player is not looking at.
- Reaction 0.33 to 0.67 s when the target was out of sight for 0.5 s.
- Flank chance 0.05 / 0.2 / 0.33, once per 15 s per group.
- Grenades never under 8 m, 10 s apart.
- Downed: below 25 % health, 25 % chance, 8 to 12 s; a quarter gets up again.
- Sneak attack: guns x2, melee x3, grenades and mines x2.
- Speeds in m/s: walk 1.1, jog 3.05, run 5.0, sprint 7.7 (`Human_Default_MT`).

## Functions read for these numbers

| Subject | RVA |
|---|---|
| visual and sound value (`fSneak*`, `fDetection*` settings) | 0xD7E2A0 |
| base range of sight and sound; the whole visual check | 0xD7DE10; 0x1940C10 |
| pool drain; thresholds and refill | 0x1ADD328; 0x1BA6AB0 |
| aggression | 0x1E7D780, 0x1E7D6B0, 0x1E7F610, 0xFF7CB0 |
| attack chance; attack time | 0x1E7F8B0; 0x1DFAFA0 |
| aim cone | 0xD82160 to 0xD825D1 |
| fire wait, burst, recoil, pause | 0x1E7F9F0, 0x1E7FEC0, 0x1E80840, 0x1E80679 |
| strafe; blind fire; retreat | 0x1E817D0; 0x1DF2E10; 0x1E81E10 |
| search; flee; threat | 0x1E7F5B0; 0x1C45B00; 0x1BE2DA0 |
| grenade chance | 0x10890C0 |
| armor formula; level bonus | 0xD81360; 0xCDB650 |

CLAIMED (inferred): how `CSTY` templates are resolved at run time, and the shape of the spread inside the cone.
