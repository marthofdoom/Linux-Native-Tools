# How planet sites (points of interest) are made

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## To get more sites, raise the branch quota `NAM9`

Trust: PROVEN. A prediction of exactly 40.0 sites per landing area was met.

Not the request count and not the "density" globals. Each `PCBN` branch of the planet content tree has limits (component
`BGSPlanetContentManagerContentProperties`, loaded by 0x7678A0 (51290), tested in 0x768260 (51294)). When every branch that
applies has used its quota, further requests create nothing. The meanings are the engine's own reason texts (0x18B6CB0
(99850)).

| Subrecord | Component | Reason | Meaning |
|---|---|---|---|
| `XNAM` | +0x48 | 3 | too many times globally |
| `WNAM` | +0x4C | 4 | too many times in this system |
| `NAM3` | +0x50 | 5 | too many times on this planet |
| **`NAM9`** | +0x54 | 6 | **too many times in this planet world (one landing area)**; 0 = no limit |
| `NAM1`, `NAM2` | +0x44, global +0x20 | 7, 8 | too close to the same node, or to the same content |

Vanilla quotas under `PCM_BlockCreationRequest` 0005B625 (READ):

| Branch | Quota |
|---|---|
| dungeons, `PCM_BlockCreation_DRsRLs` 00061914 | 1 |
| `PCM_BlockCreation_OEWorlds_HumanHabitation` 0023408A | 4 |
| caves | 4 |
| natural features | 2 |
| landing overlays 0020583C, and its duplicate | 4 + 4 |
| biomes | 3 |
| each planet trait | 6 |

Counted: Mars has 34 sites per landing area (only 5 of them human places), Enlil IV 26 to 29. The proof run raised `NAM9`
from 1 to 3 and from 4 to 8 on the two human branches: Mars went from 34.0 to 40.0, distinct layouts from 43 to 61.

What does not help:

- More than 10 requests per block add nothing. The same sites only stand closer.
- `PCM_BlockCreationMinDensity_*` are **distances in meters**, and only between sites of the same branch or layout. A
  hard-coded rule of 3 cells (`83 F8 03` at 0x18ADFA7 and seven more places) keeps every pair 300 m apart, so values up
  to 300 do nothing.

`LocTypeNoHumanPresence` on a system switches the human branches off through `PCM_HumanPresenceCondition` 001C3FB6 (READ).

## Trap: requests per block with Min equal to Max

Trust: READ (0x18AD81A to 0x18AD85E); the counts are PROVEN.

The settings are `uPlanetContentMinRequestsPerBlock` and `uPlanetContentMaxRequestsPerBlock`: 2 and 3 in the exe, 4 and 5 in
`Starfield.esm`.

- The draw goes from Min to **Max - 1**. Vanilla is always 4.
- **Min equal to Max makes the count an unbounded 32-bit random number.**
- The count is then multiplied by the biome density and by block cells / 256, minus the sites already there. A block is
  16 x 16 cells of 100 m.
- `uPlanetContentMinWorldspaceRequestsPoints` and its Max have the same code shape (0x18AB486).

A plugin that writes both at run time must never pass through Min >= Max. Worker threads read Max first and Min a few
instructions later. Store the side whose middle state is valid, wait, then store the other.

## From record to site

Trust: READ. Creation, threads and counts are PROVEN by logs.

1. **The tree in the data:** root `PCMT` -> `PCBN` branches (conditions, quotas) -> `PCCN` leaf -> `PCCC` source worldspace.
   Children point at their parent (`PRTN`) and previous sibling (`PRVN`). So a plugin adds nodes **without overriding** a
   vanilla record, and they survive another mod's override of the parent.
2. **Per landing area** 0x18ABD60 (99803) runs, on a worker thread. It asks for the request count (0x18AD7A0 (99805)) and
   walks the tree for each request.
3. **`CreateSite`** 0x18AB8D0 (99802) makes one site. It has 11 arguments: `ecx` body, `r8` source worldspace, `r9` pointer
   to longitude and latitude (two doubles).
4. Within about 3 km (30 cells) the site is made at once; farther away it is queued.
5. The worldspace in the plugin is only a **template**. The placed site is an instance (type 0x56) named from planet,
   template and `Lat..Lon..` (0xAD0650 (62317), 0xAD55B0). If the name exists, the instance is reused (0xAD0400).

- The random generator is reseeded per block from planet and place (0x18A9350 (99791)). The same place and settings give the
  same requests.
- **A hook on `CreateSite` must handle two special results:** null, and the source worldspace itself (0x18ABA20 to
  0x18ABA6E).

## Site record and site manager

Trust: READ, PROVEN in use (61 records on 21 bodies were walked and resolved).

Site record, 0x38 bytes:

| Offset | Field |
|---|---|
| +0x00, +0x08 | longitude, latitude (doubles, radians) |
| +0x10 | instance worldspace, or null |
| +0x18 | node list |
| +0x20 | requesting form (a quest), or null |
| +0x28 | request type; 1 = landing spot |
| +0x2C | state; 1 or 2 = markers handled |
| +0x30 | a byte that is **not** a reliable "scanned" sign, see [dead-ends.md](dead-ends.md) |

Manager `[0x61E1D80]` (938329), may be null before data load:

- Lock at +0x300: take it with 0x22C8D10 (123819), release it with 0x2B6720 (35640), nothing else.
- Bodies: pointer to the entries at +0x378, capacity at +0x380, entries of 0x20 bytes. An entry is empty when its u32 at
  +0x18 is -1. The body id is at entry +0.
