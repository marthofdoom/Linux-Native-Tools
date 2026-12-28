# Moving a wall or another static reference

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

Trust for this whole page: **READ. Nothing of it was run.** Test one object before you build on it.

## The engine's own mover

A `DOOR` record does not move anything. Open and close only play an animation (0x5CD7A0 (47133)); 311 of 339 vanilla doors
carry an animation graph. To slide a plain static mesh use the code behind Papyrus `TranslateTo`. Call it on the main thread,
with the reference's 3D loaded:

| What | RVA (id) | Notes |
|---|---|---|
| `TranslateTo` native | 0x2083390 (118487) | needs cell and 3D |
| start a move | 0x20C1A00 (118963) | `(ref + 0xC8, args*, ref, &0x80000000)`, args = `{ref*, float3* pos, float3* rotRadians, f32 speed, f32 maxRotSpeed}`. Adds `ExtraRefrPath` (0x9D) |
| put on the moving list | 0xB1C430 (63042) | `(ref, 1)` |
| per-frame step | 0xB048D0 (62774) | removes the extra data on arrival |
| motion type | 0x2357D20 (125023) | `(node, type, 1, 0, activate)`: 0 static, 1 dynamic, 2 keyframed |

## Walking through the opening

| What | RVA (id) | Notes |
|---|---|---|
| obstacle add, remove | 0xE6AD80 (71758), 0xE6AEC0 (71759) | `(manager [0x5FDCE88], ref)`. Takes part with reference flag 0x10 or base record flag bit 25 |

An obstacle can only **cut** navmesh, never create it. The navmesh must already run through the opening.

## The "use" prompt

| What | RVA (id) | Notes |
|---|---|---|
| block activation, hide the text | 0x531970 (45114) | extra data 0x9C: 1 blocked, 8 text hidden. With 8 a press on "use" returns early (0xB47F75) |
| the player's use | 0x1A36560 -> 0x1A368A0 | called at 0x1A367C0 and 0x1A367DC |

## Which pieces are flat

- `*IntRmSmWallMid01` pieces are floor, wall and ceiling in one mesh. Moving one drags all three.
- The flat ones are the `*IntSegSm` walls (4 x 3.6 m) and the `*_Plug*` pieces.
