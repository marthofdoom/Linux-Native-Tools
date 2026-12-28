# Headless save inspection: dump an NPC's inventory from a .ess on Linux

Read a Skyrim SE savegame directly — no game, no GUI, no Windows — and answer
questions like *"is item X actually in follower Y's inventory, at what count,
and is it worn?"*. This removes the game's runtime (Papyrus/native getters) as
the only witness: you verify what the **save file itself** says.

Working reference: [tools/DumpNPCInventory.java](tools/DumpNPCInventory.java). Proven on a
large modded save against a custom follower (14-entry inventory) and the player (72
entries, full + light + mid-order plugins all resolving).

Also here: [cleaning a save without the window](#clean-a-save-without-the-resaver-window),
[outfit and race changes](#outfit--race-runtime-change-check--toolsdumpoutfitstatejava),
[plugin records](#plugin-side-espesm-record-queries--toolsesp_querypy).

## TL;DR — the working command

```bash
# one-time: fetch the save from the test machine (a space in the profile path breaks scp; use cat over ssh)
ssh <user>@<deck-host> "cat '<instance>/profiles/<profile>/saves/<name>.ess'" > local.ess

# dump: <save> <placed-actor RefID in hex> [-v]
java -cp <ReSaver folder>/ReSaver.jar tools/DumpNPCInventory.java local.ess 6E008AE9
```

Sample output (Inigo, placed ref `6E008AE9`):

```
INVENTORY: 14 changed entries (array offset 198)
  FormID    count  flags        plugin                       name/extras
  0001FD77  2      WORN         Skyrim.esm                    extras=[OutfitItem, Worn, OutfitItem]
  6E000803  1      WORN         Inigo.esp                     extras=[Worn]
  0000000F  50                  Skyrim.esm
  000139B1  0      WORN PHANTOM Skyrim.esm                   "Frost I Ebony Sword" ench=FF001BAD charge=333 ...
  6E0AA092  0      WORN PHANTOM Inigo.esp                     extras=[Worn]
  ...
```

- `count` is the **delta/override vs. the base record's container** — negative
  counts (base items removed) and zero counts are normal.
- `WORN` / `WORN-L` = the save carries an ExtraWorn/ExtraWornLeft marker.
- `PHANTOM` = count <= 0 **and** worn: the actor renders the item but the
  inventory holds zero of it.
- Source plugin is resolved through the save's own plugin table (handles
  `FE`-prefixed light plugins correctly — better than eyeballing `FormID>>24`).

## Setup

- A **JRE** (OpenJDK 21) is enough, no `javac`: it ships the
  `jdk.compiler` module, so the **single-file source launcher** works:
  `java Foo.java args` compiles + runs in memory. Everything here is therefore
  a *single* `.java` file; no jar building, no multi-file compilation.
- ReSaver (FallrimTools) comes as `ReSaver.jar`
  (+ `ReSaver-sources.jar` next to it — unzip it when you need to read the
  parser internals, but the two can be different versions). We run it **headless as a library**: `-cp ReSaver.jar`
  gives the source-launcher file access to `resaver.ess.*` (ESS, ChangeForm,
  RefID, VSVal, GeneralElement...). The Swing GUI is never touched.
- `GeneralElement`'s `read*` helpers are `public` but its constructor is
  `protected` — a one-line subclass (`class G extends GeneralElement {}`)
  unlocks the whole low-level reader toolkit.
- `ChangeFormInitialData` is package-private; its few fixed layouts are
  trivially replicated (see the header section of the tool).

## Why ReSaver's own parser can't do this (the ACHR EXTRADATA trap)

The obvious route —

```java
ESS ess = ESS.readESS(path, new ModelBuilder(new ProgressModel(1))).ESS;
ChangeFormACHR achr = (ChangeFormACHR) cf.getData(Optional.empty(), ess.getContext(), true);
achr.INVENTORY  // <-- null
```

— fails on real modded saves with `Failed to read ACHR <refid>`. Root cause:
in `ChangeFormACHR`'s constructor the **EXTRADATA block is read before the
INVENTORY array**, and ReSaver's per-type extra-data lengths
(`ChangeFormExtraDataData`) are wrong/missing for several types that occur in
practice. The parse either throws (unknown type → `INVENTORY` stays null) or —
worse — *silently desyncs* and reads garbage as the inventory count.

Concrete gaps found (one large modded save, SE 1.6.x):

1. **Wrapper types beyond 12.** Extra types `4, 8, 12` are "wrapper" entries
   carrying `type/4` sub-entries (ReSaver: `ExtraExtraData1..3`). The pattern
   continues: **16 → 4 subs, 24 → 6 subs**. ReSaver has `//case 16:` commented
   out and misdefines 24. (28 is *not* a wrapper — it really is
   ReferenceHandle, verified in the same data.)
2. **Type 35 (Rank) is 4 bytes** — RefID (3) + one rank byte. ReSaver reads
   only the RefID, leaving a stray byte that desyncs everything after it.
3. The top-level (actor-level) EXTRADATA contains further mis-lengthed types
   (e.g. ReSaver's type-135 "TEST" guess), so even with 1–2 fixed you cannot
   trust the stream position where EXTRADATA "ends".

## How the tool gets past it: parse what you need, scan-validate the start

The tool uses ReSaver only for what it's good at (LZ4 decompression, the
form-ID table, `RefID` resolution to FormID + plugin, VSVal decoding) and
parses the inventory itself:

1. **Replay the fixed header** exactly as `ChangeFormACHR` does: INITIAL
   (layout picked by change-flag bits: CREATED→5, PROMOTED/CELL_CHANGED→6,
   HAVOK_MOVE/MOVE→4, else 0), optional HAVOK, 8 unknown bytes, optional
   form-flags/base-object/scale.
2. **Do NOT walk EXTRADATA.** Instead, brute-force the inventory array start:
   try *every* offset after the header, and accept only offsets where a
   **strict full parse succeeds** — vsval count `N` (1..4096), then exactly
   `N` items of `[RefID(3)] [int32 count] [vsval M] [M extra entries]` with
   sane values (valid non-zero RefID, |count| bounded, every extra type
   either known or cleanly parsed). A wrong offset dies within an item or
   two; the real array parses end-to-end. If several offsets survive, the one
   with the most items wins (the others are tiny coincidences — on the Inigo
   save: the real hit `[198, 14 items]` vs. noise like `[233, 1]`).
3. **Extra-data reader with the fixes** from the previous section, falling
   back to ReSaver's `ChangeFormExtraDataData` for types we don't handle.
   Worn detection recurses into wrappers. TextDisplayData (153) yields custom
   display names ("Frost I Ebony Sword"), Enchantment (155) the enchantment
   FormID + charge.

This "strict-parse-as-validator" scan is the transferable trick: any time a
save structure sits *behind* a block ReSaver can't length, you can still
recover it if the structure itself is self-checking enough (counted arrays of
RefID-led records are).

### Verifying a finding (worked example)

Question: does Inigo (`6E008AE9`) really hold vanilla `Ancient Nord Helmet`
(`0001FD77`), or is the game's `GetWornArmor` reporting a ghost?

Save says: `0001FD77 count=2 WORN` with extras `[OutfitItem, Worn, OutfitItem]`
— present, two copies, one worn-as-outfit-item. Not a ghost. Meanwhile the same
dump shows what real phantoms look like: `000139B1` ("Frost I Ebony Sword",
enchanted, count **0**, worn) and three `Inigo.esp` count-0 worn entries.
That contrast is exactly what this tool exists to establish.

## Finding the RefID to ask about

- A placed actor from a mod: load-order-prefixed form ID of the ACHR record
  (e.g. Inigo's placed ref `xx008AE9` with `Inigo.esp` at index `6E` →
  `6E008AE9`). Get the index from the modlist's `plugins.txt` / MO2, or from
  an in-game console click at any earlier point.
- The player is always `14`.
- No ChangeForm for the ref = the reference was never modified — its inventory
  is exactly the plugin-defined default (that itself is a finding).

## Extending

- Other change-form types (NPC_, container REFRs...) follow the same recipe:
  replicate the fixed prefix from the matching `ChangeForm*` source, then
  scan-validate the counted array you care about.
- When you hit a new unknown extra type, do what cracked 16/24/35: hexdump the
  region (`cf.getBodyData()` is the decompressed little-endian body), find a
  *repeating* record you can anchor on (item cadence, a known string, the
  actor's own RefID embedded in UniqueId payloads), and diff two instances of
  the pattern to get the length. Then add a case to `readExtra`.
- ReSaver sources: `unzip ReSaver-sources.jar -d resaver-src`, read
  `resaver/ess/ChangeFormACHR.java` (read order), `ChangeFormExtraDataData.java`
  (the per-type table — treat lengths as *claims*, not facts),
  `RefID.java` (3-byte refid → FormID/plugin resolution), `VSVal.java`.

## Plugin-side (ESP/ESM) record queries — `tools/esp_query.py`

Saves only carry *changes*; the plugin stack carries the defaults. For
"where does this state actually come from" questions you need both halves.
`tools/esp_query.py` is a dependency-free python3 Bethesda-plugin reader
(TES4 header, nested GRUPs, zlib-compressed records, XXXX large subrecords,
master-list FormID resolution):

    python3 esp_query.py masters   <plugin>              # master list + index bytes
    python3 esp_query.py grouplist <plugin>              # top-level GRUP labels
    python3 esp_query.py find      <plugin> ARMO 0001FD77
    python3 esp_query.py byedid    <plugin> RACE KhajiitRace

FormID-bearing subrecords print resolved as `plugin:localid`. Verified against
vanilla `DraugrHelmet01`/`KhajiitRace`/`DA13AfflictedRace` (the one vanilla RACE
with an RNAM armor-race — a good parser sanity target because RNAM is rare).

Winning-override ("rule of one") questions: get the save's own plugin list
(`ess.getPluginInfo().getFullPlugins()/getLitePlugins()` — see
`DumpOutfitState.java` header for the recipe), resolve each name to a file via
the MO2 profile's `modlist.txt` (top line = highest priority) + `Game Root/Data`,
scan each plugin's relevant top-level GRUPs for records whose
(master-resolved origin, localid) matches the target, and take the *last* hit in
load order. A full scan of 1,656 plugins takes ~3 s. For the present load order
[lodebug](tools/lodebug/README.md) does this for you: `lodebug record` prints every
plugin that defines a record and the winner.

## Outfit / race runtime-change check — `tools/DumpOutfitState.java`

    java -cp ReSaver.jar DumpOutfitState.java save.ess <achr-refid> <npcbase-refid>

Prints the save's plugin index for the top bytes, the ACHR change flags, and the
base NPC_ ChangeForm flags decoded — `CHANGE_DEFAULT_OUTFIT` (bit 12) tells you
whether a runtime `SetOutfit` was ever serialized; `CHANGE_NPC_RACE` (bit 25)
whether the race changed. If neither is set, the actor's outfit/race are exactly
the winning plugin records.

Bonus: inventory `OutfitItem` extras (type 142) carry the *source outfit's*
FormID — on looted gear this fingerprints which NPC's outfit the item
originally spawned in (e.g. a draugr's).

## Clean a save without the ReSaver window

    java -Djava.awt.headless=true -Xmx4g -cp "ReSaver.jar:lib/*" tools/HeadlessClean.java in.ess out.ess

The method is PROVEN on real saves with ReSaver 6.0.467 (Skyrim SE/AE). The tool in this repository is a cleaned-up copy. It was run on a copy of a real save: the input
stayed unchanged, 186 instances were removed, and a second pass removed 0. The output was **not loaded in game**. That run was made before the tool got its checks of
the file names and the co-save.

- **Keep the `.skse` file beside the input**, under the same name. ReSaver copies it to the output's name. Without it the output has no co-save and SKSE mod data is
  lost, with no message from ReSaver (READ, ReSaver source). The tool warns.
- **Both names must end in `.ess`.** ReSaver builds the co-save's name by replacing that ending. With an output name without it, the co-save is written under the save's own
  name and the save then overwrites it: the same silent loss (READ, ReSaver source). The tool refuses.
- **Removing instances can break mods.** ReSaver says of its "Remove non-existent form instances", which the tool also does: "Cleaning them can cause some mods to stop
  working though." (READ, ReSaver source.)

[tools/HeadlessClean.java](tools/HeadlessClean.java) calls `ESS.readESS`, then on the Papyrus part
`removeUndefinedElements()`, `removeUnattachedInstances()` and `terminateUndefinedThreads()`, then `removeNonexistentCreated()` on the save, and writes with
`ESS.writeESS(ess, out, false)`. **Always write to a NEW file** and keep the old save.

The jar of 6.0.467 has no `getESS()` on the result of `readESS`, although the source jar shows it: they are different versions, so the tool takes the field by reflection.

File layout: an uncompressed header, then the body as an LZ4 block (`compressionType` = 2; 1 = zlib).
