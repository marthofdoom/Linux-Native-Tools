# Enchantments on single items: attach, refresh, survive a load

How to put a working enchantment on ONE item (not on the base record), change it later, and have it work after a save is loaded.
Item identity, names and creating new instances: [instance-data-and-events.md](instance-data-and-events.md).
Everything here was seen in game on Skyrim 1.6.1170 (PROVEN) unless a line says otherwise.

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Recipe: change the enchantment of a worn item

1. Build the new enchantment and write it to the item's `ExtraDataList` (next section). **If the list already has an `ExtraEnchantment`, change that one;
   do not `Add` a second.**
2. **Run a real equip cycle:** `ActorEquipManager::UnequipObject`, then `EquipObject`, with the same item and the same extra list.
3. After a load, do step 2 again for every worn item with an instance enchantment (section "After a load").

```cpp
auto* em = RE::ActorEquipManager::GetSingleton();
// slot: the hand slot for one-handed weapons, nullptr for two-handed weapons and armor (see equip-from-code.md)
em->UnequipObject(actor, base, xList, 1, slot, false, false, false, true);   // last argument: apply now
em->EquipObject  (actor, base, xList, 1, slot, false, false, false, true);
```

Why it has to be the equip cycle:
- It is the only complete teardown. Unequip drops every old ability of the item, equip installs exactly one from the present extra data.
- It is idempotent: ten passes give the same result as one.
- Rebuilding the enchantment of a worn item does not reactivate its ability by itself.

While the cycle runs, the item is not worn for a moment. A scan that asks "is it worn?", or a cleanup that dispels effects of items that
are not worn, draws the wrong conclusion if it runs in between. Mark the item as "being cycled" for such code.
Slots, two-handed weapons, threads and furniture: [equip-from-code.md](equip-from-code.md).

### Dead end: the "blinkless" recipe

An older version of this page said: remove `ExtraEnchantment`, call `UpdateWeaponAbility` / `UpdateArmorAbility` as teardown, and rebuild
the enchantment in the next task, so that the item never leaves the hand. **Do not use it: the effect ends up active twice.**
- With the enchantment extra already gone, `Update*Ability` returns early. The old ability stays.
- Every rebuild makes a NEW created enchantment form (0xFF id), so the engine does not see the old ability as the same one.
- What the player sees: the same effect twice in Active Effects, once under the base item's name and once under the new name.

The mod that used it went back to the equip cycle, and the doubled effects were gone (July 2026).

## Recipe: attach a working enchantment

Putting a base `ENCH` record on the item through `ExtraEnchantment` shows the text on the item card and does nothing else.
The flow that works is the one behind SKSE's `WornObject.CreateEnchantment` (SKSE64 source, `PapyrusWornObject.cpp`):

1. Fill a `BSTArray<RE::Effect>`: `effectItem{magnitude, area, duration}`, `baseEffect` (the `EffectSetting*`), `cost`.
2. `RE::BGSCreatedObjectManager::GetSingleton()->AddWeaponEnchantment(effects)`, or `AddArmorEnchantment` for constant/self effects.
   The result is a created form with an 0xFF id; the engine stores it in the save.
3. For a weapon that should not use up charge, make it free:
   `ench->data.costOverride = 0;` and `ench->data.flags.set(RE::EnchantmentItem::EnchantmentFlag::kCostOverride);`
4. Put it on the item. **Look for an existing `ExtraEnchantment` first.** Changing the one that is there is always safe.
   Whether the engine's `ExtraDataList::Add` (1.6.1170: id 12315, 0x178AE0) checks for a second one of the same type is not confirmed (CLAIMED: it
   does not; then the old one stays first and stays the one that `GetByType` finds).

   ```cpp
   if (auto* x = xList->GetByType<RE::ExtraEnchantment>()) {
       x->enchantment = ench;
       x->charge = charge;
       x->removeOnUnequip = false;
   } else {
       xList->Add(new RE::ExtraEnchantment(ench, charge, false));   // only when there is none
   }
   ```
5. If the item is worn: the equip cycle above. Only if the worn item had NO enchantment before, and was really equipped in this session,
   `actor->UpdateWeaponAbility(base, xList, leftHand)` / `UpdateArmorAbility(base, xList)` is enough.

| Function | 1.5.97 id | 1.6.1170 id | Trust |
|---|---|---|---|
| `Actor::UpdateWeaponAbility` | 37803 | 38752 | PROVEN on 1.6.1170 |
| `AddWeaponEnchantment` / `AddArmorEnchantment` | | 36165 / 36166 | PROVEN on 1.6.1170 |
| the worker both share | | 36184 | PROVEN on 1.6.1170 |

Why step 3: the engine calculates a charge cost per hit from the magnitude, and the charge is a `uint16` (0xFFFF at most). With a big
magnitude the cost is higher than the charge: **the item card shows the enchantment, it never fires**, and its glow appears only after
sheathing and drawing again.

### Glow mods react to equip events only

