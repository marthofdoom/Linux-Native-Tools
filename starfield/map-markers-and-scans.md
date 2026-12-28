# Map markers, discovery, scans

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## Marker data and flags

Trust: READ. The "discovered" bit and its event are PROVEN.

Marker data = 0x50A840(`[ref + 0xC8]`) (44761). It is null for a reference that is no marker. Flags u32 at +0x18, type u16 at
+0x20, category u16 at +0x22.

| Bit | Meaning | Set by |
|---|---|---|
| 0 | visible | `AddToMap`, engine |
| 1 | fast travel allowed | `EnableFastTravel` 0x206C400 (118275) |
| 2 | hidden from map lists and star map | |
| 4 | on the star map | `SetMarkerVisibleOnStarMap` 0x2080560 (118459) |
| 5 | discovered | `SetMarkerDiscovered` 0x2080440 (118457), discovery loop 0x1A5FC90 (102866) |
| 6 | requires scanning | |
| 8 | added to the map by a script. **Not** "scanned" | `AddToMap` 0x2068BB8 |

The meaning of bit 9 is not known.

## When can the player travel to a marker?

Trust: READ.

- Surface map: when `flags & 0x120` is not 0, that is, discovered or added by a script (0x16D3EA2).
- Star map: bits 0 and 4 set, bit 2 clear, and a live reference (0x16841A4).

## Setting flags from code

Trust: READ.

1. Store the flag, then mark the reference changed: vtable +0xB8 with 0x80000000.
2. Only `EnableFastTravel` sends the event that refreshes the maps (0x1A1C890 (102612)).
3. None of the script functions sends the "discovered" event.

## Scans

Trust: READ. Storing and asking the scan state from code is PROVEN.

- 0x1306E80 (83007) `u8 (reference)` returns 2 when the reference is scanned. It is behind Papyrus `IsScanned`. It reads
  `[0x5FD9C30]` (937609) without a null test, so call it only when that is not null. For a marker on another planet it may
  read that planet's biome map from disk in the call.
- 0x13070C0 (83008) stores a scan.
- **A scan sets no marker flag and sends no discovery event.** Discovered and scanned are two separate things.

To be told about discoveries and scans, see [events.md](events.md).
