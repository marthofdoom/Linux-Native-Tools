# Vendors, services, mission boards, research, loot lists

> Valid for Starfield **1.16.244.0**. `0x...` is an RVA (image base 0x140000000), the number in brackets its Address Library id, eight hex digits without `0x` a form id in `Starfield.esm`. Trust: READ, unless a line says otherwise. Nothing here was run. Checked by a second, independent reading.
> Source: Starfield.esm record reading, with the official add-ons, their scripts (PEX) and voice archives.

## Vendor factions (`FACT`)

- `DATA` flag 0x4000 = vendor: 169 factions. 145 of them have a buy list.
- `VEND` = a FormList of **keywords**. `VENC` = the placed container reference that holds stock and credits.
- `VENV`, 12 bytes: start hour u16, end hour u16, radius u16, two unused bytes, then four flag bytes. CLAIMED (inferred) from comparing
  vendors: byte 8 = buys stolen goods; byte 9 = the list is an exclusion list ("everything but these").
- `VendorItemsMisc` 00022CE5 is that exclusion list: `VendorItemNoSale` 00022CE4 and `VendorItemKey` 00022CE3. 73 factions use it so.
- The no-sale keyword is carried by the 325 vendor-tagged keys, two books and one misc item.
- There is no price or discount field on factions, containers or locations.
- Services without a person: activator `TradeAuthorityVendorKiosk` 001150B3 with `VendorActivatorScript` opens the trade menu of a hidden vendor.

## Prices: vendor discounts in the vanilla data

- The Player record carries hidden perks on entry points 0x08 and 0x3C. Vendor discounts test the vendor: `TradeShips_VendorDiscount` 001BF531
  uses `GetInFaction` with 0.9.
- `Skill_Commerce` 002C5A8E: buy 0.95, 0.9, 0.85, 0.8; sell 1.1, 1.15, 1.2, 1.25.
- Selling: see [inventory-death-and-worn-gear.md](inventory-death-and-worn-gear.md) for the price function and `fVendorSellPriceMult`.

## Doctors, inns, bounty clearing

- Doctor quest `SQ_Doctors` 00189658. Faction 00189604 turns the service on, 001895E1 allows the generic lines. Only one generic voice has them:
  `GenericFemaleEvenToned`.
- Inn quest `SQ_Hoteliers` 0032AF5F: factions 0032AF8D and 0032AF96, same voice; door, bed and trigger are linked by keywords 0032AF90, 0032AFAF, 0032AFAD.
- Terminal `SQ_ClearBountyTerminal` 0017C030 clears bounties with no person near it. Fee: global 0004297B = 0.1. 43 are placed.

## Mission boards

- A board is an activator with `MissionBoardActivatorScript`: filter keyword, faction id, optional location override, optional access condition. On load
  it calls `MissionParentScript.ResetMissions` on quest `MB_Parent` 00015300; on use it calls `Game.ShowMissionBoardMenu(filter, factionId)`.
- `ResetMissions` sends one story event per mission type with the board's location, but only if the location changed or the override is set. Quests are picked by story manager branch 00015302.
- The "local" branch 002CB078 needs keyword `LocTypeMissionSource` on that location.
- Boards: general 001E2672, local 003514B4, supply 002DF8BF, Constellation 00137579, Ryujin 0013F737, Rangers 0014E95B, Stroud 001626A8, Crimson
  Fleet 001B39B9, UC 0033039C. **`MissionBoardConsoleBounty` 001DBCAC exists but is placed nowhere.**
- `MissionSupplyScript` multiplies the reward by the resource's actor value on the source location (the quest's `TargetLocation` alias), and the amount by
  `MissionSupplyAmountMult`. So a place's need is an actor value on its `LCTN`.

## Contractor groups at outposts

- Quest `SQ_Groups` 001A9565 holds 19 group activators: 13 companies, United Colonies, four hostile groups and one generic. Occupations are
  entries inside each; stock falls back to the occupation's default list.