`UpdateWeaponAbility` on a drawn weapon makes the effect work at once, but mods that draw the enchantment glow act on equip events: their glow appears after
sheathing and drawing again. That timing is theirs; the code that writes the enchantment cannot change it.

### The base item must have no enchantment of its own

If the base record has `formEnchanting` and the instance has `ExtraEnchantment`, the engine applies both.

## Charge and gold value: no 0xFFFF as a "free" marker

The engine prices a weapon enchantment at about `fEnchantmentPointsMult x MaxCharge`. A charge of 0xFFFF therefore adds roughly
0.6 x 65535 to the price: more than 20,000 gold for a dagger.
To add a chosen amount of gold, divide it by the game setting that the engine multiplies with (read the setting at runtime), and set `kCostOverride` in both cases:
- Weapon with cost 0 per hit: the charge is never spent. **charge** = price / `fEnchantmentPointsMult` (at most 0xFFFF), `costOverride` = 0.
- Constant-effect armor: **costOverride** = price / `fEnchantmentEffectPointsMult`.

General rule: no sentinel values in fields that pricing or counting code reads.

## After a load: instance enchantments are there but dead

All data comes back from the save: the created enchantment, its cost override, the charge, even the actor's item-charge actor values (all
logged). The enchantment still does nothing until the item is equipped again, because the engine rebuilds enchantment delivery
from the item's BASE form only (`formEnchanting`) and never reads the instance's `ExtraEnchantment`.
Items made at the vanilla table are not affected: the table makes an enchanted base form.

- `UpdateWeaponAbility` / `UpdateArmorAbility` do not revive it (called four times over 8 s, still dead).
- **Start from the Loading Menu's close event** (`MenuOpenCloseEvent`), not from `kPostLoadGame`. A timer that starts at
  `kPostLoadGame` can fire while the loading screen is still up, and the engine then undoes the work.
- Leave time for the fade: a pass 1.5 s after the close was swallowed once. Two passes, 5 s and 12 s after the close, held.
- Have a fallback (15 s) for loads that never show a loading menu.
- Give each load a generation number. With a single "pending" flag, the fallback timer of an earlier load uses up the work of the next one.

### Conditions (CTDA) on a created enchantment are lost

Conditions on the effect entries of a created `ENCH` are not written to the save. After a reload the enchantment works without them (seen
in the log on two reloads). Build the enchantment again, or put the conditions back, on every load.

## Weapon enchantments hit allies and the wielder: gate them with conditions

The friendly-fire setting, and combat mods such as Precision, stop only the PHYSICAL hit. The weapon's magic effect lands on whatever the
blade touches: allies, the player, even the wielder. This holds for every enchanted NPC weapon, vanilla or modded, with area 0 too.
The Hostile and Detrimental flags of the MGEF do not prevent it.

Fix: conditions on the created enchantment's OWN effect entries, after `AddWeaponEnchantment` has returned
(`ench->effects[i]->conditions.head`; not on your local effect array, which is destroyed):

| Condition | Function id | Meaning |
|---|---|---|
| `Subject.GetIsID(Player 0x7) == 0` | 72 | never the player |
| `Subject.GetPlayerTeammate == 0` | 453 | never a follower, and so not the wielder either |

- `CONDITIONITEMOBJECT::kSelf` is the Creation Kit's "Subject": the actor that is HIT. `kTarget` is not the victim.
- `new RE::TESConditionItem()` is right: the class uses the game's heap.
- Make it idempotent. The engine can hand back a shared form (next section): a `conditions.head` that is not null means "already gated".
- Not covered: guards, quest allies, summons.
- Never put this gate on armor effects; they act on the wearer.

## Two items can share one created enchantment

The engine gives identical effect lists the SAME 0xFF form.
- Code that removes "duplicates" by enchantment form must first calculate how many are allowed (worn copies x occurrences of the MGEF),
  or it removes a legitimate second one.
- Never change a created form in a way that is not idempotent.

## Dead end: `area` on a weapon enchantment

The `area` of a contact weapon enchantment does nothing (log). For an area effect, take `TESHitEvent` and cast on the neighbors.

## Tempering enchanted items: Arcane Blacksmith is hard-coded

The engine allows tempering of enchanted items by checking for the perk `Skyrim.esm` 0x05218E by FormID. No entry point and no condition
opens it. Granting that perk is the only lever that data has.

## Copying effects: which conditions come along

- Conditions of the MGEF record itself are evaluated wherever the effect is used, also in created enchantments. Copy the effect and its
  gating comes for free.
- Conditions on an `ENCH` effect ENTRY do not come along. Created effects are bare until you write conditions.
- Script-archetype MGEFs work normally in created enchantments. Requiem, for example, has vanilla effects rebuilt as Script archetype under the vanilla id
  (slow, 0x0B72A0), so the archetype is no test for "can this be copied".
- A staff is `ENCH.EnchantType == StaffEnchantment` with a concentration or aimed cast.

Choosing effects by record, and why effects with the same name are not the same effect: [magic-effect-records.md](magic-effect-records.md).
The hum that enchanted gear makes when many items are equipped at once: [sound-engine.md](sound-engine.md).
