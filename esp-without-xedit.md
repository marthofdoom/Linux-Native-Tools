# ESP/ESL from Python, no xEdit or CK

You do not need xEdit or the Creation Kit to author a plugin. A plugin file is
just nested records; you can emit the bytes directly from Python. MRO's
`MRO_GenerateESP.py` builds a complete ESL-flagged ESP (TES4 header, GMST, GLOB,
FLST, PERK, MGEF, SPEL, QUST with VMAD script bindings) this way.

Reference: `MRO_GenerateESP.py` and `docs/MANUAL_MOD_CREATION_GUIDE.md` in github.com/marthofdoom/MRO.

**Only want to read records?** Don't write a parser:

| Question | Tool |
|---|---|
| what is in this one plugin | [tools/esp_query.py](tools/esp_query.py) (`masters`, `grouplist`, `find`, `byedid`) |
| who wins this record in my load order | [tools/lodebug](tools/lodebug/README.md) `record`, `grep-records` |
| decoded view of a generated plugin | `tools/esp_inspect.py` in github.com/marthofdoom/MFO (see the procedure below) |
| Starfield records | the public skill [game-data](https://github.com/marthofdoom/claude-modding-skills) |
| navmesh, both games | [navmesh-format.md](navmesh-format.md) |

Skill trees have a page of their own: [perk-trees-avif.md](perk-trees-avif.md).

## Record model in ~30 lines

- A record is `TYPE(4) + dataSize(u32) + flags(u32) + formID(u32) + versionInfo(6) + body`.
- The body is a concatenation of subrecords: `TYPE(4) + size(u16) + bytes`.
- Strings are usually zero-terminated (`zstr`). Fixed structs (DATA, etc.) are
  packed little-endian.
- Groups (`GRUP`) wrap records of a type. Some record types must live in a GRUP;
  MRO nests QUST/PERK/etc. under their GRUPs.

Helper primitives to build first (MRO has these): `subrec(type, bytes)`,
`zstr(s)`, `record(type, formid, flags, body)`, `grup(...)`.

## The non-negotiable workflow: dump, then mimic

```
tools/dump_record.py <EDID> [--type PERK] [--plugin path.esp]
```

`dump_record.py` walks any plugin (handles zlib-compressed records), finds a
record by EditorID, and prints every subrecord with sizes and hex. **Before
creating any new record type, dump a *vanilla* (base-game) record that already
does what you want and mirror its subrecord list, order, and byte layout
exactly — that structure IS the format the engine requires.** You are
replicating the engine's expected format from Bethesda's own base-game data
(the authoritative spec) and then filling in your own values; where a specific
vanilla byte is reproduced it is because that byte is format-critical (an
archetype, a flag), i.e. a fact about the format, not borrowed authorship. The
engine silently drops records whose layout it doesn't like — there is no error.
The universal debugging method is: dump yours and the vanilla twin, diff every
subrecord (type, order, size, bytes).

## Traps that cost real time (all silent failures)

| Symptom | Cause | Fix |
|---|---|---|
| Record missing from `help <edid> 4` in-game but parses fine offline | Loader rejected the layout | Diff vs vanilla twin |
| Ability does nothing / not in Active Effects | SPEL `SPIT` spell type 3 (Lesser Power); must be **4** (Ability). Or missing OBND/ETYP/DESC | Copy a vanilla ability's subrecords |
| Fortify-AV ability applies but the value never moves | MGEF archetype 0 (Value Modifier) no-ops for fortify-from-ability | Use archetype **34 (Peak Value Modifier)** + Recover flag; copy a vanilla fortify MGEF's DATA byte-for-byte |
| PERK rejected by loader | trailing PRKF after the last section, or wrong playable/hidden flags | No trailing PRKF; `playable=1 hidden=0` |
| One record silently deletes a real record | own FormIDs collided with a master's FormID space | Use the own-file master-index prefix |
| Start-game quest never starts on existing save | non-Run-Once quest with no SEQ | Emit `SEQ/<plugin>.seq` listing start-game-enabled quests |

## FormID rules for an ESL-flagged plugin

- Own records use the **own-file master-index prefix**: with N masters the prefix
  is `0x<N>` in the high byte (MRO: 5 masters → `0x05000000 | localID`).
- ESL-legal local ID range is **`0x800`–`0xFFF`**. Stay inside it or the ESL
  flag is a lie and the game truncates.
- **Never change a FormID after release** — saved games bind to them; changing
  one orphans script instances and globals.

## Audit before every test

```
tools/audit_esp.py
```

Validates, against the `.psc` sources:
1. every VMAD script property has a matching `Property` in the script (orphans
   unfill silently at runtime),
2. every non-`AutoReadOnly` script `Property` is wired in the VMAD (unwired =
   `None` at runtime),
3. every shipped `.pex` is attached to a record and vice-versa,
4. all own records use the correct FormID prefix and sit in `0x800`–`0xFFF`.

A FAIL here is guaranteed runtime breakage. Run it after every generator or
script-property change. (MRO's audit reads a fixed path
`MRO-nofomod/MRO.esp` — parameterize this in a new project.)

`dump_record.py` and MRO's `audit_esp.py` have their paths written into them: take the parsing logic and pass the paths in.

## More record types (beyond the MRO originals)

- **PACK (AI packages).** Ride a vanilla template (`Skyrim.esm` ships 104) via
  `PKCU.template`; the QNAM-before-PKCU ordering rule, the `0x2000` preferred-
  speed flag gate, and the target/alias layout are all in
  [actor-ai-and-packages.md](actor-ai-and-packages.md) §7 — malformed PACKs load
  silently and misbehave.
- **Marker PERKs for DLL-driven perks.** Ship effect-less PERK records gated by a
  `CTDA GetBaseActorValue(Skill) >= req` and read `HasPerk` from the DLL. A
  ranked NNAM chain must set `numRanks` to the vanilla convention (dump
  `Alchemist00` = 5); `numRanks=1` makes the Skills UI show an already-held rank.
  Freeze the FormID band (generator↔DLL↔installer contract; only ever append).
  See [load-order-agnostic-esp.md](load-order-agnostic-esp.md) §5.
- **SEQ starts a quest on an EXISTING save.** A start-game-enabled quest listed
  in `SEQ/<plugin>.seq` starts on an existing save (not just a new game) — which
  is what lets an ESP-only alias-package PoC (§1 of the actor-AI doc) run without
  a fresh game.

## Procedure: regenerate, audit and inspect a generated plugin (MFO flow)

**When:** any change to a record, a FormID, a script property, an MCM file the
generator writes, or the generator itself. The emitted plugin is a build
product. Never hand-edit it.

MFO: `MFO_GenerateESP.py` writes `out/MFO.esp`, `out/MFO_Progression.esl` (+
`.esp`), `out/SEQ/*.seq` and the MCM configs. APMF: `APMF_GenerateESL.py`
writes `Data/APMF.esl`. MEO: `MEO_GenerateESP.py` writes `out/MEO.esp`.

```bash
python3 MFO_GenerateESP.py out            # regenerate everything under out/
python3 tools/audit_esp.py                # no args = audit every emitted plugin, must print PASS
python3 tools/audit_mcm.py                # MCM wiring gate, must print PASS
git diff --stat out/                      # what actually changed
```

**Check determinism.** Generating twice must give identical bytes. APMF's
release script depends on it (it regenerates and `cmp`s against the committed
ESL):
```bash
python3 MFO_GenerateESP.py /tmp/esp-check >/dev/null && cmp /tmp/esp-check/MFO.esp out/MFO.esp && echo IDENTICAL
```

**Inspect a record** with `tools/esp_inspect.py` (MFO) instead of a throwaway
parser. It inflates compressed records and decodes the structures MFO uses.
```bash
python3 tools/esp_inspect.py out/MFO.esp                   # summary: masters, counts
python3 tools/esp_inspect.py out/MFO.esp --list QUST       # FormID + EDID per record
python3 tools/esp_inspect.py out/MFO.esp --dump 0x01000808 # full FormID or EDID, ordered subrecords
python3 tools/esp_inspect.py "<Stock Game>/Data/Skyrim.esm" --dump <EDID>   # the vanilla twin
```

**Subrecord order matters to tools even when the game does not care.** The
engine loads out-of-order subrecords, and `audit_esp.py` passes them, but
xEdit, Vortex and Synthesis reject them. After touching any record maker, dump
the same record type from `Skyrim.esm` and match its order (MFO invariant #75:
QUST puts `VMAD` right after `EDID`, MESG is `EDID, DESC, FULL, INAM, DNAM`).

**Frozen contract.** FormIDs in the generator are mirrored in the DLL (MFO:
`native/Forms.h`, APMF: the channel code). Only append. A changed FormID orphans
every save that saw it.

**Verify in game:** `help <EditorIDprefix> 0` in the console lists the loaded
forms. A record missing there but present offline was rejected silently. Diff
it against its vanilla twin.
