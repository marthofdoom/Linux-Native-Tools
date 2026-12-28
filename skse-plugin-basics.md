# SKSE plugin basics: events, threads, messages, form lookup, logs

What a native plugin can listen to, on which thread its code runs, how plugins talk to each other, and where the log goes. Skyrim SE/AE; PROVEN on 1.6.1170 unless a line says otherwise.
Library bugs that crash in your own DLL: [commonlibsse-ng-traps.md](commonlibsse-ng-traps.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Which thread am I on?

| Code | Thread |
|---|---|
| `SKSE::GetTaskInterface()->AddTask`, game running | **a job worker, NOT the main thread** (PROVEN by crash stacks) |
| `AddTask`, game paused | the main thread (READ) |
| `kDataLoaded` | the data-load thread, NOT the main thread (PROVEN by logged thread ids); it ends when loading ends |
| `kPreLoadGame`, `kPostLoadGame`, `kInputLoaded` | main thread (READ) |
| `PlayerCharacter::Update`, vtable slot 0xAD | main thread, once per frame (PROVEN) |
| `Character::Update`, slot 0xAD of the other vtable | several workers at once (PROVEN) |
| a `Present` hook | the render thread |

An AddTask body that queues another task lands on a worker again, one drain later.
In a crash log such a task shows as `skse64 task delegate -> Job_Post_process -> BSJobs::JobThread`.

**The way to the main thread:** `write_vfunc` on `RE::VTABLE_PlayerCharacter[0]`, index 0xAD (`Actor::Update(float)`), draining a queue guarded by a mutex (SHIPPED: MFO and Harbinger,
1.6.1170). It costs nothing per NPC. The slot differs on VR: do not install it there.
To ask "is this the main thread?", compare with `RE::Main::threadID` (+0x28), not with the thread on which `kDataLoaded` came.

| Must be on the main thread | Fine on a worker |
|---|---|
| `PickUpObject`, `Activate`, anything that changes 3D or a cell | moving items out of a CONTAINER |
| every equip and unequip | |
| **moving items out of an ACTOR**: a worn item is unequipped on the calling thread (READ) | |
| reading inventories and active effects: lists without locks (READ) | |

An older version of this page called all inventory transfers safe on a worker. That holds for a container as the source only.

In anything that runs later, keep actors by handle and values by copy. Never keep a reference.

### Walking references near an actor

Use the cell: `GetParentCell()->ForEachReferenceInRange(...)`, when `IsAttached()`. It takes the cell's lock and touches nothing else.
**Do not call `RE::TES::ForEachReference` / `ForEachReferenceInRange`** on AE. This page once explained their crash as a race with cell streaming.
The cause is a layout error: CommonLib reads `TES::worldSpace` at +0x140, on AE and 1.7 it is at +0x148 (PROVEN by two crashes, one on the main thread).

## Events you can listen to without a hook

Register on `RE::ScriptEventSourceHolder`. Let the sink only queue the work.

| Event | Contents | Notes |
|---|---|---|
| `TESEquipEvent` | actor, baseObject, uniqueID, equipped | `uniqueID` 0 for plain items; synchronous |
| `TESSpellCastEvent` | object, spell | also for lesser powers; one press can send several, ignore repeats for about 400 ms |
| `TESDeathEvent` | actorDying, actorKiller, dead | comes twice; act on `dead == true` |
| `TESCellAttachDetachEvent` | reference, attached | once per REFERENCE, loose world references only; items on racks and in display cases can be missed |
| `TESContainerChangedEvent` | | `uniqueID` = the id in the new container; what it misses: [inventory-containers-and-vendors.md](inventory-containers-and-vendors.md) |
| `SKSE::CrosshairRefEvent` | crosshairRef | through `SKSE::GetCrosshairRefEventSource()` |

`RegisterForActorAction` (Papyrus) sends events for every actor in the loaded area: [papyrus-at-runtime.md](papyrus-at-runtime.md).

## Find a form

- `RE::TESDataHandler::LookupForm<T>(localID, "Plugin.esp")` at `kDataLoaded`. A missing plugin should switch off one feature and write one log line.
- **`LookupForm<T>` returns null for every base class**, such as `TESBoundObject`: it compares `T::FORMTYPE`, and those classes have none. It compiles and fails for 100 % of the
  forms. Use concrete record classes, or `LookupForm(id, plugin)` and then `->As<RE::TESBoundObject>()`. `LookupFormRaw<T>` makes the same test. `TESForm::LookupByID<T>` does not have this fault.
- When you resolve a table, count the failures per reason. One total hides "every single row failed".
- In marthofdoom's CommonLib fork a missing Address Library id ends the game. Check all ids for all supported versions at build time.
- Text and numbers in files: `std::to_chars`; printf-style output follows the user's locale.
- Build data into the DLL (generate a constexpr header from the design data) instead of reading a file at runtime: no path to break, no drift.

## Messages between plugins

SKSE keeps listeners in one bucket per SENDER.
- `RegisterListener(callback)` means "messages from SKSE" only.
- `Dispatch(type, data, len, receiver)` walks only the sending plugin's own bucket; `receiver` filters inside it. A directed message never reaches a listener that was registered for SKSE.
- **To receive requests from any plugin: `RegisterListener(callback, nullptr)`**, and test your own message type first; the SKSE messages arrive there as well.
- The receiver's name is the plugin name in its SKSE version data, compared without regard to case.
- The usual alternative is an exported function: `GetModuleHandle` + `GetProcAddress("RequestPluginAPI")` (TrueHUD, TDM and Precision do this).

## Call a vanilla Papyrus function from C++

PROVEN in released builds:
- `vm->DispatchMethodCall2(handle, "Actor", "Method", args, callback)` (or `"ObjectReference"`) reaches a vanilla native by class name. No script has to be attached.
- Handle: `vm->GetObjectHandlePolicy()->GetHandleForObject(formType, form)`. Compare with `EmptyHandle()`; it is not zero.
- `RE::MakeFunctionArguments` returns a raw `new`: hold it in a `unique_ptr`.
- The call is asynchronous; a result comes only through a callback object. Simpler for data: register your own natives, dispatch one call to your script, and let the script push its result.

## Where the log goes is your choice

1. `Data/SKSE/Plugins/<Mod>.log`, a path relative to the game: under MO2 it lands in the profile's **overwrite** folder, next to the logs of many other plugins.
2. `SKSE::log::log_directory()`: in the Proton prefix, `My Games/Skyrim Special Edition/SKSE/`, or `My Games/Skyrim Special Edition GOG/SKSE/` for GOG.

Plugins built with the old CommonLibSSE-NG 3.7.0 from the colorglass registry wrote to `My Games/Skyrim.INI/SKSE/` in some prefixes. After a move to a newer build the old file stays there and looks
current. **Check the version line in the log, not only that a log exists.** Finding logs: [deploy-and-logs.md](deploy-and-logs.md#read-logs).

## Reading a crash log: the named mod may be innocent

A crash logger names the innermost frame for which it has a SYMBOL. A mod named there may own only a return address on the stack, not the faulting instruction.
