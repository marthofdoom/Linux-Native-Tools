# Time and calendar

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## Move the clock with one call

Trust: READ; PROVEN (test runs moved the clock by 8 game days with it).

`0x18778E0(calendar = [0x5FDCDF8], f32 seconds)` (99158). The argument is **real seconds, not game hours**:
hours added = seconds x `TimeScale` / 3600. For H game hours pass `H x 3600 / TimeScale`, and read `TimeScale` in the same step.

- Any number of days in one call is fine. It sends its events on the calling thread and takes no lock. Call it on the main
  thread.
- The calendar `[0x5FDCDF8]` (937673) holds pointers to globals: +0x10 year, +0x18 month, +0x20 day, +0x28 hour, +0x30
  `GameDaysPassed`, +0x38 `TimeScale` (GLOB 0000003A). It is null during a [game reset](saves-and-loads.md).

## Changing `TimeScale` does not last

Trust: READ; the two values are PROVEN.

Every arrival overwrites it (0x17DF2BF) from the game settings `fCalendarTimeScaleGround` (15) or `fCalendarTimeScaleSpace` (5).
Change the two settings, not the global.

## What costs time in vanilla

Trust: READ.

| Movement | Time the game adds |
|---|---|
| fast travel to a reference | walking distance / the player's speed, x 15 |
| no walking route found, or a trip to a body | nothing |
| flight inside a system | meters / `fSpaceshipFarTravelTimePassedScale` (300,000,000) real seconds, x 5 |
| grav jump, landing, takeoff, ship course from the ground | nothing |

## Local days

Trust: READ.

- There is one clock for the whole game, with 24-hour days everywhere.
- Each body also has a day length: 24 / spin. Spin is `PNDT` `ENAM` +52, in **turns per 24 h**, signed. It is 0 on 1,043 of 1,765
  bodies.
- Waiting H local hours passes H x day / 24 on the clock (limit x100). On Venus (5,832 h) "sleep 8 h" is 33 days.
- For spin 0 (nearly every moon) three places give three answers: the wait code uses 24 h, Papyrus `Planet.GetDayLength`
  returns infinity, and the orbit formula gives another number. See
  [open-questions.md](open-questions.md#4-how-long-is-a-day-on-a-moon).
