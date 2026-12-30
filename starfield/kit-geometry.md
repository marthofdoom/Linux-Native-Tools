# Kit geometry: measures of vanilla interiors

> Measured in `Starfield.esm` **1.16.244** over 67 sites and every interior kit. Trust: READ, unless a line says otherwise.
> Units are meters. See [trust words](README.md#trust-words).

## The grid

- Interior kits are 4 x 4 m cells, storeys 4 m, half storeys 2 m.
- Pieces pivot at the **center** of their cell.
- A site is several lattices, each with its own rotation and offset. It is not one grid.
- `REFR` rotation is clockwise around z (a compass heading), as in Skyrim.

## Doorways

- A doorway lies exactly 2 m along the plug piece's own -x (422 of 431 doors).
- The opening differs by kit:

| Kit, `PlugA00` | Width x height |
|---|---|
| commercial | 2.40 x 2.50 |
| industrial | 2.52 x 2.77 |
| science | 2.56 x 2.79 |
| utility | 2.60 x 2.86 |
| concrete | 3.34 x 3.27 |

- The snap template `TraversalDoorway_PlugA_Interior01` (000505AB) and its relatives sit on 52 of 207 plugs. They are AI
  doorway data, not a size.

## Door records

Read from the base form's bounds and the placement in 24 vanilla sites (site extractor, Living Starfield G1.1). READ.

- **Most placed door records are not doors between rooms.** In those 24 sites, 190 door records hang inside a fixed thing as
  high as the leaf (toilet stalls, cages, containers) and 528 more are under doorway size (under 32 in wide or 80 in high:
  lockers, fridges, cases), against 398 doors between spaces. 22 of the 24 sites have at least one.
- **Size does not tell a room door from a cage door.** `StorageCage_DoorLG01` (starfield.esm:24f6b0) is 2.11 m by 2.47 m,
  doorway size, but stands among `StorageCage_*` kit panels, not in a wall: its leaf's ends meet no full-height wall. Whether
  the leaf's ends meet a wall is the test.
- **A door reference's position is not the middle of its leaf.** `StorageCage_DoorLG01` in OEBB021World: reference at
  [23.263, 12.789], middle of its box line [23.00, 11.95], 0.88 m apart. Take the leaf from the base bounds and the placement.
- **One door form, one leaf size, at any angle.** `GenIntRmSmWallMid_DoorA00b` (starfield.esm:209f8e) is 2.16 m by 2.76 m at
  60 degrees in SFFLDR024World and along the axes in LC008SlaytonAerospace.
- Reading tip: on a 0.2 m plan grid, an askew leaf's jamb falls one cell off its rasterized line. Test the cell on the line
  and one to either side.

## Rooms

- `DMP_Room_*` box activators are the AI's room marks (134 of 225 sites).
- `RoomMarker` and `PortalMarker` occlusion references are practically unused.

## Player and world limits

- Jump 1.286 m (`fJumpHeightMin`). Fall damage from 8.57 m.
- Loaded area: `uGridsToLoad` 5 x 5 cells of 100 m.
- Vanilla maxima, useful as limits: 17,709 references in one exterior cell, 47,666 in one interior, 174 hostiles in one
  interior.
