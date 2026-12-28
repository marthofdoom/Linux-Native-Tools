# Forms, plugin files, form ids

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## Form ids in the running game

Trust: READ and PROVEN (ids were saved and resolved over restarts).

| Kind of file | Run-time id | Index in `TESFile` |
|---|---|---|
| full | `ii LLLLLL` | u8 +0x218 (0xFF = not active) |
| medium | `FD ii LLLL` | u8 +0x219 |
| small | `FE iii LLL` | u16 +0x21A |
| run-time form | `FF......` | none, never stable |

**To store a form on disk use file name + local id, never the load index.** A file with flag 0x200 has no index of its own;
its forms belong to its first master.

On disk the ids look different: see [file-formats.md](file-formats.md#plugin-files-esm).

## Functions and layouts

Trust: READ, PROVEN in use; 0x5DE3B0, 0x598430, `[0x5FD9B28]` and `TESFile` +0x218 are SHIPPED (marth Loot Fix 1.0.0).

| Need | Function (id) |
|---|---|
| form of a run-time id | 0x5DE3B0 (47401) |
| file by name | 0x598430 (46372) |
| file of a run-time id | 0x5B62A0 (1015183) `(handler + 0x1580, id)` |
| local id to run-time id | 0x5B78C0 (1015184) `(file, u32* id)`, changed in place |
| visit every form of a type | 0x593280 (46349) `(handler, u8 type, visitor)`. Visitor vtable slot 2 `(visitor, form)`, returns 0 to stop |

- `TESForm`: flags u32 +0x20, form id u32 +0x28, type u8 +0x2E.
- `TESFile`: name +0x38, flags +0x1B8 (1 master, 0x100 small, 0x200 update, 0x400 medium), masters +0x1D8.
- Data handler `[0x5FD9B28]` (937572): file list +0x1570; loaded files by kind +0x1580 full, +0x1590 small, +0x15A0 medium
  (count, array); form arrays at +(type + 5) x 0x18 (lock, count +8, pointers +0x10).

## Form type numbers

Trust: READ. The table is at 0x58CEB00 (809219), 0x10 bytes per type.

| Type | Number | Type | Number | Type | Number |
|---|---|---|---|---|---|
| GLOB | 0x0A | QUST | 0x5B | CNDF | 0xBC |
| CELL | 0x49 | LCTN | 0x75 | PCBN | 0xBD |
| REFR | 0x4A | PCMT | 0xB7 | PCCN | 0xBE |
| WRLD | 0x56 | PNDT | 0xBA | STDT | 0xBF |
| | | | | GPOF | 0xD8 |

SHIPPED as well (marth Loot Fix 1.0.0): KYWD 0x04, RACE 0x11, ARMO 0x22, actor reference 0x4B.

## How overrides merge

Trust: READ (record dumps over a whole load order).

- Record flag 0x4000 = **partial override**: only changed subrecords are in it. They are laid over the last full record. A
  tool that treats it as a whole record loses fields.
- A location's `AC**` lists (added cells, references) add up over all plugins.
- Everything else: the last plugin wins whole.

## Quest "completed" is also true for failed quests

Trust: READ.

Quest flags are u32 at +0x114. A **failed** quest has the completed bit as well (0xD09FE0, in 68516, stores 0x42), so Papyrus
`IsCompleted` is true for it. Really completed: `(flags & 0x42) == 2`.

## Create a reference from native code

Trust: READ, and **incomplete**: the parameter block is not known.

Papyrus `PlaceAtMe` 0x2079E10 (118394) -> 0x2078B20 (118392) -> 0x5A0520 (46570)
`(data handler, out handle, parameter block)`. Until the block is known, use the console line `player.placeatme <id> 1` and the
list of last-created references: [console-from-native-code.md](console-from-native-code.md). That route is PROVEN.
