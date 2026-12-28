# Which thread runs what in Skyrim, and what you may touch there

Hooks, SKSE messages and SKSE tasks arrive on different threads. This page says which, and which engine data is unsafe to read or write from them.
Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104. Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words).

## The short answer

| your code runs from | thread | trust |
|---|---|---|
| `PlayerCharacter::Update` (slot 0xAD) | main thread, once per frame. **The place for main-thread work** | PROVEN |
| `Character::Update` (slot 0xAD) | several worker threads at once | PROVEN |
| `UpdateCombat` (slot 0xE4), combat tree nodes, item and caster slots | combat worker threads, several actors at once | PROVEN |
| SKSE `AddTask`, game running | a worker thread (job "Post process") | PROVEN by crash stacks |
| SKSE `AddTask`, game paused | main thread | READ |
| SKSE message kDataLoaded | **the data load worker, NOT the main thread** | PROVEN |
| kInputLoaded, kPreLoadGame, kPostLoadGame | main thread | READ |
| input polling on 1.6.1170 | a thread of its own | PROVEN by crash stacks |

SKSE messages, events and tasks in general: [skse-plugin-basics.md](skse-plugin-basics.md).

Not traced: SKSEPluginLoad, kNewGame, the thread of a Papyrus `Actor.StopCombat`.

## Main-thread rules

Do these ONLY on the main thread:

- equip, unequip, and every item transfer whose SOURCE is an actor, dead or alive (see below);
- quest alias fills and evictions;
- anything that builds or removes 3D, cells, references;
- reading inventories, worn armor, gold and active effects (next section);
- CastSpellImmediate copies, summon counts, armor base factor.

Pattern: a queue with a lock, emptied once per frame from `PlayerCharacter::Update`. Workers put requests in and read finished copies.

**The main-thread hook is not a quiet moment.** The player's update runs beside the NPC updates, not after them.

### Which thread is "main"?

`RE::Main +0x28` holds the thread id (window +0x18, instance +0x20). Singleton: AE 403449 0x31872C0, SE 516943 0x2F26BF8, 1.7 0x3230530. **Never learn "the main thread" from the thread kDataLoaded arrived on**: that worker
ends when loading ends (field log: kDataLoaded on 1908, frames on 1364).

| function | SE | AE | 1.7 |
|---|---|---|---|
| WinMain | 0x5ACBD0 | 0x63E970 | 0x651300 |
| Main constructor / stores the thread id | 0x5ACC20 / 0x5AD88A | 0x63EB50 / 0x63F7FE | 0x6514E0 / 0x65218E |
| init, starts the data load thread | 0x5AEC80 | 0x641190 | 0x653B40 |
| Main::Update | 0x5B2FF0 | 0x645EA0 | 0x658870 |

SKSE sends kDataLoaded from that load thread (SE 0x5B0508, AE 0x642FC7 in 36553).

## Data that workers must not even read

Trust: READ (writers and list types on three builds). The overlap itself was not caught in the act.

- `changes->entryList` and each entry's `extraLists` are lists without a lock. `GetInventory`, `GetInventoryCounts`, `GetWornArmor`, `GetGoldAmount` walk them. A node is freed when a stack becomes empty.
- `GetActiveEffectList` and `HasMagicEffect` walk another one.
- The cell's spin lock protects only the cell's list of references.
- So copy what you need on the main thread into plain values, and let workers read the copy.
- `HasMagicEffect` (AE 34517, SE 33733) tests no flags: an effect that is inactive or already dispelled still counts.
- `Actor::GetHeight` and the bound functions (slots 0x73, 0x74) write process globals. On a worker use the cached height of the high process, or OBND z x scale.
- `inventory entry` pointers live only as long as the map that `GetInventory` returned. Keeping one crashed (PROVEN).

### Taking an item from an actor runs the whole unequip

Trust: READ on three builds. The fix followed a real freeze.

`Actor::RemoveItem` (AE 37797) -> `TESObjectREFR::RemoveItem` (19689) -> `InventoryChanges::RemoveItem` (16059) -> `UnequipObject` (38901) at once, on the calling thread, if the copy is worn. Then by type
(AE 16067 0x22CA20, SE 15828 0x1E0020, 1.7 0x232330):

