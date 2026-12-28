# Starting, joining and ending combat for an NPC

`Actor::StartCombat` needs three arguments, joins and MERGES combat groups, and refuses some targets without a word. `StopCombat` must not be
called from the combat jobs. Also here: combat music, combat lines, and what exists only while an actor is in combat.
Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104. Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words).

## StartCombat takes three arguments

```
bool Actor::StartCombat(Actor* this /*rcx*/, Actor* target /*rdx, may be null*/, CombatGroup* join /*r8, may be null*/)
```

AE id 38561 0x6B6930, SE id 37608 0x6251B0, 1.7 0x6C93B0. Trust: SHIPPED on AE, READ on SE.

**With a two-argument declaration the game crashes:** `r8` keeps garbage and the engine reads `[r8+0x30]`. Always pass the third argument, null if you have
no group. CommonLibSSE-NG 3.7.0 does not bind this function.

### What it refuses

Trust: READ on AE and SE.

| case | result |
|---|---|
| `target == this` (AE 0x6B69B3, SE 0x625231) | refused |
| this actor is dead, unconscious or restrained; the target is dead | refused |
| too far away (its own distance test) | refused. The limit was not read. That this test refused the one case seen in game (a target at 2,792 units: the call returns, no fight) is only CLAIMED, the log does not say which test stopped it |
| one engine-global actor (AE id 401069, SE id 514905) | refused |
| no target and no group | builds no controller |
| `actor->currentProcess` is null | **crash.** No test in the engine: test it yourself |
| the target is not an actor (a marker, a chest) | **not refused.** The engine reads past the end of the object. Never pass one |
| target is the player | a branch of its own (AE 0x6B6AFE): crime and hostility bookkeeping, one process flag |

### Side effects

