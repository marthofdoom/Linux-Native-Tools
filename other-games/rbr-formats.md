# Richard Burns Rally: route and pacenotes from .trk and .dls

RBR with the RSF stage set. Not Skyrim. READ: 506 stages without an error, median length error 0.01 % against the stage catalog.

Trust words: **PROVEN** = seen running in the game. **READ** = decoded from the files and checked (exact byte count, byte-identical rewrite, or the output of a working exporter). **CLAIMED** = only stated.

## The route (`.trk`)

- `.trk` and `.lbs` are chunks `[u32 8][version][type][size][data]` to the end of the file.
- `.trk` type 20 = the driveline: u32 n, then n x 8 f32: x, y, z, dx, dy, dz, s, 0. Meters, z up, right-handed.
- `s` is the game's own distance. On community stages it can be 0.5 to 1.6 % longer than the straight pieces between the points.

## The pacenotes (`.dls`)

- ASCII `MINAATAD`, u32 18, u32 0, u32 offsets[10] at 0x10.
- At offsets[0]: u32 k, k x (u32, u32), then `[w0, cnt0..5, w7, w8, off0..5]`.
- List 5 = pacenotes, 12 bytes each: i32 type, u32 flags, f32 distance. **Not sorted.**

| Type | Meaning |
|---|---|
| 0 to 5 / 6 to 11 | left corners / right corners |
| 21 / 22 | start / finish |
| 23 | split, two per stage |
| 24 | end of the stage zone |

16 stages have no start note; there the start is 0.

## Stage variants

- The letters M, N, E, O are variants of the same stage; 435 of 448 folders have identical routes.
- 106 pairs of stages are the same road in reverse.

## Other files

- `.mat` = 9 conditions x 16 materials x 16x16 surface ids.
- `.lbs` stores (x, up, y).
- Not decoded: `.col` (`OC7R`) and the vertex layout of `.lbs`.

## Limits

Some scanned stages are encrypted, and many licenses forbid any reuse of objects or textures. Read facts only, and do not work around the encryption.
