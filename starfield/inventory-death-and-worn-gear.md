# Inventory, death, worn gear, prices

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## Why a dead NPC's worn suit cannot be looted

Trust: READ, then PROVEN by a released mod that changes it.

The game never tests for "dead". It hides every **worn armor piece of any actor that is not the player**:

- `LootableCount` 0x1732350 (96190) returns the count minus one for a worn `ARMO`. Exceptions: the owner has
  `ShowWornItemsKeyword` (0012DFF1; only `Mannequin_FemaleTemplate` has it), or the reference is an armor rack (test
  0xF38600 (73733), called at 0x173245E).
- `IsItemShownInUI` 0x17321A0 (96189) has the same clause at 0x1732205.
- The container menu filters once more, in mode 1 (0x1EAE022). Quick loot has a visitor of its own (0xB614A1).

What a player does find on a body comes from a roll at death: 0x18DA660 (100459) calls 0x18DA910 (100460) with the game
setting `fEquippedArmorChanceToDrop` (0.1) and puts **one copy** into the inventory. The worn original stays invisible.

## Equip, unequip, remove: the working calls

Trust: PROVEN in game (item gone, visibly undressed) and SHIPPED (marth Loot Fix 1.0.0) for the three named functions.

| Function | RVA (id) | Call |
|---|---|---|
| **Equip** | 0x19A20C0 (101949) | `(mgr = *[0x61E2540], actor, &{object, instance}, slot = null, 0, 0, 1, 0, 0)`. 5th argument: 0 = do it now, 1 may hand the job to the AI process. A non-zero 6th argument marks the item "cannot be unequipped"; the engine passes the same flag as the 9th |
| **Unequip** | 0x19A2780 (101951) | `(mgr, actor, &{object, instance}, slot = null, 0, 0, 1, 0, null)`. 5th argument as above. The 6th is **another** flag: when set, unworn entries of the pair are changed afterwards (inferred: their "cannot be unequipped" mark is cleared) |
| **`Actor::RemoveItem`** | 0x19480B0 (101136), vtable +0x458 | `(actor, out handle, request*)` |
| base `RemoveItem` | 0xB66680 | unequips a whole worn stack by itself (READ) |

**Trap: Equip and Unequip are easy to swap.** The first reading had them the wrong way round; added clothes were never
worn. Test such a pair in game with one item before you build on it.

The remove request is 0x40 bytes. Zero all of it, then fill what you need:

| Offset | Field |
|---|---|
| +0x00 | object |
| +0x08 | instance data |
| +0x10 | extra data, read only when there is no item handle |
| +0x18 | item handle, -1 = none (**not** 0) |
| +0x1C | count |
| +0x20 | reason: 0 with no destination deletes; 3 and 0x2D drop into the world; 0x2A is quick loot (READ) |
| +0x28 | destination reference |
| +0x30 | drop position, null = none |
| +0x38 | drop rotation, null = none |

## Inventory layout

Trust: READ, PROVEN in use, and the offsets are SHIPPED (marth Loot Fix 1.0.0).

- Reference +0xA0: the inventory list. +0xA8: its lock. Take it with 0x22CC3D0 (123863), release with 0x2C45A0 (35983).
- List: u32 count +0x28, pointer to the entries +0x30, owner handle +0x38. One entry is 0x28 bytes.
- Entry: object +0x00, instance +0x08, number of stacks +0x10, pointer to the stacks +0x18 (16 bytes each, item count at +8), flags +0x20.
  `flags & 7` not 0 = worn.

| Need | Function (id) | Signature |
|---|---|---|
| make an item handle | 0x63CF10 (48483) | `(u32* out, u32 ownerHandle, u32 entryIndex)`, under the list's lock. `ownerHandle` is list +0x38 |
| resolve an item handle | 0xB84890 (63893) | `bool (registry, const u32* handle, out)`. `out` is three levels deep, see below |
| release an item handle | 0x63D720 (48490); registry pointer `[0x5E608C0]` (883301) | `(registry, const u32* handle)` |
| make an item | 0x63E4E0 (48502) | `void* (out, owner, form, extra, u32 count)`. `out` is one entry, 0x28 bytes |
| add an entry | 0x643360 (48566) | `(list, &item, 0, 1)` |
| destroy the stacks of the item you made | 0x6424E0 (48556) | `(&item + 0x10, 1)`, after adding it |
| tell the game that the inventory changed | 0xB5C350 (63520) | `(actor)`, after the unlock |
| worn count | 0xB6B750 (63619) | `u32 (ref, keyword, 0, 1, null)` |
| is it a quest item (READ, not in the release) | 0x63FAF0 (48520) | not recorded here |
| refresh the 3D | 0x35ABA0 (38129) | `(void** actor)`: the address of a variable that holds the actor |

