# Reading spells and magic effects from the records

Which fields of SPEL, MGEF, BOOK and HAZD say what a spell does, which spells a player can buy, and how to tell effects apart that share a name. Skyrim SE, record dumps of Skyrim.esm (READ; the MGEF offsets checked over all 950 records) unless a line says otherwise.
Building such records: [record-layouts.md](record-layouts.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Fields

| Record | Offset | Meaning |
|---|---|---|
| SPEL `SPIT` (36 bytes) | 0 / 4 / 8 / 12 / 16 / 20 | cost u32 / flags u32 (bit 0 = manual cost) / type / charge time f32 / cast type / delivery |
| `EFIT` | 0 / 4 / 8 | magnitude f32 / area u32 / duration u32 |
| MGEF `DATA` (152 bytes) | 0 | flags; bit 0 = hostile, 0x8000 = hidden in the UI |
| | 4 | base cost |
| | 8 | associated item: for a Cloak the SPEL it applies, else a summoned NPC_, a bound WEAP and so on |
| | 12 | skill |
| | 16 | resist actor value |
| | **40** | **minimum skill** (0 / 25 / 50 / 75 / 100) |
| | 64 | archetype (0 value modifier, 34 peak value modifier, 35 Cloak) |
| | 68 | actor value (24 Health, 25 Magicka, 26 Stamina, -1 none) |
| | 80 | cast type (0 constant, 1 fire and forget, 2 concentration) |
| | 84 | delivery (0 self, 1 touch, 2 aimed, 3 target actor, 4 target location) |
| | 88 | second actor value |
| | 112 | dual cast scale |
| | 136 | perk that the effect gives while it is active |
| BOOK `DATA` (16 bytes) | 4 | taught spell |
| HAZD `DATA` (40 bytes) | 24 | the spell that the hazard applies to actors inside |

An old manual of ours says the minimum skill is at +16. That is the resist value.

## Which spells can the player buy?

Spells taught by a book: 93 of the 821 books in Skyrim.esm have a taught spell, and these are exactly the spell tomes.

## Damage numbers that mislead

- **Wall spells have no marker** in SPEL or MGEF (archetype 0, associated item 0, delivery Aimed like Flames). Their magnitude is only the spray tip; the damage is in the hazard.
- `PerkDisintegrate*` riders have magnitude 200, duration 1 and base cost 0. Count only hostile Health effects with a base cost above 0.
- Conditions that make damage special: functions 560 HasKeyword, 69 GetIsRace, 71 GetInFaction, 448 HasPerk with `== 1`.
- Automatic cost over effects without a base cost gives cost 0 (Transmute went from 261 to 0). Do not switch non-damage spells to automatic cost.
- Resolve spells and effects over the WHOLE load order. Overhauls override vanilla spells with effects from their own plugins.

## The same name does not mean the same effect

PROVEN on three mod lists. Matching MGEFs by name and signature picks wrong ones:
- Perk riders share vanilla names. Thaumaturgy's `MAG_PerkSpellStrikeFireEffect` is called "Fire Damage", has the flag 0x8000 and an EMPTY description, and rides on the generic enchantments.
- A part of a composite effect has the plain name: `DLC2EnchFireDamageFFContact50`, the fire part of the Chaos enchantment, is "Fire Damage" (as is Skyrim.esm 0x04605A).

Reject a candidate when one of these holds:
1. it is hidden in the UI (0x8000), or known as a rider of another effect, or the main effect of another family;
2. it has conditions while the family's base effect has none (Chaos frost and shock parts: `GetRandomPercent <= 50`; Requiem's bonus shock against Dwemer);
3. its archetype or its primary actor value differs from the base effect's (Requiem's Silent Moons absorb is a value modifier, not Absorb Health).

**Units differ too.** The same effect can store a fraction (vanilla Fortify Shout, `ShoutRecoveryMult` 0.1 = 10 %) or a percent (Requiem's Muffle, 15 to 100 against vanilla's 0 to 1). Decide by the magnitudes that the list's own enchantments use, by majority, not by the actor value.

## Dead ends when deriving balance from records

Measured on vanilla and three lists:
- **Turning the base cost back into a magnitude** (cost is about base cost x magnitude^1.1) fails: small errors go in with about the 10th power. Base cost tells the direction only.
- **A perfect median (x1.00) can hide errors per tier**, because most samples are Novice spells. Check each tier.
- Procs that scripts cast, with a real-looking cost, cannot be told from player spells by their records.

## Requiem: zones and leveled lists say almost nothing about difficulty

One Requiem list of about 3,500 plugins (record census):
- Requiem changes 1 of 280 ECZN records. 4,449 of 4,520 LVLN have every entry at level 1, so a list draws evenly from all members and the zone's minimum level does nothing. About 2,126 of 2,191 NPCs have a fixed level.
- So logic that reads "difficulty" from zones or leveled lists does not work there. Use the NPC's own stats.
- Its respawn settings: `iHoursToRespawnCell` 720 (vanilla 240), `iHoursToRespawnCellCleared` 7200 (vanilla 720).
- An NPC's real stats take three steps: winning override, template inheritance (`TPLT` with the `ACBS` template flags), leveled list resolution. Health = `DNAM` base + `ACBS` health offset. Placed actors are ACHR, not REFR. Leave out corpses and mannequins.
