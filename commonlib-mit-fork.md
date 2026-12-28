# CommonLibSSE-NG, the MIT fork: what differs from 3.7.0

All five mods (MFO, Harbinger/APMF, MEO, MAO, MRO) build this library since autumn 2026. How it gets into a build is in
[native-dll-via-github-actions.md](native-dll-via-github-actions.md#procedure-where-commonlibsse-ng-comes-from-and-verifying-a-symbol).
Bugs of the library that hit your own DLL are in [commonlibsse-ng-traps.md](commonlibsse-ng-traps.md); differences of the game builds
themselves in [porting-between-runtimes.md](porting-between-runtimes.md).

- Source: github.com/marthofdoom/CommonLibSSE-NG, branch `main`. Its README holds the proof for each change.
- Ancestor: upstream 3.7.0 (`c4ab853d`), plus everything upstream gained up to 2024-09.
- **Why it exists:** the maintained CommonLibSSE-NG (alandtse, 7.x) is GPL-3.0-or-later with modding exceptions, and these mods are MIT. Clean room:
  nothing is copied from the GPL line. Facts may be compared, code must not be taken into an MIT plugin.

**Trust:** SHIPPED for 1.6.1170 where one of the released mods uses the function; READ for the rest, for 1.5.97 and 1.7.104, and for
1.6.1179 (GOG), which was never run on a GOG install.

## Which build has what

| | 1.5.97 | 1.6.1170 | 1.6.1179 GOG | 1.7.104 |
|---|---|---|---|---|
| exe on disk | encrypted (SteamStub) | encrypted | plain | plain (flag NoEncryption) |
| ids | SE column | AE column | the same ids as 1.6.1170, other RVAs | AE column |
| library | `version-1-5-97-0.bin` | `versionlib-1-6-1170-0.bin` | `versionlib-1-6-1179-0.bin` | a table inside the DLL (below) |
| stock CommonLibSSE-NG 3.7.0 | loads, with [traps](commonlibsse-ng-traps.md) | loads, with traps | not checked | **can never load** |

- Address Library "format 5" (1.7.x) cannot be read by 3.7.0: `Unsupported address library format: 5`, fatal inside `SKSE::Init`. 3.7.0 also files minor
  version 7 as SE.
- Next to `versionlib-1-6-1170-0.bin` there may be a `-0-1.bin`: a trap. Id 38048 must give `0x6A35F0`.
- A gate written as "== 1.6.1170" refuses the GOG build.

## Supported versions

| Game version | Ids from | Layouts |
|---|---|---|
| 1.5.97 | Address Library `version-1-5-97-0.bin` | verified |
| 1.6.1170 | Address Library `versionlib-1-6-1170-0.bin` | verified |
| 1.6.1179 (GOG) | Address Library `versionlib-1-6-1179-0.bin` | the same as 1.6.1170, by comparing the two exes |
| 1.7.104 (Steam) | a table inside your DLL (about 280 KB), players install nothing | verified |
| other 1.5.x, 1.6.x | the Address Library | 3.7.0's values, not verified; the exact-build accessors refuse them by name |
| other 1.7.x | none: refused at load | none |

## Changes in behavior

- **`REL::Module::IsAE()` and `IsSE()` are buckets.** AE is every 1.6.x and 1.7.x. For anything verified on one build use
  `REL::Module::IsExactly(version)` with `SKSE::RUNTIME_SSE_1_6_1170`, `RUNTIME_SSE_1_6_1179` or `RUNTIME_SSE_1_7_104`.
- **An id missing from the library stops the game with a message.** 3.7.0 silently used the NEXT id's address.
  `IDDatabase::try_id2offset` is the quiet version for self-checks. `REL::SelfCheck` lets a plugin list its ids with the expected RVAs
  and refuse a hook. So check every id for every supported version at build time.
- **1.7.104:** the table is bound to the PE stamp and image size of the Steam exe. Revision 5 holds 17,792 records, 16,543 mapped and
  1,249 known absent. Call `REL::IDDatabase::RequireMitTableRevision(n)` right after `SKSE::Init`. Build with AE enabled.
- `TESForm::LookupByID` and `LookupByEditorID` really hold the engine's read lock. 3.7.0 copied the lock and held nothing, so a lookup
  from another thread could read a map while it changed.
- `REL::IDDatabase::get()` and `Module::get()` check again under their lock. 3.7.0 loaded the database a second time under readers.
- Virtual functions that return a class work (`REL::RelocateVirtual`). In 3.7.0 they overwrite the object: `Actor::QLastRiddenMount` and
  `Actor::DropObject` crashed.
- `BGSDefaultObjectManager` reads the right arrays per build. 3.7.0's `GetObject` is wrong, and `Actor::GetGoldAmount` crashes through it.
- Plugins log to `My Games/Skyrim Special Edition/SKSE/` again. PROVEN on 1.6.1170. Builds with the old library logged to
  `My Games/Skyrim.INI/SKSE/` in some prefixes; after moving, the old log file stays there and looks current.

## Compile errors on purpose

The old member was at a wrong offset on some build.

| 3.7.0 | Fork |
|---|---|
| `ControlMap` members after `controlMap[]` | `GetRuntimeData().<member>`, contexts through `GetInputContext(id)` (+8 on 1.6.1170 and 1.7.104; 18 contexts, kFavor = 17) |
| `CombatController` members from +0x68 | `GetRuntimeData().<member>` (+8 on 1.6.1170 and 1.7.104) |
| `CombatMagicCaster::GetMagicTarget` -> `void*` | -> `MagicTarget{handle, actor}` (16 bytes through a hidden slot) |
| `ControlMap::ToggleControls(flags, enable)` | third argument `storeState` (default true); calls the game's own function |
| `SkyrimVM` members | `GetRuntimeData().<member>` (+0x10 on 1.7.104: `impl` 0x200 -> 0x210) |
| `BSInputEventQueue` arrays, queueHead, queueTail | `GetButtonEvents()`, `GetCharEvents()`, ... `GetQueueHead()`, `GetQueueTail()` |

From the upstream sync of 2024-09:

- `<Windows.h>` and `SKSE::WinAPI` are gone, `REX::W32` types instead. The renderer pointers (`swapChain`, `forwarder`, `context`) are such
  types: cast them to the real D3D11 and DXGI types before you give them to ImGui.
- `std::format` and C++23; no fmt or boost of its own. `stl::to_underlying` is `std::to_underlying`.
- Every `ForEach*` callback takes a pointer, not a reference. `WriteRecord*` templates return `bool`. `Actor::IsPointDeepUnderWater` is gone.

## Silent changes (no compile error)

- `HighProcessData::subtitle` (+0x218) is now called `voiceSubtitle`; what was called `voiceSubtitle` (+0xF0) is `currentMovementType`.
- `AIProcess::CachedValueData`: `value` is at +0 and `invalid` at +4 (was `dirty` +0, `value` +4).
- `HitData::stagger` is a float.

## Wrong on 1.7.104 when used directly

| Don't | Use |
|---|---|
| `BSInputDeviceManager::devices[]` (six slots, virtual keyboard in slot 5) and its inline runtime members (+0x80 -> +0x90) | `GetDevice` |
| `BGSDefaultObjectManager::objects[i]` from index 188 | `GetObject` |
| `PlayerCharacter`'s own fields (+8) | the accessors |
| `UIMessage::type` (13 is new, `kChatterEvent` = 14) | `GetType()` |
| `SkyrimVM` bases at +0x180 and above | `AsStatsEventSource()` |

**Not handled yet:** `PlayerInputHandler` and `MenuEventHandler` gained two virtuals at slots 2 and 3, so `ProcessButton`,
`ProcessThumbstick`, `ProcessMouseMove` and `ProcessKinect` move by 2 in every subclass. The vtables of `Inventory3DManager`,
`BSGamerProfile`, `BSSystemUtility` and `BSSaveDataSystemUtility` grew.

## Port versions

Registry: github.com/marthofdoom/vcpkg-registry, one port `commonlibsse-ng` (portfile Apache-2.0, library MIT).

| Port version | Holds |
|---|---|
| 1 | 3.7.0 plus a README |
| 17 to 19 | corrections, the upstream sync, 1.7.104 |
| 20 | the 1.7.104 id table is compiled into the DLL |
| 21 | id table revision 4 |
| 22 | fix for virtuals that return a class, revision 5, `~ExtraDataList` |
| 23 | builds for a single runtime link again |
| 24 | side line: 22 plus 1.6.1179. MFO 2.11.10 and Harbinger 0.20.6 were released with it. New projects skip it |
| **25** | 23 plus 1.6.1179. MEO 1.0.22, MAO 1.0.14 and MRO 1.1.0 were released with it |

The registry only ever grows, because consumers pin its baseline. A `reference` in `vcpkg-configuration.json` is only for testing a port from
another branch.