- Entry +8 -> tile map: pointer to its entries at +0x20, capacity at +0x28, the same entry size. Its entry +8 -> tile: u32
  count at +0, and at +8 a pointer to an array of 8-byte pointers to records (read from the disassembly; record `k` is
  `[[tile + 8] + 8*k]`).
- Copy plain values under the lock. Look forms up after you have released it.

**Which site is a cell in?** Reference +0xB0 cell; cell +0x58 exterior data and +0x110 worldspace; then 0xAD3520 (62344).
For a **far** marker this returns null in most cases (30 of 36 in one landing, PROVEN). Then compare with the sites' own
locations: worldspace +0x2B0, walked by 0xAC18B0 (62144).

## Site conditions and chances

Trust: READ (record dump and exe).

- `HabitabilityCheck` = High OR Medium OR Low OR landing override, each with **its own roll**. All 57 High worlds also match
  Medium.
- A roll is 0 to 99, tested with `<=`. So a value of N means N + 1 percent.
- `PCM_BlockCreation_HabitabilityChance*`, low / medium / high: civilized 25 / 50 / 60, uncivilized 7 / 30 / 50.
- "Civilized" ends 5.5 parsecs out. Kryx, Ixyll, Algorab and Kavnyk are settled but beyond it.
- Condition functions: 77 GetRandomPercent, 837 IsTrueForConditionForm, 858 BodyHasKeyword, 860 SystemHasKeyword, 861
  GetDistanceFromLocationWithKeyword, 896 GetDistanceGalacticParsec.
- `SystemHasKeyword`: 0xC0C880 (65725) finds the system's `LCTN` form by editor id, and that form's own keywords are tested.

## Facts about the vanilla templates

Trust: READ (record dump of `Starfield.esm` and the official add-ons).

- Block creation: 999 leaves, 402 distinct templates; about 270 are built places, 130 natural. Planet scan: 147 leaves, 94
  templates. Quests: 343 leaves, 232 templates.
- A site worldspace carries `BGSWorldSpaceOverlay_Component`. `DR001World` has 6 x 6 cells of 100 m, but only the 4 central
  ones hold references and navmesh. Most sites are 500 to 700 m square.
- The interior of a building is in the same worldspace as the ground. There are no load doors.
- Newer official sites use sets of enable parents for variety (up to 1,144 references in `SFTEROESD05World`). Base-game
  dungeons use almost none (median 0).
- `LVLP` records are leveled lists of pack-ins. `PCM_Cooldown_*` globals limit repeats of single sites and are saved.
- Player outposts are an empty template that is filled at run time (`TemplateOutpostOverlay_DO` -> worldspace
  `OutpostOverlayTemplate`).

## Starborn temples and their anomaly fields

Trust: READ (records of `Starfield.esm` and the exe). Nothing in this section was seen running. Distances are in meters.

- **16 worldspaces,** `SB001TempleWorld` to `SB016TempleWorld` (number 3 is `SB003TempleWorld02`). Limits and conditions stand on the `WRLD`
  record: `NAM3` 1 = once per planet, and one condition with function 859 each. Only `SB012TempleWorld` 000ED7A5 has no condition. It is the last
  leaf in the chain, so it is the fallback.
- **Tree:** `PCM_BlockCreationRequest` 0005B625 -> `PCM_BlockCreation_Special` 001F9BA1 -> `PCM_StarbornAnomalyContent` 00111EA5 -> 16 leaves. `Special`
  comes before `PCM_BlockCreation_General` 0005B627 in the chain of siblings.
- `PCM_StarbornAnomalyContent` asks for a place with keyword 00111EA6 (the anomaly marker) more than 400 and less than 5,000 away. The marker has a
  branch of its own: 000F4540 -> leaf 0003FC9C -> worldspace 0003FBA3.
- So a temple comes from ordinary block creation near a marker. The locations of the 16 temples carry `PCM_StarbornTemple` 0020C59F; the 17th location
  with that keyword is `BQ01_Location_TemplePlanet`.
- **Trap: no `PNDT` carries `PlanetTrait26GravitationalAnomaly` 00111F62.** 105 locations carry `..._Possible` 0007C6A8. That the quest `SQ_GravitationalTraits`
  0007C6A9 then adds the real trait at run time is read from its script once (CLAIMED). A count of traits from the plugin files misses it.
- **Trap: temples are not in the exclusion zones.** Parents in this tree test for `PCM_OverlayExclusionZone` 001984BD more than 4,000 away. Temples do not carry
  that keyword, so the test keeps nothing away from a temple.

### A block is generated once

- Tile record (see the site manager above): count at +0, records at +8, **u8 "generated" at +0x24**, size at +0x28. Made in 0x18AE790 (99809), flag cleared there.
- 0x18AD2B0 (99804) passes over a block whose flag is set (0x18AD6CE) and sets it when it takes the block (0x18AD737). So a later landing makes no new
  requests for that block.
- The search for a marker spot, 0x18AF8E0 (99817), takes only tiles with flag 0 (0x18AFEB2) and count 0 (0x18AFEBC).

### Condition function 861, GetDistanceFromLocationWithKeyword

- Handler 0xBF6620 (65325). It takes the smallest distance over the body's placed sites (0x3A6500, 0xBF7550) and stored sites (0xC0CB20).
- **Without such a site it returns FLT_MAX** (0xBF6647), so "distance > N" is true. Without a body it returns -1 (0xBF705F).
