# Cooked Unreal 5.6 packages: read, change and write them without the editor

Unreal Engine 5.6.1 with IoStore (`.utoc` / `.ucas`). Not Skyrim. PROVEN: levels and tables written this way load in a game, and 34 files were rewritten byte for byte.

Trust words: **PROVEN** = seen running in the game. **READ** = decoded from the files and checked (exact byte count, byte-identical rewrite, or the output of a working exporter). **CLAIMED** = only stated.

## Work flow with retoc (MIT license)

```
retoc to-legacy --no-shaders -f <filter> <Paks folder> <out>      # -> .uasset / .uexp
...change the files...
retoc to-zen --version UE5_6 <dir> <name>_P.utoc
retoc verify <name>_P.utoc
```

Traps:
- **Give `to-legacy` the real Paks folder**, or a folder of symlinks to `global.*` and all chunks with dependencies. One `.utoc` alone fails ("does not contain ScriptObjects"). Missing chunks turn imports into `/Engine/UnknownPackage`, which cannot be packed back correctly.
- **Copy `scriptobjects.bin`**, which `to-legacy` writes, into the input of `to-zen`. Without it the output is different.
- `retoc list` prints chunk ids only. Package names come from `retoc manifest` (`pakstore.json` in the current folder).
- `.ucas` files differ from run to run. Compare the legacy files instead.
- Cooked properties are unversioned, so you need a `.usmap` of this exact build (here: magic 0x30C4, version 4, zstd).

## Rules for a reader and writer

| Item | Rule |
|---|---|
| property indices | the struct's OWN properties first, then its parent's |
| export table entry | 96 bytes in retoc's legacy output |
| SoftObjectPath sub path | int32 byte length, UTF-8, no terminator |
| object without properties | one fragment that skips all of them (0x012c for 44); with values present, leave out trailing skips |
| name table | first the names used by export data, then names used only by imports; the hashes are 0 |
| enum inside Array, Set, Map | FName, 8 bytes; directly in a struct: the integer |
| RichCurveKey / SimpleCurveKey | 3 bytes + 6 f32 / 2 f32 |
| InstancedStruct | int32 struct import, int32 size, payload; no version byte |
| data resource table | u32 1, i32 count, then 44 bytes each: flags, offset, duplicate offset, size, raw size, outer, legacy flags |
| FString of length 1 | a lone terminator is NOT the same as an empty string (length 0): keep the difference |
| actor tail | int32 0, int32 1, label FString, 16-byte GUID, 16 zero bytes (meaning only partly known) |

**Open:** how preload dependencies must be rebuilt when exports move between packages; MulticastDelegateProperty.

## Foliage instances (HISM) in a cooked level

READ: 21 of 23 components were generated again byte for byte. Not tested in a game.

Tail of the export, in order:
1. 12 zero bytes
2. i32 `1,0,1,1,128,n`
3. n x 128-byte matrix of doubles (row vectors, translation in the last row, cm from the actor's pivot)
4. i32 `4,0,0`
5. i32 `64,k`
6. k x 64-byte cluster node: min[3], firstChild, max[3], lastChild, firstInst, lastInst, minScale[3], maxScale[3]

- Order of the instances: median split along the longest axis of the instance centers, left part = max(16, (n//32) x 16), stop at 16. Nodes group 16 children, breadth first, root first. Leaf children = -1.
- Set as well: `NumBuiltInstances` = `InstanceCountToRender` = n; `SortedInstances` and `InstanceReorderTable` = identity; `BuiltInstanceBounds` = the root's box; `OcclusionLayerNumNodes` = children of the root.