| type | on the calling thread |
|---|---|
| armor | sets the "3D must update" flag, calls WornArmorChanged (slot 0x121) |
| torch, ammo | removes torch or quiver from the body at once |
| weapon | the only one with a thread test: queues a task when not on the main thread |
| all | clears the worn mark, writes the count, merges and FREES equal stacks |

It also re-arms a living NPC and marks his combat inventory dirty. An older note here said "a transfer does not touch 3D, so it is safe on a worker". That is true only when the source is a container.

## The combat controller can be freed while you read it

Trust: READ on SE and AE.

`Actor::StopCombat` frees the CombatController at once, on whatever thread, without a lock or reference count ([starting-and-ending-combat.md](starting-and-ending-combat.md#ending-combat)).
Reading the POINTER of another actor is safe. Reading THROUGH it races. A check after the read does not help: the first access is already the fault. `IsInCombat` (slot 0xE3) reads through it too.

What works: from your UpdateCombat hook write what others need (in combat, number of foes, target id) into atomics. Clear them from a StopCombat hook. Everybody else reads only those.

Groups are deleted once per frame on the main thread, without a reference count.

## The jobs of a frame

Trust: READ (job tables AE 0x2011920, SE 508691 0x1DEE210).

TES animation, combat manager, ..., actor update (every NPC's slot 0xAD), actor movement, detection, ..., combat and magic (one UpdateCombat job per group member), ..., process lists, pathing, AI that is not render-safe (detection
listener), post process (engine task queue, then SKSE tasks), poll controls.

- Job "combat and magic": AE 39065 0x6D2920, SE 38109 0x640250. "Post process": AE 39092 0x6D34B0, SE 38136 0x640DB0.
- The thread that hands out jobs also runs some while it waits.
- SKSE runs its tasks directly after the engine's own queue (AE 36891 0x654880, SE 35916 0x5C1BE0, 1.7 0x667270). That queue has two callers: the post process job, and Main::Update while the game is paused.
- Not settled: whether a barrier separates "combat and magic" from "post process".

## Engine locks

| lock | functions | trust (1.6.1170) |
|---|---|---|
| `BSReadWriteLock`: writer thread id +0x00, count +0x04 (bit 31 = write) | LockForRead AE 68233, SE 66976; UnlockForRead 68239 / 66982; LockForWrite 68234 / 66977; UnlockForWrite 68240 / 66983 | SHIPPED |
| `BSSpinLock`: owner thread id +0x00, count +0x04 | | READ |

A thread that holds the read / write lock may read again. Readers leave no owner, writers get no preference, waiting is Sleep(0), later Sleep(1). Do not take another lock while you hold one.

**Form lookups of CommonLibSSE-NG 3.7.0 hold no lock** although they look as if they did:
[commonlibsse-ng-traps.md](commonlibsse-ng-traps.md#7-form-lookups-hold-no-lock-in-370).

| | AE | SE | 1.7 |
|---|---|---|---|
| all forms: map / lock | 400507 0x20FBB88 / 400517 0x20FC018 | 514351 0x1EC3CB8 / 514360 0x1EC4150 | 0x21A3808 / 0x21A3C98 |
| editor ids: map / lock | 400509 0x20FBFE0 / 400518 0x20FC020 | 514352 0x1EC3CC0 / 514361 0x1EC4158 | 0x21A3C60 / 0x21A3CA0 |
| the engine's lookup by id / editor id | 14617 0x1E01A0 / 14618 0x1E0250 | 14461 0x194230 / 14462 0x1942E0 | |

`AddObjectToContainer` sends its event at once. If your event sink takes a lock you hold, the thread waits for itself.

## Walking references near an actor

`RE::TES::ForEachReference` and `ForEachReferenceInRange` crash on AE because of a wrong layout, on ANY thread:
[commonlibsse-ng-traps.md](commonlibsse-ng-traps.md#8-tesforeachreference-crashes-on-16x-and-looks-like-a-race). Walk the actor's own parent cell instead.
