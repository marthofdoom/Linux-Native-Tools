# Doors: load doors, airlocks, lifts, Cutter barriers, locks, navmesh

> Read from the records, meshes and navmeshes of `Starfield.esm` and the official add-ons, **1.16.244**, over 225 vanilla
> sites and checked by a second, independent reading. Trust: READ, unless a line says otherwise. Units are meters.
> Door sizes and door records that are furniture: [kit-geometry.md](kit-geometry.md#doorways).

## Load doors

- **`XTEL` makes a load door, not the form.** Placed `_Load` forms without `XTEL` exist (for example 184c5c in `LC164Int01`).
  All 1,278 `XTEL` doors point back at each other.
- Arrival point from the target door, horizontal median: 1.3 for doors with a leaf, 0 for the invisible lift doors, about 12
  for caves.
- `AutoloadDoor_Cave` (24f9ce) has no leaf and carries the Automatic flag. It is the usual cave entrance.
- `LoadDoor_ViewBlocker01` (217134) is the black panel behind load doors: 95 of 166 lie within 5 cm of an `XTEL` door, 142
  within 1 m.
- `XTEL` can sit on a button-shaped door (`Mechanical_Button_02_Door_Load`, 2df187).

## Airlocks

- `Airlock_GenAirlock_Main_DoorA01_PackIn` (0c68bb): two doors 4.0 m apart; the `_Inv` one starts open.
- The two are tied by `LinkPassOpenCloseEvent` (02b7a0). The keyword `InvertOpenCloseEvent` (03fb29) marks the inverted form.
- `SQ_Airlock_Doorway_Volume` (046611) links to both with `SQ_Airlock_Link_Door_Inside` (046615) and `_Outside` (046616).
- The chamber shell is separate: `GenAirlock_IntExSm01` (18e5ee) and `GenAirlock_ExtExSm01` (18e5ec).
- Most airlock doors sit inside pack-ins: a reader that skips links, locks and `XTEL` of pack-in parts loses them.
- **Most links of a pack-in's children name a sibling in the same pack-in, not all:** 6,517 of 80,779 child links and 4 of 8
  child `XTEL` cross to another pack-in. A child's target form id is shared by every placed copy of the pack-in, so name a
  child by the placed reference and its own id together. Tied airlock pairs: 0715a5 with 071c75 (`GenAirlock_Main_DoorA01`),
  12b609 with 12b60a (`_Fast`), 02bc6e with 02a5b9 (`TentHab01_Door01`, the tent's own airlock).
- Children carry `XTEL` and locks too: `ShipExtDoor_ShipCeilingLoadHatch` (10c9ce, lock 254) and `ShipFloorLoadHatch` (10ca48)
  lead to each other inside one pack-in, and `ATM_Galbank` children (3bf495, 3bf496) have lock 50.

## Lifts

- A teleport lift is a `LoadElevator_ManagerMarker` (1d072c) and one `LoadElevator_FloorMarker` (1d074d) per floor, with two
  invisible teleporting doors (`LoadElevator_InvisibleDoor`, 21f2a7) and one visible, non-teleporting door per floor.
- Link keywords: `LoadElevatorComponent` (1d074c), `LoadElevatorLobbyDoor` (21f21f), `LoadElevatorCosmeticEntranceDoor`
  (21f2a8), and `LoadElevatorFloorRequestTarget` (21f21e) on the button panel.
- `PoweredLever_ElevatorButtonsPanel` (1e048e) is a static backing plate with no links in or out (89 placed). The button in
  front of it is the control.

## Cutter barriers

- They are not door records. A pack-in holds a plug, a panel activator, four `CuttableWallPin` (3d7e8b) and a dummy with
  `CuttableWallScript`. The pins are the mark; loose pin sets also exist outside pack-ins.

## Locks

- `XLOC` level byte: 25 novice, 50 advanced, 75 expert, 100 master. 253 requires a terminal (65 of 114 such doors are linked
  from a terminal), 254 inaccessible, 255 requires a key (122 of 206 name one). 251 barred and 252 chained fit the names but
  were too few to test (CLAIMED, names from xEdit). The key at +4 is always a `KEYM`; level 0 can carry one too.
- That a lock of 255 opens with its key and in no other way is inferred from the name and the data (CLAIMED). Whether people with a key
  walk through such a door is not known.
- **Containers and terminals use `XLOC` as well.** All 12 official plugins together (READ), references with a lock and a level:

| Level | Doors without key / with key | Containers | Terminals |
|---|---|---|---|
| 0 | 4 / 78 | key on 398 | key on 129 |
| 25, 50, 75, 100 | 86 / 39, 90 / 51, 85 / 44, 40 / 29 | | |
| 251, 252 | 16 / 0, 3 / 0 | | |
| 253, 254 | 110 / 4, 265 / 3 | | |
| 255 | 84 / 122 | 15 / 27 | 3 / 32 |

- In all 2,857 locks, 1,010 with a key: 461 containers, 370 doors, 179 terminals. **A key with level 0 is common (605):** level alone
  does not tell you that a key exists, read +4.
- Key records: 242 in `Starfield.esm`, 49 in `ShatteredSpace.esm`. A general one is `GenericSecurityKeycard` 003A3FF9. The kit doors that
  most often name a key are `SciIntRmSmWallMid_DoorA01` (29), `GenIntRmSmWallMid_DoorA00b` (19) and `_DoorA00` (15).
- Controls link **to** the door: `LinkPassOpenCloseEvent` from switches, `LinkTerminalDoor` (0fe749) and
  `LinkTerminalSecurityDoor` (0de95b) from terminals, `LinkIDReader` (17c063) from card readers.

## Doors and navmesh

- **The navmesh runs on through shut and locked room doors:** about 1,200 of 1,300 have walkable triangles under the leaf. Doors
  that never open (lock 254) have it less often (24 of 32).
- It stops at load doors: 7 to 11 of 159 with a leaf have mesh under it.
- Triangle flag 0x400 and the door-link rows belong to teleport doors: 1,189 of 1,190 references with `XNDP` also have `XTEL`.
- The mesh in a doorway is 1.8 to 1.9 wide in a 2.0 opening, 2.8 to 2.9 in a 3.0 opening.
