# Porting a Skyrim plugin between game versions: 1.5.97, 1.6.1170, GOG 1.6.1179, 1.7.104

What changes between the builds, what stays, and how to carry an address over without guessing.
Addresses for all four: [addresses-by-version.md](addresses-by-version.md). Trust words are explained
[there](addresses-by-version.md#trust-words). `SE` = 1.5.97, `AE` = 1.6.1170.

## The short answer

| from -> to | what changes | what you can keep |
|---|---|---|
| AE 1.6.1170 -> GOG 1.6.1179 | RVAs only | ids, offsets in functions, layouts, slot numbers |
| AE 1.6.1170 -> 1.7.104 | RVAs, a few layouts (below); there is no Address Library | function bodies, offsets in functions, slot numbers |
| AE 1.6.1170 -> SE 1.5.97 | ids, RVAs, offsets in functions, several layouts | slot numbers, behavior. SE is a different compile: read it on its own |
| anything -> VR | the Actor vtable is shifted | refuse to install |

## Test the exact version, not the family

Trust: READ (CommonLibSSE-NG 3.7.0 source).

- `REL::Module::IsSE()` is the DEFAULT branch of the version switch. An unknown build counts as SE, also 1.7.x.
- `IsAE()` is true for every 1.6.x.
- 3.7.0 does not report an unknown Address Library id. It returns the address of a neighbor.
- So compare the exact version before you use a literal offset, then compare the first bytes of the target or the RTTI name of
  the class, then hook. If one of them does not match, leave that feature off and log it.
- A test written as `== 1.6.1170` refuses GOG. SKSE's own version number for GOG ends in 1 (1.6.1179.1), but the exe
  says 1.6.1179.0. Test the number of the exe.

## Member offsets that move

Trust: READ, from constructors and a comparison of all displacements per class. The rows for Actor and CombatController are also
used by the published MFO and Harbinger releases on SE and AE (SHIPPED on AE, READ on SE).

| what | SE 1.5.97 | AE 1.6.1170 and GOG | 1.7.104 |
|---|---|---|---|
| Actor runtime members (changed at 1.6.629) | base | +8 | +8 |
| Actor: ActorValueOwner sub-object | +0xB0 | +0xB8 | +0xB8 |
| Actor: ActorState, state dword 1 / 2 | +0xC0 / +0xC4 | +0xC8 / +0xCC | +0xC8 / +0xCC |
| Actor: boolBits | +0xE0 | +0xE8 | +0xE8 |
| Actor: currentProcess | +0xF0 | +0xF8 | +0xF8 |
| Actor: currentCombatTarget | +0xFC | +0x104 | +0x104 |
| Actor: combatController | +0x158 | +0x160 | +0x160 |
| Actor: magicCasters[4] / boolFlags | +0x1A0 / +0x1FC | +0x1A8 / +0x204 | +0x1A8 / +0x204 |
| CombatController, size | 0xD8 | 0xE0 | 0xE0 |
| CombatController, members below +0x68 | same | same | same |
| CombatController, members from +0x68 | base | +8 | +8 |
| controller: current aim controller / current area | +0x68 / +0x90 | +0x70 / +0x98 | +0x70 / +0x98 |
| PlayerCharacter, members from +0x2D8 | base | base | +8 (a new base class, `BSTEventSink<BSSystemEvent>`) |
| SkyrimVM, own members from +0x180 | base | base | +0x10 (two new event sinks): `impl` +0x200 -> +0x210 |
| ControlMap: number of input contexts | 17 | 18 | 18 |
| ControlMap: context stack / enabledControls / saved copy | +0x100 / +0x118 / +0x11C | +0x108 / +0x120 / +0x124 | as AE |
| input context "favorites" / "none" | 16 / 0x12 | 17 / 0x13 | 17 / 0x13 ("none" is inferred from the count) |
| BSInputDeviceManager::devices[] | 4 | 4 | 6, later members +0x10 |
| input queue head read by PollInputDevices | +0x380 | +0x380 | +0x558 |
| default objects: count / flag array | 364 / +0xB80 | 366 / +0xB90 | 372 / +0xBC0 |
| ExtraDataList, allocation size | 0x18 | 0x20 | 0x20 |
| TES::worldSpace | +0x140 | +0x148 | +0x148 |
| bhkWorld: members from +0xC5E8 | | base | +0x108 |

CombatController below +0x68: group +0x00, state +0x08, inventory +0x10, blackboard +0x18, behavior +0x20, attacker handle +0x28,
target handle +0x2C, previous target +0x30, hide byte +0x34, style +0x38, "ignoring combat" copy +0x42, inactive +0x43.
A project table once put the group at +0x10. The constructor and several readers say +0x00.

The new ControlMap context (index 16, "Creations Menu") is INSERTED, so index 16 means something else on SE.
The new default objects are inserted too: indexes below 188 mean the same on all builds. AE adds HMCC (363) and HMAE (364) before
MHFL (363 on SE, 365 on AE). 1.7.104 inserts at 188 and again from 263.

## Layouts that are the same on AE and 1.7.104

Trust: READ, member by member. Useful as one offset table for both. (Offsets of `Actor` above.)

| object | offsets |
|---|---|
| AIProcess (0x140) | middle-high data +0x08, high data +0x10, currentPackage +0x18 (pointer +0x20), process level +0x137 |
| MiddleHighProcessData (0x338) | run-once package +0x58, commandedActors data +0x100 / count +0x110 (element 0x10: handle, ActiveEffect*), left hand +0x220, furniture idle +0x228, torch timer +0x2C4 |
| HighProcessData (0x478) | movement speed +0x88 (3 floats), cached height +0x1E4 |
| ProcessLists | high actor handles data +0x30, size +0x40 |
| CombatGroup (0x168) | targets array +0x08 (stride 0xA8, handle first), lock +0x160 |
| MagicCaster | desiredTarget +0x20, currentSpell +0x28, state +0x30, casting timer +0x34 |
| ActiveEffect | spell +0x40, elapsed seconds +0x70, flags +0x7C (bit 18 = dispelled) |
| TESObjectREFR | angle +0x48, position +0x54, parent cell +0x60, loaded data +0x68, extra list +0x70, scale +0x98 |
| TESObjectCELL | flags +0x40, state +0x44, navmeshes +0x80, spin lock +0x120, worldspace +0x128 |
| UI | menu map +0x128, pause count +0x160; IMenu flags +0x1C (0x40 = on the stack) |
| TESDataHandler / TESFile | files +0xD60 / compile index +0x478, light index +0x47A |
| forms | ammo projectile / flags / damage +0x110 / +0x118 / +0x11C; weapon data +0x168, crit +0x1A0; armor rating +0x200; spell data +0xC0; effect data +0x68; NPC perks +0x140, count +0x148 |
| input events | InputEvent device +0x08, type +0x0C, next +0x10; ButtonEvent user event +0x18, id +0x20, value +0x28, held +0x2C; mouse and thumbstick x / y +0x28 / +0x2C |
| Renderer (singleton AE 411393, SE 524907) | data +0x10; from the singleton: forwarder +0x48, context +0x50, windows +0x58, first swap chain +0x70 |

Also unchanged on all builds: ActorMagicCaster (0x100), MagicCaster (0x48), NonActorMagicCaster (0x68), every `CombatMagicCaster*`,
`CombatInventoryItem*` and behavior tree class, CombatAimController, CombatTargetSelector, TESPackage, TESWorldSpace, NavMesh and the Havok behavior classes.

## 1.7.104: other changes

Trust: READ. No install was used.

- The exe is not encrypted (`.text` entropy 6.03; a packed exe measures 8.0). md5 113faeb71fd8f62b26d0c8627299ab40.
- Only two classes change their layout: `PlayerCharacter` and `SkyrimVM`. Found by comparing the RTTI base class lists of 8,557 classes.
- AE and 1.7.104 were compared at 241 hooked slot functions: 239 are identical. The other two (`Update` of Character and PlayerCharacter) differ in
  stack variables and player fields. So an AE offset inside a function is valid in 1.7.104.
- Event types 6, 7 and 8 are appended. Device "none" is 7 (was 5), Kinect is 8 (was 6). Keyboard, mouse, gamepad stay 0, 1, 2.
- `UI_MESSAGE_TYPE` 13 is a new type; `kChatterEvent` is 14 (was 13).
- `PlayerInputHandler` and `MenuEventHandler` have two more virtual functions from slot 2 on.
- `ExtraDataList::GetRuntimeSize()` of CommonLibSSE-NG 3.7 has no 1.7.104 case, so `new ExtraDataList` ends the game. Use `malloc(0x20)` and the engine
  constructor.
- Stock CommonLibSSE-NG 3.7.0 cannot load there at all: it stops with `Unsupported address library format: 5`.

**No id table exists for 1.7.104 from the Address Library.** The [MIT fork](commonlib-mit-fork.md) of CommonLib compiles its own table into the DLL, with AE ids as keys
(revision 5: 17,792 records, 16,543 with an address, 1,249 known to be absent). An id that is missing there is fatal at start-up. Everything outside
that table must be a plain RVA. AE ids that needed a plain RVA in Harbinger: 12017, 17201, 18102, 19784, 24673, 33231, 33235, 33239, 33261, 36550,
36960, 37172, 37348, 37577, 38536, 38746, 39144, 39145, 44396, 44672, 44673, 44699, 44703, 44705, 44725, 44804, 46888, 47191, 47195, 47196, 47307,
47532, 49170, 50675, 56194.

## GOG 1.6.1179: the same engine as Steam 1.6.1170

Trust: READ, by comparing the two executables. Never run on a GOG install.

- 418,099 ids are in both libraries. Of 209,402 functions 944 differ, of 169,254 pointers 139 differ. No layout change was found.
- Different: Steam input and virtual keyboard are gone, store / Creations / online code, two more console commands, two Direct3D release bugs fixed.
- Ids that CommonLib names and that differ: 77235 `Renderer::RequestWindowResize` (missing), 77245 `Renderer::Begin`, 84469 `BSScaleformImageLoader::AddTexture`,
  vtables 215710, 246983, 255896, 255898, 255953, 256077.
- Library file: `versionlib-1-6-1179-0.bin`. The exe was never encrypted.
- 686 of the 9,413 AE ids that CommonLib 3.7 names are in neither library: fatal on 1.6.1170 as well.

## How to carry an address to another build

Trust: PROVEN as a method. It carried 345 rows and found real mistakes.

**AE -> 1.7.104 or GOG (nearly the same compile).**

1. Take the AE bytes of the function. Replace the targets of relative calls and jumps and the RIP displacements by wildcards. Keep everything else exact.
2. This signature must hit exactly ONE place in the new `.text`. Zero or two hits means "not found", never "take the first".
3. The shift must fit the shift of the neighboring functions.
4. Callers, strings or RTTI must agree where they exist. One signal alone is never enough.
5. An identical body also proves every offset, size and constant in it.

**AE -> SE (another compile).** Do not compare bytes. Compare the ORDER of the direct calls, with every callee turned into its library id, the slot
numbers of virtual calls, the constants and the struct offsets. All must line up. Expect other inlining, other call-site offsets, more small thunks.

**Vtables.** Walk the RTTI: type descriptor name, then the CompleteObjectLocator (signature 1, its self-RVA equals its own place), then the pointer before
slot 0. Then look the RVA up in the library backwards. On 1.7.104 some classes have extra bases: choose the vtable by the name of the base part, not by order.

**Global data.** Find it through a function that reads it. Never add the shift of a neighbor.

**Class layouts after a game update.** Compare the RTTI base class lists of every class first: a new base moves the class's own members. Then compare
the constructor stores and the readers of each class you use, instruction by instruction.

## Dead ends

- "Take the address of 1.6.1170 and add the difference of the neighbor." It works often enough to be believed, and then fails without a sign.
- "The library family check (`IsAE`, `IsSE`) is enough." See above: unknown builds land in the SE branch.
- "The SE body must look like the AE body." Shield, Torch and Melee score slots are right on SE and look different.
