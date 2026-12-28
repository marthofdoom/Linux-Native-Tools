# Reading and patching a whole load order with Mutagen

What a C# patcher needs to see every plugin, find the winning record, and write a clean patch, on Linux without a virtual file system. Skyrim SE, PROVEN unless a line says otherwise.
Getting a patcher found, built and run by Synthesis: [synthesis-on-linux.md](synthesis-on-linux.md). What to patch and what not: [load-order-agnostic-esp.md](load-order-agnostic-esp.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Build the load order yourself

**Synthesis's `state.LoadOrder` leaves out the Creation Club plugins** that are not in `plugins.txt`; on an Anniversary Edition install that is all of them (0 of 74 listed). One patcher lost 24 % of its content that way, and one whole enchantment family.
1. Base masters (Skyrim.esm to Dragonborn.esm). They are not in `plugins.txt` either.
2. `Skyrim.ccc` from the game folder.
3. `plugins.txt`: lines that begin with `*` are enabled, in load order.
4. **Leave out your own output**, or the patch grows with every run.

Files under MO2 without its virtual file system: `modlist.txt` has the highest priority FIRST, `+` lines are active; the first hit in `mods/<name>/` wins, the game's `Data` folder is the last resort.
A load order of 3,418 plugins opens in about 1.5 s. Every overlay keeps its file open: `ulimit -n 8192`.

## Find the winning record

`ModListing<ISkyrimModGetter>` per plugin -> `LoadOrder` -> `.PriorityOrder.<Group>().WinningOverrides()`; `ToImmutableLinkCache()` resolves links across masters.

Check a patch without installing it: put the new plugin into its place in the list, append the patch, and print the winning record again.

## Write the patch

- `GetOrAddAsOverride(getter)` copies a record into your mod; `WriteToBinary(path)` works out the masters. **The file name must equal the ModKey.**
- `IsSmallMaster = true` sets the ESL flag: only on your own output, never on Synthesis's shared `state.PatchMod`.
- **Do not pass results through keywords that you add to other mods' records:** the next override drops them. Write data rows of your own.
- `IGetIsObjectTypeConditionDataGetter` hides its parameter. Read the form type by reflection.

## Linux: fewer records than on Windows

Mutagen running natively on Linux does not resolve references to a plugin whose name is written with other upper and lower case than the file. The same patcher on the same load order found 4,139 items natively and 5,392 under Proton.
**Check a patcher under Proton or on Windows**, or you chase a fault that is not there. Proton does not pass the program's console output on: read the files it writes.

To run a Windows build of a patcher under the game's own Proton prefix (PROVEN):
```
STEAM_COMPAT_DATA_PATH=<library>/steamapps/compatdata/489830 \
STEAM_COMPAT_CLIENT_INSTALL_PATH=<Steam folder> \
"<Proton folder>/proton" run <patcher.exe> <arguments, with paths as Z:\...>
```
As a parity check, compare its output byte for byte with that of another build of the patcher on the same load order.

## Distribution

A single-file self-contained exe sets off virus scanners and the quarantine of Nexus. A Synthesis git patcher avoids that.
