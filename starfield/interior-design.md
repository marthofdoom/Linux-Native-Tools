# How vanilla lays out interiors: rooms, joins, halls, locks

> Measured in the official files of **1.16.244** on hand-drawn floor plans of 34 built places (466 rooms and corridors), drawn from the
> collision meshes, with every placed object. Trust: READ, unless a line says otherwise; the plans are one person's tracing and nothing was checked
> by walking the game. **The 34 places were picked, not drawn at random:** use the shares as a guide. Units are meters, floor is clear floor
> inside the walls. Kit measures: [kit-geometry.md](kit-geometry.md). People: [people-and-guards.md](people-and-guards.md).

## Rooms

- **Sides follow the 4 m grid less the walls.** In rectangular rooms under 80 m2, 266 of 304 sides measure 4n - 1.5 to 4n + 0.5.
- Clear heights come in steps of 4: most often 3.6 to 4.0, then 7.6 to 8.0, then 11.6.
- **Large floor is rarely a plain box.** 160 of 466 rooms and corridors fill less than 85% of their bounding box, and they hold 54% of the
  floor. Of 155 small rooms, 69% are plain rectangles.
- 34 of 326 doors and frames stand in a 45 degree wall.

## How rooms connect

- Joins: 265 doors, 61 frames without a leaf, 57 open sides, 49 stairs, 47 galleries.
- **Small levels have a hub, large ones do not.** One space holds at least half of the joins on 21 of 23 levels with 6 to 11 rooms, and on none of 5
  levels with 13 or more (best share .21 to .33). On levels of 4 or 5 rooms this proves nothing: every tree passes.
- **Corridors are rare:** under 10% of the floor in 27 of 34 places.
- 35 of 44 stairs to another level end in a room, 7 in a corridor.
- **Kits change inside a place, mostly one main kit though** (READ, 1.16.244: rooms of 124 places cut apart by a script, each room's kit taken from its wall pieces). 181 of 933 joints
  between two rooms change the kit (science, industrial, commercial, utility, concrete, soft), 106 of them with a door in the data, 75 without, 20 locked. Utility pieces border
  every other kit. Of 73 places with 5 or more rooms, 45 have one kit with two or more rooms beside utility, 26 have several. Sleeping, eating and wash rooms are in the place's own kit:
  107 of 117 in science places.
- The way between the two farthest doors of a room is at its narrowest 2.8 in rooms under 80 m2, 2.2 from 80 to 250, 2.1 above (medians).

## Big halls

A hall here is one room of at least 250 m2 and 7 high. 153 places, read automatically:

| Indoor floor | Places with a hall |
|---|---|
| under 300 m2 | 0 of 41 |
| 300 to 800 | 1 of 28 |
| 800 to 2,000 | 6 of 24 |
| 2,000 to 5,000 | 16 of 26 |
| over 5,000 | 24 of 34 |

These are lower bounds: on the hand-drawn places the automatic reading finds 12 of 17 halls and invents none.

## Goals, locks and ways back

Except for the boss chest, these come from an automatic reading of the walkable ways, not from the plans.

- The boss stands deep in the place: median .79 of the farthest walking distance (23 places, quartiles .62 and .89).
- The boss chest is in another room than the boss in 5 of the 9 traced places that have both.
- 7 of 88 locked doors lie on the main way; the others are beside it.
- 10 of 33 places with a boss or a boss chest offer a second way out.

## Furniture

- Share of pieces at a wall (center to wall, less half the longer side, under 0.35), rooms under 80 m2 against rooms of 150 m2 or more: workshop 98% / 48%, beds 92% / 29%, control desks 90% / 42%,
  office 81% / 48%, stored goods 72% / 40%, dining 29% / 21%. Seating groups stay at the wall in both (77% / 85%).
