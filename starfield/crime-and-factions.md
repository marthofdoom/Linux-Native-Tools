# Crime: who counts as a victim, who is a witness, how vanilla stages a fight

> Valid for Starfield **1.16.244.0**. `0x...` is an RVA, eight hex digits are a form id. Ids whose name has `SFBGS001` are in
> `ShatteredSpace.esm`, the others in `Starfield.esm`. Trust: READ (disassembly, compiled scripts, records). Nothing here was run.
> Function names are descriptions, not symbols. See [trust words](README.md#trust-words).

## What makes a crime against a person

- **Crime faction of an actor:** 0x1949090 (101150). An override in the reference's extra data wins, else the base record counts.
- **Does the faction ignore this crime?** 0xCC9190 (67981) `(faction, type)` tests the `FACT` flags at faction +0x68:

| Type | Flag | Meaning |
|---|---|---|
| 0 | 0x200 | steal (CLAIMED, from the flag's place) |
| 1 | 0x2000 | pickpocket (CLAIMED, same) |
| 2 | 0x400 | trespass (CLAIMED, same) |
| 3 | 0x100 | assault |
| 4 | 0x80 | murder |
| 5 | none | never ignored |
| 6 | 0x10000 | piracy |

- **Assault:** 0x19336D0 (101019) `(victim, attacker)`. It ends without a crime when the victim has no crime faction, when that faction
  ignores assault, or when the victim is already hostile (0x191F1F0). `Actor.SendAssaultAlarm` 0x1F219B0 calls it with the player as attacker.
- **Murder:** the death function 0x1906250 (100770) decides and keeps the answer as bit 0x4 at actor +0x208. 0x19316C0 (101016) raises the alarm.
  The bit is not set without a crime faction, when the faction ignores murder, or when the victim was ready to attack the killer:
  aggression 1 and an enemy, or aggression 2 and an enemy or neutral. Aggression 3 goes through a test of its own, 0x179A0B0.
- **Witness of a murder:** a person counts only if its own crime faction is the victim's, or if its shared crime list (`FACT` `CRGR`, faction
  +0x70) holds the victim's (0x1931FDE to 0x1932002).

## The player's crime switch

- `Game.SetPlayerReportCrime(bool)` 0x2014A80 writes bit 0x10 of the byte at player +0x112B.
- While it is clear, theft 0x192E980, pickpocketing 0x1930240, piracy 0x1930C50, murder 0x19316C0 and assault 0x19336D0 do nothing for the player.
- **It is global and is saved** (written in 0x1A46940, read in 0x1A48F50). Two vanilla quests use it for a battle in a city: `UC04` (off at stage
  400, on at 1000) and `MQ204` (off at 105, on at 610, 700 and 2000). A mod that uses it can collide with both.

## Crime factions

| Faction | Flags | Shared list |
|---|---|---|
| `CrimeFactionUC` 0005BD93, `CrimeFactionFreestar` 000638E5, `CrimeFactionNeon` 0026FDEA | 0x9041 | `FactionSharedCrimeList` 001EBAFC |
| `CrimeFactionVaruun` 002758C5 | 0x7BFC0 | none |
| `CrimeFactionCrimsonFleet` 00010B30 | 0x7BFC1 | none |

- The last two ignore every crime in the table above.
- `Faction.SetPlayerEnemy` 0x20493A0 sets flag 0x8 at faction +0x68 and a time at +0x110. `SetPlayerExpelled` 0x20493B0 sets 0x4.

## Companions

- `CompanionCrimeResponseScript`: a companion reacts to the player's assault or murder only if the victim's crime faction is in the companion's
  crime group (`IsFactionInCrimeGroup`), the victim lacks the keyword `COM_NotCivilian` 000F223F, and it is in none of the script's exempt factions.

## How vanilla stages a fight

- Ship fights near the player (two quests `SFBGS001_SE_Player_Attack...` of the add-on, local ids 03AB6F and 03AB70): at stage 10 both sides get `SetCrimeFaction(None)` and aggression 1. The
  side that the player shoots goes into `PPlayerEnemyFaction`. Stages 30 and 50 give the usual crime factions back.
- `BEScript` (boarding) can call `SendAssaultAlarm` on the whole crew.
- **A city turns hostile:** stage 2100 of the quest `SFBGS001MQ06` calls `SetEnemy(PlayerFaction)` on the city's crime faction `SFBGS001_CrimeFactionDazra`, but only
  if the global `SFBGS001_MQ_HouseVaruun_BurnItAll` is not 0.

## Which places and people a quest needs

- `LocTypeSENotAllowed` 002253D1 marks 134 of 6,412 locations. By its name: no space encounter here (CLAIMED).
- 367 locations are named by a quest alias field `ALFL`, over all official plugins.
- 766 of 8,427 base NPCs are essential.
