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
