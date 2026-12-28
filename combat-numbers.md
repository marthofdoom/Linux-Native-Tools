# Combat numbers: weapon damage, armor, spell cost, what a block costs

The formulas the engine uses, with ids and game setting names. Overhauls change the settings, so read them by name at runtime.
Builds: AE = 1.6.1170, SE = 1.5.97. Trust: READ on both, unless marked. The results were not compared with live hits.
Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words).

## Weapon damage

```
damage = ((record damage + ammo damage) x fDamageWeaponMult + tempering) x skill x attackMult + flat
skill  = fDamageSkillMin + (fDamageSkillMax - fDamageSkillMin) x skill value / 100      (player: the fDamagePCSkill pair)
flat   = MeleeDamage actor value for melee, UnarmedDamage for fists, 0 for bows and staves
```

The skill value is the current one, limited to 0..100.

| piece | AE id | SE id | note |
|---|---|---|---|
| core damage | 26410 | 25847, 25845 | `float(ActorValueOwner*, TESObjectWEAP*, TESAmmo*, float itemHealth, float attackMult, bool useEquippedAmmoIfPlayer)`, only reads |
| displayed damage | 40253, 40291 | 39179, 39215 | `PlayerCharacter::GetDamage`. Works with an NPC, but asks perks with the PLAYER as target |
| real hit | 44001 | 42832 | fills HitData: core, then entry points 0x1C (power attacks), 0x00, 0x23, 0x24, then armor |
| armor step | 44014 | 42842 | |
| damage per second for the AI | 26411 | 25848 | core x weapon speed x `fCombatDPSMeleeSpeedMult` or `fCombatDPSBowSpeedMult` |
| item health | 15990 | 15752 | |

## Armor

```
r = DamageResist x fArmorScalingFactor x 0.01 + GetArmorBaseFactorSum()      then entry point 0x25, then cap fMaxArmorRating x 0.01
damage x (1 - r)
```

`GetArmorBaseFactorSum` is Character slot 0xE7. It writes a cache on the actor (AE +0x274, SE +0x26C): main thread only.

## Magic

- Magnitude: AE 34048, SE 33273. Entry point 0x1D (caster, spell, target, &value), dual cast factor, level check.
- Resistance (AE 38737): multiplier (1 - p)(1 - s). p = PoisonResist for poison, else ResistMagic. s = the effect's own resist value. 0 if one of them is 100. Only the PLAYER has a
  cap, `fPlayerMaxResistance`.

## What a spell costs

AE 11321, SE 11213, then entry point 0x26. The skill curve is AE 26505 0x41AA40 and has two branches. The NPC numbers fit field logs to 1 % (PROVEN on AE).

```
player: cost x fMagicCasterPCSkillCostMult x (1 - (fMagicCasterPCSkillCostBase x skill) ^ fMagicPCSkillCostScale)
NPC:    the same with fMagicCasterSkillCostMult / fMagicCasterSkillCostBase / fMagicSkillCostScale
```

| skill | 0 | 50 | 100 |
|---|---|---|---|
| player pays (vanilla) | 1.0 | 0.741 | 0.594 |
| NPC pays (vanilla) | 0.5 | 0.25 | 0.146 |

NPC health per level: `iAVDhmsLevelUp` + `fNPCHealthLevelBonus` (vanilla 10 + 5). The player gets 10.

## What a blocked hit costs in stamina

AE 0x4184D0, one caller (0x6B86F9), for every actor with stamina above 0:

```
fStaminaBlockBase + fStaminaBlockDmgMult x (percentBlocked x physicalDamage) + fStaminaBlockStaggerMult x stagger      (exe: 10 / 0.25 / 5)
```

At stamina 0 the engine only stops charging. Nothing breaks an NPC's guard.

## HitData fields

| field | offset |
|---|---|
| total damage / physical damage | +0x50 / +0x54 |
| percent blocked / resisted physical damage | +0x5C / +0x60 |
| stagger | +0x68 |

`weapon` null = magic or fists. Flags: 0x1 blocked, 0x2 blocked with a weapon, 0x20 fatal, 0x800 sneak attack, 0x4000 bash, 0x10000 power attack.

## Setting objects

Value at +0x08, name pointer at +0x10. AE ids: fDamageWeaponMult 374110, fDamageSkillMin / Max 374113 / 374116, fDamagePCSkillMin / Max 374119 / 374122, fArmorScalingFactor 374515,
fMaxArmorRating 374509, fPlayerMaxResistance 375301.

Perk entry points: which ones the engine asks for NPCs, and how to call them yourself: [perk-entry-points.md](perk-entry-points.md).
Prices, tempering, lockpicking: [economy-and-crafting.md](economy-and-crafting.md).
