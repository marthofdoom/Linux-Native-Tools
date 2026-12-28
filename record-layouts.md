# Record layouts for generated plugins

Subrecord order and byte layout of the records our generators write, and how to copy records between plugins. Skyrim SE, form version 44. The records work in game (PROVEN) unless a line says otherwise.
How to write a plugin from Python, and the silent failures: [esp-without-xedit.md](esp-without-xedit.md). Perk trees: [perk-trees-avif.md](perk-trees-avif.md). What spell and effect fields mean: [magic-effect-records.md](magic-effect-records.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

**Order:** the game does not care about the order of subrecords, but xEdit, Synthesis and Vortex reject a wrong one. Use xEdit's order.

| Record | Layout and facts |
|---|---|
| QUST | `EDID`, `VMAD`, `FULL`, `DNAM`, ... `DNAM` flags: 0x1 start game enabled, 0x4 run once |
| GMST | matched by EDITOR ID, so a FormID of your own is fine; the last plugin wins |
| ALCH | `EDID`, `OBND`, `FULL`, `KSIZ`, `KWDA`, `MODL` (`MODT` not needed), `YNAM`/`ZNAM`, `DATA` (weight f32), `ENIT` (20 bytes: value i32, flags, addiction, chance f32, sound), then per effect `EFID` + `EFIT` (magnitude f32, area u32, duration u32). Flags: 0x1 own price, 0x2 food, 0x10000 medicine, 0x20000 poison |
| SPEL | needs `OBND`, `ETYP` and `DESC`; `SPIT` 36 bytes; type 4 = ability |
| MGEF | `DATA` 152 bytes: see [magic-effect-records.md](magic-effect-records.md#fields). The minimum skill is at +40, not +16 |
| PERK | per entry `PRKE {2,0,0}`, `DATA {entry point, function, conditions}`, `EPFT`, `EPFD`, `PRKF`; no `PRKF` at the record's end; playable 1, hidden 0 |
| LVLI | `EDID`, `LVLD` (1 byte, chance none), `LVLF` (1 byte, 0x01 = from all levels), `LLCT` (1 byte, count), `LVLO` (12 bytes each: level u32, reference u32, count u32). READ: the in-game check of our generated lists was still open |

**Rare loot without a level gate:** put the items into sub-lists that have their own chance-none, and add the sub-lists to the vanilla lists.

**Fixing an MGEF does not change effects that already run in a save.** Remove the ability and add it again.

**A changed default of a global never reaches a save that already holds the global:** [cosave-and-loading.md](cosave-and-loading.md#globals-the-save-beats-your-plugin).

## Copying records from one plugin into another

- **The top byte of a FormID counts in the master list of the plugin that CONTAINS the record.** To copy records byte for byte, begin the patch's master list with the source's masters in the same order, then the source plugin itself.
- **Skyrim.esm is localized:** `FULL` and `DESC` there are 4-byte string ids. Copied into a plugin without the localized flag, the text is blank. Write the text itself.
- Overrides do not count toward the 2048 new records of a light plugin. A patch that only overrides can always carry the ESL flag.

## Scanning Skyrim.esm

A plain Python walk over the file can take longer than a 120 s command limit and die without output. Print progress, and treat empty output as a failure, not as "nothing found".

## Records to memory (READ on 1.5.97, 1.6.1170 and 1.7.104, equal on all three)

| Record | In memory |
|---|---|
| FACT `PLVD` (vendor place) | `TESFaction` +0xB8 -> `PackageLocation`: type +0x08, radius +0x0C, data +0x10. Type 1 = a cell pointer, type 0 = a 32-bit reference handle, type 12 = near self, no place. Vendors of type 12 (College tome sellers, court wizard): use the cell of the merchant chest |
| LCTN `LCSR` | array at `BGSLocation` +0x70 (size +0x80), stride 0x18: reference id +0x08, parent space +0x0C |
| LCTN `LCUN` / `ACUN` | array at +0x88 (size +0x98), stride 0x18: `TESNPC*` +0, placed reference id +8, `BGSLocation*` +0x10. Entries without an NPC are dropped |
