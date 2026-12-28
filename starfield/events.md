# Engine events from native code

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## Register a sink

Trust: READ. The discovery sink is PROVEN (it was registered and called).

- Register 0x22C8E80 (123821) and unregister 0x22C9010 (123822), both `(source, sink)`. A sink that is already present is
  skipped. A call from inside a dispatch of the same source is deferred.
- A sink is one vtable pointer: slot 0 destructor, slot 1 `u32 ProcessEvent(sink, const Event*, Source*)`.
- **Return 0.** Any other value stops the sinks after yours.
- The source getters return a static object, never null, and are safe on any thread.
- Notify 0x22C9300 (123824) holds the source's read lock during all callbacks. Do not register or unregister from another
  thread that the callback waits for.

In the sink copy the form id, queue it, return 0. The sender may hold engine locks, so take none and call nothing. Expect
**any** thread.

Source object: +0 vtable, +8 u32 count, +0xC u32 capacity, +0x10 pointer to an array of sink pointers, +0x18 lock (8 bytes), +0x20 version.

## Known events

| Event | Getter (id) | Layout | Notes |
|---|---|---|---|
| `MapMarkerDiscoveredEvent` | 0xB9C020 (64217) | 8 bytes: +0 counted reference pointer | PROVEN, on worker threads. Sender 0x1A5FC90 (102866), a frame job that holds the lock 0x5F47130 and the source lock. Marker flag bit 5 is already set |
| `ObjectScannedEvent` | 0xB9BF40 (64215) | 0x18 bytes: +0 reference, +8 and +0xC survey fraction before and after, +0x10 and +0x11 percent, +0x12 kind (2 plant, 3 animal, 5 feature, 6 map marker) | READ. Hand scanner only. Never seen to arrive, so its thread is unknown |
| `ScannableUtils::ScannedEvent` | 0x13088B0 (83018) | 0x14 bytes: +0 handle, +4 body id, +0xC form id, +0x10 percent | READ. Every route, also Papyrus `SetScanned` |

The exe also has the sources `GameplayOptionChangedEvent`, `GameplayOptionAppliedEvent` and
`GameplayOptionUpdateFinishedEvent` (READ, by name).

## Show a HUD message

Trust: READ from the body of `Debug.Notification` 0x2003A60 (117311). It was sent in game, but **nobody has confirmed that the
HUD draws it**. Main thread only.

1. `0x28CBA80(slot, text, true)` (1186742) makes a pooled string in an 8-byte slot that you have set to zero.
2. `source = 0x14915A0()` (86800).
3. Event, 0x18 bytes: +0 the slot, +8 a second slot (null), +0x10 u16 = 1.
4. Carrier `{vtable 0x4C7E350 (442192), &event, source}`, then `0x22C9300(source, &carrier)`.
5. Release both slots with `0x28CAEA0(&slot)` (139340).

Call the send function 0x22C9300, not the Papyrus native. An installed UI mod had redirected the last call inside the native
(0x2003B0C), so do not include that call in a byte check either.
