# Kit geometry: measures of vanilla interiors

> Measured in `Starfield.esm` **1.16.244** over 67 sites and every interior kit. Trust: READ, unless a line says otherwise.
> Units are meters. See [trust words](README.md#trust-words).

## The grid

- Interior kits are 4 x 4 m cells, storeys 4 m, half storeys 2 m.
- Pieces pivot at the **center** of their cell.
- A site is several lattices, each with its own rotation and offset. It is not one grid.
- `REFR` rotation is clockwise around z (a compass heading), as in Skyrim.

## Doorways

- A plug's door usually lies 2 m along the plug piece's own -x (1,041 of 1,176 within 2 cm); the rest are mostly shifted
  0.1 to 0.5 m along x only. In partition walls (`*ParSmWallA_MidFull_*`) the door is at local (2, 0, 0): those pieces pivot at
  their end.
- **The clear opening is the same in every kit:** `PlugA*` 2.00 x 2.30, `PlugB*` 3.00 x 2.40, measured with rays through the
  meshes of 8 kits on a 2 cm grid (READ, checked twice). Exceptions: `SftIntRmSmWallMid_PlugA01` is open only from z 1.0 to
  2.3; `GenIntParSmWallA_MidFull_ExLg01` is 3.00 x 2.30; concrete `PlugA01`/`A02` are 2.37 high.
- Large openings differ: `IndIntRmSmWallMid_PlugD01` 6.00 x 7.00, science D 5.80 x 3.05, station D 3.98 x 2.49, concrete D
  2.88 x 2.38. Ship `_ExSm` is 1.58 x 2.29.
- The earlier per-kit table here (commercial 2.40 x 2.50, industrial 2.52 x 2.77, science 2.56 x 2.79, utility 2.60 x 2.86,
  concrete 3.34 x 3.27) is the **outer box** of `PlugA00`, below-floor part included, not the opening.
- The snap template `TraversalDoorway_PlugA_Interior01` (000505AB) and its relatives sit on 52 of 207 plugs. They are AI
  doorway data, not a size.

## Door records

Read from the base forms and placements in 24 vanilla sites (site extractor, Living Starfield G1.1). READ.

- **Most placed door records are not doors between rooms.** In those 24 sites, 190 door records hang inside a fixed thing as
  high as the leaf (toilet stalls, cages, containers) and 528 more are under doorway size (under 32 in wide or 80 in high:
  lockers, fridges, cases), against 398 doors between spaces. 22 of the 24 sites have at least one.
- **Size does not tell a room door from a cage door.** `StorageCage_DoorLG01` (starfield.esm:24f6b0) is 2.11 m by 2.47 m,
  doorway size, but stands among `StorageCage_*` kit panels, not in a wall: its leaf's ends meet no full-height wall. Whether
  the leaf's ends meet a wall is the test.
- **A door form's `OBND` is often wrong.** 59 of 334 door forms (25 of 197 used in sites) are over 0.15 m off their mesh:
  `GenHatch_Door01` is a 24 m cube, `ComIntRmSmWallMid_DoorA01_Load` is zero. Check `OBND` against the mesh before using it.
  The box is not only too large: `TentHab01_Door01_Inv` is 1.92 m off and `SciExtRmSmWallMid_DoorA_Airlock01_Inv` (22619d)
  2.56 m, the lift doors `ElvGen_*_DoorOuter/Inner*_NoName` (22db28, 22db2b, 22db4b) are zero, `GenIntRmSmWallMid_DoorB00_Load01`
  (25ecd8) is a 24 m cube. `LoadElevator_InvisibleDoor` and `AutoloadDoor_Cave` have only a marker mesh: no leaf at all.
- **`GenHatch_Door01` (20bb25) is a floor hatch:** its mesh lies flat, 1.8 m by 1.7 m and 0.42 m high. It closes a hole in a
  floor, not a doorway.
- **A door reference's position is not the middle of its leaf.** `StorageCage_DoorLG01` in OEBB021World: reference at
  [23.263, 12.789], middle of its box line [23.00, 11.95], 0.88 m apart. Take the leaf from the mesh and the placement, and check the bounds first (next line).
- **One door form, one leaf size, at any angle.** `GenIntRmSmWallMid_DoorA00b` (starfield.esm:209f8e) is 2.16 m by 2.76 m at
  60 degrees in SFFLDR024World and along the axes in LC008SlaytonAerospace.
- Reading tip: on a 0.2 m plan grid, an askew leaf's jamb falls one cell off its rasterized line. Test the cell on the line
  and one to either side.

## Rooms

- `DMP_Room_*` box activators are the AI's room marks (134 of 225 sites).
- `RoomMarker` and `PortalMarker` occlusion references are practically unused.

## Hall pieces and stairs

Read from the drawn meshes with rays, 1.16.244, science, utility, industrial and commercial kits, and checked a second time with another method. No collision, nothing seen in the game.

- Small hall pieces (`<Kit>IntHallSm*`) fill one cell of 4 x 4 m with the pivot in its middle.
- A small stair piece rises 2 m. In science and commercial places stairs stand 4 m above each other, so a storey is two flights.
- **A wall with a door socket is hollow and open to the void without its plug.** With the kit's `PlugA01` on both sides 109 sockets were closed, between all pairs of these kits.
  Where a socket is not wanted, a plain wall panel of the kit covers the hole.
- A stair's upper end is not always an open side: some pieces have a door socket there (`SciIntHallSm1WayStairsScktA_Up01`).

## Glass: windows, panes and doors you can see through

- Whether a pane is clear is a flag of its material, `IsGlass` ([how to read it](file-formats.md#material-database-cdb)). The names agree: all
  21 `*IntAddOn_GlassPane_Clear*` forms read have it, none of the 7 `*_Opaque*` forms does.
- **A window is two parts.** The wall piece with the class C socket holds no glass. The pack-in `<Kit>IntRmSmWallMid_PlugC*` brings frame and
  pane. So a wall mesh alone does not tell you that one can see through.
- **Some room doors have a clear pane, so a shut door does not always hide what is behind it.** 33 of 89 door forms read have one
  (from the materials, not looked at in the game):

| Clear pane | No clear pane |
|---|---|
| science `DoorA01`, `A02`, `B01`, `B02`, `SciIntParSmWallA_DoorSm01`, `_DoorLg01` | generic `DoorA00`, `A01`, `B00` and their letters (patterned, opaque) |
| industrial `DoorA01`, `B01` | industrial load forms `DoorA01_Load`, `B01_Load` |
| concrete `DoorA01`, `B01`, `B02`, `D01` | concrete `DoorE01_Load` |
| commercial `DoorB01` | commercial `DoorA01` |
| `GenIntParSmWallA_DoorLg01`, `GenInt..._SecurityDoorA00Win01`, `ShpGenInt..._SecurityDoor01`, `02` | `SftInt..._DoorA00`, `ShpGenInt..._Door03` |

- **Vanilla windows look at something.** In 20 places with 469 see-through class C openings, rays through the drawn meshes ended in the
  expected room or view 386 times, on rock or dressing outside any room 35 times, were blocked 42 times and reached another room 6
  times. None looked mainly into the void.
- To close a window, put the plain wall of the same kit in its place, or the opaque pane. What hides the void behind a load door is on
  [doors.md](doors.md#load-doors).

## Areas without a mesh

- Sound planes (`AOPF`), sound spaces (`ASPC`) and the `DMP_Room_*` boxes (`ACTI`) have no model. **Their size is in the reference's `XPRM`,
  first three floats.** All 9,452 such references in `Starfield.esm` have it. That these are half extents is CLAIMED.
- The base form's `OBND` says nothing about them: the plane `AudioOcclusionPrimitive_Occlude_010_Percent` 0009AA2F has an `OBND` of 209 x 0 x
  164.
- Leave them out when you look for solid things: a room mark can be over 100 m long.

## Wall finishes: one piece, many looks

- The same wall piece gets its color and texture from material swaps on the reference: [`XLMS`](file-formats.md#material-swaps-on-a-reference).
- How many finishes `Starfield.esm` uses per kit, each wall reference in the file counted once, the ones inside pack-in
  cells included:

| Kit | Wall references | With a swap | Different swap sets | Sets used 20 times or more |
|---|---|---|---|---|
| industrial | 37,744 | 25,117 | 588 | 96 |
| science | 17,672 | 4,855 | 384 | 37 |
| commercial | 12,357 | 6,995 | 914 | 53 |
| concrete | 6,158 | 1,002 | 25 | 7 |
| utility | 4,536 | 1,842 | 109 | 19 |
| `Sft` | 2,853 | 21 | 3 | 0 |

- Swaps are named by kit and theme, such as `ScienceKit_Collection_Theme01_LightGrey01` or `IndustrialKit_Collection_Theme03_BareMetalA`.

## Player and world limits

- Jump 1.286 m (`fJumpHeightMin`). Fall damage from 8.57 m.
- Loaded area: `uGridsToLoad` 5 x 5 cells of 100 m.
- Vanilla maxima, useful as limits: 17,709 references in one exterior cell, 47,666 in one interior, 174 hostiles in one
  interior.
