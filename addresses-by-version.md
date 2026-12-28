# Skyrim engine functions: ids and addresses on four builds

A lookup table: function, call site or data -> Address Library id and address (RVA) on Skyrim 1.6.1170, 1.5.97,
1.7.104 and GOG 1.6.1179.
Vtables and slots are in [addresses-vtables.md](addresses-vtables.md), combat AI nodes in
[addresses-behavior-tree.md](addresses-behavior-tree.md). What a function does is explained on the topic pages
(list at the end).

## How to read a row

- RVA = address minus the image base. The image base is 0x140000000. `RVA +0x8F` = a place 0x8F bytes into the function.
- `id` is the Address Library number. 1.6.1170 and GOG 1.6.1179 use the SAME ids, only the RVAs differ.
- **1.7.104 has no Address Library.** Use the RVA, or an id table of your own
  ([porting-between-runtimes.md](porting-between-runtimes.md)). `(AE twin 0x...)` names the same place in 1.6.1170.
- "place in it" is one instruction, mostly a `call`. "reads data at" is an instruction that loads the global named in the
  row beside it: a safe way to find that global again.
- `-` in a cell means not looked up. Where the row gives a reason ("inlined"), there is no such function to look up.
- Some ids point at a 5-byte `jmp`, not at the function. See
  [hook-site-verification.md](hook-site-verification.md#procedure-checklist-verify-an-address-vfunc-or-hook-site).
- `AE` in these pages means 1.6.1170, `SE` means 1.5.97, `1.7` means 1.7.104, `GOG` means 1.6.1179.

## Trust words

| word | means |
|---|---|
| PROVEN | seen running: a log line, a test, an observed effect |
| SHIPPED | used by the code of a published mod release on that game version (here: 1.6.1170), played by thousands without a report against it. It says "the address is right". It does not say that the engine often runs that code |
| READ | read from the disassembly, a header, or a record dump. Not in a release, or not for that game version |
| CLAIMED | only stated somewhere |

**Trust is for 1.6.1170; 1.5.97 is READ unless marked PROVEN.** SHIPPED comes from Harbinger v0.20.5 / v0.20.6 or
[MFO](https://github.com/marthofdoom/MFO) v2.11.9 / v2.11.10.
**The 1.5.97, 1.7.104 and GOG columns are READ.** The same releases carry them, but no log from those builds proves a row.
A row is SHIPPED only if a wrong address would have been noticed: the release writes a hook there, calls it, or follows the
pointer. Rows that a release only compares or logs stay READ.

## Check a row again (after a game update, or before you use it)

1. Decode the id with the Address Library file of that exact exe:
   `python3 addrlib.py ae:38561 se:37608` in [tools/steamstub-rtti](tools/steamstub-rtti/README.md).
2. Disassemble the start of the function in the UNPACKED exe and compare it with the version you know. For a "place in it"
   row the byte there must be the instruction you expect (`E8` for a call), and the call must reach the function you expect.
3. For a new game version: carry the row over by signature, never by adding a difference. The method is in
   [porting-between-runtimes.md](porting-between-runtimes.md).
4. Let the plugin test the bytes at start-up and leave the feature off if they differ
   ([hook-site-verification.md](hook-site-verification.md#a-verified-address-table-generated-from-your-own-exe-checked-at-start)).

The Harbinger rows were compared with the exe by script on 2026-12-20: 345 of 345 on 1.6.1170, 344 of 344 on 1.5.97, 345 of
345 on GOG.

## Functions and places by subject

### Starting, running and ending combat

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| `Actor::StartCombat(target, group)` | function | 38561 0x6B6930 | 37608 0x6251B0 | 0x6C93B0 | 0x6B8B60 | SHIPPED |
| StartCombat: its own `IsDead(true)` call (the byte sequence starts 5 bytes before) | place in it | 38561 0x6B6930 +0x94 | 37608 0x6251B0 +0x92 | 0x6C93B0 +0x94 | 0x6B8B60 +0x94 | SHIPPED |
| StartCombat: the target's `IsDead(false)` call (the byte sequence starts 8 bytes before) | place in it | 38561 0x6B6930 +0xD4 | 37608 0x6251B0 +0xD2 | 0x6C93B0 +0xD4 | 0x6B8B60 +0xD4 | SHIPPED |
| StartCombat: target and group copied to rsi / rbp | place in it | 38561 0x6B6930 +0x23 | 37608 0x6251B0 +0x24 | 0x6C93B0 +0x23 | 0x6B8B60 +0x23 | SHIPPED |
| queue a StopCombat, `void(TaskQueueInterface*, Actor*)` | function | 36960 0x656530 | 35985 0x5C57A0 | 0x668F20 | 0x658760 | SHIPPED |
| `CombatGroup::RemoveTarget` | function | 44705 0x803D70 | 43483 0x76A560 | 0x818BD0 | 0x805FA0 | SHIPPED |
| `AIProcess::SetAggressor` | function | 39145 0x6D6CB0 | 38185 0x644300 | 0x6E9860 | 0x6D8EE0 | SHIPPED |
| `AIProcess::GetAggressor` | function | 39144 0x6D6C90 | 38184 0x6442E0 | 0x6E9840 | 0x6D8EC0 | SHIPPED |
| group update: takes the write lock | place in it | 44703 0x803710 +0x30 | 43481 0x76A2F0 +0x2B | 0x8185A0 (AE twin 0x803740) | 0x805940 +0x30 | SHIPPED |
| group update: calls the detection pass | place in it | 44703 0x803710 +0x6D | 43481 0x76A2F0 +0x65 | 0x8185DD (AE twin 0x80377D) | 0x805940 +0x6D | SHIPPED |
| group update: "music undecided" test | place in it | 44703 0x803710 +0x23C | 43481 0x76A2F0 +0x94 | 0x8187AC (AE twin 0x80394C) | 0x805940 +0x23C | SHIPPED |
| CombatManager: battle music play test | place in it | 46888 0x83DF10 +0x1E9 | 45588 0x7A6A30 +0x1E7 | 0x852FD9 (AE twin 0x83E0F9) | 0x840140 +0x1E9 | SHIPPED |
| first controller update: call of the START line step | place in it | 33231 0x559280 +0xA9 | 32484 0x4FDBF0 +0xBD | 0x561199 (AE twin 0x559329) | 0x5593C0 +0xA9 | SHIPPED |
| call of the combat line core | place in it | 44672 0x802130 +0xFB | 43466 0x768C10 +0x114 | 0x81708B (AE twin 0x80222B) | 0x804360 +0xFB | SHIPPED |
| combat line core: timer slot | place in it | 44673 0x8022B0 +0x106 | 43467 0x768DA0 +0x10E | 0x817216 (AE twin 0x8023B6) | 0x8044E0 +0x106 | SHIPPED |
| combat line core: reads the AI clock | reads data at | 44673 0x8022B0 +0x118 | 43467 0x768DA0 +0x120 | 0x817228 (AE twin 0x8023C8) | 0x8044E0 +0x118 | SHIPPED |
| AI clock (float, seconds) | data | 404125 0x319B05C | 517597 0x2F3A644 | - | 0x319C47C | SHIPPED |

### Choosing and losing targets

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| `CombatController::Update` | function | 33217 0x5589B0 | - | - | 0x558AF0 | READ |
| `CombatController::SetTarget` | function | 33235 0x559630 | 32488 0x4FDFE0 | 0x5614A0 | 0x559770 | SHIPPED |
| `CombatTargetSelectorStandard::SelectTarget` (slot 0x06) | function | 47191 0x84CFE0 | 45918 0x7B5E50 | 0x862040 | 0x84F210 | SHIPPED |
| the scorer it calls | function | 47195 0x84D280 | 45922 0x7B5FF0 | 0x8622E0 | 0x84F4B0 | SHIPPED |
| candidate validity test (inlined on 1.5.97) | function | 47196 0x84D940 | - | 0x8629A0 | 0x84FB70 | SHIPPED |
| actor handle lookup used by the scorer | function | 17201 0x261E40 | 16828 0x2130F0 | 0x2676C0 | 0x261C70 | SHIPPED |
| reference to `BGSWorldLocation` | function | 19784 0x2EA5E0 | 19357 0x2964A0 | 0x2F0B70 | 0x2EA410 | SHIPPED |
| `CombatController::IsInCombatArea` | function | 33261 0x55B310 | 32512 0x4FFA60 | 0x563180 | 0x55B450 | SHIPPED |
| path test into another cell space | function | 47307 0x853F10 | 46043 0x7BCCD0 | 0x868F80 | 0x856140 | SHIPPED |
| `IsFleeing(Actor*)` | function | 37577 0x67EFE0 | 36575 0x5ECB70 | 0x691AA0 | 0x681210 | SHIPPED |
| `CombatGroup::UpdateTargetDetection` | function | 44725 0x805090 | 43501 0x76B5D0 | 0x819EF0 | 0x8072C0 | SHIPPED |
| its call in the detection listener | place in it | 44699 0x803140 +0x85 | 43477 0x769CF0 +0x85 | 0x818025 (AE twin 0x8031C5) | 0x805370 +0x85 | SHIPPED |
| its call in the group pass | place in it | 44804 0x80CE00 +0x143 | 43572 0x772CD0 +0x143 | 0x821E23 (AE twin 0x80CF43) | 0x80F030 +0x143 | SHIPPED |
| `Actor::IsHostileToActor` | function | 37537 0x679F10 | 36537 0x5E7E40 | 0x68C9D0 | 0x67C140 | SHIPPED |

### Behavior tree

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| `SetFailed(thread, bool)` | function | 47496 0x85E0A0 | 46240 0x7C6D30 | 0x8732D0 | 0x8602D0 | SHIPPED |
| `Ascend(thread)` | function | 47484 0x85DD70 | 46229 0x7C69D0 | 0x872FA0 | 0x85FFA0 | SHIPPED |
| data push used by the Parallel node | function | 47532 0x85F990 | 46278 0x7C8260 | 0x874BC0 | 0x861BC0 | SHIPPED |

### Combat style

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| `Actor::GetCombatStyle` | function | 38536 0x6B5580 | 37586 0x623E60 | 0x6C8000 | 0x6B77B0 | SHIPPED |
| `ExtraDataList::GetCombatStyle` | function | 12017 0x16BFC0 | 11878 0x1246E0 | 0x171550 | 0x16BDF0 | SHIPPED |
| `CombatController::UpdateCombatStyle` | function | 33239 0x559BD0 | 32492 0x4FE5B0 | 0x561A40 | 0x559D10 | SHIPPED |

### Casting

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| classifier: keep the best row | function | 45325 0x81DBA0 | 43934 0x7815A0 | 0x833090 | 0x81FE20 | SHIPPED |
| `MagicItem::VisitEffects(visitor)` | function | 11341 0x14C780 | - | - | 0x14C5B0 | READ |
| `MagicItem::CalculateMagickaCost(caster)` | function | 11321 0x14C1F0 | 11213 0x101A30 | 0x151780 | 0x14C020 | SHIPPED |
| `InventoryEntryData::GetEnchantment` | function | 16026 0x2249A0 | 15788 0x1D7F10 | 0x22A290 | 0x2247D0 | READ |
| `MagicCaster::InterruptCast(bool)` | function | 34408 0x5BBFA0 | 33630 0x54CB70 | 0x5CAAE0 | 0x5BE420 | SHIPPED |
| leaf CastImmediateSpell: enter | function | 49100 0x89FCE0 | 48053 0x8094D0 | 0x8B5180 | 0x8A1F10 | READ |
| leaf CastConcentrationSpell: enter | function | 49105 0x89FFF0 | 48058 0x8097D0 | 0x8B5490 | 0x8A2220 | READ |
| leaf PrepareDualCast: enter | function | 49110 0x8A02D0 | 48063 0x809AB0 | 0x8B5770 | 0x8A2500 | READ |
| leaf CastShout: enter | function | 49764 0x8BBB70 | 48809 0x825290 | 0x8D1150 | 0x8BDDA0 | READ |
| the cast helper the leaves call `(ctx, dual)` | function | 49083 0x89EE30 | 48037 0x8085E0 | 0x8B42D0 | 0x8A1060 | READ |
| the shout helper | function | 49758 0x8BB660 | 48803 0x824D00 | 0x8D0C40 | 0x8BD890 | READ |
| `TESDataHandler::CreateReferenceAtLocation` | function | 13723 0x1B6C10 | 13625 0x16C210 | 0x1BC1C0 | 0x1B6A40 | READ |

### Equipping, potions, torches

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| `ActorEquipManager` worker | function | 38929 0x6CBE30 | 37974 0x639E20 | 0x6DE920 | 0x6CE060 | SHIPPED |
| `EquipObject`: its call of the worker | place in it | 38894 0x6C9820 +0x170 | 37938 0x637A80 +0xE5 | 0x6DC310 +0x170 | 0x6CBA50 +0x170 | SHIPPED |
| the list sibling: its call of the worker | place in it | 38893 0x6C9730 +0xBC | 37937 0x637990 +0xBC | 0x6DC220 +0xBC | 0x6CB960 +0xBC | SHIPPED |
| `Actor::DrinkPotion` (slot 0x10F) | function | 38746 0x6C2DD0 | 37797 0x630E80 | - | 0x6C5000 | SHIPPED |
| DrinkPotion call in the combat leaf | place in it | 49928 0x8C3110 +0xE6 | 48984 0x82B6D0 +0xBE | - | 0x8C5340 +0xE6 | READ |
| DrinkPotion call in the equip apply step | place in it | 38001 0x69F9C0 +0x7B7 | 36976 0x60B9E0 +0x82F | - | 0x6A1BF0 +0x7B7 | READ |
| worker: call of the apply step | place in it | 38929 0x6CBE30 +0x289 | 37963 0x6394B0 +0x4D | - | 0x6CE060 +0x289 | READ |
| `UpdateTorch(AIProcess*, Actor*)` | function | 39948 0x713A80 | 38902 0x6801D0 | 0x7265C0 | 0x715CB0 | SHIPPED |
| its only call site | place in it | 39637 0x6F20A0 +0x8B1 | 38606 0x65F040 +0x798 | 0x704C70 +0x8B1 | 0x6F42D0 +0x8B1 | SHIPPED |
| `ShouldUseTorch(Actor*)` | function | 37567 0x67E590 | 36566 0x5EC230 | - | 0x6807C0 | SHIPPED |
| its call in the light spell test | place in it | 45403 0x821260 +0xC6 | 44010 0x784EC0 +0xE2 | - | 0x8234E0 +0xC6 | SHIPPED |
| controller "is searching" test | function | 33233 0x5594A0 | 32486 0x4FDE20 | - | 0x5595E0 | SHIPPED |
| its call in the light spell test | place in it | 45403 0x821260 +0x2C | 44010 0x784EC0 +0x2A | - | 0x8234E0 +0x2C | SHIPPED |

### Who calls the equip functions

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| outfit apply | function | 418622 0x3BD380 | 24234 0x364710 | 0x3C4440 | 0x3BD4C0 | READ |
| add worn outfit | function | 19692 0x2E1B00 | 19266 0x28DDA0 | 0x2E8070 | 0x2E1930 | READ |
| AI command dispatcher | function | 39637 0x6F20A0 | 38606 0x65F040 | 0x704C70 | 0x6F42D0 | READ |
| AI command | function | 39649 0x6FCA70 | 38618 0x669210 | 0x70F670 | 0x6FECA0 | READ |
| AI command | function | 39650 0x6FD880 | 38619 0x66A040 | 0x710480 | 0x6FFAB0 | READ |
| AI command | function | 39655 0x700A50 | 38624 0x66D0B0 | 0x7135D0 | 0x702C80 | READ |
| AI command | function | 39645 0x6FA450 | 38614 0x666E20 | 0x70D050 | 0x6FC680 | READ |
| AI command | function | 37510 0x677BE0 | 36510 0x5E5B60 | 0x68A6C0 | 0x679E10 | READ |
| leaf EquipRangedWeapon | function | 48126 0x8780B0 | 46957 0x7E09D0 | 0x88D360 | 0x87A2E0 | READ |
| leaf EquipObject | function | 48124 0x877D40 | 46955 0x7E0660 | 0x88CFF0 | 0x879F70 | READ |
| `Actor::RemoveItem` (re-arms) | function | 37797 0x692800 | 36781 0x5FF750 | 0x6A5370 | 0x694A30 | READ |
| `TESObjectREFR::RemoveItem` | function | 19689 0x2E1750 | 19263 0x28D9E0 | 0x2E7CC0 | 0x2E1580 | READ |
| `InventoryChanges::RemoveItem` | function | 16059 0x228180 | 15821 0x1DB660 | 0x22DA70 | 0x227FB0 | READ |
| inventory re-equip | function | 41244 0x764060 | 40241 0x6CFC00 | 0x776D10 | 0x766290 | READ |
| Papyrus EquipItem | function | 54661 0x9E7E10 | 53861 0x94A5D0 | 0xA00040 | 0x9E98E0 | READ |
| console equip | function | 22351 0x355C70 | 21869 0x2FF2B0 | 0x35C2D0 | 0x355AA0 | READ |
| player menu | function | 29383 0x48A470 | 28629 0x42F810 | 0x491990 | 0x48A5B0 | READ |
| player menu | function | 29346 0x487CB0 | 28593 0x42D330 | 0x48F1D0 | 0x487DF0 | READ |
| player menu | function | 38907 0x6CA610 | 37951 0x638710 | 0x6DD100 | 0x6CC840 | READ |
| worker re-entry | function | 38913 0x6CACC0 | 37957 0x638DD0 | 0x6DD7B0 | 0x6CCEF0 | READ |
| queued equip | function | 38906 0x6CA4D0 | 37950 0x6385D0 | 0x6DCFC0 | 0x6CC700 | READ |
| queued equip, applied | function | 39814 0x70E250 | 38789 0x67AB00 | 0x720D90 | 0x710480 | READ |
| `Actor::DropObject` (slot 0xCB) | function | 37520 0x6781D0 | 36520 0x5E6150 | 0x68ACB0 | 0x67A400 | READ |
| `Character::PickUpObject` | function | 37521 0x678600 | 36521 0x5E6580 | 0x68B0E0 | 0x67A830 | READ |
| conjured bound weapon | function | 38898 0x6C9B20 | 37942 0x637CE0 | 0x6DC610 | 0x6CBD50 | READ |
| eating procedure | function | 28422 0x45D840 | 27700 0x403280 | 0x464CF0 | 0x45D980 | READ |

### Callers of the outfit routine

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| call 1 of 12 | place in it | 24725 0x3BBA20 +0x156 | 24221 0x363000 +0x151 | 0x3C2C36 (AE twin 0x3BBB76) | 0x3BBB60 +0x156 | READ |
| call 2 of 12 | place in it | 37322 0x665EC0 +0xDF | 36332 0x5D56B0 +0xDE | 0x678A2F (AE twin 0x665F9F) | 0x6680F0 +0xDF | READ |
| call 3 of 12 | place in it | 37651 0x687720 +0x1AC | 36643 0x5F4B40 +0x1AA | 0x69A3EC (AE twin 0x6878CC) | 0x689950 +0x1AC | READ |
| call 4 of 12 | place in it | 40080 0x71C3A0 +0x26B | 39013 0x688540 +0x296 | 0x72F17B (AE twin 0x71C60B) | 0x71E5D0 +0x26B | READ |
| call 5 of 12 | place in it | 39800 0x70D7B0 +0x9F | 38775 0x67A080 +0xA0 | 0x72038F (AE twin 0x70D84F) | 0x70F9E0 +0x9F | READ |
| call 6 of 12 | place in it | 39653 0x6FF5F0 +0x893 | 38622 0x66BCC0 +0x7ED | 0x712A63 (AE twin 0x6FFE83) | 0x701820 +0x893 | READ |
| call 7 of 12 | place in it | 39654 0x700200 +0x609 | 38623 0x66C860 +0x60B | 0x7133E9 (AE twin 0x700809) | 0x702430 +0x609 | READ |
| call 8 of 12 | place in it | 39671 0x704C20 +0x1BF | 38640 0x670F90 +0x1C1 | 0x71790F (AE twin 0x704DDF) | 0x706E50 +0x1BF | READ |
| call 9 of 12 | place in it | 40083 0x71CF20 +0xFA | 39016 0x6890B0 +0xF9 | 0x72FB8A (AE twin 0x71D01A) | 0x71F150 +0xFA | READ |
| call 10 of 12 | place in it | 40088 0x71E630 +0x6A0 | 39021 0x68A7A0 +0x62F | 0x731840 (AE twin 0x71ECD0) | 0x720860 +0x6A0 | READ |
| call 11 of 12 | place in it | 22405 0x3581D0 +0x1E7 | 21923 0x3017F0 +0x1E7 | 0x35EA17 (AE twin 0x3583B7) | 0x358000 +0x1E7 | READ |
| call 12 of 12 | place in it | 35498 0x600590 +0x77 | 34576 0x577B80 +0x77 | 0x612F97 (AE twin 0x600607) | 0x6027F0 +0x77 | READ |

### Packages and movement

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| `Actor::EvaluatePackage(immediate, resetAI)` | function | 37401 0x66CCF0 | 36407 0x5DB310 | 0x67F7B0 | 0x66EF20 | SHIPPED |
| package selector: call of the next row | place in it | 37172 0x65DE90 +0xF3 | 36193 0x5CD930 +0xEA | - | 0x6600C0 +0xF3 | SHIPPED |
| `GetEnterCombatOverridePackage(npc, actor)` | function | 24673 0x3B79C0 | 24169 0x35EE70 | 0x3BEA80 | 0x3B7B00 | SHIPPED |
| `Actor::SetDontMove(bool)` | function | 37489 0x6750D0 | 36490 0x5E3330 | 0x687BA0 | 0x677300 | SHIPPED |
| `Actor::KeepOffsetFromActor` | function | 37894 0x697110 | 36870 0x603990 | 0x6A9C90 | 0x699340 | SHIPPED |
| `Actor::ClearKeepOffsetFromActor` | function | 37895 0x697250 | 36871 0x603AC0 | 0x6A9DD0 | 0x699480 | SHIPPED |
| `TESObjectREFR::MoveTo_Impl` | function | 56626 0xA447F0 | 56227 0x9AE5C0 | 0xA5D370 | 0xA462C0 | SHIPPED |
| door open state of a reference | function | 14288 0x1D4A50 | 14180 0x189750 | 0x1DA110 | 0x1D4880 | SHIPPED |
| `AIProcess::SetupSpecialIdle` | function | 39256 0x6DDE70 | 38290 0x64B140 | 0x6F0A20 | 0x6E00A0 | SHIPPED |
| `Actor::Update`: reads the controller's hide byte | place in it | 37348 0x667D40 +0x54C | 36357 0x5D6FB0 +0x579 | 0x67AD3F (AE twin 0x66828C) | 0x669F70 +0x54C | READ |
| `Actor::Update`: reads forceSneak | place in it | 37348 0x667D40 +0x4F9 | 36357 0x5D6FB0 +0x528 | 0x67ACEC (AE twin 0x668239) | 0x669F70 +0x4F9 | READ |

### Attacks and shooting

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| melee `StartAttack` | function | 49170 0x8A28B0 | 48139 0x80C020 | 0x8B7D60 | 0x8A4AE0 | SHIPPED |
| weight of one attack entry | function | 50675 0x8DCD30 | 49748 0x845B30 | 0x8F2830 | 0x8DEF60 | SHIPPED |
| its call in StartAttack | place in it | 49170 0x8A28B0 +0x28D | 48139 0x80C020 +0x2AE | - | 0x8A4AE0 +0x28D | SHIPPED |
| `BGSActionData` constructor | function | 41558 0x77AD40 | 15916 0x1ED550 | 0x78DB90 | 0x77CF70 | SHIPPED |
| `TESObjectWEAP::Fire` | function | 18102 0x286C90 | 17693 0x235240 | 0x28C450 | 0x286AC0 | READ |
| `Projectile::Launch` | function | 44108 0x7E46C0 | 42928 0x74B170 | 0x7F9300 | 0x7E68F0 | READ |
| its call in Fire | place in it | 18102 0x286C90 +0xE60 | 17693 0x235240 +0xE82 | 0x28D2C0 (AE twin 0x287AF0) | 0x286AC0 +0xE60 | READ |
| projectile aim solve, gravity read | reads data at | 44396 0x7F7C40 +0x2A6 | 43174 0x75D7B0 +0x2E5 | 0x80CC26 (AE twin 0x7F7EE6) | 0x7F9E70 +0x2A6 | READ |
| gravity scale (float) | data | 405286 0x31AB8E0 | 518746 0x2F4AED0 | - | 0x31ACD00 | READ |
| target seen lately (ranged start gate) | function | 46950 0x841850 | 45653 0x7AA8F0 | 0x856750 | 0x843A80 | READ |
| aim controller: aim is on target | function | 44385 0x7F6D40 | 43163 0x75C8F0 | 0x80BA70 | 0x7F8F70 | READ |
| aim controller: path test | function | 44386 0x7F6DA0 | 43164 0x75C950 | 0x80BAD0 | 0x7F8FD0 | READ |
| style: maximum optimal range | function | 50704 0x8DDB60 | 49776 0x8467B0 | 0x8F3680 | 0x8DFD90 | READ |
| style: range band | function | 50705 0x8DDBB0 | 49777 0x846800 | 0x8F36D0 | 0x8DFDE0 | READ |
| heading to target | function | 47341 0x856780 | 46077 0x7BF5E0 | 0x86B950 | 0x8589B0 | READ |
| leaf RangedAttack: frame | function | 33177 0x5575F0 | 32405 0x4FB550 | 0x55F460 | 0x557730 | READ |
| leaf RangedAttack: update | function | 33145 0x556390 | 32394 0x4FAB50 | 0x55E200 | 0x5564D0 | READ |
| leaf RangedAttack: exit | function | 33182 0x557720 | 32437 0x4FC020 | 0x55F590 | 0x557860 | READ |

### World queries

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| `TES::GetCell` | function | 13322 0x19E850 | 13177 0x155090 | 0x1A3C60 | 0x19E680 | SHIPPED |
| `Actor::GetCollisionFilterInfo` | function | 37560 0x67E120 | 36559 0x5EBD90 | 0x690BE0 | 0x680350 | SHIPPED |
| `TESObjectCELL::GetbhkWorld` | function | 18995 0x2B8D30 | 18536 0x2654C0 | 0x2BE9B0 | 0x2B8B60 | SHIPPED |
| Havok world scale (float, 0.0142875) | data | 188105 0x17849DC | 231896 0x154064C | 0x17FDE5C | 0x178599C | SHIPPED |
| `TESHavokUtilities::FindCollidableRef` | function | 26003 0x3FD3D0 | 25466 0x3A4DD0 | 0x404740 | 0x3FD510 | READ |
| `AIProcess::KnockExplosion` | reads data at | 39895 0x710C80 +0x2CA | 38858 0x67D4A0 +0x387 | 0x7237C0 +0x2CA | 0x712EB0 +0x2CA | READ |

### Locks, lookups, singletons

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| `BSReadWriteLock::LockForRead` | function | 68233 0xCC90C0 | 66976 0xC072D0 | 0xCE3250 | 0xCCAB80 | SHIPPED |
| `BSReadWriteLock::UnlockForRead` | function | 68239 0xCC9380 | 66982 0xC07590 | 0xCE3510 | 0xCCAE40 | SHIPPED |
| `BSReadWriteLock::LockForWrite` | function | 68234 0xCC9140 | 66977 0xC07350 | 0xCE32D0 | 0xCCAC00 | SHIPPED |
| `BSReadWriteLock::UnlockForWrite` | function | 68240 0xCC9390 | 66983 0xC075A0 | 0xCE3520 | 0xCCAE50 | SHIPPED |
| reference handle lookup | function | 12332 0x179710 | 12204 0x1329D0 | 0x17ED00 | 0x179540 | SHIPPED |
| `ScriptEventSourceHolder::GetSingleton` | function | 14298 0x1D5230 | 14108 0x186790 | 0x1DA8F0 | 0x1D5060 | SHIPPED |
| `BGSDefaultObjectManager::GetSingleton` | function | 13894 0x1C2E70 | 10878 0xF7210 | 0x1C8530 | 0x1C2CA0 | SHIPPED |
| `BSMusicManager` singleton | data | 400896 0x30FDB20 | 514738 0x2EC5CE0 | - | 0x30FEF20 | SHIPPED |
| a function that reads it | reads data at | 36550 0x641AD0 +0xCF | 35551 0x5AF3D0 +0xCF | 0x65454F (AE twin 0x641B9F) | 0x643D30 +0xCF | READ |
| `MenuTopicManager` singleton | data | 401099 0x3137778 | 514959 0x2EFF988 | - | 0x3138B78 | SHIPPED |
| a function that reads it | reads data at | 56194 0xA2D7A0 +0x27 | 55663 0x994660 +0x27 | 0xA46267 (AE twin 0xA2D7C7) | 0xA2F270 +0x27 | READ |
| Papyrus `NativeFunctionBase::Call` (slot 0x0F) | function | 104651 0x143DC00 | 97923 0x12507F0 | 0x14A9C10 | 0x143ECA0 | SHIPPED |

### Quests, references, items, sound, input

| what | kind | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG 1.6.1179 RVA | trust (1.6.1170) |
|---|---|---|---|---|---|---|
| `PollInputDevices`: call of the input dispatch | place in it | 68617 0xCD8F40 +0x7B | 67315 0xC150B0 +0x7B | 0xCF95F0 +0x7B | 0xCDAA00 +0x7B | SHIPPED |
| `ControlMap::ToggleControls(flags, enable, storeState)` | function | 68545 0xCD5650 | 67245 0xC11C60 | 0xCEFAA0 | 0xCD7110 | SHIPPED |
| `TESQuest::ForceRefTo(aliasID, ref)` | function | 25052 0x3CDEE0 | 24523 0x375050 | 0x3D4FA0 | 0x3CE020 | SHIPPED |
| `Unlock(TESObjectREFR*)` | function | 20226 0x2FAF00 | 19821 0x2A75B0 | 0x301500 | 0x2FAD30 | SHIPPED |
| `TESObjectREFR::ActivateRef` | function | 19796 0x2EAC20 | 19369 0x296C00 | 0x2F11B0 | 0x2EAA50 | SHIPPED |
| add commanded actor: reads the skip-limit flag | place in it | 40056 0x717800 +0xA1 | 38993 0x683D70 +0x51 | 0x72A370 +0xA1 | 0x719A30 +0xA1 | SHIPPED |
| object with the skip flag, dword +0x340 bit 1 | data | 403330 0x317ABA8 | 516851 0x2F266F8 | 0x3223E18 | 0x317BFC0 | SHIPPED |
| `Actor::PlayPickUpSound` (slot 0xA3): sound build call | place in it | 37196 0x65FE90 +0x14A | 36216 0x5CF8E0 +0x73 | 0x6728B0 | 0x6620C0 +0x14A | SHIPPED |
| `BSAudioManager::BuildSoundDataFromDescriptor` | function | 67666 0xCB11A0 | 66404 0xBEF0B0 | 0xCCB320 | 0xCB2C60 | SHIPPED |
| `BSSoundHandle::SetOutputModel` | function | 67624 0xCAF660 | 66363 0xBED740 | 0xCC97E0 | 0xCB1120 | SHIPPED |
| `BGSEntryPoint::HandleEntryPoint` | function | 23526 0x385F30 | 23073 0x32ECE0 | 0x38CFF0 | 0x386070 | SHIPPED |
| `TESCondition::IsTrue(action, target)` | function | 29888 0x49F8F0 | 29074 0x4447A0 | 0x4A6E20 | 0x49FA30 | SHIPPED |
| `TESQuest::CreateRefHandleByAliasID` | function | 25066 0x3D14D0 | 24537 0x378760 | 0x3D8590 | 0x3D1610 | SHIPPED |
| `ExtraDataList` constructor | function | 11583 0x151E90 | 11437 0x107690 | 0x157420 | 0x151CC0 | SHIPPED |
| `ExtraDataList` destructor body | function | 11572 0x1513D0 | 11438 0x1076D0 | 0x156960 | 0x151200 | SHIPPED |

Signatures for this last table:

- `ForceRefTo`: what it changes on the actor is in [actor-ai-and-packages.md](actor-ai-and-packages.md#what-an-alias-fill-changes).
- `Unlock` is the engine's own unlock: clears ExtraLock, marks the change (0x1000), sends the lock-changed event. The
  lockpicking menu calls it on success (AE 51968 +0xA8, SE 51088 +0xA8).
- `HandleEntryPoint` is C-variadic: `void(u32 entryPoint, Actor* owner, conditionArg*..., float* value...)`. All arguments are
  8-byte pointers. It returns at once for entry point >= 0x5C or a null owner. The number of condition arguments differs per
  entry point: take it from an engine call site, a wrong count writes through garbage.
- `IsTrue`: `bool(const TESCondition*, TESObjectREFR* action, TESObjectREFR* target)`. An empty condition list is true.
- `CreateRefHandleByAliasID`: `ObjectRefHandle&(TESQuest*, ObjectRefHandle& out, u32 aliasID)`. It takes the read lock at quest
  +0xD0. The alias map is at quest +0x70 (AE), +0x78 (SE).
- `ExtraDataList`: allocate 0x20 bytes (AE, 1.7) or 0x18 (SE) with `RE::malloc`, then call the constructor. The destructor body
  does not free the object.
- Input dispatch: `rdx` at the call is the address of a stack slot with the first event. Writing null there swallows the
  input of this dispatch.

## Topic pages

| subject | page |
|---|---|
| start, stop and join fights, combat music and lines | [starting-and-ending-combat.md](starting-and-ending-combat.md) |
| who an NPC fights, lost targets | [combat-target-selection.md](combat-target-selection.md) |
| combat AI nodes, movement, combat areas | [combat-behavior-tree.md](combat-behavior-tree.md) |
| how the combat AI casts | [npc-spellcasting.md](npc-spellcasting.md) |
| casting from your own code | [casting-from-code.md](casting-from-code.md) |
| what an NPC equips and drinks | [npc-equipment-choice.md](npc-equipment-choice.md) |
| attacks, blocking, bows | [npc-attacks-and-bows.md](npc-attacks-and-bows.md) |
| packages, aliases, travel | [actor-ai-and-packages.md](actor-ai-and-packages.md) |
| locks and threads | [engine-threads.md](engine-threads.md) |
