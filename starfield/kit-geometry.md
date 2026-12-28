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

## Rooms

- `DMP_Room_*` box activators are the AI's room marks (134 of 225 sites).
- `RoomMarker` and `PortalMarker` occlusion references are practically unused.

## Player and world limits

- Jump 1.286 m (`fJumpHeightMin`). Fall damage from 8.57 m.
- Loaded area: `uGridsToLoad` 5 x 5 cells of 100 m.
- Vanilla maxima, useful as limits: 17,709 references in one exterior cell, 47,666 in one interior, 174 hostiles in one
  interior.
