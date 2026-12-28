# Prices, tempering and lockpicking: the engine's formulas

The numbers behind barter, the sharpening wheel and the lock minigame, so that your own code gets the same result. Skyrim 1.5.97 and 1.6.1170, from the disassembly (READ). All `f...` names are game settings; overhauls change them, so read them by name.
Perk entry points: [perk-entry-points.md](perk-entry-points.md). Vendor stock: [inventory-containers-and-vendors.md](inventory-containers-and-vendors.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Barter price

```
s    = clamp(Speech, 0, 100)
buy  = max(fBarterMax - (fBarterMax - fBarterMin) * s * 0.01, fBarterBuyMin)
sell = min(1 / buy, fBarterSellMax)
buy  = entry point 8  (owner, vendor actor, &buy)
sell = entry point 60 (owner, vendor actor, &sell)
buy  = max(fMinBuyMult, buy, 1.0);   sell = min(fMaxSellMult, sell, 1.0)
```

Unit price = base value x multiplier. The rounding is done in the barter menu's swf, not in native code.

## Tempering

```
raw   = max(1, ((skill - 15) * fSmithingConditionFactor + 1) * 0.01 * (fHealthDataValue6 - fHealthDataValue1) + fHealthDataValue1)
delta = raw - fHealthDataValue1
if delta > 0:  entry point 76 (owner, worn base item, &delta)
               target = round_half_up((max(delta, 0) + fHealthDataValue1) * 10) / 10
else:          target = raw
```

- `skill` is the Smithing value, not clamped: fortify effects count. (1.6.1170: the improve list is built in id 51360.)
- The recipe is the COBJ whose created object (`CNAM`) is the item itself and whose bench keyword (`BNAM`) is `CraftingSmithingSharpeningWheel` 0x088108 (weapons) or `CraftingSmithingArmorTable` 0x0ADB78 (armor). If there is none, the menu tries the weapon's
  `templateWeapon` (+0x208) or the armor's `templateArmor` (+0x220).
- Condition functions 659 and 660 (tempered item is enchanted / has a keyword) read the menu's own context and mean nothing outside it.
- To write the result: SKSE's `WornObject.SetItemHealthPercent` sets the absolute health (1.1 = Fine). Read it back before you take the materials.
- Tempering of ENCHANTED items hangs on one hard-coded perk: [enchantments-on-items.md](enchantments-on-items.md).

## Lockpicking

There is no hidden chance roll. `{lvl}` is the setting for the lock's level.

```
sweet   = fSweetSpot{lvl} * (fLockpickSkillSweetSpotBase + Mult*skill) * entry point 59 + brokenPicks * fLockpickBrokenPicksMult
partial = fPartialPick{lvl} * (fLockpickSkillPartialPickBase + Mult*skill)
life    = (fLockpickBreakSkillBase + fLockpickBreakSkillMult*skill) * fLockpickBreak{lvl}     seconds of binding one pick survives
center  = uniform in [sweet/2 - fPickMaxAngle, fPickMaxAngle - sweet/2];  start angle 0, or near the center with entry point 63
turn allowed at distance d: d <= sweet/2 -> fLockMaxAngle; within partial -> (1 - (d - sweet/2)/partial) * fLockMaxAngle; else 0
```

The lock turns at `fLockRotationSpeed` degrees a second and springs back twice as fast. While it binds, the pick loses 100/life a second. Entry point 65 not 0: picks never break. A negative life never breaks either.

| Function | 1.5.97 | 1.6.1170 | Trust (1.6.1170) |
|---|---|---|---|
| `void Unlock(TESObjectREFR*)`, main thread | 19821, 0x2A75B0 | 20226, 0x2FAF00 | SHIPPED (MFO) |
| lock menu | 51085, 0x897860 | 51964, 0x938170 | READ |
| pick damage | 51093, 0x8983E0 | 51975, 0x938D30 | READ |

`Unlock` clears the lock, marks the change and sends `TESLockChangedEvent`. An NPC who activates a locked door unlocks it without a skill check.

## Why a College vendor does not sell the high spell tomes

Each tier's leveled list has a chance-none of 100, overridden through `LVLG` by a global that starts at 100: `PC{Alteration,Conjuration,Destruction,Illusion,Restoration}{Adept,Expert,Master}`, 0x0F2584 to 0x0F2592. The quest `WISkillIncrease02` (0x0F2593) sets it to 0 at PLAYER skill 50 or 75.
The value is read when the chest is restocked, not when the menu opens. To open a tier, set its global to 0 and wait for a restock; the player's shop changes too.
