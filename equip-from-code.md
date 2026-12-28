# Equipping and unequipping from native code

What to pass to `ActorEquipManager`, on which thread, and what goes wrong. Skyrim SE/AE.
Enchantments that must be refreshed by an equip cycle: [enchantments-on-items.md](enchantments-on-items.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## The slot argument

| Item | Slot to pass | What happens otherwise |
|---|---|---|
| two-handed sword, two-handed axe, bow, crossbow | `nullptr` | with the right-hand slot the equip is only half done: the weapon FIRES but is invisible, is shown as not equipped, and that state goes into the save (PROVEN, 1.6.1170) |
| one-handed weapon | the hand it should be in | |
| armor, ammo | `nullptr` | |

A two-hander is worn as `kWorn`, never `kWornLeft`. Code that derives the slot from the worn flag therefore picks "right hand" for it.

Hand slot forms in Skyrim.esm: right 0x13F42, left 0x13F43, either hand 0x13F44, both hands 0x13F45, shield 0x141E8, voice 0x25BEE.
`LookupByID<RE::BGSEquipSlot>(0x13F42)` is the simplest way to get one. **Do not use `BGSDefaultObjectManager::GetObject<T>()` of
CommonLibSSE-NG 3.7.0**, see [below](#the-default-object-manager-crashes-in-commonlib-370).

## Threads and events

- **Main thread only** for every equip, every unequip and every transfer OUT of an actor (READ). Removing a worn item from an actor runs the whole
  unequip on the calling thread, for a dead actor too; it edits the worn data, the item counts and, for torches and quivers, the 3D
  directly. A container as the source is fine from a worker.
- `SKSE::GetTaskInterface()->AddTask` is not the main thread while the game runs: [skse-plugin-basics.md](skse-plugin-basics.md).
- `EquipObject` holds one global lock. It orders equips against equips and protects nobody who reads an inventory (READ).
- `TESEquipEvent` is sent synchronously. Follower AI and outfit mods react inside your call and may change the same inventory. Collect
  (object, extra list, key) first, then act, and find each record again before you touch it.

| Function | 1.5.97 | 1.6.1170 | 1.7.104 | Trust (1.6.1170) |
|---|---|---|---|---|
| `ActorEquipManager::EquipObject` | 37938, 0x637A80 | 38894, 0x6C9820 | 0x6DC310 | SHIPPED (Harbinger) |
| `ActorEquipManager::UnequipObject` | 37945 | 38901, 0x6CA010 | | SHIPPED (MFO, Harbinger) |
| `TESObjectREFR::RemoveItem` | 19263 | 19689, 0x2E1750 | 0x2E7CC0 | READ |
| `Actor::RemoveItem` | | 37797, 0x692800 | | READ |
| the unwear routine | 15828, 0x1E0020 | 16067, 0x22CA20 | 0x232330 | READ |

The other columns are READ: checked in the disassembly, no log from players.

## No equip cycle while the actor uses furniture

Skip the cycle when `actor->AsActorState()->GetSitSleepState() != RE::SIT_SLEEP_STATE::kNormal`. Sitting down, leaning and crouching are
synchronized transitions that want a stable animation graph. This is a precaution, not the fix of a proven fault: the furniture
eject that led to it had another cause, see [furniture-and-alias-packages.md](furniture-and-alias-packages.md).

## Weapon poison is extra data on the worn list

`ExtraPoison(potion, count)` on the worn weapon's extra list; `count` = hits left. After an unequip it stays on the inventory entry, so a
cleanup has to walk ALL weapons, not only the worn ones. Remove only your own poison. More: [alchemy-and-potions.md](alchemy-and-potions.md).

## An item that is worn but cannot be seen

Creature gear carries the record flag 0x4 (`GetFormFlags() & (1 << 2)`), for example DraugrHelmet01 0x01FD77 and the Dwarven Sphere crossbow. An NPC equips it without complaint: the helmet hides the head and draws nothing, the crossbow is invisible and still fires (PROVEN).
- Test for armor: `GetArmorAddon(race)`, then the same up the race's `armorParentRace` chain. No hit means that it draws on nobody of that race.
- Dead end: `DoReset3D` and `Update3DModel` do not bring the head back. Nothing is damaged; the item has no mesh for him.

## "Cannot be removed" is a mark on the item

READ on 1.6.1170. `forceEquip = true` writes the extra data `ExtraCannotWear` (0x3D) on the worn item's extra list.
- Every equip writes the mark new, so an equip with `forceEquip = false` clears an old one.
- **A plain unequip clears it too**, before it looks at its own force argument. "A plain unequip is refused on a forced item" is false.
- The only refusal: an equip without force, when the extra list that YOU pass carries the mark. Passing `nullptr` skips the test.

## An outfit change empties both hands first

READ on 1.5.97, 1.6.1170 and 1.7.104; seen when a conjured weapon vanished (PROVEN). The routine that applies an outfit (1.6.1170 id 418622, 0x3BD380; 1.5.97 id 24234, 0x364710; 1.7.104 0x3C4440) takes off the worn gear and both hands, then equips.
A hook on equip is asked too late: the weapon is already gone.

## The default object manager crashes in CommonLib 3.7.0

`BGSDefaultObjectManager::GetObject<T>()` and `IsObjectInitialized()` of 3.7.0 load the bytes of a flag array and use them as a pointer. `Actor::GetGoldAmount` goes through them. On 1.5.97 it fails every time: a register full of 0x01 bytes
(`0x0101010101010101`) is the sign. On 1.6.1170 it can appear to work, and crashed there too (PROVEN on both).

| | 1.5.97 | 1.6.1170 | 1.7.104 |
|---|---|---|---|
| entries | 364 | 366 | 372 |
| `objects[]` | +0x20 | +0x20 | +0x20 |
| init flags (`bool[]`) | +0xB80 | +0xB90 | +0xBC0 |

Entries were INSERTED, not appended. The same index means the same object only below 188 on all three builds (below 363 between 1.5.97 and 1.6.1170), so `objects[19]` and `objects[20]` (left and right hand) are safe to read directly.
Fixed in marthofdoom's CommonLib fork. Upstream corrected the pointer fault in July 2024, but alandtse's 7.2.0 still uses the 1.5.97 layout (364 entries, +0xB80) for 1.6.1170 (READ). A `#include <d3d11.h>` adds another trap: `wingdi.h` defines `GetObject` as a macro; write `#undef GetObject` after it.
