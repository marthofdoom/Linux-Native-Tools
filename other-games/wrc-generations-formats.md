# WRC Generations: world, route, road, prop and text files

Build 10260555, decoded on the world MX_MEXICO, the headers also checked on two other worlds. Not Skyrim. READ: compared with the output of a working exporter (heights exact to 1 mm in 99.9 % of points, 36 of 36 road meshes, 38 of 38 collision meshes, 38 of 38 prop types).

Trust words: **PROVEN** = seen running in the game. **READ** = decoded from the files and checked (exact byte count, byte-identical rewrite, or the output of a working exporter). **CLAIMED** = only stated.

`<W>` = the world's name.

| What | File |
|---|---|
| terrain | `WIN32/LEVELS/<W>/TILE_X00/TILE_X00_Y00/<W>.PWS` |
| scene graph and route | `<W>.PLM` |
| roads | `COMMON/LEVELS/<W>/ROADBUILDSTEP/*.PRM`; collision `.PMC` (the `ROADS/*.PRO` files are an older format) |
| props | `.P3D` (from `.PSI`, materials in `.PMA`) |
| textures | `.PTX` |
| stage length and height | `COMMON/TUNING/RALLIESMETRICS.CFG`, `FACTORIES/BONUS_RALLIES.CFG` (Lua text) |
| texts | `LOCALISATION.LUA` + `LOCALISATION_EN.PLOC` |

World: meters, Z up, local forward +Y, rotation z after y after x, counter-clockwise. To Unreal: (x, -y, z) x 100 + origin.

## Terrain (`.PWS`)

- Header: u16 20, u32 1, six u32 section offsets at 6, 10, 14, 18, 22, 26. At 22: zlib tiles. At 18: the index (u32 N, then N x offset + size). At 14: global 2 m heights, f32. At 10: global BC1 normal map.
- Quadtree: the children SW, SE, NW, NE in one block, then each child's descendants. **The depth follows from N** (21845 = 7, 1365 = 5): do not hard-code the size of the world.
- Unpacked tile: 0x78 / 0x7C max / min height; 0x81: 65x65 f32 heights, row 0 = north; 0x4285: normals f16 x2; 256x256 BC1 color, only on levels up to depth-2; splat 68x68 x (layer a, layer b, weight); instance list u32 n, n x 7 (type first), x[n], y[n], z[n], n x 8, n x 4.

**Dead end:** `OCTREEVOXEL_*.SVO` is a colored voxel copy of the world with 1 m cells, not the terrain.

## Scene graph and route (`.PLM`)

- String pool at 0x80 (its size at 0x30, the node count at 0x34).
- Nodes of 65 bytes, `<HHBIIIii9fI>`: name offset, id, parent, X, Y = stage mask, position, rotation in degrees, scale, child count; depth-first order. Then component blocks per stage mask, all values as text in the pool.
- Route: the children of `*_TrackSpline`, a uniform Catmull-Rom curve through the points. Start and finish: `StartLane*` and `EndLane*`. Each stage has its own spline; only the shakedown is a part of another one.

## Roads and collision

- `.PRM`: RIFF; `vpos` f32 x3, `vuvs` i16 x4, `vnor` f16 x4. Collision is a cooked PhysX 3.4 mesh (`NXS\x01MESH`, version 14) plus the path of the `.PMC`.
- Surface: the token after the last `$` in the `.PMC` name.

## Props, textures, texts

- `.P3D`: RIFF; one shared buffer `GHda`; `SuGe` = vertex count, 4 streams (`vtan`, `vnor` f16 x4, `vpos` f32 x3, `vuvs` i16 x2 / 4096), triangle count, index offset. The level of detail comes from the node's NAME, not from the order.
- `.PTX`: RIFF `PATX-SP2`: fourcc, width, height, mip count; pixels in pieces of up to 512 KiB.
- `.PLOC`: UTF-16LE strings separated by NUL. The index counts non-empty strings only.

## Not in the files, or not decoded

- Yaw and scale of the vegetation are not in the file. Trees sit in a section that is not decoded.
- Car torque: real Nm is about peak torque x (1 + turbo pressure) for turbo cars (29 cars, within about 6 %).
- **Open:** the tire friction for gravel is 0.85 in the archive copy and 1.040 in a loose copy of one install. Which one is stock is not known; the loose copy may have been changed.
