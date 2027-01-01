# File formats

> Checked against the installed files of Starfield **1.16.244.0** and its official add-ons. All numbers little endian.
> PROVEN here means: a reader built on this layout reads the game's files. See [trust words](README.md#trust-words).

Ready readers (Python, MIT):
[game-data](https://github.com/marthofdoom/claude-modding-skills/tree/main/skills/game-data). Use them before you write a
parser. The first knowledge of BA2, NIF, `.mesh` and `.cdb` came from community documentation and was then checked against the
files. Field names follow xEdit's.

## Plugin files (ESM)

Trust: PROVEN (a whole load order read; the order matches the list in real save headers). Header version 0.96, record form
version 582 (0x246).

- `TES4` flags: 0x1 master, 0x80 localized, 0x100 small, 0x400 medium.
- **Full, medium and small files are numbered in three separate sequences**, so a mod never moves an official file.
- Inside a file every id has a plain top byte: the index into that file's masters; own records = number of masters. The
  prefixes `FE` and `FD` exist only [in the running game](forms-files-and-ids.md).
- Capacity: small 4,096 records, medium 65,536.
- Record header, 24 bytes: `sig, u32 size, u32 flags, u32 id, u32 vcs, u16 form version, u16`.
- Record flags: 0x20 deleted, 0x40 constant (`GLOB`), 0x800 disabled, 0x4000 partial override, 0x40000 compressed (zlib, with
  the u32 unpacked size first). Every `PNDT` record is compressed.
- `XXXX` carries the size of a subrecord above 65,535 bytes.

Which official file is what: `Starfield.esm` and `ShatteredSpace.esm` full; `SFBGS003`, `SFBGS006` medium; `Constellation`,
`OldMars`, `SFBGS004`, `007`, `008`, `047` small.

**Load order:** all installed official plugins first (Starfield, Constellation, OldMars, ShatteredSpace, SFBGS003, 004, 006, 007,
008, 00D, 047, 050), then the starred ones of `plugins.txt`. The surest source for one session is the plugin list in its save
header, below.

**Write a plugin without xEdit or the Creation Kit** (PROVEN: such plugins load and take effect). After the signature:
`struct.pack('<IIIIHH', len, flags, id, 0, 582, 0)`; groups in the order of `Starfield.esm`. The general method is on
[../esp-without-xedit.md](../esp-without-xedit.md), but take its record layouts from Starfield files, not from Skyrim.

## BA2 archives (BTDX, versions 2 and 3)

Trust: PROVEN (the installed archives read with it).

1. Header `<4sI4sIQ`: `BTDX`, version, `GNRL` or `DX10`, file count, offset of the names.
2. From version 2: eight more bytes. From version 3: a u32 method, 3 = LZ4 block, else zlib.
3. The entries, below.
4. Names at the offset: u16 length + text, in the order of the entries.

| Kind | Entry | Fields that matter |
|---|---|---|
| `GNRL` | `<I4sIIQIII`, 36 bytes | 5th offset, 6th packed size (0 = stored), 7th size |
| `DX10` | `<I4sIBBHHHBBH`, 24 bytes | 5th chunk count, 7th height, 8th width, 9th mips, 10th DXGI format, 11th flags (bit 0 = cube map) |
| `DX10` chunk, after its entry | `<QIIHHI` | offset, packed size, size |

## NIF and the external `.mesh`

Trust: PROVEN (bounds equal the stored part boxes to 1 mm on 11,238 of 11,311 meshes). NIF version 20.2.0.7.

- `BSGeometry` names its geometry as `<20 hex>\<20 hex>`. The file is `geometries/<..>.mesh` in the Meshes archives, up to four
  levels of detail. Flag 0x200 = the geometry is inside the NIF.
- `.mesh`, in this order:
  1. u32 version (1 or 2), u32 index count, u16 indices
  2. f32 scale, u32 weights per vertex, u32 vertex count
  3. i16 x 3 positions: value / 32767 x scale, in **meters**
  4. streams, each with its own u32 count (0 or the vertex count): UV half2, second UV half2, color u32, normal u32 packed
     10:10:10 (/ 511.5 - 1)
- **The game does not apply the transform of the NIF's root block.** `OBND` and placements ignore it. `OBND` holds floats in
  meters.
- Collision: `bhkPhysicsSystem` tagfile, SDK 2019.2, shapes `hknpCompressedMeshShape` and `hknpConvexShape`. Seen, no decoder.

## Material database (`.cdb`)

Trust: PROVEN (textures of kit pieces were resolved).

There are no loose `.mat` files. Everything is in `materials/materialsbeta.cdb` inside `Starfield - Materials.ba2` (105 MB).

- Container `BETH`, then the chunks `STRT` (strings), `CLAS` (classes), `OBJT` / `DIFF` / `LIST`.
- A path becomes three numbers: CRC-32 of the lower-case stem, the extension as four bytes, CRC-32 of the folder with
  backslashes. **The CRC starts at zero and has no final inversion.**
- Texture slots of layer 0: 0 color, 2 opacity.
- **See-through glass** is `BSMaterial::EffectSettingsComponent`, field `IsGlass` (READ). Set in `GlassCleanTransparent01` and its cracked forms,
  `SciExtDefrostPattern01_Glass01` and `_TechPatter01`, `PlasticCleanClear01`. Not set in `GlassCleanOpaque01`, `GlassCleanOpaqueDark01`,
  `GenericGlassPattern01_Opaque`. Props have it too (boxes, domes), so the flag alone does not mean "window".

## Material swaps on a reference

Trust: READ (`Starfield.esm`).

- `XLMS` on a `REFR` is an array of `LMSW` form ids, 4 bytes each. Most hold one, many two.
- 689,041 of 3,291,860 references carry it. `Starfield.esm` has 12,966 `LMSW` records.

## String tables

Trust: PROVEN.

`<plugin>_<lang>.strings`, `.dlstrings`, `.ilstrings`: u32 count, u32 data size, pairs (id, offset), then the texts. In the `dl`
and `il` files each text has a u32 length before it. An id is unique only inside one plugin.

## Save file header (`.sfs`)

Trust: PROVEN on real saves. It gives the exact load order of the session.

1. File: `BCPS`; u64 at 24 = offset of the first chunk; u32 at 48 = unpacked chunk size; u32 at 72 = packed size of the first
   chunk. The chunk is zlib.
2. Unpacked: `SFS_SAVEGAME`, u32 header size at 12.
3. After the header and one byte: the game version twice (strings with a u16 length), then the u32 length of the lists.
4. Plugin names: full (u8 count), small (u16 count), medium (u32 count).
5. Each name is followed by a byte. When it is 1 (a mod), three strings and a byte follow.

## Planet biome maps (`.biom`)

Trust: READ. File `planetdata/biomemaps/<planet>.biom`.

u16 0x105, u32 count, biome form ids, u32 2. Then per hemisphere: u32 256, u32 256, u32 65536, 65536 x u32 biome, u32 65536,
65536 x u8 resource.

## Interior cells: groups and own cells

Trust: PROVEN (all 17,020 interior cells of the official plugins; a plugin written by these rules loaded in the game).

- `CELL` group > kind 2 (label = last decimal digit of the cell's **local** id) > kind 3 (label = last digit but one) > the cell >
  kind 6 (label = cell id) > kind 9 temporary and kind 8 persistent. Blocks, sub-blocks and cells ascend.
- A record in kind 8 has flag 0x400, one in kind 9 does not. A `NAVM` never stands in kind 8.
- Only habits (two official files break them): kind 9 before kind 8, navmeshes first, stamps of 0.
- References can be copied as bytes from a vanilla cell with position, rotation and links changed. **Reference ids also hide in**
  `XPLK`, `XPDO` and, unaligned, in the `XNSE` blob; `RFGP.RNAM` names a vanilla reference too.
- A `REFR`'s `FULL` is a string number of its own plugin: drop it when copying.
- Such a cell opens with `coc <editor id>`. Open question: `coc` refused one vanilla cell by its exact editor id
  (`DR012ScienceFacility01`, `DATA` 05 00 00 00), while `QASmoke` and our cells (01 00 00 00) work. Cause unknown.
- **Glass counts as a wall only for walking.** Class C sockets often hold [windows](kit-geometry.md#glass-windows-panes-and-doors-you-can-see-through);
  a room moved elsewhere shows the void through them.

## Navmesh

See [navmesh.md](navmesh.md).
