# Item instances: identity, names, and creating them

How to tell one iron sword from another, give it its own data, and keep that data through containers, trade and saves, without a hook.
Skyrim 1.6.1170, seen in game (PROVEN) unless a line says otherwise.

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

This page used to hold everything about native mods. The other subjects have pages of their own now; the
[table at the end](#old-section-numbers) says where each old section number went.

**First rule for all of this: let the engine do it.** Call the engine's own flow, the way SKSE's Papyrus natives do, instead of writing the state
that flow would produce. Before you change extra data, read the SKSE64 source (github.com/ianpatt/skse64) for the matching native and make the same
calls. Do not trust CommonLibSSE-NG's C++ re-implementations for state the engine reads (`SetName` below is an example).

## Which extra data makes an item unique

Three entries on the item's `ExtraDataList` (of the inventory entry, or of the world reference). The engine writes them into the save itself:

| Extra | Role |
|---|---|
| `ExtraUniqueID` (0x9F) | identity. **Unique only per base form**: key every map by `(baseFormID, uniqueID)` |
| `ExtraTextDisplayData` (0x99) | the item's own name |
| `ExtraEnchantment` (0x9B) | the item's own enchantment: [enchantments-on-items.md](enchantments-on-items.md) |

**One extra list can stand for several items.** A stack of identical weapons can share one `ExtraDataList` with `GetCount() > 1`; writing on it
changes all of them. Take one off the stack first, by dropping it and picking it up.

## The unique id changes or disappears

| What happens to the item | What happens to `uniqueID` |
|---|---|
| drop and pick up, equip and unequip | stays |
| moves to another container (chest, corpse, vendor) | the engine gives it a NEW id, counted per container from 1 |
| added in place to an UNWORN item, then save and load | **the id is gone** (seen in a save dump and in game) |
| worn item, save and load | written again by the equip at load |
| bought from a vendor | changed without any container event (CLAIMED: from one report without a log) |

An item can also come back from a save with its enchantment and name but with no `ExtraUniqueID` at all. Data keyed by the unique id therefore
needs a second way back, from the item's own enchantment. Run it after a load and when your menu opens.

### Follow an item into another container

Use a `TESContainerChangedEvent` sink. **Its `uniqueID` is the id in the NEW container.**
1. Cheap test first: do you have any record for this base form?
2. In a task, look in the new container for an extra list with your enchantment but no record, and among your records for one whose id is in neither
   container. Move the record to the new id. Prefer the event's id when it fits one side.
3. If several stranded records remain, take the one whose own effect is in the arriving item's enchantment (compare effect settings;
   allow for ranked variants of the same effect). Exactly one left: move it. None or several: log and skip.

Step 3 matters. With "ambiguous, so skip" alone, one old stranded record blocks every later transfer of that base form for ever.

### Give an item a unique id

- **Worn item:** it already has an extra list (it carries `kWorn` / `kWornLeft`). Add the id in place:
  `wornXList->Add(new RE::ExtraUniqueID(base, uid))`. Never drop a worn item for this: it gets unequipped, and an NPC may not put it on again.
- **Unworn item:** `RemoveItem(form, 1, kDropping, ...)`, then on the dropped reference `extraList.SetOwner(actor->GetActorBase())` and
  `extraList.Add(new RE::ExtraUniqueID(base, uid))`, then `actor->PickUpObject(ref, ...)`. This one survives the save.
- **`PickUpObject` can refuse without an error.** Check the result. If it failed, delete the world reference and add the item again, or it stays on the floor.

## Create an item with its own data directly in a container

Build a heap `ExtraDataList` with the engine's constructor, fill it, and hand it over:
`holder->AddObjectToContainer(base, xl, 1, nullptr)`. No placeholder reference is needed.

```cpp
RE::ExtraDataList* MakeEngineXList() {                     // 1.6.1170
    auto* mem = RE::MemoryManager::GetSingleton()->Allocate(0x20, 0, false);
    if (!mem) return nullptr;
    using ctor_t = RE::ExtraDataList* (*)(void*);
    static REL::Relocation<ctor_t> ctor{ RELOCATION_ID(11437, 11583) };
    return ctor(mem);
}
```

