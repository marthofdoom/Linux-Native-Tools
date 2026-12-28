# Inventories, containers and vendor stock from native code

Reading, walking and changing what actors, chests and merchants hold. Skyrim 1.6.1170, seen in game (PROVEN) unless a line says otherwise.
Single items with their own data: [instance-data-and-events.md](instance-data-and-events.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Change a vendor's stock and refresh the open barter menu

1. Do the work at the **`BarterMenu` open** event, not at `DialogueMenu` open. The engine restocks from the leveled lists between the two, on top of
   what you did (seen in the log: 7 items converted at dialogue time, fresh ones on sale a moment later). Whether it restocks depends on the days since the
   vendor's last restock against the game setting `iDaysToRespawnVendor` (CLAIMED).
2. **Wait two frames** (`AddTask` inside `AddTask`). Changing the chest while the list is being built breaks the menu.
3. Change the stock, then send the engine's own inventory update, the one a purchase sends. **Send it for the reference the menu is bound to**,
   `BarterMenu::GetTargetRefHandle()`, usually the vendor ACTOR, and also for the vendor and the chest. An update for the chest alone is ignored.

| Function | 1.5.97 | 1.6.1170 | Trust |
|---|---|---|---|
| `SendInventoryUpdateMessage(TESObjectREFR*, const TESBoundObject*)` | 51911 | 52849 | PROVEN on 1.6.1170 |

CommonLibSSE-NG up to 3.7.0 has no name for it; newer versions have `RE::SendUIMessage::SendInventoryUpdateMessage(ref, nullptr)`.

- Restocking sends **no `TESContainerChangedEvent`**.
- Do not force the restock yourself by writing `vendorData.lastDayReset`; that puts the vendor's gold refresh out of step.

## Where a vendor's goods are

In three places. A sweep over the chest alone misses the third:
1. the chest reference `faction->vendorData.merchantContainer`,
2. what the leveled lists put into that chest when barter opens,
3. the vendor ACTOR's own inventory.

When the faction has no merchant chest, work on the inventory of the actor you are talking to.

**Never read an unopened merchant chest with native `GetInventory()`**: its inventory data can be unfilled, and the call dereferences null on any thread (PROVEN,
crashed twice). A non-null `GetContainer()` is not enough. Ask through Papyrus on the chest (`GetItemCount`), or wait until barter is open.
Skip teammates when you look for vendors: a follower can carry a stray vendor faction with a broken container.

## Which changes raise no container event

- Items from the base container (what a chest or NPC is born with).
- Restocking of vendors.
- Loot-window mods (QuickLoot, iEquip) take items without opening `ContainerMenu`; do not rely on that menu.
- `TESCellAttachDetachEvent` covers loose world references only, not container contents or what NPCs carry. Items shown on racks and in display cases
  (linked, persistent references) can also not come through it. To reach those, use a container-changed sink or handle the item when it is moved.

To reach all of it, sweep containers at cell attach. **Touch a container only if it already has `ExtraContainerChanges`, or if its base lists something you look for.**
Asking an untouched container for its inventory changes rolls its leveled loot early and makes the save larger.

The target handle of `ContainerMenu` is a raw `RefHandle`: resolve it with `LookupByHandle`.

## Walking an inventory

- `InventoryChanges::entryList` and each entry's `extraLists` are live linked lists without a lock. **Never change an inventory that you are walking.** Collect (object,
  extra list, key) first, act afterwards, and find each record again by its key. Hold actors by handle.
- Your own calls change it in ways you may not expect: an item added deep inside a helper is put at the head, and the walk visits the head twice (seen as double rewards).
- Equip and unequip run other mods' event sinks inside your call: [equip-from-code.md](equip-from-code.md).
- `GetInventory()` returns a SNAPSHOT of entries and nodes (only the `ExtraDataList` objects are live). Walking its map while you equip or convert is safe.
- `GetInventoryCounts()` keeps entries with count 0 for forms that have extra data. Test for a positive count.
- The same rules hold for active effects (collect, then `Dispel(true)`) and for `ProcessLists::highActorHandles`.
- Workers must not even read inventories or active effects (READ: the engine frees nodes without a lock). Copy what you need on the main thread.

**Deadlock with yourself:** `AddObjectToContainer` sends `TESContainerChangedEvent` synchronously. If you call it while holding a lock that your own sink takes, the thread
waits for itself.

## Leveled lists

- `TESLeveledList::GetContainedForms()` recurses with no guard against cycles. Walk the entries yourself.
- To ask "can this item appear as loot at all?", collect the direct entries of all LVLI once, on first use, so that entries added at `kDataLoaded` are included.
