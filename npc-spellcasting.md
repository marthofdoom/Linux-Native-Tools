# How the combat AI casts spells, and why an NPC does not cast yours

The way a spell takes through Skyrim's combat AI: admission, choice, decision, casting. For each step: what it asks, where to change the answer, and
which spells cannot get through at all. Casting without the AI: [casting-from-code.md](casting-from-code.md).
Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104. Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words).

## My NPC never casts the spell: check in this order

1. Is he in combat with an ACTIVE controller? Out of combat none of this exists.
2. Does he KNOW the spell? Equipping is not enough.
3. Is each effect's minimum skill at or below his current skill?
4. Is his permanent magicka at least the spell's cost?
5. Does the spell have a row in the [classifier table](#spells-the-ai-cannot-represent)? A heal for OTHERS has none.
6. Was the item list rebuilt after you changed something? ([dirty](npc-equipment-choice.md#the-inventory-is-rebuilt-only-when-it-is-dirty))
7. Does his combat style have a magic multiplier of 0?
8. Does the caster's `CheckStartCast` say yes?

**The rule behind the list:** admission -> choice -> decision -> casting. If admission drops the spell, no later hook is ever called. It is not wrong, it is
unreachable. A hook that never runs looks exactly like a hook that does not work, so count the calls first.

## Admission: which spells become an item

Trust: READ on three builds; the skill gate is PROVEN (three followers got a too difficult spell once the gate was answered).

The list belongs to the CombatController: `CombatInventory::Init` (AE 44857) builds it, `Rebuild` (AE 44879) updates it.
Sources: carried items, the actor's known spells (`Actor::VisitSpells`, AE 38781, SE 37827: added spells, base record, race), base shouts, the fists.

The factory (AE 44882 0x811CC0) tests a spell in this order:

1. Spell type 0 (spell) or 5.
2. The race allows the equip slot (AE 0x810340).
3. **Skill:** for every effect with a skill, the actor's CURRENT value must reach `EffectSetting::minimumSkill`. `CombatMagicItemSkillChecker` slot 1: AE 0x81DE80,
   SE 0x781B20, 1.7 0x833370. The level of the spell tome plays no part.
4. **Row:** the classifier must find a row with a creator (next section).
5. **Magicka:** no item if the cost is above the PERMANENT magicka (base + permanent modifier; a temporary fortify does not count). AE 44898 0x8132A0,
   SE 43665 0x778E80, 1.7 0x828180. Spell types 0, 3 and 5 only. The permanent modifier of magicka is at Actor +0x23C (AE, 1.7), +0x234 (SE).

An either-hand spell becomes two items, one per hand (AE 0x811AC0). A both-hands spell becomes ONE item.

## Spells the AI cannot represent

Trust: READ on AE. Table: 23 rows of 0x30 bytes, AE 382289 0x20163B0, SE 0x1DF2B00, 1.7 0x20B98D0.

`CombatMagicItemData` (vtable AE 211955, SE 265000) looks at every effect. Slot 1 (AE 45321 0x81D830, SE 0x7811F0, 1.7 0x832D20) builds a key:

```
key = (archetype << 16) | ((primary actor value & 0xFF) << 8) | (hostile << 1) | (the SPELL's delivery is Self)
```

(Effect record: archetype +0xC0, primary value +0xC4, flags +0x68 with bit 0 = hostile. The value counts only when bit 1 of the archetype's flag table at AE 0x1FD3028 is set, else it is 0xFF. "Self" is the
delivery of the SPELL, not of the effect. The key is looked up in a hash map, AE 405245 0x31AB790, built by AE 45326 0x81DC90.)

| archetype, value | self | hostile | item |
|---|---|---|---|
| ValueModifier, Health | no | yes | Offensive |
| ValueModifier, Health or Magicka | yes | no | Restore |
| ValueModifier, Stamina | yes | no | row without a creator: no item |
| ValueModifier, Magicka or Stamina | no | yes | row without a creator: no item. That is why NPCs never cast pure magicka damage |
| **ValueModifier, Health** | **no** | **no** | **no row at all** |
| Summon | yes or no | no | Summon |

- **The combat AI cannot heal somebody else.** Its data has no place for such a spell. No tuning, no hook on the caster, no target change helps.
- Archetypes 4 Absorb, 5 DualValueModifier, 32 AccumulateMagnitude and 34 PeakValueModifier use the ValueModifier rows too. A copy of the table that knows only
  ValueModifier misses flesh spells, wards, frost and shock.
- A spell with several effects takes the row of the best scoring effect that has a creator (keep-best: AE 45325 0x81DBA0, SE 43934 0x7815A0, 1.7 0x833090).
- Row +0x10 points to the game setting with the minimum cast time: Script and Restore 1.0 (`fCombatMagicDefaultMinCastTime`), Ward 1.5, Paralyze 2, Offensive 3, Cloak 5, Light and TargetEffect 10,
  Summon, Invisibility, Armor and Reanimate 15 s.
- `CombatMagicItemData`: +0x10 spell, +0x18 controller, +0x30 kept effect, +0x38 kept score, +0x40 kept row, +0x4C self, +0x4D concentration.

To make an NPC use such a spell, change the key in slot 1, or lend him a spell that has a row. Then also answer the target
([below](#decision-start-aim-stop)): the engine aims every spell that is not Self at the FOE.

## Spell shapes and what an NPC does with them

Trust: records READ from Skyrim.esm; "works" from an engine-wide count in two sessions (PROVEN).

| shape | how to recognize it | what happens |
|---|---|---|
| rune | delivery Target Location, projectile type Lobber | plays the cast, places nothing. Only the player has a point to aim at |
| summon | archetype SummonCreature; Target Location, no projectile | works, the engine places it |
| reanimate | archetype Reanimate | works, the caster finds its own corpse |
| wall | concentration, Aimed, impact data with a hazard (BGSImpactData +0x80). NOT Target Location | cast at the target like Flames |
| ward | AccumulateMagnitude, actor value 63, concentration, Self | works |
| cloak | archetype Cloak, not flagged hostile | works |
| storm around the caster | Self, archetype SpawnHazard; the harm is only in the hazard's spell (BGSHazard +0x18) | no row |
| hostile area on Self (Fire Storm, Mass Paralysis) | Self, hostile, area > 0 | no row |
| master spell | `SpellItem::IsTwoHanded()` (slot 0x67); charge time from slot 0x64, the record value can be 0 | cast with ONE hand, see [both-hands spells](#both-hands-spells-and-dual-casting) |

Vanilla Target Location spells are only summons, runes and one quest ritual. "Charged" or "dual cast only" spells of mods cannot be recognized from the record.

### How often each caster runs

Trust: PROVEN on AE (counters over all NPCs, several sessions).

`CheckStartCast` yes / asked: Offensive 115/293, Restore 29/518, Ward 13/219, Light 22/205, Summon 2/84, Reanimate 10/36, Cloak 4/35, Armor 25/39, Paralyze 2/10,
Script 10/10, Bound Item 1/1. Stagger was seen in another session. **Never seen on any actor: Invisibility, Disarm, TargetEffect.**
In an 8 minute session the engine built 120 Offensive, 5 Reanimate and 3 Restore casters. In two earlier sessions it built no Restore caster at all.
Five reviewed, correct hooks were once shipped on a caster that never ran. **Count before you hook a caster class.**

## Choice

How an item wins a hand (categories, score, slots): [npc-equipment-choice.md](npc-equipment-choice.md). Restore is category 1 and is asked first. Offensive spells
share category 0 with weapons.

## Decision: start, aim, stop

Trust: seats SHIPPED on AE and READ on SE, meaning READ, use PROVEN on AE.

A `CombatMagicCaster` is made for one cast. The magic context (AE constructor 0x89EAE0) calls slot 0x15 `CreateCaster` of whatever item is in the hand. "The Restore
caster never ran" means "no Restore item was ever in the hand".

| slot | function | question |
|---|---|---|
| 0x06 | `bool CheckStartCast(this, CombatController*)` | start now? |
| 0x07 | `CheckStopCast` | stop? |
| 0x0A | `GetMagicTarget` | at whom? |
| 0x0B | `NotifyStartCast` | |
| 0x0C | `NotifyStopCast` | |
| 0x0D | `SetupAimController` | aim point |

- **Answering `CheckStartCast` lets the NPC cast by himself:** he moves, aims, animates and pays. This is better than any way to push a cast in from outside.
- **`GetMagicTarget` has a hidden argument.** The real shape is `Out* (this rcx, Out* out rdx, CombatController* r8)`, `Out = {u32 handle +0; Actor* +8}`, returns `out`.
  A hook written from the CommonLibSSE-NG 3.7.0 declaration corrupts the caller and crashes at the first cast.
  See [commonlibsse-ng-traps.md](commonlibsse-ng-traps.md#6-a-declared-virtual-function-is-not-the-abi-the-hidden-return-slot).
- The shared body (AE 0x81E020, SE 0x781CB0, 1.7 0x833510) answers: Self -> the caster, else the controller's TARGET, the foe.
- Only Reanimate has its own (AE 0x8222C0, SE 0x785F60, 1.7 0x8377B0). Every other caster uses the shared body, Armor too. `CombatMagicCasterArmor` is a real engine class on
  every build. Only CommonLib has no C++ class for it. (An older note called it "a symbol without a class".)
- A healing potion runs through the Restore caster. If you refuse in `CheckStartCast`, test that the item's form is a spell.
- `CastSpellImmediate` asks neither CheckStartCast nor CheckCast. A "no" there never stops a direct cast.
- In the hook compare the object's vtable with the ones you recorded. If it is another one, call the original.

### Restore: when an NPC heals himself

Trust: READ on AE. Starts below `fCombatRestoreHealthPercentMin` (0) to `Max` (0.5) of health, by the style value +0x24. Restrict time 15 s (`fCombatRestoreHealthRestrictTime`), stop threshold 0.25
(`fCombatRestoreStopCastThreshold`), minimum time for a concentration spell 2 s (`fCombatMagicConcentrationMinCastTime`). So a vanilla NPC heals below half health and mostly far lower. The Restore caster runs only when the controller has a heal target.

### Summon

Trust: READ on three builds. `CheckStartCast` (AE 0x8203B0, SE 0x784080, 1.7 0x8358A0) and the item's slot 0x0F both refuse while ANY active effect on the caster comes from the same spell
(test: AE 45344 0x81E400, SE 43953 0x782090, 1.7 0x8338F0). It is a yes or no, never a count, and it does not look at the summon limit. More:
[casting-from-code.md](casting-from-code.md#summons).

### Reanimate: the corpse is chosen twice

Trust: READ on three builds, not seen running. Slot 0x06 keeps or searches the corpse (handle at +0x28, search AE 0x822890, SE 0x7864E0, 1.7 0x837D80) and writes +0x28 and the aim
controller's +0x30. Slot 0x0D searches AGAIN and overwrites both. To name the corpse, write both places after both calls. The aim controller is at +0x20.

### Script spells wait for a timer

Trust: READ on three builds. An actor has ONE delay timer for all Script items. `CombatMagicCasterScript` slot 0x0C (AE 0x823080, SE 0x786C30, 1.7 0x838570) writes it when a cast STOPS:
{AI clock now, the effect's AI delay time} in the combat blackboard. Slot 0x0F of a Script item asks, in this order: not fleeing, timer over, target, can pay, not on the target
already, effect applies. It does not ask for threat, health or distance. (The effect's delay is at `item -> effect -> base effect`: +0x48, +0x10, +0x150.)

| | AE | SE | 1.7 |
|---|---|---|---|
| timer key | 0x31AB780 | 0x1DF2FD8 | 0x3254A60 |
| blackboard Set | 0x8356D0 | 0x789210 | 0x84A5B0 |
| AI clock (float, stops in menus) | 404125 0x319B05C | 517597 0x2F3A644 | 0x324430C |
| "target valid for this effect" | 45343 0x81E290 | 43952 0x781F00 | |

## Casting: the animation drives it

Trust: READ on AE.

Node -> `MagicCaster::CastSpell` (AE 34401 0x5BB720) -> `RequestCastImpl`. The last one does NOT start a cast. It sets the graph variable `bWantCastLeft`, `bWantCastRight` or
`bWantCastVoice` (`Actor::SetWantCast`, AE 37950) and returns. The animation then moves the state on. `currentSpell` must be set before, else nothing happens and the state stays 0.
The steps: 2 start charge, 3 ready, 4 start cast, 5 release, 6 sustained (from the code; the names in CommonLib do not match what a running game shows, where 1 is ready, 2 charging, 3 charged, 4 casting).
The AI waits for the graph variable `bMLh_Ready` / `bMRh_Ready` (AE 0x6B91E0), not for "weapon drawn".

### Both-hands spells and dual casting

Trust: PROVEN on AE for the one-handed cast (field log, 5 of 5 dual attempts ended "not dual"), READ for the roads on three builds.

- Today the AI casts a both-hands (master) spell with ONE hand: the left caster, with the one-hand animation. The effect works.
- The two-handed cast exists only on the dual road: a chance node (AE 0x89F7A0, `fCombatMagicDualCastChance` 0.33, only from the left hand's context) -> PrepareDualCast -> the actor's dual
  start AE 0x6C3E70. It needs: no busy caster, the same spell selected in both hands (AE actor +0x1C8 and +0x1D0), spell type "spell". The perk is asked for the PLAYER only. `ActorMagicCaster +0xF8` bit 0
  marks a dual cast. Spells with data flag bit 23 (no dual cast modifications) skip the dual flag of the process.
- `CastImmediateSpell<bool>` and `CastConcentrationSpell<bool>` are the dual versions of the cast nodes.

### Which caster blocks which

Trust: READ on SE and AE; the cut concentration spell is PROVEN.

`magicCasters[4]` = left hand, right hand, voice, instant (scripts, potions, `CastSpellImmediate`).

- `ActorMagicCaster::CheckCast` (slot 0x0A, AE 34145, SE 33364) is asked at the start, at the release and on EVERY tick of a concentration spell. A "no" on a tick calls `InterruptCast(true)`.
  So a filter there also cuts running streams, script casts and potions.
- A hand cannot start while the voice caster holds a spell. The voice cannot start while a hand casts. The instant caster blocks a hand only for Invisibility.
- **A weapon hit asks the weapon hand's CheckCast with the weapon's ENCHANTMENT.** A spell filter there removes enchantment damage without a sign. Let the form pass if it is the one
  `InventoryEntryData::GetEnchantment` (AE 16026, SE 15788) gives for that weapon, and the weapon is not a staff.

## What a cast costs, and will it work on this target

- The cost value (AE 34609 0x5C6670, SE 33817 0x556780, 1.7 0x5D51C0): spells, lesser powers and poisons pay magicka; enchantments pay the item charge of that hand; everything
  else is free (READ).
- NPCs pay far less than the player at the same skill: [combat-numbers.md](combat-numbers.md#what-a-spell-costs).
- Calm, Frenzy, Demoralize, Rally, Turn Undead, Reanimate: the magnitude IS the highest target level. Ask entry point 0x1D (caster, spell, target, &value) and compare with
  `Actor::GetLevel` (PROVEN for Turn Undead). Vanilla paralysis has no level limit.
- Then test the conditions on the spell's effect AND on the magic effect record, with subject = target. Lists with a random condition must not decide.
- One effect that passes does not mean the spell works: a second effect can be without a limit (Turn Lesser Undead has one).
- Immunity to stagger or paralysis cannot be read as a flag, only through conditions.
- Poisoned: an active effect whose spell answers `MagicItem::IsPoison()` (slot 0x61). The spell type does not help.