- To resolve: `void* entry = null; void* inner = &entry; void* outer = &inner;` and pass `&outer`.
- **Adding an item** (as marth Loot Fix 1.0.0 does it): under the list's lock, make the item, add it, then destroy its stacks. Then give
  back the item's reference on its instance data (+0x08, if not null) and set the field to null: atomically take 1 from the
  u32 at instance +8, and when it was the last one call vtable slot 0 `(instance, 1)`. Unlock, then tell the game.

**Trap:** the engine's own outfit reset 0xB5F8F0 deletes and re-adds outfit items (extra data 0x86 marks them). It also
hits bodies that were killed before their 3D was first loaded. What a plugin did to such a body can be undone once.

## Why a head disappears when a helmet leaves a corpse

Trust: READ and PROVEN; addresses, mask offset and bits SHIPPED (marth Loot Fix 1.0.0).

A mask at `[[actor + 0x228] + 8] + 0x570` says which layers are drawn:

| Bit | Layer |
|---|---|
| 0x01 | suit |
| 0x02 | helmet |
| 0x04 | pack |
| 0x08 | body apparel, or the naked skin |
| 0x10 | head apparel |

- 0x18E5650 (100538; Actor vtable slot 0x134, +0x9A0) computes it. For a **dead** actor it returns the stored value (early
  out at 0x18E5680). So after you take the helmet the mask still says "helmet on, head hidden": a neck without a head.
- Fix: compute the right mask for the dead actor yourself, and apply it with 0x18E6770 (100540).
- The mask is saved with the actor's process data (written at 0x19ED082, read at 0x19EF2B5; READ).
- Skin: `Skin_Naked` ARMO 00000D64 with the keyword `ArmorTypeApparelOrNakedBody` 000E048C. `HumanRace` 0000347D,
  `ActorTypeHuman` 0025E194 (READ).
- Biped bits seen on `ARMO`: 3 clothes, 35 suit, 36 helmet, 37 pack (READ).
- **569 of 1,017 `ARMO` records are non-playable** (READ). Filter them, or the player gets broken items.

## Actor state, keywords, playable

Trust: READ. Dead and dying are PROVEN; offsets SHIPPED (marth Loot Fix 1.0.0).

- `IsDead` is vtable +0x868; call it as `IsDead(actor, true)`, which accepts life states 1, 2 and 5 (with `false` it accepts 7
  as well). Life state: `(u32[actor + 0xF8] >> 17) & 0xF`: 1 dying, 2 dead, 3 unconscious, 5 dead (second
  form). 7 = bleeding out is CLAIMED (inferred).
- Keyword test: an interface at actor +0x68, `ARMO` +0x230, `RACE` +0xA0. Its vtable +8 is `(iface, keyword, ctx**)`. The
  context comes back counted and must be released.
- Playable: vtable +0x130 of the form.
- **Trap (READ):** `SetOutfit` writes to the shared base record (`[base + 0x398]`). Changing one body's outfit changes every
  NPC of that base.

## Vendor prices: a perk cannot see the item

Trust: READ.

- The price function 0xD834A0 (69504) is `(sellerHandle, buyerHandle, value)`. It has no item argument.
- Perk entry points 0x3C (sell) and 0x08 (buy) run there. So a perk condition on the **item** (an item list, a keyword) can
  never be true.
- To change the price of one kind of item, hook the callers or change the record's value.
- `fVendorSellPriceMult` is 0.5 in the exe and 0.125 in `Starfield.esm`.

## Hit data

Target +0x48 (read at 0xB987F0) and aggressor +0x40 (0xB98890): READ. Damage +0x94: CLAIMED (inferred).
