# Travel: land anywhere, star map trips, fast-travel rules

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## `Land`: put the player on any place of any planet

Trust: READ; PROVEN on foot without a ship, which means with no home ship either (many unattended landings). With a ship,
piloted or home ship, it was not run by us.

```
struct Out40 { u32 cellHandle; u32 pad; void* marker; float pos[3]; float rot[3]; };
Out40* Land(Out40* out, u32 bodyId, const double lonLat[2], u32 markerRefHandle, bool shipLanding, i32 mode);
// 0x17DEC70 (97897)
```

- The arguments that the console command `cow` uses work: marker 0, `false`, `0`.
- Coordinates are **radians, longitude first**.
- **Body id:** `u32 [PNDT form + 0x54]`. `0x7791D0(bodyId)` (51562) gives the form back (form type 0xBA).
- Mode 2: no search for a landing spot. Mode 1: sets request byte +0x93.

**Did it work?**

- Failure is `out.cellHandle == [0x61FAEB0]` (944502).
- A valid handle is not yet a trip. Check `byte [player + 0xA9D] != 0` right after the call. The request is 0x98 bytes at
  player +0xA08, and the player update 0x1A20380 (102632) consumes it one pass later.
- **Halfway trap:** `Land` sets the planet (0x78B030 (51740)) before it knows that it will travel. If it then refuses, the
  current planet is changed and the player has not moved. Do not save in that state.

**Where to call it:** in the console drain (call site 0x1886327, see [known-hooks.md](known-hooks.md)), which is where `cow`
runs it. Not from an SFSE task, nor from a job inside the renderer's submit: it takes the planet state lock, loads the planet
and blocks for seconds. Wait until no travel request, load, save or writer of the planet state is pending. After a load, wait
some seconds more ([deadlock](main-loop-threads-and-locks.md#vanilla-deadlock-a-second-world-change-right-after-a-load)).

**What it does not do:** it tests nothing of ship, fuel or range, and burns no fuel. Those tests are in its seven callers.
With `bOnlyForShip:Landing` = 1 (the default) and no ship (none piloted **and** no home ship), it makes no landing overlay and
no marker.

**With a home ship** (READ, not run): on foot with a home ship, `Land` uses it. If no landing marker is found, the planet
changes but the player does not travel (see the halfway trap above).

## Surface coordinates

Trust: READ. That a landing gives the same position again, to the unit, is PROVEN.

- Direction = (cos lat cos lon, cos lat sin lon, sin lat). The sign of the latitude picks the hemisphere. Each hemisphere is
  a square of 256 x 256 tiles with the pole in the center (0x23321F0 (124761)).
- Tile = 16 blocks x 12 cells x 100 m = 19.2 km (`uBlockSize:Stitching` 10 + `uBlockMergeZoneSize:Stitching` 2).
- The world origin is the point snapped to **half a tile** (0x96EFB0 (57898)): block 0-3 -> 0, 4-11 -> 8, 12-15 -> 0 of the
  next tile. Positions are meters from that origin (0x78D370 (51762)), so the player does not start at 0,0.
- Playable border: +-3,950 from the origin (0x1A33CB0 (102678); `bBorderRegionsEnabled:General`). Without a ship the landing
  point is clamped to +-39 cells (0x3A5990 (39355)).
- Another origin block on the same body unloads and reloads the whole planet (0x789FE9).

Planet state `[0x5FD9C30]` (937609):

| Offset | Field |
|---|---|
| +0x24 | write lock |
| +0x78 | planet data |
| +0x80 | body whose **surface is loaded** |
| +0x98 | wanted coordinates |
| +0xB0 | origin coordinates |
| +0xC8 | origin key |
| +0x148 | landing markers |

**Which body is the player at?** Ask 0x17E2710 (97914) `(u32* out)`. Do not read `[state + 0x80]`: in orbit it still is the
last surface.

## Which code runs for a trip from the star map

Trust: READ. None of these trips was run by us.

The handler is 0x16BBDE0 (94697), the destination body `[menu + 0x1294]`.

| Trip | What runs | Travel request |
|---|---|---|
| a place in the loaded landing area | 0x1A28CD0 (102646) | with a target reference |
| a known landing spot, or the body the player is at | fuel 0x210ED60 (119844), then `Land` | cell and position |
| another body of the same system, piloting in space | 0x17BDD80 (97629), fade steps `FarTravel::Departure`, `UpdateGalacticPositions`, `Arrival`; end 0x17BCED0 (97619) | |
| the same system, not flying | 0x17BED40 (97632) -> 0x16D48B0 (94930) | body only |
| another system, piloting | 0x210EA50 (119843) -> 0x210D7B0 (119839) jumps straight to the **last** entry of the route | |
| another system, not flying | 0x210DFF0 (119841) -> 0x16D48B0 | body only |

- Plotted route: count `[0x5F3A050]` (922261), entries `[0x5F3A058]` (922263), 8 bytes each: star id, body id. A route of any
  length is **one** move. The legs only cost fuel.
- Only a request with a target reference reaches the arrival function 0x1A27D80 (102645) that
  [adds time](time-and-calendar.md).
- Distance of two bodies: 0x911190 (56998) `f64 (a, b, unit)`; unit 0 parsecs, 1 thousand km, 2 light-years. PROVEN for Earth
  to Mars. Inside one system it is the difference of the **mean orbits**, not the live distance.

## The game's fast-travel rules, step by step

Trust: READ. Every row was compared with the exe, none was run by us outside the menu.

| Step | Function (id) | Answer |
|---|---|---|
| allowed now | 0x17E73D0 (1016672) `bool (body, bool skipDocked, bool fromOrbit, text*)` | false + the game's text. Nine callers |
| place open | 0x17E72D0 (1016671) `bool (body, bool surface)` | the closed list is 0x17E71F0 (97937) |
| make, end a course | 0x2104ED0 (119779), 0x1560110 (89355) | the course object, below |
| add a body | 0x2104FF0 (119781) | 0 done, 1 already there, 2 the player is there, 3 a star, 4 unknown, 5 body 0, 6 locked. **"No path" returns 0** with one direct leg |
| count | 0x21058F0 (119784) | verdict: 0 go, 1 too little fuel, 2 out of range, 3 unexplored system |
| pay | 0x210ED60 (119844) `(ship, cost*)` | the ship comes from 0x17E0490 (97902): a counted reference, release it with 0x384600 (38742) |
| home ship | 0x17E06A0 (97904) | |
| undock | 0x2138E90 (120228), docked test 0x2139810 (120230) | |
| player controls | 0x22F72E0 (124215) mask 0x100: landing from orbit. 0x22F7380 (124216) masks 0x4000: grav jump, 0x8000: far travel | object `[0x61DF328]` (938036) |
| god mode | byte 0x5ED3D77 (896992) | skips fuel and range |

- Course object: +0 star, +4 body, +0x28 number of legs, +0x30 legs of 0x28 bytes, +0x68 kind (1 plain, 2 through explored
  systems), +0x70 cost (+0x74 fuel, +0x78 light-years), +0xE8 verdict.
- The text argument is a 16-byte string: u16 +0xC = length with the end. Above 12 the pointer at +0 is an allocation; free it
  with 0x22C7560 (123786).
- Predicates: player in space 0xB58D50 (63482); ship the player is in 0x2116840 (119881), where a station may count too; ship
  in a grav jump 0x211A7B0 (119914).