- It re-arms the actor: a direct weapon equip that does not go through the item choice of the combat AI.
- The whole body runs under one global spin lock (AE 0x6B6A85 to 0x6B6D88), so calling it from the main thread is allowed.
- On an actor already in combat it writes into the running controller. Do not call it while a queued StopCombat for that actor waits.
- The new controller can stay `inactive` (+0x43) for a while. `IsInCombat` (slot 0xE3) says false in that time, and no caster object is built.
- A foe the actor has not detected is lost again within a second:
  [combat-target-selection.md](combat-target-selection.md#lost-targets-one-function-decides-for-the-whole-group).

## There is no "combat with nobody"

Trust: READ.

An actor is in combat exactly when it has a `CombatController`. The controller needs a target or an existing group. Combat inventory, combat items,
casters, the magic context and all combat nodes hang on the controller. Out of combat none of them exists. Outside a load the controller is built only by
`CombatManager` (AE 46873 0x83D180 for a target, 46874 0x83D2C0 for a group; SE 45573, 45574), and only StartCombat calls these two.
So every way into combat (detection, a hit, an ally, a script, a mod) goes through this one non-virtual function. It has ten callers per build.

## Joining a group merges the groups

Trust: PROVEN in a field log (a private target reached an ally's fight), READ for the addresses.

| the actor has | arguments | what happens | AE |
|---|---|---|---|
| no controller | a group | he JOINS the group and gets its targets | 0x6B6CB7 calls the join |
| no controller | a target, no group | a new group for the two | 0x6B6CD0 calls 0x83D180 |
| a controller | another target | the target is set, no join | 0x6B6D5F calls 0x559150 |
| a controller | a group; target null or his current one | the join again: his WHOLE old group is merged into the new one | 0x6B6D78 calls the join |

| function | AE | SE | 1.7 |
|---|---|---|---|
| join `(CombatManager*, Actor*, CombatGroup*)` | 0x83D2C0 | 0x7A5FA0 | 0x8521A0 |
| merge `(new group, old group)`, one caller: the join | 0x804A80, called at 0x83D325 | 0x76B160, called at 0x7A6005 | |

The merge moves every target (array +0x08, stride 0xA8, count +0x18) and every member (array +0x20, stride 0x0C, count +0x30). It moves nothing and returns
false if a target of one group fails a test against the other (AE 0x803F30).

What follows:

- The engine's own "an ally is fighting, join him" call (AE 0x71C2DD, SE 0x68848E) passes a NULL target and the ally's group. On an actor who is in combat
  already, this merges his whole group into the ally's.
- A stand-in target you put into one actor's group can show up in an ally's fight a moment later, and the ally attacks it.
- To keep a group private, refuse the join for that actor at the start of StartCombat. Target and group are copied to `rsi` and `rbp` at AE +0x23 /
  SE +0x24 (`mov rbp,r8; mov rsi,rdx; mov rdi,rcx`).
- Compare groups by address only. A CombatGroup has no reference count.
- From the group alone you cannot tell who joined whom. Keep a history before you stop anybody's combat.

## Refusing combat for one actor

Trust: PROVEN on AE (first-call log line), READ on SE and 1.7.

StartCombat calls `this->IsDead(true)` (Character slot 0x99) before its lock, the re-arm and every side effect. Hook slot 0x99 and answer true only when the
return address is AE 0x6B69CA or SE 0x625248. The call is at +0x94 (AE, 1.7), +0x92 (SE). The byte sequence that holds it starts at +0x8F (SE +0x8D):
`B2 01 48 8B CF FF 90 C8 04 00 00`. The target's own `IsDead(false)` test has another return address (AE 0x6B6A0A, SE 0x625288; call at +0xD4 / +0xD2, its sequence
starts at +0xCC / +0xCA).

## Ending combat

`Actor::StopCombat` is slot 0xE5, `void(this)`: AE 0x6B70A0, SE 37613 0x625920, 1.7 0x6C9B20.

### Never call it inside a combat job

Trust: READ on three builds.

StopCombat FREES the CombatController at once (AE 0x6B7214; size 0xE0, SE 0xD8), without a lock and without a reference count, then clears the actor's
controller pointer and target. The engine never does that inside `UpdateCombat`. There it only posts message 0x2B to its task queue. So use the
engine's sender:

| | AE | SE | 1.7 |
|---|---|---|---|
| TaskQueueInterface singleton | 403759 0x31993A0 | 517228 0x2F38978 | 0x3242650 |
| sender `void(TaskQueueInterface*, Actor*)` | 36960 0x656530 | 35985 0x5C57A0 | 0x668F20 |
| poster | 36993 0x6595D0 | inline | 0x66BFC0 |
| queue flag | 381120 0x20130B8 | 509007 0x1DEF8A0 | |
| message processor (0x2B calls slot 0xE5) | 36991 0x656F30 | | |

The sender is SHIPPED on AE, READ on SE. With the queue flag clear, or a refused push, the message runs at once on the calling thread.

StopCombat has 34 call sites on SE, among them EvaluatePackage, KillImmediate and the Papyrus function. So a controller can disappear on any thread:
see [engine-threads.md](engine-threads.md#the-combat-controller-can-be-freed-while-you-read-it).
The group itself is not freed there. The CombatManager deletes empty groups once per frame on the main thread (SE 0x7A5A50 id 45570).

### Dead end, and an open question

- "Run queued StopCombat calls at the end of the outermost UpdateCombat hook." This rests on the false belief that the engine frees controllers there.
- A build that did this froze at the first combat frame after a load. Older notes blame the StopCombat call. The newer explanation is a lock the engine leaks in its
  face morph code, and that leak was PROVEN on a live frozen process. No stack was taken for the older freeze, so its cause stays open. The rule above does
  not depend on it.

## Combat music is decided once per group

Trust: READ on three builds, SHIPPED places on AE.

`CombatGroup +0x15C` is a byte: 0xFF = not decided. One second after its first run the group update writes 0, then 1 if the strength ratio is between 0.5 and
2.0, and never changes it again. The CombatManager plays battle music for a group that does not target the player only while the byte is 1. A merge copies
a decided value. The byte is saved. Write it only while the group's write lock is held. Places: "group update" rows in
[addresses-by-version.md](addresses-by-version.md#starting-running-and-ending-combat).

## Combat lines ("Never should have come here!")

Trust: READ, SHIPPED places on AE.

The first controller update calls a START step (AE 33231, SE 32484) while `controller +0x35` is 0. The line core (AE 44673, SE 43467) reads a timer at
`group +0x58 + (subtype - 55) x 8`: NormalToAlert at +0x68, NormalToCombat at +0x78. A pair {AI clock now, seconds} written there before the START step
silences that line. The core takes no lock for the timer. AI clock: AE 404125 0x319B05C, SE 517597 0x2F3A644, 1.7 0x324430C.

## Smaller facts

- `AIProcess::SetAggressor` / `GetAggressor`: AE 39145 / 39144, SE 38185 / 38184.
- Killing the last enemy ends combat before your death handler asks. Remember "was in combat" from before.
- Resetting the AI in combat (`EvaluatePackage(x, true)`) clears the combat group, and the next hit does no damage (PROVEN).

## Borrowing one part of combat without the rest

Much of the engine works only inside a state that switches on a lot more: the cast machinery needs a CombatController, and the controller brings movement,
targets and crime. You can enter such a state and refuse everything you did not come for. That is sound only if the refusal is COMPLETE. So do not ask
"which side effects can we live with". Write down every part the state switches on, name the place that refuses it, and name the holes. Do not enter the
state while a hole is open.