`new RE::ExtraDataList()` does not link: CommonLibSSE-NG declares the constructor and never defines it.

| Build | Constructor | Destructor body | Size | After the engine MERGED your list into an equal stack |
|---|---|---|---|---|
| 1.6.1170 | 11583, 0x151E90 | 11572, 0x1513D0 | 0x20 | the list is still yours: destroy and free it |
| 1.5.97 | 11437, 0x107690 | 11438, 0x1076D0 | 0x18 | the engine has FREED it, or, while `BarterMenu` is open, dropped it unfreed. Never touch it again |
| 1.7.104 | 11583, 0x157420 | 0x156960 | 0x20 | the list is still yours |

Trust: the 1.6.1170 row is SHIPPED (MFO), the others READ. The destructor does not free the memory; call `RE::free` after it.

**How to tell that it merged.** Compare pointers only. Free only if an existing list's count grew by exactly your amount; if unsure, leak it.
1. Before the add, note every extra list the target holds for this item, with its count.
2. After the add, look for your pointer in all entries. Found: the container owns it.
3. Not found, and a noted list now counts exactly your amount more: merged.
4. Anything else is unknown (another plugin's container event runs inside the add and may move the item on, list and all).

Never read through your own pointer here: on 1.5.97 it may be freed already.

Since 1.6.629 `BaseExtraList` has a virtual table, so set a list up with the engine's constructor only. A fresh list has no presence bits yet; `HasType` and `GetByType` are safe on it, and the engine allocates them at the first add.

**The container LINKS your pointer; it does not copy the list** (READ). `TESObjectREFR::AddObjectToContainer` (vtable slot 0x5A) ends in the inventory
worker (1.6.1170 id 16053, 0x226A20; 1.5.97 id 15815, 0x1D9E10; 1.7.104 0x22C310), which stores the caller's pointer in the entry (`+0x484`: `mov [node], rsi`).
From then on the entry owns it.
- Never pass a pointer INTO another object, such as `&ref->extraList`, and then delete that object.
- **Dead end:** "place a hidden reference, fill `ref->extraList`, pass it to `AddObjectToContainer`, delete the reference". It looked right and
  shipped once. The container then held a freed list; it moved with the item into the player's inventory and crashed later, on the next
  inventory walk or save, with the mod nowhere on the stack.
- What such a crash looks like: an access violation on a torn pointer such as 0x2 inside the game exe, or one in the allocator's free path (`freeOwnObject` in tbbmalloc).
- For a living actor `PlaceObjectAtMe`, fill `ref->extraList`, `PickUpObject` is fine: the pickup consumes the reference and moves its list.

## Rename an item: six traps

1. **Force it, do not "add if missing".** For every tempered item the engine makes a blank `ExtraTextDisplayData` to show "Fine ...". Code that only adds when none
   exists skips all tempered gear. As SKSE's `SetDisplayName(force = true)` does: reuse the entry, null `displayNameText` and `ownerQuest`, then `SetName`.
2. **`temperFactor` must equal the item's health.** CommonLib's `SetName` writes 1.0. On tempered gear the pickup message and other
   displays then fall back to the base name. Repair it with the engine's builder `xText->GetDisplayName(baseObj, health)` (1.5.97 id 12626, 1.6.1170 id 12768, PROVEN).
3. **No square brackets.** moreHUD, BTPS and similar mods cut a leading `[...]` as an icon tag. The rename looks failed.
4. **After trap 2's repair, `displayName` contains the temper suffix** ("Name (Fine)"). `customNameLength` is the length without it. Do all text work on
   `displayName.substr(0, customNameLength)`.
5. **Only a `kCustomName` entry is a real custom name.** The engine's blank one holds the decorated name; taken as custom, the next call adds a second suffix:
   "... (Fine) (Fine)". Test with `IsPlayerSet()`.
6. **`ExtraDataList::GetDisplayName` goes through `ExtraReferenceHandle` (0x1C)** to the original world reference if there is one, and can return its OLD name.

## World references

- **`PlaceObjectAtMe` makes a reference without an owner.** In an owned place, picking it up is theft, with a bounty if someone sees it. Before the pickup:
  `ref->extraList.SetOwner(player->GetActorBase())`. The same for references that `RemoveItem(kDropping)` made.
- **Do not mark loot as owned by the NPC who carries it:** looting the corpse becomes theft. Set an owner only when the item is for the player.
- **Replacing an item that lies in the world:** `data.location` is the EDITOR position; physics may have moved the object. Read
  `ref->Get3D()->world.translate`, disable and delete the old reference first (its collision pushes the new one away), then `SetPosition`.
- **`Actor::PickUpObject` (1.6.1170 RVA 0x678600) crashes for an NPC that is still loading** (READ, from a user's crash description). It reads through the actor's
  process without a check. Require `Is3DLoaded()` and `GetActorRuntimeData().currentProcess`. CommonLibSSE-NG has no `GetCurrentProcess()`.
- `PickUpObject` and `Activate` change the 3D and the cell: main thread only.

## Two checks before you write on an item

- **Skip quest items.** An extra list with `kAliasInstanceArray` is held by a quest alias; scripts compare the base form and break if you replace it.
- **Whose item is it?** A helper that scans THE PLAYER's worn items gives a wrong "no" for an NPC's item. One mod stripped the
  enchantment of every NPC item that way. Pass the owning actor through every layer, and name in the function's comment whose state it reads.

Biped slots: `BGSBipedObjectForm::HasPartOf(mask)` means ALL bits. Test each slot alone and combine the results.

## Debugging item data

Compare with an item the engine made: rename a weapon at the enchanting table and print its whole extra list next to yours. A renamed control item such as
`[pookie] X`, which shows as "X", settled trap 3 at once.

## Old section numbers

| Old section | Subject | Now |
|---|---|---|
| 1, 2, 10, 10b, 20, "Minting an ExtraUniqueID" | identity, names, ownership, creating instances | this page |
| 3, 9, 13, 29 | enchantments, load, conditions, friendly fire | [enchantments-on-items.md](enchantments-on-items.md) |
| 4, 14, 21 (AddTask note), 22, 26, "SKSE inter-plugin messaging" | events, form lookup, threads, logs, messages | [skse-plugin-basics.md](skse-plugin-basics.md) |
| 5, 11, 28 | message box, menus, crafting stations | [crafting-stations-and-menus.md](crafting-stations-and-menus.md) |
| 6, 17 | co-save | [cosave-and-loading.md](cosave-and-loading.md) |
| 7 | test protocol | [deploy-and-logs.md](deploy-and-logs.md) |
| 8 | build pipeline additions; unique ids and containers | [skse-plugin-basics.md](skse-plugin-basics.md); this page |
| 12, 16 | Mutagen and Synthesis | [mutagen-patching.md](mutagen-patching.md) |
| 15, 18 | vendors, walking inventories | [inventory-containers-and-vendors.md](inventory-containers-and-vendors.md) |
| 19, 28 (second half) | MCM Helper keys | [mcm-helper-config.md](mcm-helper-config.md) |
| 21 | who is a follower | [follower-detection.md](follower-detection.md) |
| 23 | `BGSDefaultObjectManager` | [equip-from-code.md](equip-from-code.md#the-default-object-manager-crashes-in-commonlib-370) |
| 25 | furniture | [furniture-and-alias-packages.md](furniture-and-alias-packages.md) |
| 27 | equip slots, inventory snapshots, poison | [equip-from-code.md](equip-from-code.md), [inventory-containers-and-vendors.md](inventory-containers-and-vendors.md) |
| "Name-matched MGEFs are not kin" | telling effects apart | [magic-effect-records.md](magic-effect-records.md) |

### Procedure: add or change a co-save record

Moved to [cosave-and-loading.md](cosave-and-loading.md#procedure-add-or-change-a-co-save-record).
