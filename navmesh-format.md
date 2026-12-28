# Navmesh (NVNM): reading it without the Creation Kit

Games: Skyrim SE (NVNM version 12) and Starfield (version 17). PROVEN: every navmesh of vanilla Skyrim and of two large load orders was decoded; in Starfield
all but six records.

**Don't write a parser.** The public skill [navmesh](https://github.com/marthofdoom/claude-modding-skills) (Python 3, standard library only, read-only) reads both games:

| Command | Gives |
|---|---|
| `cells` | places that have navmesh |
| `tris` | vertices, triangles, neighbors, flags as JSON |
| `doors` | door links and where they lead |
| `islands` | connected walkable parts |
| `path` | can one walk from A to B, and how far |
| `svg` | a picture from above |
| `selfcheck` | strict parse of everything |

The byte layout of both versions is in that skill's `reference.md` and the docstrings of its readers. None of its answers was checked in a running game.

## Facts worth knowing

- **Triangle flags:** 0x1, 0x2, 0x4 = edge 0, 1, 2 leads to another navmesh; 0x200 water (Skyrim); 0x400 door. 0x40 is called "preferred", its effect is not measured. 0x800 is on
  96 % of the triangles, meaning unknown.
- **Kinds of external links (Skyrim):** 0 portal, 1 ledge up, 2 drop down, 3 a portal that has to be enabled. Read from the data, not seen in game.
- **Mods "delete" a navmesh by moving it far below the world.** Leave out meshes far under the terrain, or they show up as walkable islands.
- **Terrain (LAND, VHGT):** running sums x 8 units, 33 x 33 points at 128 units. A child worldspace with PNAM bit 0 uses its parent's land. The low four bits of
  XCLC hide the quarters SW, SE, NW, NE.
- **Starfield:** magic 0xA5E9A03C. Six navmeshes in Starfield.esm use 12-byte vertices under the same version number and are refused (110ad3, 14fc69, 17fec6, 1ba29e,
  1ba29f, 2f01ca). Door entries are nearly absent (1,266 in 92,422 records): take door positions from the placed references, not from the navmesh.
