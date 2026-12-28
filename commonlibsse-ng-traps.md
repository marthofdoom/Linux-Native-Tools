# CommonLibSSE-NG traps: library bugs that crash inside YOUR plugin

CommonLibSSE-NG is mostly headers. A wrong layout or a wrong helper is compiled into your DLL, so the crash shows an address in your module and no library name.
This page lists the known ones for version 3.7.0 (vcpkg, commit `c4ab853`) with the cure. Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104. Trust words:
[addresses-by-version.md](addresses-by-version.md#trust-words).

"Fork" below means the MIT fork of 3.7.0 at https://github.com/marthofdoom/vcpkg-registry, which corrects many of these. The maintained successor (alandtse, 7.x) is GPL-3.0-or-later with
exceptions: compare facts, do not copy its code into an MIT plugin.

## Find your symptom

| you see | section |
|---|---|
| crash with a tiny "pointer" like 1 or 0x99 | [2](#2-combatcontroller-members-from-0x68-are-8-bytes-off-on-ae), [1](#1-extradatalistremovebytype-crashes-when-it-empties-the-list) |
| crash at 0x0101010101010101, or in `GetGoldAmount` | [9](#9-default-objects-getobject-reads-the-wrong-memory-on-every-build) |
| crash at SkyrimSE.exe+0xCD509D minutes after a menu | [10](#10-togglecontrols-destroys-the-input-context-stack-on-ae) |
| crash at the first cast after you hooked a caster | [6](#6-a-declared-virtual-function-is-not-the-abi-the-hidden-return-slot) |
| `DropObject` or `QLastRiddenMount` crashes every time | [6](#6-a-declared-virtual-function-is-not-the-abi-the-hidden-return-slot) |
| crash while walking references near a door or cell change | [8](#8-tesforeachreference-crashes-on-16x-and-looks-like-a-race) |
| arrows are taken for bolts, odd ammo or weapon values | [11](#11-direct-members-are-wrong-in-a-multi-runtime-build-isbolt) |
| works for you, null for others | [3](#3-lookupbyeditorid-works-for-about-15-form-types) |
| a form flagged playable disappears | [12](#12-kplayable-means-not-playable) |

## 1. `ExtraDataList::RemoveByType` crashes when it empties the list

Trust: PROVEN on AE.

The loop reads the new head after it removed the last node. It happens the first time a list holds nothing but the types you remove, for example only {enchantment, text data}. Until then the bug sleeps.
Cure: never call it. Use `GetByType` + `Remove` + `delete`. One node per type is a rule of the engine, so one `Remove` per type is enough.

## 2. CombatController: members from +0x68 are 8 bytes off on AE

Trust: PROVEN on AE.

The header hides its AE member behind `#ifdef SKYRIM_SUPPORT_AE`, a macro nobody defines. So the SE layout is always compiled. On AE every member from +0x68 on is 8 bytes later. Example: `cachedAttacker` compiles to +0xC8,
where AE holds a counter; the value 1 is then used as a pointer.
Safe below +0x68: group +0x00, inventory +0x10, attacker +0x28, target +0x2C, previous target +0x30, style +0x38, inactive +0x43. Read the rest with offsets per build:
[porting-between-runtimes.md](porting-between-runtimes.md#member-offsets-that-move).

## 3. `LookupByEditorID` works for about 15 form types

Trust: PROVEN.

Without powerofthree's Tweaks only these keep their editor id: BGSKeyword (and derived), TESGlobal, TESQuest, TESRace, TESTopic, TESObjectCELL, TESWorldSpace, TESIdleForm, TESObjectANIO, TESSound,
TESImageSpaceModifier, BGSHeadPart, BGSSoundDescriptorForm, BGSVoiceType, BGSMusicType. Everything else gives null, `ActorValueInfo` too. The Tweaks fill the map for all forms, so your test setup can hide the bug.
For actor values use `RE::ActorValueList::GetSingleton()->GetActorValue(...)`. Never test an editor id lookup only with the Tweaks installed.

## 4. A Papyrus function is not a C++ function

Reading how a Papyrus native works does not mean that the library offers it. Search the headers before a design depends on a call. Trust: READ (3.7.0).

| missing in 3.7.0 | what to do |
|---|---|
| `Actor::StartCombat` | declare it with THREE arguments: [starting-and-ending-combat.md](starting-and-ending-combat.md#startcombat-takes-three-arguments) |
| `KeepOffsetFromActor`, `ClearKeepOffsetFromActor`, `SetDontMove` | ids: [actor-ai-and-packages.md](actor-ai-and-packages.md#make-him-stand-still) |
| `MagicCaster::SetCurrentSpell` | only `SetCurrentSpellImpl`, which does nothing for actors |
| `DoCombatSpellApply` | Papyrus only |
| `Actor::StopCurrentDialogue` | the virtual function is `PauseCurrentDialogue()` (0x4F). `SetDialogueWithPlayer` takes `(bool, bool, TESTopicInfo*)` |
| `CombatBehaviorTreeNode`, `CombatProjectileAimController`, weapon item classes | only vtable ids. Declare the slots yourself |

`movementController` is a smart pointer (use `.get()`), `combatController` a raw pointer. The virtual functions of `MovementControllerNPC` have no names: calling them blind crashed.

Calls that do more than you want: `RemoveByType` (section 1), PapyrusUtil `ClearPackageOverride` (removes overrides of OTHER mods), Papyrus `PathToReference` (blocks until the walk ends).

## 5. Insert, then `erase(it)`, in an `unordered_map`

Not the library, but the same kind of crash. `map[newKey] = std::move(it->second); map.erase(it);` is undefined as soon as the insert makes the map grow: `it` is dead. Move the value into a local variable, erase, then insert.

## 6. A declared virtual function is not the ABI: the hidden return slot

Trust: PROVEN (crashes in the field; measured with MSVC).

MSVC returns a class from a MEMBER function through a hidden pointer, whatever its size:

| | rcx | rdx | r8 ... | rax |
|---|---|---|---|---|
| member function (every virtual) that returns a class | `this` | **return slot** | declared arguments | the slot |
| free or static function that returns a large class | return slot | declared arguments | | the slot |

(An older version of this page said the slot is in the first register for virtuals too. That is only true for free functions.)

Two consequences:

- **`REL::RelocateVirtual` in 3.7.0 calls through a free-function pointer.** For a function that returns a class it swaps `this` and the slot, and the engine writes the result OVER THE OBJECT. Broken wrappers: `Actor::DropObject`
  (slot 0xCB, 0xCD on VR; AE 0x6781D0, SE 0x5E6150) and `Actor::QLastRiddenMount` (slot 0x114). Take the slot yourself:
  `ObjectRefHandle*(Actor*, ObjectRefHandle* out, TESBoundObject*, ExtraDataList*, int32, const NiPoint3*, const NiPoint3*)`. Fixed in the fork.
- **`CombatMagicCaster::GetMagicTarget` (slot 0x0A) is declared wrongly.** Real: `Out* (this, Out* out, CombatController*)`, `Out = {u32 handle +0; Actor* +8}`. A hook that only watched crashed the game at the first cast. "I only read" does not
  protect you from a wrong signature.

Before you write a hook on a virtual function: disassemble the engine's own implementation and see what it does with rcx, rdx, r8, r9. In a watch-only hook read fields, do not call virtual functions. A wrong offset gives a wrong value, a wrong
signature destroys the stack frame.

And check what stands behind a `VTABLE_` or `RTTI_` name. `RTTI_` ids point at the type descriptor in .data, not at a vtable. `VTABLE_CombatMagicCasterArmor` is a real class on every build, only without a C++ class in the
library. (An older note here called it a symbol without a class.)

Do not distrust everything, though: `EffectSetting::data` (+0x68, minimum skill +0x40 in it, archetype +0x58, primary value +0x5C, delivery +0x74) is right. Verify each one.

## 7. Form lookups hold no lock in 3.7.0

Trust: READ. Fixed in the fork.

`TESForm::LookupByID` and `LookupByEditorID` say `const BSReadWriteLock l{ lock };`. That copies the lock and holds nothing. A lookup from a worker thread can read the form map while the game inserts. The game itself takes the read lock. Take the
real lock around your call, or use `BSReadLockGuard`. Ids of maps and locks: [engine-threads.md](engine-threads.md#engine-locks).

## 8. `TES::ForEachReference` crashes on 1.6.x and looks like a race

Trust: PROVEN on AE (two crashes, one on the main thread), READ on SE and 1.7.

`RE::TES::worldSpace` is read at +0x140. On AE and 1.7 it is at +0x148 (the same dead macro as in section 2). `ForEachReference` and `ForEachReferenceInRange` then hand whatever is at +0x140 to `GetSkyCell`. The bad "pointer" was two floats,
which looked like a pointer written halfway. It is not a race: the main thread crashes too. **Never call the two walkers on AE.** Walk the actor's own parent cell. For the grid read the members yourself: interior cell +0xC0, grid cells +0x78
(length +0x10, cells +0x18, `cells[x * length + y]`). `GetSkyCell` CREATES a missing cell: read the member instead.

## 9. Default objects: `GetObject` reads the wrong memory on every build

Trust: PROVEN (crashes on AE and SE), READ for the layout. Fixed in the fork.

`BGSDefaultObjectManager::GetObject` and `IsObjectInitialized` load the 8 bytes AT the flag array and use them as a pointer. On SE that is 0x0101010101010101 and crashes each time. On AE it is garbage: silent, or a crash. `Actor::GetGoldAmount` goes through it.

| | SE | AE | 1.7 |
|---|---|---|---|
| objects | 364 | 366 | 372 |
| `objects[]` / flags | +0x20 / +0xB80 | +0x20 / +0xB90 | +0x20 / +0xBC0 |

Cure: look the form up by its id (right hand slot 0x00013F42, left 0x00013F43, gold 0x0000000F), or read `objects[i]` directly for i below 188. Higher indexes differ per build.
("Right on SE, 16 bytes early on AE" was an earlier, wrong explanation.)

## 10. `ToggleControls` destroys the input context stack on AE

Trust: PROVEN (field crash, gone after the fix). SE is not affected.

3.7.0 writes `ControlMap +0x118`. On SE that is the set of enabled controls. On 1.6.1130 and later it is the SIZE of the context stack. Minutes later the game crashes at SkyrimSE.exe+0xCD509D on a key or gamepad event. Signature: ids 68542 +0x12D, 68617 +0x58, 69378,
69380, 69344, 68445.
Cure: call the engine's own function, AE 68545 0xCD5650, SE 67245 0xC11C60, 1.7 0xCEFAA0, `void(this, u32 flags, bool enable, bool storeState)`. Every other ControlMap member after `controlMap[]` (+0x60) has the same fault. `controlMap[]` and
`GetMappedKey` are safe. A public log without our plugin shows the same signature, so another plugin can run into it as well.

The input contexts differ too: 17 on SE, 18 on AE and 1.7, a new one INSERTED at 16 ("Creations Menu"). "Favorites" is 16 on SE and 17 on AE, "no context" 0x12 and 0x13.

## 11. Direct members are wrong in a multi-runtime build (`IsBolt`)

Trust: PROVEN (Iron, Steel and Ancient Nord arrows were read as bolts).

In a build for SE, AE and VR together some forms get a shorter list of base classes in the header. The direct member then has a wrong offset: `TESAmmo::data` compiles to +0xB0 instead of +0x110. The library's own `IsBolt()` and `IgnoresNormalWeaponResistance()` use it.
Use `ammo->GetRuntimeData().data.flags`; a bolt has kNonBolt (1 << 2) NOT set. Rule: if a header has an `ENABLE_SKYRIM_VR` branch in its base list, go through `GetRuntimeData()` or the `As...()` helpers.

Actor state has the same trap: read it through `AsActorState()`. State dword 1 (SE +0xC0, AE +0xC8): fly state bits 18-20 (5 = perching), life state bits 21-24 (2 dead, 3 unconscious, 6 restrained, 7 essential down, 8 bleedout), knock state bits 25-27.
Paralyzed = boolBits bit 31, player teammate = bit 26 (SE +0xE0, AE +0xE8). Kill move = boolFlags bit 14 (SE +0x1FC, AE +0x204).

## 12. `kPlayable` means NOT playable

Trust: READ on AE (GetPlayable, slot 0x19, 0x141260). Record flag bit 2 SET = not playable. Setting `RecordFlags::kPlayable` hides the form. A reference answers with its OWN flag, because neither TESObjectREFR nor Character overrides the function. Target selector mods
skip actors that are not playable or have an empty name: use one of the two for an actor nobody should select.

## 13. More wrong declarations in 3.7.0

Trust: READ, unless marked.

| declaration | truth |
|---|---|
| `REL::Module::IsSE()` | the default branch: unknown versions count as SE. Compare the exact version |
| an unknown Address Library id | gives a neighbor's address silently. In the fork it stops the game with a message |
| `SKSE::log::log_directory` (AE id 380738) | not in the 1.6.1170 library. The variable is id 502114 (0x20123B0) |
| `RE::UniqueNPCData` +0x00 `Actor*` | it is a `TESNPC*` |
| `BSSoundHandle::SetOutputModel(form)` | passes the form. The engine wants form + 0x20 |
| `ExtraDataList::GetRuntimeSize` | no case for 1.7.104: `new ExtraDataList` ends the game |
| names of the MagicCaster states | do not match what the game shows: 1 ready, 2 charging, 3 charged, 4 casting (field) |
| Address Library format 5 (1.7.x) | cannot be read: the plugin stops at `SKSE::Init` |

## Member offsets the library does not give

Trust: READ on SE and AE (same there); the Havok behavior classes are unchanged on 1.7.

- hkbCharacter: behavior graph +0x58. hkbBehaviorGraph: root generator +0x80, clone +0x90. hkbStateMachine: current state id +0x80, active +0x88, states +0x90. State: name +0x60, id +0x68. hkbBehaviorReferenceGenerator: linked graph +0x50.
- BShkbAnimationGraph: character instance +0xC0, behavior graph +0x208 (compared at runtime only). BSAnimationGraphManager: graphs +0x40. The graph holder part of a reference is at +0x38.
- hkpWorldObject: world +0x10, collidable +0x20 (filter info +0x4C). hkpEntity: motion +0x150. NiAVObject: collision object +0x40. bhkNiCollisionObject: body +0x20. bhkRefObject: Havok object +0x10.

BSNavmesh: [actor-ai-and-packages.md](actor-ai-and-packages.md#find-a-point-he-can-reach).

## Hex numbers come out as garbage in the log

Trust: symptom PROVEN, cause UNKNOWN. In one plugin build `{:X}` and `{:08X}` of spdlog wrote raw bytes (grep then says "binary file"), decimal and text were clean, and another plugin with the same tools was fine. Formatting hex by hand worked.

## When a crash log names your module

If the bad pointer is a small number (1 used as `Actor*`), suspect a layout or a helper of the library before your own logic. Disassemble the DLL you really shipped at the crash offset and compare the member the compiler chose with the real layout.
Two of the bugs above were "fixed" twice in the wrong place before somebody did that.
