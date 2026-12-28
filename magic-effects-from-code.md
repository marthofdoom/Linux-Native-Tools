# Spells and effects on actors, from native code

Put a constant effect on another actor, make a two-handed spell castable with one hand, and get the armor rating without spells. Skyrim 1.6.1170, PROVEN unless a line says otherwise.
Making NPCs cast: [actor-ai-and-packages.md](actor-ai-and-packages.md). What the records say: [magic-effect-records.md](magic-effect-records.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## A constant effect on another actor works only as an ability

A constant-effect / self MGEF put on a follower with `CastSpellImmediate`, or through a created 0xFF spell, does nothing (checked with `getav`).
- `AddSpell` with an ability form (spell type 4) works; `RemoveSpell` ends it.
- If you rewrite ONE shared spell form for each target, the last writer wins for all of them. Use a pool of forms, one per target.
- Fixing an MGEF does not change effects that already run in a save. Remove the ability and add it again.

## Make a two-handed (master) spell castable with one hand

Change the spell's equip slot at runtime: `BGSEquipType::equipSlot` (+0x08 in that base class), or `SetEquipSlot`. "Two-handed" is `equipSlot->flags & 1`.

| Slot | FormID (Skyrim.esm) | Result |
|---|---|---|
| RightHand | 0x13F42 | one hand, never dual cast |
| LeftHand | 0x13F43 | |
| EitherHand | 0x13F44 | one hand; dual cast possible, but only with the school's dual-casting perk |
| BothHands | 0x13F45 | two hands |
| Shield | 0x141E8 | |
| Voice | 0x25BEE | |

The change is not saved. Repeat it at `kPostLoadGame` and `kNewGame`, and after a spell was learned (when `MagicMenu` or `Book Menu` closes). The SpellsLearned event is reported as a crash risk on AE (CLAIMED).

## Armor rating without wards and flesh spells

`GetActorValue(kDamageResist)` contains cast spells. **`GetPermanentActorValue` is the wrong tool**: it also drops constant abilities.
Do this: walk the active effects (`MagicTarget::GetActiveEffectList()`; in CharmedBaryon's CommonLibSSE-NG it is not on `Actor`) and subtract each effect for which all of these hold:
- the source spell has type `kSpell`,
- the archetype is ValueModifier, PeakValueModifier or DualValueModifier,
- the primary actor value is `kDamageResist`,
- it is not detrimental and not inactive.

Perks are not active effects, so they stay in. The cap and the scale are the game settings `fMaxArmorRating` and `fArmorScalingFactor`; overhauls change them, so read them at runtime.
