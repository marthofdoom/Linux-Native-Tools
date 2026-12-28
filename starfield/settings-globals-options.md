# Game settings, globals, gameplay options

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## Game settings (`GMST`)

Trust: READ.

- A `GMST` record is not a form. The loader (0x59F2B2) matches its `EDID` with the registered setting and stores `DATA`. It
  **ignores the `:Section` suffix** of the registered name.
- Setting object: +0 vtable, +8 value, +0x10 default in the exe, +0x18 name.
- A raw store to +8 skips the notification of the engine's setter (0x58D6A0). That is harmless when the code reads the value
  directly each time.

### After a load

Trust: PROVEN (four logged loads).

A game reset sets every setting to its default in the exe. Still, the first values read after a real load were those of the
plugins' `GMST` records (10 / 8 / 30 / 8) and not the exe's (3 / 2 / 30 / 5). A value that a **DLL** wrote before the load is
gone. So a DLL must write its values again after every load; a plugin record needs nothing.

## Globals (`GLOB`)

Trust: READ.

- `TESGlobal` is form type 0x0A, value f32 at +0x48.
- Papyrus and the console refuse to set a **constant** global (form flag 0x40). A native store works and is read live.
- Only non-constant globals are saved. See [saves-and-loads.md](saves-and-loads.md).

## Gameplay options: your own entry in the game's settings page

Trust: READ. A change of an option is PROVEN by a log. Some published mods ship these records, so an own settings page needs
no menu framework.

An option is a `GPOF` record (type 0xD8), listed by a `GPOG` group. Subrecord order:

1. `EDID`, `NNAM` name, `DNAM` text
2. `TNAM`: 1 numeric, 0 yes/no
3. `VNAM` current, `WNAM` default, `GPOD` min, max, step (floats)
4. per step: `VOVS` text, `VORV` value, `RESN` label, `VORN` 0

Traps:

- **`TNAM` must come before `GPOD`, `VNAM`, `WNAM`.** It resets the block.
- The minimum must be a multiple of the step. Else the label of a step is not found.
- Never change an option's kind after release: the save is read by the kind.
- No subrecord links an option to a global or a setting. A script or a DLL has to carry the value over. The exe has
  `GameplayOptionChangedEvent`.

In memory: kind i8 +0x7C. Numeric: min, max, step +0x68, +0x6C, +0x70, current +0x74, default +0x78. Yes/no: u8 +0x68 current,
+0x69 default. Setter 0x3ADDF0 (39521).
