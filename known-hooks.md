# Known hook sites in Skyrim: where to hook for what

A catalog by purpose: the site, the signature, what can go wrong, which other mods sit there. Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104, GOG = 1.6.1179.
Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words). How to prove a site: [hook-site-verification.md](hook-site-verification.md).

## First: do you need a hook at all?

| you want | without a hook |
|---|---|
| react to equip, cast, death, container changes | event sinks: [skse-plugin-basics.md](skse-plugin-basics.md) |
| different leveled list counts or vendor gold | change the records in memory at kDataLoaded ([below](#leveled-lists-no-hook-at-all)) |
| an NPC does something | arrange what the engine asks for: [actor-ai-and-packages.md](actor-ai-and-packages.md) |

## Find the site

| purpose | site | kind |
|---|---|---|
| main thread, once per frame | PlayerCharacter slot 0xAD `Update(float)` | [vtable](#vtable-hooks) |
| change a weapon hit | call to the hit handler | [call site](#call-site-hooks-with-addresses-for-four-builds) |
| see or change a magic effect when it lands | call in the magic target code | [call site](#call-site-hooks-with-addresses-for-four-builds) |
| skill experience given by code | call in AddSkillExperience | [call site](#call-site-hooks-with-addresses-for-four-builds) |
| somebody drinks or eats | slot 0x10F `DrinkPotion` | [vtable](#vtable-hooks) |
| an NPC equips an item, last "no" | two calls of the equip worker | [npc-equipment-choice.md](npc-equipment-choice.md#equip-calls-one-worker-two-call-sites) |
| an NPC chooses an item | item slots 0x0F and 0x0C | [npc-equipment-choice.md](npc-equipment-choice.md) |
| an NPC starts a spell, picks its target | caster slots 0x06 and 0x0A | [npc-spellcasting.md](npc-spellcasting.md#decision-start-aim-stop) |
| forbid any cast, also scripts and potions | ActorMagicCaster slot 0x0A `CheckCast` | [npc-spellcasting.md](npc-spellcasting.md#which-caster-blocks-which) |
| who an NPC fights | the score call in the target selector | [combat-target-selection.md](combat-target-selection.md) |
| forbid that a fight starts or ends | StartCombat and StopCombat | [starting-and-ending-combat.md](starting-and-ending-combat.md) |
| forbid attack, block, flee, any combat action | tree node slots 0x02 and 0x03, always both | [combat-behavior-tree.md](combat-behavior-tree.md#block-a-node-the-one-safe-way) |
| which attack an NPC picks | the weight call | [npc-attacks-and-bows.md](npc-attacks-and-bows.md#how-the-ai-picks-an-attack-entry) |
| which package an NPC runs | Character slot 0x49 | [actor-ai-and-packages.md](actor-ai-and-packages.md#the-package-is-offered-but-he-does-not-take-it) |
| stop bystanders from staring at a fight | Character slot 0xDC | [actor-ai-and-packages.md](actor-ai-and-packages.md#bystanders-and-retreating-followers-stand-and-stare) |
| theft and crime | the start of the `Actor::*Alarm` functions | [crime-and-theft-alarms.md](crime-and-theft-alarms.md) |
| keyboard, mouse, gamepad | the call at +0x7B of the input poll | [imgui-overlay-and-input.md](imgui-overlay-and-input.md) |

All vtables and functions with ids: [addresses-by-version.md](addresses-by-version.md), [addresses-vtables.md](addresses-vtables.md),
[addresses-behavior-tree.md](addresses-behavior-tree.md).

## Rules for all hooks

- **Prefer a vtable slot.** Slot numbers were the same on SE, AE, GOG and 1.7 for every class used here. Offsets inside functions differ between SE and AE.
- **A slot number needs its class.** 0x0A is `GetMagicTarget` in `CombatMagicCaster` and `CheckCast` in `ActorMagicCaster`.
- **Player and NPC have different vtables.** A hook on Character never sees the player if `PlayerCharacter` overrides the slot (0xAD, 0x10F and others), and the other way round.
- Test the site when you install, and refuse if it is not what you expect. No fixed patches in the middle of a function: the recompile at 1.6.1130 moved such sites of a published armor mod, and it crashed.
- **Do not patch a call that others patch.** `write_call<5>` on the same site as SCAR or Valhalla Combat crashed ([example](npc-attacks-and-bows.md#do-not-patch-the-attack-call)). Vtable hooks chain.
- **Count the calls.** A site that exists may never run ([caster counts](npc-spellcasting.md#how-often-each-caster-runs)).
- VR shifts the Actor vtable: refuse to install when `REL::Module::IsVR()`.
- Allocate the trampoline once, before the first `write_call`.
- Read the declaration as a guess. For functions that return a class see
  [commonlibsse-ng-traps.md](commonlibsse-ng-traps.md#6-a-declared-virtual-function-is-not-the-abi-the-hidden-return-slot).

## Vtable hooks

| site | signature | notes | trust (1.6.1170) |
|---|---|---|---|
| `VTABLE_PlayerCharacter[0]` 0xAD | `void Update(Actor*, float)` | main thread, once per frame. Empty a locked queue here | SHIPPED |
| `VTABLE_Character[0]` 0xAD | the same | every NPC, on several worker threads at once | SHIPPED |
| `VTABLE_Character[0]` 0xE4 | `void UpdateCombat(Actor*)` | worker threads. See below | SHIPPED |
| `VTABLE_PlayerCharacter[0]` 0x10F | `bool DrinkPotion(Actor*, AlchemyItem*, ExtraDataList*)` | every drink of the player, also by auto-potion mods. Return true without calling the original: handled, and the item stays | PROVEN on AE |
| `VTABLE_Character[0]` 0x10F | the same | every NPC. Return false without the original: nothing drunk, nothing removed. The equip event was sent before | SHIPPED |
| `CombatMagicCaster*` 0x06 | `bool CheckStartCast(this, CombatController*)` | one vtable per spell kind | SHIPPED |
| `CombatMagicCaster*` 0x0A | returns through a hidden argument | crashes when written from the 3.7.0 declaration | SHIPPED |
| `CombatInventoryItem*` 0x0F | `bool CheckShouldEquip(this, CombatController*)` | also for weapons, shield, torch | SHIPPED |
| `VTABLE_Character[0]` 0xA3 | `PlayPickUpSound` | sound models: [sound-engine.md](sound-engine.md) | SHIPPED |

SHIPPED here means AE. SE is READ unless marked PROVEN, and all rows are READ on 1.7 and GOG. DrinkPotion in detail: [npc-equipment-choice.md](npc-equipment-choice.md#potions).

**UpdateCombat and combat targets (0xE4).** Writing `currentCombatTarget` plus the controller's target after the original, under the group's read lock, works (PROVEN), but the engine picks again at every call, so it must be written
again each time, and only when a target exists. Answering the score call is better: [combat-target-selection.md](combat-target-selection.md). `SmartNPCTargetSelector.dll` ("Aggro Management") hooks the same slot, steers every NPC by a hate table and can hook
detection (READ). Write only for actors you own, look for that DLL at start, and say so in the log. True Directional Movement, SCAR, Valhalla Combat and Precision only read the target.

## Call-site hooks, with addresses for four builds

Trust: PROVEN on AE (run in game), READ on SE, GOG and 1.7. The patched `E8` byte is at `function + offset`.

| hook | build | function id / RVA | offset of the call | callee id / RVA |
|---|---|---|---|---|
| weapon hit: HitData is ready, damage not yet applied | SE | 37673 / 0x628C20 | +0x3C0 | 37633 / 0x626400 |
| | AE | 38627 / 0x6BA870 | +0x4A8 | 38586 / 0x6B7BC0 |
| | GOG | 38627 / 0x6BCAA0 | +0x4A8 | 38586 / 0x6B9DF0 |
| | 1.7 | - / 0x6CD2F0 | +0x4A8 | - / 0x6CA640 |
| magic effect applied | SE | 33742 / 0x553750 | +0x1E8 | 33763 / 0x554700 |
| | AE | 34526 / 0x5C3250 | +0x20B | 34547 / 0x5C4580 |
| | GOG | 34526 / 0x5C56D0 | +0x20B | 34547 / 0x5C6A00 |
| | 1.7 | - / 0x5D1DA0 | +0x20B | - / 0x5D30D0 |
| skill experience given by code | SE | 39413 / 0x6A2540 | +0x25 | 40554 / 0x6E61D0 |
| | AE | 40488 / 0x736E20 | +0x25 | 41561 / 0x77AE60 |
| | GOG | 40488 / 0x739050 | +0x25 | 41561 / 0x77D090 |
| | 1.7 | 40488 / 0x7499E0 | +0x25 | - / 0x78DCB0 |

[MRO](https://github.com/marthofdoom/MRO) holds the rows (`native/VerifiedSites.h`) and a script that proves them (`tools/verify_sites.py`). The first two sites were published by
[Valhalla Combat](https://github.com/D7ry/valhallaCombat) and powerofthree's Papyrus Extender.

### Weapon hit

`void thunk(Actor* victim, HitData& hit)`. Change `hit.totalDamage`, THEN call the original. The engine's armor reduction is in the number already:
to use your own, multiply by (1 - yours) / (1 - engine's). Read `fMaxArmorRating` and `fArmorScalingFactor` at runtime. HitData fields: [combat-numbers.md](combat-numbers.md#hitdata-fields).

### Magic effect applied

`bool thunk(MagicTarget* self, MagicTarget::AddTargetData* data)`. Call the original FIRST, then do your work.

- `data->magnitude` (+0x3C) is the magnitude BEFORE resistance, with skill, perks and dual casting in it. Papyrus `OnHit` sees only the base value of the record.
- Victim: `self->MagicTargetIsActor()`, then cast `self->GetTargetStatsObject()`.
- Damage effects: test the archetype (ValueModifier, DualValueModifier). A resist flag alone is also on staggers, hazards and script effects. Overhauls let elements hurt different values
  (fire health, frost stamina, shock magicka), so do not test the value.
- Give back health with `AsActorValueOwner()->RestoreActorValue(kDamage, kHealth, amount)`.

### Skill experience

This call sees what mods give with `PlayerCharacter::AddSkillExperience`. Experience by use is multiplied earlier. On a list that sets the use multipliers to 0 it arrives here as 0.

## The shape of a call-site hook

```cpp
struct MyHook {
    static bool thunk(RE::MagicTarget* a_self, RE::MagicTarget::AddTargetData* a_data) {
        const bool ok = func(a_self, a_data);   // original first (or last, see above)
        // your work
        return ok;
    }
    static inline REL::Relocation<decltype(thunk)> func;
};

bool Install() {
    REL::Relocation<std::uintptr_t> site{ REL::ID(id), offset };          // from your checked table
    if (*reinterpret_cast<std::uint8_t*>(site.address()) != 0xE8) {
        logger::warn("site is not a call: hook refused");                 // never patch blindly
        return false;
    }
    MyHook::func = SKSE::GetTrampoline().write_call<5>(site.address(), MyHook::thunk);
    return true;
}
```

`E8` alone is a weak test. Check the callee too: [hook-site-verification.md](hook-site-verification.md#a-verified-address-table-generated-from-your-own-exe-checked-at-start).

**Tell Papyrus that the hook runs:** set a GlobalVariable to 1, so a script fallback stands down. The save overwrites it: set it again at kPostLoadGame and kNewGame
([saving-runtime-state.md](saving-runtime-state.md)).

## Leveled lists: no hook at all

Trust: PROVEN on AE. No address is used. Papyrus and powerofthree's extender cannot write the counts. Double all vendor gold at kDataLoaded:

```cpp
auto* lvli = RE::TESForm::LookupByID<RE::TESLevItem>(formID);
for (std::uint8_t i = 0; i < lvli->numEntries; ++i)
    lvli->entries[i].count = static_cast<std::uint16_t>((std::min)(lvli->entries[i].count * 2, 0xFFFF));
```

When you test: a merchant's stock is unchanged until his chest resets. Stay away from the cell for more than 72 game hours.

## Dead ends

| tried | why not |
|---|---|
| vtable addresses 0x1709EB8 / 0x170ADC0 for the magic casters, published elsewhere | not valid on 1.6.1170 |
| "do not hook the standard target selector" (older note here) | the score call in it is the best site there is: [combat-target-selection.md](combat-target-selection.md) |
| "slot 0x0F cannot be hooked on weapon items" | CommonLib has no class for them, but the vtables have ids |
| hooking the rescore function AE 0x811A10 | nothing calls it |
| `CastSpellImmediate` blocked through CheckCast or CheckStartCast | it asks neither |
