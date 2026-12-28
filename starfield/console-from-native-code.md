# Console commands from a DLL

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## Run a line without the console menu

Trust: PROVEN in two test DLLs.

`ExecuteConsoleLine` 0x1EA1E10 (113576): `(console = *[0x61E26B0], "%s", line)`.

- It is printf-style. A `%` in the line itself would be a format, so always pass the line as the argument of `"%s"`.
- **It only queues.** The queue is run once per pass by 0x1EA3130 (113579). Your lines are done when `[0x591DC20]` (830413,
  published) equals `[0x591DC40]` (830416, run).
- A line issued in the frame hook 0x1888504 takes effect by the next frame. A `kill` is queued a second time
  ([deferred commands](main-loop-threads-and-locks.md#deferred-commands-a-kill-does-not-act-at-once)).
- Papyrus `Debug.ExecuteConsole` 0x20034E0 (117306) is a tail jump into the same function.

## Address a reference

- By prefix: `<form id>.kill`, `player.placeatme 5432b 1`. `prid` is not needed.
- What `placeatme` made: u32 count `[0x5EB0D10]` (896581), u32 handles at `[0x5EB0D18]` + 4*i (0x5EB0D18 (896583) holds a
  pointer to the array).
- Handle to reference: 0x28CCC40 (139363) `(table [0x5E60380], handle, functor)`. A reference's own handle is at +0x24.

## Commands and their handlers

Trust: READ, from the game's command tables.

| Command | Handler | Command | Handler |
|---|---|---|---|
| `PlaceAtMe` | 0xC299D0 | `coc` | 0xC68810 |
| `prid` | 0xC673B0 | `cow` | 0xC68B60 |
| `kill` | 0xC217B0 | `save` / `load` | 0xC69D40 / 0xC6A450 |
| `resurrect` | 0xC22190 | `Disable` / `MarkForDelete` | 0xC28C50 / 0xC43900 |
| `EquipItem` / `UnequipItem` | 0xC3B320 / 0xC3C070 | `tgm` / `tcai` / `tdetect` | 0xC6B780 / 0xC65C40 / 0xC65530 |
| `AddItem` / `RemoveItem` | 0xC1DD60 / 0xC1E640 | `SetAV` | 0xC56F00 |
| `UnequipAll` | 0xC3BFF0 | `awpb` | 0xC7C280 |
| `mtp` (moves a ship only) | 0xC7BAC0 | `lopm` (land at a marker, same planet) | 0x155EF90 |
| `SetINISetting` | 0xC22F10 | `poc` | 0xC557B0 |

## Commands that do nothing in the release game

Trust: READ. Their handler is 0x2B75D0: `mov al,1; ret`.

`lop`, `lopb`, `lopa`, `lapm`, `tots`, `cosc`, `awp`, `fcff` (`ForceConditionFormFalse`).

`cow` is real, but only for worldspaces that the data places on a planet. Procedural land has none. So the console alone cannot
bring the player to a planet he never visited. Call [`Land`](travel-and-landing.md) instead.
