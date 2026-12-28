# Perk entry points: which exist, for whom they work, how to ask them

Skyrim 1.5.97, 1.6.1170 and 1.7.104. From the disassembly (READ) unless a line says otherwise.
Perk records and trees: [perk-trees-avif.md](perk-trees-avif.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Does this entry point work for NPCs?

All entry-point effects go through one function, `BGSEntryPoint::HandleEntryPoint`. The table is a census of every call to it (109 calls on 1.5.97, 115 on 1.6.1170 and 1.7.104, the same classes on all three).

| Class | Entry points |
|---|---|
| **player only**: the engine passes the player as owner | 3, 5, 8, 9, 14, 16, 19, 20, 21, 22, 24, 25, 43, 46, 49, 59, 60, 61, 63, 65, 66, 72 to 77, 79 to 84, 86, 89, 90 |
| any actor | 0, 1, 2, 4, 6, 7, 10, 11, 12, 15, 17, 18, 23, 26 to 42, 47, 48, 50 to 58, 67 to 71, 78, 85, 87, 88, 91 |
| never evaluated at all | 13, 44, 45, 62, 64 |

Player only, by subject: 8 / 60 buy and sell price, 21 recover arrows, 22 skill use, 59 / 63 / 65 / 86 / 90 lockpicking, 66 / 73 / 89 alchemy, 72 ingredients learned, **75 can dual cast**, 76 tempering, 77 / 79 / 80 enchanting, 82 shout,
83 poison doses, 14 / 74 / 81 activation, 9 leveled list on death, 43 / 46 intimidate and bribe, 49 recharge.
Quest entries of perks do nothing for NPCs. Bow draw speed is no entry point; perks do it with an ability that raises an actor value.

## Ask the engine what a perk is worth

Call the function yourself with any actor as owner, and it works for that actor, also for "player only" entries. Value out divided by value in is the effect, whatever overhaul is installed.
Main thread, and the owner needs a middle-high process.

| Function | 1.5.97 | 1.6.1170 | 1.7.104 | Trust (1.6.1170) |
|---|---|---|---|---|
| `BGSEntryPoint::HandleEntryPoint` | 23073, 0x32ECE0 | 23526, 0x385F30 | 0x38CFF0 | SHIPPED (MFO) |

The function is C-variadic: `void(std::uint32_t entryPoint, RE::Actor* owner, ...)`. After the owner come **pointer arguments only** (8 bytes each), the condition
arguments first, then the value pointers (`float*`). It returns nothing you can use, and returns at once for an entry point >= 0x5C or a null owner (READ).

**The number of condition arguments differs per entry point.** Take it from the engine's call; a wrong count reads garbage. After the owner come:

| Entry point | Arguments |
|---|---|
| 0, 28, 35 (`ModAttackDamage`), 37 | weapon, target, &value; for 37 the owner is the ATTACKER |
| 85 `ModArmorRating` | armor, &value (not asked for clothing) |
| 38 `ModSpellCost`, 68 summon limit, 75 `CanDualCastSpell` | spell, &value |
| 29 spell magnitude, 30 spell duration | spell, target, &value |
| 39 `ModPercentBlocked` | &value |
| 8, 60 prices | vendor reference, &value |
| 76 tempering | item, &value |

22 (skill use) cannot be asked for somebody else: the skill comes from `PlayerCharacter` +0xAF4, written just before the call.

Used in released records: 36 incoming damage, 8 buy price, 60 sell price.

## Method for a new game version

Find every rel32 call to the function, take the surrounding function from `.pdata`, and follow `ecx` (entry point) and `rdx` (owner) back; the player singleton is id 517014 (1.5.97) / 403521 (1.6.1170).
