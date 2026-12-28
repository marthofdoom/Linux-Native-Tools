# Perk trees: AVIF nodes, perk chains, and patching them

How a Skyrim skill tree is stored, how to add, move or remove perks without breaking it, and where a perk comes from that nobody bought. Skyrim SE records, PROVEN (16 generated trees played in game) unless a line says otherwise.
Writing records at all: [esp-without-xedit.md](esp-without-xedit.md). A patch that fits any load order: [load-order-agnostic-esp.md](load-order-agnostic-esp.md). What perks do: [perk-entry-points.md](perk-entry-points.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Traps

1. **One AVIF record holds the whole tree.** The last override wins and every other plugin's nodes disappear. Start a patch from the WINNING override, never from Skyrim.esm.
2. **The lines are only display and navigation.** What locks a perk is its own condition `HasPerk(...)`. If you remove a perk that another one requires, that other perk can never be bought. After each removal
   check again, until nothing changes.
3. **Never put the same PERK on two nodes.** Buying one marks both. So never graft a perk that only overrides a vanilla FormID already in the tree.
4. `CNAM` holds the child's `INAM` value, not its position in the list. INAMs have gaps in vanilla.
5. Two position systems, and both must be free of collisions: `HNAM`/`VNAM` place the star in the vanilla menu, `XNAM`/`YNAM` drive controller navigation and third-party tree displays. A check of the first system alone left 41 of 359 perks sharing a cell in the other.
6. Attach a new node to a real parent perk (see "Open" below).

## AVIF node layout

Per node, in this order:

| Subrecord | Type | Meaning |
|---|---|---|
| `PNAM` | FormID | the perk (first rank); 0 for the root |
| `FNAM` | u32 | 300 for the root, 1 for others |
| `XNAM`, `YNAM` | u32 | grid cell; Y grows outward |
| `HNAM`, `VNAM` | f32 | position in the constellation |
| `SNAM` | FormID | the AVIF itself |
| `CNAM` | u32, none or several | one per child: the child's `INAM` |
| `INAM` | u32 | this node's id |

- Root: `INAM` 0, `PNAM` 0. Its `XNAM`/`YNAM` hold no real cell (398, 40). Keep the bytes and leave the root out of layout calculations.
- A node may have several parents: it is a DAG, not a tree. Guard every walk against cycles.
- The menu shows nodes of one column with growing Y as a sequence. Put parallel choices at the same depth into different columns.
- Write unknown data back unchanged.
- Enchanting is AVIF 0x45D. At runtime walk the winning tree from `ActorValueInfo::perkTree` (1.6.1170: SHIPPED in MFO).

To make a layout look like vanilla: fit it into the bounds of the UNCHANGED tree, keep each branch on one side of the trunk, and vary the height by depth, sibling and branch.

## Ranked perks: two settings that the skills menu needs

Vanilla chains (Alchemist00 to 80, linked by `NNAM`), both seen in game:
1. **`numRanks` in PERK DATA is the length of the whole chain, on EVERY record in it** (Alchemist00: `00 00 05 01 00`). With 1, the menu treats each record as a perk of its own and offers a rank the player already has.
2. **Ranks 2 and higher need the condition `HasPerk(previous rank) == 1`** beside the skill condition. Without it the menu offers a held rank too.

A perk without ranks keeps numRanks 1.
An older note said "numRanks stays 1, as Requiem does it". The result above is newer and was seen in the vanilla skills menu. The old note may still hold for Requiem's own menus.

## PERK record

- Two kinds of `DATA`: 5 bytes = the header (byte 2 number of ranks, byte 3 playable, byte 4 hidden), 8 bytes = inside an entry point. **Read "playable" only from a DATA of length 5.**
- For the skills menu: playable 1, hidden 0. (An old manual of ours had it the other way around.)
- An entry: `PRKE {2,0,0}`, `DATA {entry point, function, conditions}`, `EPFT`, `EPFD`, `PRKF`. No extra `PRKF` at the end of the record.
- The perk's own conditions are the `CTDA` BEFORE the first `PRKE`; later ones belong to entries.

### Conditions used by perks

`CTDA` is 32 bytes, `<B3x f H2x i i i i i>`: operator, value, function, param1, param2, run on, reference, -1.

| Condition | Function | Operator | param1 |
|---|---|---|---|
| has a perk | 448 `HasPerk` | 0x00 (==), value 1 | perk FormID (offset 12) |
| base skill at least N | 277 `GetBaseActorValue` | 0x60 (>=), value N | actor value index: Enchanting 23, Alchemy 16 |

An older note gave 19 for Alchemy; that is wrong.

## Removing perks by what they do

Classify by entry points and conditions, never by name. For alchemy trees: `ModAlchemyEffectiveness`, `ModPotionsCreated`, `ModInitialIngredientEffectsLearned`, `PurifyAlchemyIngredients`, `ModPoisonDoseCount`. Scalers from other mods show
themselves by the condition `GetIsObjectType == Ingredient` (or Enchantment). When you follow `NNAM`, guard against cycles.

## The player has a perk that he never bought

If your override wins, is valid, and still changes nothing, the perk comes from somewhere else (PROVEN with a fresh character, after four wrong fixes):
1. **A start-game quest whose OnInit calls AddPerk.** Clearing the start-game-enabled bit in QUST `DNAM` was NOT enough; the quest still ran. Dropping the quest's `VMAD` in the override stopped it. Existing saves keep the perks.
2. **An ability whose MGEF applies a perk** (MGEF `DATA` +136). Remove the effect from the SPEL; the perk disappears from existing saves after a load.

Search the scripts inside the BSAs for `AddPerk` before you edit trees. If another patcher owns a skill's AVIF, do not empty that tree in your own patch.

## Open: new nodes attached straight to the root

- One project saw them drawn as detached and free, and rules it out.
- Two released patchers move orphaned perks to the root, and it worked there.

Use a real parent; take the root only when there is none.

## Tools

A generator that reads the winning AVIF, adds and removes nodes and writes a light patch exists (Python). A patch built this way contains other authors' records: share the generator, not the plugin.
Copying records between plugins: [record-layouts.md](record-layouts.md#copying-records-from-one-plugin-into-another).
