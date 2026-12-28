# Potions, poisons and alchemy from native code

Where drinking a potion passes through, how other mods recognize a potion, weapon poison, and the traps of changing potion forms. Skyrim SE/AE; PROVEN on 1.6.1170 unless a line says otherwise.
Replacing the alchemy table's menu: [crafting-stations-and-menus.md](crafting-stations-and-menus.md). Alchemy perks: [perk-trees-avif.md](perk-trees-avif.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## One function sees every drink: `Actor::DrinkPotion`

`Actor::DrinkPotion(AlchemyItem*, ExtraDataList*)`, **vtable index 0x10F** (1.6.1170: SHIPPED in Harbinger, PROVEN in MAO). On VR the Actor vtable is shifted: do not hook there.
- It is reached from Papyrus `EquipItem` / `EquipItemEx` and from `ActorEquipManager::EquipObject` (1.5.97 id 37938, 1.6.1170 id 38894).
- A mod that removes the potion and applies the effect itself goes around it.
- NPCs have call sites of their own; see row 3b in [known-hooks.md](known-hooks.md).

## What automatic potion mods look for

From the source of iEquip and UAPNG (READ); for closed-source mods only assumed (CLAIMED).

- **By magic effect, not by name:** Restore Health 0x03EB15, Restore Magicka 0x03EB17, Restore Stamina 0x03EB16.
- Flags: `kMedicine` (1<<16) set, `kPoison` and `kFoodItem` clear. Keyword `VendorItemPotion` 0x08CDEC.
- "Drink when health is low" mods ask `GetItemCount` in a loop. **An item that still counts but does nothing is used again and again. An empty item must report 0.**
- One such mod uses only potions with exactly one effect.

## Weapon poison

- `ExtraPoison(potion, count)` on the worn weapon's extra list; `count` = hits left. Replacing it coats the weapon through the engine's own slot.
- After an unequip it stays on the inventory entry. A cleanup must walk all weapons, and remove only your own poison.
- A timer for the poison exists only while the game runs. Remove old coatings after a load instead of saving the timer.

## Changing potion forms at runtime

- A name or an effect written on the form is seen by every instance, and lasts for the whole game session, also after loading another save. On each load, write the forms you changed and reset the ones
  this save does not change.
- `AlchemyItem::IsPoison()` follows the FIRST effect's hostility. Writing a hostile effect into a potion moves its use from `DrinkPotion` to the vanilla poison dialog.
- **Never store the FormID of a potion brewed at a bench (0xFF...).** In the next session it is empty or belongs to another form.

## Counting and containers

`GetInventoryCounts` can return entries with count 0, and `AddObjectToContainer` can deadlock with your own container sink: [inventory-containers-and-vendors.md](inventory-containers-and-vendors.md).
