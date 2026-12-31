# Navmesh

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

Ready reader and checker (Python, MIT):
[navmesh](https://github.com/marthofdoom/claude-modding-skills/tree/main/skills/navmesh).

## Different from Skyrim

- Version 17, triangles of 21 bytes.
- **Meters**, not units of 1/70 m.
- **Almost no door links:** 1,266 rows in 92,422 navmeshes. Find doorways from the wall plug pieces
  ([kit-geometry.md](kit-geometry.md)), not from the navmesh. The mesh also runs on through shut room doors
  ([doors.md](doors.md#doors-and-navmesh)).

## `NVNM` version 17, byte by byte

Trust: PROVEN (a strict check of 40.36 million neighbors and 298,710 links in the official plugins).

```
u32 17; u32 magic 0xA5E9A03C; u32 worldspace (0 = interior); interior: u32 cell; exterior: i16 gridY, i16 gridX
u32 n x { f32 x, y, z; u32 }                                                     vertices, meters (16 bytes)
u32 n x { u16 v0, v1, v2; i16 e01, e12, e20; f32; u8; u16 flags; u16 cover }     triangles, 21 bytes
u32 n x { u32 kind; u32 navmesh; u16 triangle; u8 edge }                         edge links, 11 bytes (only kind 0)
u32 n x { u16 triangle; u32 crc; u32 door ref }                                  door links, 10 bytes
u32 n x 12 bytes cover (not decoded);  u32 n x { u16; u16 cover index }
u32 n x { f32 x, y, z; u16 triangle; u32 flags }                                 waypoints, 18 bytes
u32 divisor; 8 x f32; divisor^2 x { u32 n; n x u16 }                             spatial index;  4 bytes
```

- Exception: in six records of cell 00000025 a vertex has 12 bytes.
- Triangle flag 0x400 = a triangle with a door-link row, which belongs to a teleport (`XTEL`) door, not a room door (1,084 of
  1,089 flagged triangles have a row; every row's triangle has the flag). See [doors.md](doors.md#doors-and-navmesh).
- 290 base forms (ship walls, outpost pods, catwalks) carry an `NVNM` of their own, and 97 pack-in cells hold a `NAVM`.

## The spatial index and other rules of vanilla's meshes

Trust: PROVEN on files (interior navmeshes of `Starfield.esm`, rebuilt and compared).

- Divisor: 1 under 17 triangles, 2 under 50, then 2 + n / 50 (whole number), at most 12.
- The 8 floats: cell size x and y (extent x (1 / divisor), in f32), then min x, y, z and max x, y, z. **Max z is the highest
  corner plus the clear height** (the f32 of its triangle).
- A list holds, in ascending order, each triangle that touches the cell. All lists equal in 3,305 of 3,340 interior navmeshes; in the
  other 35 the difference is a triangle within 0.000002 m of touching a cell.
- Vertex word: 1 on the corners of the mesh's border in 5,242 meshes; 141 meshes have 0 on all of them.
- Edges joined by an edge link can lie up to 0.5 m apart.
- Triangle flag 0x1000 is set only in cells with several navmeshes, and there on all triangles of a mesh or on none. Meaning unknown.
- 48 of 650 whole rooms from vanilla interiors have no navmesh at all: vanilla left them without.

## The navmesh info record (`NAVI` 00000FF1)

Trust: PROVEN on files (all 56,631 rows of `Starfield.esm` parse; the fields marked ? are not explained).

Every official plugin with navmeshes carries the record under the same id, right before its `CELL` group, with rows for its own
navmeshes, any it overrides, and the same 68 rows of `Starfield.esm` that name navmeshes which no longer exist. So the game most
likely merges the record row by row (inferred, not seen). One `NVMI` per navmesh:

```
u32 navmesh; u32 flags (0x20 = island block follows); 3 x f32 mean of all vertices; f32 share of triangles with byte bit 2
u32 n x u32 linked navmeshes;  u32 n x u32 of those, linked over a triangle with byte bit 2
u32 n x { u32 crc; u32 door ref };  u32 n x 60 bytes traversals (?)
u8 island; if 1: 6 x f32 box; u32 n x 3 u16 triangles; u32 n x 3 f32 vertices (a thinned copy of the mesh)
u32 magic 0xA5E9A03C; u32 worldspace; interior: u32 cell, exterior: i16 gridY, i16 gridX; 5 bytes (interior: 0)
```

- A cell with one navmesh never has the island block (231 of 231). For those the row follows from the `NVNM` byte for byte (228 of
  228 that could be read).
- **A new interior cell does not need a row.** Seen in the game: next point.

## A navmesh joined from pieces works in a new cell

Trust: PROVEN (seen running, one session, one try each).

- An interior cell of our own plugin, eight rooms from several vanilla cells, one `NAVM`: the source rooms' triangles moved and
  turned, cut at the door faces, corners shared across the joint, neighbors and index rebuilt, no cover, no door links.
- Hostile actors placed in it came through the doors to the player, **with and without** an info row.
- Not tested: the same cell without any navmesh, cover, actors following between cells.

## The engine can build and edit navmesh at run time

Trust: READ. **Nothing of it was run.**

Build:

- A Recast-based generator ships in the exe. Its only client is `BGSPlanet::NavMeshGen` 0x791970 (51825).
- The request (built on that function's stack, passed to 0x6A94C0) holds its switches: traversal +0x16D, link doors +0x170,
  covers +0x171, mode +0x1B8. 0x6986A0 (49631) copies them from settings.
- Covers, traversal, door links and waypoints are off by default.
- It reads the collision of objects, not only terrain (0x6AE320; keyword `NavmeshUseDefaultCollisionForGeneration`).
- Its settings in the exe: voxel 0.2 m x 0.05 m, agent height 1.8 m, slope 45 degrees, step 0.43 m.

Edit:

- `DynamicNavmesh` cuts holes, injects navmesh and joins portals. The gate is 0x6944C0 (49589): the keyword
  `UpdatesDynamicNavmeshKeyword`, or a builder-placed ACTI, CONT, DOOR, STAT, SCOL, PKIN or FURN without
  `IgnoredByDynamicNavmeshKeyword`.
- Landed ships use it (0x91D280, keyword `CutNavmeshWhenLanded`).
- Navmesh cut references (`*_NavcutRefType`, layer `L_NAVCUT`) can be toggled as in Skyrim. Several vanilla quests do it.
