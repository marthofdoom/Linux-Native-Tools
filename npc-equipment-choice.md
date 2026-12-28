# What an NPC equips in combat: weapon choice, equip calls, torches, potions

How the combat AI chooses weapon, spell, shield and potion, where to say no, and which engine functions put things into hands.
Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104. Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words).

## The short answer

- **To forbid an item:** hook slot 0x0F `CheckShouldEquip` of the item classes and return false. It is asked for every candidate.
- **To prefer an item:** hook slot 0x0C `CalculateScore`. A score only decides inside one category.
- **Refusing only the equip call makes the AI loop.** It chose a refused staff again every 2.04 s, 399 times, and stood idle (PROVEN).
- Force-equipping fights the AI and loses: the choice is made again about once a second.

## How the choice works

Trust: READ on AE and SE; scores and pace PROVEN by logs on AE.

1. Combat only: `CombatInventory` hangs on the CombatController (+0x10).
2. Every usable thing becomes a `CombatInventoryItem`: weapons, fists (item 0x1F4), shields, torches, spells, staves, scrolls, potions, shouts. How a spell
   gets in: [npc-spellcasting.md](npc-spellcasting.md#admission-which-spells-become-an-item).
3. Each item goes into a category (slot 0x0B). The selector walks the categories in the fixed order **1, 2, 4, 0, 3, 5, 0, 6**.
4. Across categories: first come, first served, no score. Inside a category: highest score first.
5. Each candidate must pass range, then slot 0x0F, then find a free equip slot.

| category | items |
|---|---|
| 0 | melee weapons, ranged weapons, **and every offensive spell and staff** |
| 1 | Restore (heals, healing potions) |
| 2 or 3 | Ward |
| 3 | Shield, Torch |
| 4 or 5 | Summon, Armor, Cloak, Invisibility, Bound Item, Stagger, Paralyze, Reanimate |
| 4 | Disarm, Light |
| 6 | one-handed block |

So a weapon against an offensive spell IS a score comparison. A weapon against a heal, ward or buff is decided by slot 0x0F alone.
Script items are in category 0 when the effect lasts less than `fCombatMagicTacticalDuration` (30 s), else 4.

| function | AE | SE | 1.7 |
|---|---|---|---|
| `CombatInventory::Init` | 44857 0x80F010 | | |
| `CombatInventory::Update` | 44858 0x80F380 | | |
| `CombatInventory::Rebuild` | 44879 0x811030 | | |
| add item (form to item) | 44882 0x811CC0 | | |
| pre-loop, first caller of slot 0x0F | 44868 (call 0x80FF32) | 43637 | |
| selector, asks slot 0x0F at four places | 44899 0x8134C0 (calls 0x813AF2, 0x813D38, 0x814270, 0x8144B2) | 43666 | |
| category order table / its count | 0x20162C8 / 0x20162F0 | | |

- `CombatInventoryItem`: +0x10 form, +0x18 score, +0x20 equip slot, +0x28 slot mask. +0x40 is a field of the magic classes, not the weapon score.
- Hand of an item: compare its equip slot with default objects 19 (left) and 20 (right). Either-hand items have neither.
- Two equipment sets are filled (+0x118, +0x148), each by a full pass. One item per slot bit.
- Selection runs at most 1.0 s apart (+0x194 last, +0x198 interval) and at once when the inventory is dirty.
- A candidate out of range is skipped: a bow not used at melee range is correct behavior.
- Ammo is not an item. It rides on the ranged item (+0x30) and is equipped by the ranged node.

### The tests one candidate goes through

Trust: READ on AE. In this order, inside a category:

1. Slot already taken in this set: skipped.
2. A counter per FORM (blackboard map) has reached 0: dropped, without a sign and apparently for good. A form that once failed to equip can stay barred, and no hookable function sees it.
3. Range: the item can go to an "out of range" list WITHOUT slot 0x0F being asked. The range band is compared with the items already chosen in this pass, not with the distance to the foe.
4. Slot 0x0F says no: dropped.
5. Slot 0x10 `GetResource` (AE 0x8199B0) and a magicka budget (AE 0x815050) follow. Neither drops an item.
6. `CombatEquipment::AddItem` (AE 0x80E490): one item per slot bit, first come, first served.

So the score decides the ORDER, slot 0x0F the ADMISSION, and the slot bits who gets the place. Slot 0x0E `CheckBusy` (AE 0x819DA0) is not asked here.

## Score traps

Trust: PROVEN on AE by logs, unless marked.

- **Never add a constant to a score.** Real scores: 0.08 to 29 on a small list, 0.22 to 1320 (median 147) on a large one. An added 1000 loses against a
  1320 battleaxe. Lift the wanted item above the best competitor by more than the drift: scores move by up to 4 % between passes.
- **A score of 0 does not exclude an item,** and slot 0x0F does not lower a score.
- **Every spell scores exactly 0** (seen: 33 of 33): the combat style's magic multiplier (TESCombatStyle +0x30) is 0. The score is that multiplier times the
  effect sum, heals too. A failed effect lookup gives -1, not 0.
- A bow without arrows scores 0 (READ, helper AE 0x8189D0).
- **AE 0x811A10 looks like the rescore function and has no callers.** Hooking it does nothing. The live code is inline in `Update` (AE 0x80F40E calls slot 0x0C). Look
  for callers before you hook anything.

## The inventory is rebuilt only when it is "dirty"

Trust: READ on three builds.

`CombatInventory +0x1C4` is set by a change of the cached combat style (AE 0x559C57, SE 0x4FE651, 1.7 0x561AC7) and by a setter
(AE 0x559D90, SE 0x4FE7B0, 1.7 0x561C00) that `Actor::AddSpell` (AE 38716), its three neighbors and the inventory functions 37521, 37525, 37797, 38002
call. It is tested in `Update` (AE 0x80F3A2, SE 0x7754D6, 1.7 0x824282).

- **`AddSpell` does mark the inventory dirty.** An older note here said it does not.
- A rebuild adds only forms that have NO item yet, then selects at once.
- So a form that was refused (skill too low, magicka too small) stays without an item until the next rebuild, even when the reason is gone. If you lift the reason,
  set `dirty` yourself, but not more often than every 2 s per form: each rebuild resets the equip timer.
- A spell lent with AddSpell stays in the lists after RemoveSpell until the next rebuild.

## One item per hand

Trust: READ on AE. A spell or weapon that fits either hand gets one item per hand: the first hand keeps the original, each further hand a copy made
by item slot 0x0D `Clone` (in AE 0x811AC0). Each carries the equip slot at item +0x20 and the slot bits at +0x28. So a list holds two entries for
one such spell.

## Slot 0x0F by class

80 item classes exist: Melee, Ranged, Shield, OneHandedBlock, Torch, and 5 sources (Magic, Staff, Scroll, Potion, Shout) x 15 spell kinds. Tables:
[addresses-vtables.md](addresses-vtables.md#combat-items-weapons-shield-torch).

- `bool CheckShouldEquip(CombatInventoryItem* this, CombatController*)`.
- Melee, Ranged and Shield share one body: "not fleeing". Torch and OneHandedBlock have their own.
- CommonLibSSE-NG has no classes for the weapon items. The slot can still be hooked through the vtable ids. (Believed impossible for a month, and wrong.)
- Stagger, Disarm, TargetEffect and Paralyze use a static `(controller, item)` test (AE 0x820860, 0x821F50, 0x822AE0) with the controller's target, a cooldown map
  and a distance. Restore (AE 0x81F7C0) takes the heal target from the controller too. Answering `GetMagicTarget` does not change these tests.
- Bound items (AE 0x8199A0, 0x821710): not fleeing, can pay, effect not on, conditions, the effect's associated form is a weapon, score minus
  `fCombatBoundWeaponDPSBonus` (100000) above the best category 0 score, distance `fCombatMagicBoundItemDistance` (1024). A bound bow scores 0 without arrows in the
  inventory, so an NPC without arrows never conjures one.

## Equip calls: one worker, two call sites

Trust: READ by a scan of all calls, jumps and pointers; SHIPPED on AE, READ on SE.

Every engine equip of an item goes through the `ActorEquipManager` worker (AE 38929 0x6CBE30, SE 37974 0x639E20, 1.7 0x6DE920), called from two places only:
`EquipObject` (AE 38894 +0x170, SE 37938 +0xE5) and its list sibling (AE 38893 +0xBC, SE 37937 +0xBC). Those two calls are the place for a last "no": scripts, outfits,
commands, menus. Check both `E8` bytes first.

- The 4th argument is a struct: extra list +0x00, count +0x08, equip slot +0x10.
- Spells are separate: EquipSpell is AE 38896, SE 37940.
- `UnequipObject` AE 38901, SE 37945 -> worker AE 38934, SE 37979.
- The callers with ids: [addresses-by-version.md](addresses-by-version.md#who-calls-the-equip-functions). No clear class: AE 16104 / SE 15864 (reached from
  ServePrisonTime 40657 / 39571, among others) and AE 52410 / SE 51535 (no reference anywhere).
- AE 38001, SE 36976 (apply) also runs when an actor's 3D loads, to restore worn items. That is not a choice.

### Rules for calling EquipObject

More about calling it yourself: [equip-from-code.md](equip-from-code.md).

| rule | trust |
|---|---|
| **Ammo needs the carried COUNT.** With 1 the first shot uses up the worn stack and every later shot is refused silently. For everything else 1 is right | PROVEN |
| Pass a null slot for bows and two-handers. An explicit right-hand slot sets the combat slot, but the item is not worn and has no model | PROVEN |
| Main thread only. The call holds one global lock (AE 0x6C9883) that orders equips against equips. It protects no inventory reader | READ |
| `forceEquip` writes ExtraCannotWear (type 0x3D) on the worn item's extra list (AE 0x22C1B2). The byte is written, not added: an equip with false clears it | READ |
| Any unequip clears that lock. "A plain unequip is refused on a forced item" is false. Only an equip without force is refused, and only if the extra list YOU pass carries the lock | READ |
| Items with record flag 0x4 (non-playable) are creature gear: an invisible head or weapon on an NPC. For armor test `GetArmorAddon(race)`, then up the race's armor parents | PROVEN |

## Outfits

Trust: READ on all builds; the vanishing weapon is PROVEN.

Outfit apply (AE 418622 0x3BD380, SE 24234 0x364710, 1.7 0x3C4440) strips the worn marks and BOTH HANDS first, then equips. A hook on the equip call comes too
late: the weapon (also a conjured one) is already gone. It has 12 callers on every build
([list](addresses-by-version.md#callers-of-the-outfit-routine)). It runs at every cell load, so the base outfit, or one given by SPID, comes back.

Armor choice: an NPC wears the highest armor rating per slot from his inventory. His Light or Heavy Armor skill plays no part (PROVEN). To dress him differently, equip the piece
yourself.

## Torches

Trust: READ, SHIPPED on AE, READ on SE.

`UpdateTorch(AIProcess*, Actor*)` (AE 39948 0x713A80, SE 38902 0x6801D0, 1.7 0x7265C0) has one call site (AE 39637 +0x8B1, SE 38606 +0x798). It takes the torch
away on EVERY update while the actor sits, sleeps, interacts or plays a furniture idle, and out of combat it equips or unequips every 5 s by light level. A torch you force into his
hand is taken away again unless you skip this function for him.

`ShouldUseTorch` (AE 37567 0x67E590, SE 36566 0x5EC230, 1.7 0x691050) is asked by this updater, by slot 0x0F of the Torch item, and by the light spell test.

## Potions

Trust: SHIPPED slot, READ callers (scan of every `call [reg+0x878]`).

`bool Actor::DrinkPotion(AlchemyItem*, ExtraDataList*)` is slot 0x10F: AE 38746 0x6C2DD0, SE 37797 0x630E80. All roads end there:

- the combat node DrinkPotion (AE 49928 +0xE6, SE 48984 +0xBE);
- the equip apply step (AE 38001 +0x7B7, SE 36976 +0x82F), so also eating, scripts, console, menus and other plugins.

Returning false without calling the original casts nothing and removes nothing. The equip event was already sent. For the AI refuse at item slot 0x0F of the
15 potion classes as well, or it chooses the potion again and again. `PlayerCharacter` overrides the slot (AE 40690 0x749600, SE 39604 0x6B4820): a hook on
Character never sees the player, one on the player never sees NPCs.
