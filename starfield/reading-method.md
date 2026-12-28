# Reading the exe: rules that changed a result

> Valid for any game version. Each rule was paid for by a corrected mistake. The general procedure (Skyrim, but most of it holds
> here) is on [../hook-site-verification.md](../hook-site-verification.md).

**Start:** `Starfield.exe` 1.16.244.0 can be disassembled directly from disk. Its code is not packed, so there is no SteamStub
step (READ; the address table was compared with the file itself). Load it with capstone or `objdump`, name call targets with the
[Address Library](sfse-and-address-library.md#address-library-format-5).

## Finding

1. **Derive first, compare second.** Find the address in the exe (RTTI, a masked signature that hits once, a call site), only
   then ask the library.
2. One signal is never enough. Get a second one of another kind: callee ids, a vtable slot, a string, an immediate.
3. List **all** callers, with tail jumps, vtable and pointer references. A scan for direct calls misses `E9` tail jumps.

## Understanding

4. Pairs are swapped easily (equip and unequip, set and clear, min and max). Check with one visible action in the game.
5. A global's meaning comes from its **writer**, not its reader. A "main thread id" turned out to be the owner of a lock.
6. Disassembly proves that a path exists, not that it runs. Call a hook "installed" until a log line shows a hit.
7. Write a `NOT FOUND` down. Do not write a guess down.

## Testing

8. A prediction with a number before the run ("34.0 becomes 40.0") settles more than ten logs.
9. Before you believe "the setting does nothing", check three things: does the write arrive, is it read live, is another limit
   reached first.
10. Keep a copy of the exe before every game update.
