# SFSE 0.2.21 and the Address Library

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## The two things to know first

1. A task added with `AddTaskPermanent` runs **several times per frame and on several threads**. It is not a frame hook.
   For one call per frame on the main thread use the call site on
   [main-loop-threads-and-locks.md](main-loop-threads-and-locks.md#one-call-per-frame-on-the-main-thread).
2. SFSE 0.2.21 sends **no message for save, load or new game, and its co-save is switched off**. Write your own file per
   save and find loads yourself: [saves-and-loads.md](saves-and-loads.md).

## Permanent tasks: when and where they run

Trust: READ in the SFSE DLL; the counts are PROVEN in game (231 calls per second; one main-thread call per frame, about 8
on other threads).

- SFSE detours the entry of the engine's command-queue run 0x28D7FD0 (139493). At least ten queues use that function (16
  references), on the main thread and on workers.
- After **every** run SFSE executes the permanent tasks, then the one-shot tasks, all under one `std::mutex`. So two tasks
  never run at the same time, but they run on whatever thread the queue was run on.
- Tasks also run during loading screens.
- Work that must be on the main thread needs its own thread test: compare `GetCurrentThreadId()` with `[0x5E71700]`
  (883601).
- Never byte-check the entry of 0x28D7FD0. SFSE has already changed it when plugins load.

## Messages

Trust: READ in the DLL. That PostDataLoad arrives is PROVEN.

| Sent | Never sent by this version |
|---|---|
| types 0 to 3: PostLoad, PostPostLoad, PostDataLoad, PostPostDataLoad | PreSaveGame, PostSaveGame, PreLoadGame, PostLoadGame, NewGame |

Serialization (the co-save) is disabled in this version. Its own save hooks are compiled out.

## Address Library "format 5"

Trust: PROVEN and SHIPPED (marth Loot Fix 1.0.0): its own reader resolves every row. File:
`versionlib-1-16-244-0.bin`, 1,274,968 ids.

It is not Skyrim's delta-coded format 1 or 2. It is a 96-byte header and an array.

| Offset | Type | Value |
|---|---|---|
| 0x00 | u32 | format = 5 |
| 0x04 | 4 x u32 | game version: 1, 16, 244, 0 |
| 0x14 | char[64] | module name `Starfield.exe` |
| 0x54 | u32 | pointer size = 8 |
| 0x5C | u32 | count |
| 0x60 | u32[count] | RVA of id 0, 1, 2, ... A 0 means that the id does not exist in this version |

- The file size must be exactly 96 + 4 x count. Refuse anything else.
- id to RVA is one array read. RVA to id needs a scan or a sorted copy.

```python
import struct
b = open('versionlib-1-16-244-0.bin', 'rb').read()
count, = struct.unpack_from('<I', b, 0x5C)
assert struct.unpack_from('<5I', b, 0) == (5, 1, 16, 244, 0) and len(b) == 96 + 4 * count
rva = struct.unpack_from('<%dI' % count, b, 0x60)
print(hex(rva[99406]))      # 0x1888410, the main-loop pass
```

An id only says where a function is. It does not say that the function still does the same: compare bytes as well
([address table](address-table-1.16.244.md#how-to-use-a-row-in-code)).
