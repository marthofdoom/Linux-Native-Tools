# Papyrus at runtime: events that never come, calls that wait, data that stays in the save

Behavior of the script engine that compiles fine and then fails in game. Skyrim SE/AE, PROVEN unless a line says otherwise.
Compiling on Linux: [papyrus-on-linux.md](papyrus-on-linux.md). Calling Papyrus from C++: [skse-plugin-basics.md](skse-plugin-basics.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## An event is registered and never comes

powerofthree's Papyrus Extender sends its per-form events (`RegisterForWeaponHit` and similar) only to scripts on an **ObjectReference, an ActiveMagicEffect or a ReferenceAlias**. On a Quest script the registration succeeds and nothing ever arrives.
Put the script on a hidden constant ability. `RegisterForHitEventEx` reports hits ON the registered reference.

## The menu page appears, but its controls never change

- **A stub without the default parameter.** `SKI_ConfigBase` functions such as `SetSliderOptionValue` end with `bool a_noUpdate = false`. A stub without it compiles, and the VM then rejects the call because of the number of arguments; the only trace is a line in `Papyrus.0.log`.
  How to write stubs: [papyrus-on-linux.md](papyrus-on-linux.md).
- **A call into a busy script waits for its lock.** A menu handler that asks a quest script which sits in a long update loop repaints only when that loop ends. Keep the repaint inside the menu script (read a global, set the option's value) and call the quest afterwards.

## Frame rate drops with many NPCs around

SKSE's `RegisterForActorAction` sends events for ALL actors, and the registration stays in the save after you take the call out of the script: [papyrus-on-linux.md](papyrus-on-linux.md#event-registrations-live-in-the-save).
The cost is the dispatch, so leaving the handler early does not help. Native replacement: a `TESSpellCastEvent` or `TESHitEvent` sink that filters for the player and sends one mod event.

## A SkyUI menu keeps its old name and pages after an update

Assign `Pages` and `ModName` again in `OnConfigOpen()`. `setstage SKI_ConfigManagerInstance 1` does not refresh them. Details and what else failed: [papyrus-on-linux.md](papyrus-on-linux.md#an-mcm-shows-its-old-title-or-tabs-on-an-existing-save).
Show the version in the menu's header with `SetTitleText` in `OnConfigOpen`; then "did my update arrive?" is answered at a glance.

## Small facts

- There is no getter for the maximum of an actor value. Calculate `GetActorValue / GetActorValuePercentage` (READ).
- Papyrus `Sound.Play` on a 2D UI sound is silent.

## Members of the VirtualMachine that matter for script health

From the CommonLibSSE-NG header of August 2026 (READ, not run). Each table has its own spin lock: copy under one lock at a time and work on the copy.

| Member | Offset | Use |
|---|---|---|
| `attachedScripts` | 0x93A8 | handle -> attached scripts. **This is the live registry** |
| `objectTable` / `arrayTable` | 0x9448 / 0x9478 | filled ONLY while a save is loading, although generated online documentation describes them as live |
| `objectTypeMap` | 0x158 | script definitions |
| `allRunningStacks` | 0x9320 | running stacks |
| `waitingLatentReturns` | 0x9350 | |
| `frozenStacks` / count / state | 0x9390 / 0x9398 / 0x939C | |
| stacks to resume / suspend | 0x92F8 to 0x9310 | |
| `objectsAwaitingCleanup` / Reset | 0x93E0 / 0x9428 | the engine's own queues |
| `nextArrayToClean`, `arrays` | 0x9400, 0x9408 | cleans one array per frame |
| `queuedUnbinds` | 0x94B0 | |
| `overstressed` | 0x827C | bool; meaning not confirmed |
| `handlePolicy` | 0x90 | handle <-> FormID |