- `SQ_GroupScript.SpawnGroupReference` makes the person, the vendor container (base 0036E4E3, linked by `VendorContainerKeyword01`) and its stock.
- Outpost lines are in `OE_Dialogue` 0010AC08. The quest is gated by any of the factions 0010AD9D (`SQ_Group_CommonDialogueFaction`), 0038C5F2, 00362602. All generic voices have them.

## Voice files

- Path: `sound/voice/<plugin>/<voice type>/<8 hex digits>.wem`. The number is the `TRDA` wem id of the response, not the INFO's form id.
- **In add-on plugins the top byte of that id is 00 in the file name**, whatever the plugin index is in the record. With this, 5,065 of 6,154
  responses match in `sfbgs050.esm`; without it, none. In `Starfield.esm`, 109,382 of 130,284 match as they are.

## Research projects (`RSPJ`, 82 records)

- `FVPA` = materials, 12 bytes each: form, amount u32, 4 bytes 0. `RQPK` = required perks, 12 bytes: form, rank u32, 4 bytes 0. `RNAM` = project
  before it. `KNAM` = category keyword. `BNAM` = bench keyword. `CNAM` = display object. `SNAM` = float 0 to 23, an order number (CLAIMED, inferred).
- State object: the manager is `[0x61E26A0]` (938525). At +0x18 it has a tree map from form id to the project's state.

| State offset | Meaning |
|---|---|
| +0x08 | byte: 2 = complete; 1 = started (CLAIMED, inferred) |
| +0x10, +0x18 | array begin, end: states of the projects it depends on |
| +0x40, +0x48 | array begin, end of materials, 16 bytes each: form pointer, delivered u32, needed u32 |
| +0x58 | float: share done |

- **Complete** 0x1801EE0 (98177) `(manager, state)`: completes the projects before it, then fills every material. Callers: the script native
  `ResearchProject.Complete()` 0x1F06F80 (114789) and the console command `CompleteResearch` 0xC7FB70 (67070).
- **Add material** 0x1800F20 (98168) `(state, player, reference or null, &{form, amount u32, 1 u32}, out used[], out left[])`. The other caller is at
  0x1502F17. Only its first half was read.
- `Game.IsResearchComplete` 0x200E610 (117423) tests the state byte for 2. Condition function 874 does the same job by name.

## Leveled lists (`LVLI`)

- `LVLO`, 12 bytes: level u16, 2 unused, form u32, count u16, chance-none u8, 1 unused. `CTDA` can follow each entry. `LVLD` = float chance none,
  `LVLG` = global for it, `LVLM` = maximum count.
- **Vanilla way to add to a list without overriding it:** quest script `DefaultAddItemToLeveledList` calls `LeveledItem.AddForm(form, level, count)` when
  the quest starts. 13 quests of the official add-ons do this.
- Bodies of hostile humans draw from `LL_LootTheme_*` (Spacer 003D092B, Crimson Fleet 003D0929, Ecliptic 003D092A) inside their outfit lists `LLI_*`.
- Boss chests: science 0017267E (list 00128C5D), industrial 0016886E (001F27F4), military 002C5450.

## Item value

- `MISC`, `BOOK` and `KEYM` store value u32 and weight f32 in an 8-byte `DATA`. All 325 vendor-tagged keys carry the no-sale keyword.
- Survey slates are 20 books, five planet tiers by four completion steps (25, 50, 75, 100 percent), 1,200 to 60,000. Three vendor factions buy only these (lists 001BF6B5,
  0018DDA0).

## Story state worth reading

- `ECS_EndState` 00273F96: 1 = the ECS Constant's people settled at Paradiso, 2 = they left with a grav drive and roam, 3 = destroyed.

## Dead ends

- No account, deposit or loan service exists. GalBank has guards, offices and ships; the Dream Home mortgage has a function, and GalBank has a
  debt-collection job, RAD05 002AD3D5, with voiced lines.
- `DialogueTrackersAllianceAgents` 00216D3C is recorded in four generic voices, but 12 of its 166 lines are gated by `GetIsID`, and its scenes use four agent aliases.
