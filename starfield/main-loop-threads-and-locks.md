# Main loop, threads, locks

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## One call per frame on the main thread

Trust: PROVEN in two plugins (its counter equals the engine's frame counter) and SHIPPED (marth Loot Fix 1.0.0).

Hook the **call site 0x1888504**: the first call in the main-loop pass 0x1888410 (99406), at +0xF4, bytes
`E8 C7 FA 04 01`, to the command-queue run 0x28D7FD0 (139493).

- Gate it: go on only when `GetCurrentThreadId()` equals `[0x5E71700]` (883601), the main thread id, and, if you must not run
  twice, when the frame counter `[0x58D5870]` (810311) has changed. The counter goes up at 0x1888ACC.
- It does **not** run in a loading screen. 0x18891E0 runs instead, chosen by the fields +0x458 and +0x44C of the main
  object (READ). It does not run while the window is inactive either.
- Check the bytes of the call site, never the entry of the callee: SFSE has detoured it.

## Order of work inside one pass

Trust: READ. The frame counter, the save/load step and the console drain are PROVEN by hooks there.

| Order | Address | What happens |
|---|---|---|
| 1 | 0x1887C90 | frame time |
| 2 | 0x1888504 | command-queue run: SFSE tasks, and the frame hook above |
| 3 | 0x18889CB -> 0x18844B0 -> 0x18501B0 | save and load requests; the running clock (0x1884785) |
| 4 | 0x18842A0 | job |
| 5 | 0x1888ACC | frame counter + 1 |
| 6 | 0x1884350 | job |
| 7 | 0x1889115 -> 0x1885CB0 (99398) | the frame proper, below |

Inside step 7: test for a game reset at +0xC7 (0x1885D77); console queue drain at +0x677 (0x1886327 -> 0x1EA3130); deferred
commands at 0x1886508 -> 0x18BD1D0; the renderer through 0x188B800.

## Deferred commands: a kill does not act at once

Trust: READ, then PROVEN by a test in game.

`Kill` 0x18BEAE0 (99976) and parts of the equip, add-item and perk paths **queue** their work when they are called outside the
deferred-command drain 0x18BD1D0 (99961; the one with a time budget; 0x18BD310 (99962) drains all). The
effect is there one pass later. So a test must wait a frame before it looks.

Two globals that are easy to confuse:

| Global | Meaning |
|---|---|
| `[0x5E71700]` (883601) | the main thread id. Written once at start-up (0x1898895) |
| `[0x5F43DC8]` (923104) | the owner thread of the drain's **lock**. Outside the drain it is 0. Engine code compares it to ask "am I inside the drain?" |

The byte 0x58D585E (810305) switches the deferring of kills.

## Which lock functions to use

Trust: READ. The two write pairs are PROVEN in use; 0x22CC3D0 and 0x2C45A0 are SHIPPED (marth Loot Fix 1.0.0, for the
inventory lock).

A lock is 8 bytes: owner thread id at +0, lock word at +4.

| Function | Id | Meaning |
|---|---|---|
| 0x22C8D10 | 123819 | exclusive, recursive for its owner. Used by the planet content manager (lock at manager +0x300) |
| 0x2B6720 | 35640 | release of the row above |
| 0x22CC3D0 | 123863 | write lock, recursive for its owner. Spins about 100 pauses, then sleeps in `WaitOnAddress` |
| 0x2C45A0 | 35983 | release of the write lock |
| 0x22CC350 | 123862 | read lock. Right for the planet state and the form arrays, **wrong** for the planet content manager's +0x300 |

Take the pair that the object's own code takes. The function that releases the read lock is not recorded here.

## Vanilla deadlock: a second world change right after a load

Trust: the hang is PROVEN (several unattended runs, two job threads at 100 % CPU). The cause is READ.

1. The planet update 0x17DF210 (97898) takes the planet state's write lock (`[0x5FD9C30]` +0x24).
2. Below it, 0x18B1B40 (99826) busy-waits until the content manager's pending counts at +0x348 and +0x34C are 0.
3. The queued request that would count them down, 0x18BBF00 (99940), needs the read lock of the same object.

If a request is still queued when a second world change starts, both wait forever.

- **Seen with** `coc` directly after a load. It is more likely when a plugin does heavy clean-up in the load request: 5 of 6
  trips, against 0 of 17 without that work.
- **Avoid it:** let the world settle for some seconds after a load before the next `coc`, `cow` or landing, and do no long
  work at the load request.
- **Not the cause:** a damaged save. Deleting the save changed nothing.

## Threads on which the engine calls common places

Trust: PROVEN (thread ids were logged), unless the row says otherwise.

| Event | Thread |
|---|---|
| save requested by a script (`SaveGame` part 1, 0x18425D0) | main |
| save from the system menu | not seen. READ: it starts in the UI tick. CLAIMED (inferred): that is normally a frame-job worker |
| `MapMarkerDiscoveredEvent` | worker threads (4 of 4) |
| `ObjectScannedEvent` | not seen |
| site creation 0x18AB8D0 (99802) through block creation | worker threads |
| a console line run by the drain | main |
| a load, worker part 0x1841610 (98642) | the load's worker thread, while the main thread waits |

Write event sinks and creation hooks for **any** thread: copy plain values, push them to a queue, and work on them in the
frame hook.
