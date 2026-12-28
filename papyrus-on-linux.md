# Compiling Papyrus (.psc → .pex) on Linux

The Papyrus compiler is a .NET/Mono Windows exe. It runs fine under wine — but
**only wine that ships Mono**. System wine usually lacks it and fails with mono
errors. Proton's bundled wine has Mono.

Reference: `tools/compile.sh` in github.com/marthofdoom/MRO.

## The recipe

Run `PapyrusCompiler.exe` (bundled with Nemesis, or the CK tools) via Proton's
wine, pointing `WINEDATADIR` at Proton's wine share so Mono resolves:

```bash
STEAM="<Steam library>"      # for example ~/.local/share/Steam
PROTON="$STEAM/steamapps/common/Proton Hotfix/files/bin/wine"
MONO_DATA="$STEAM/steamapps/common/Proton Hotfix/files/share/wine"
PAPYRUS=".../Nemesis_Engine/Papyrus Compiler/PapyrusCompiler.exe"
FLAGS=".../Papyrus Compiler/scripts/TESV_Papyrus_Flags.flg"

WINEDATADIR="$MONO_DATA" "$PROTON" "$PAPYRUS" "Source/Scripts/Foo.psc" \
    -f="$FLAGS" -i="$IMPORTS" -o="out/Scripts"
```

Success is the line `1 succeeded, 0 failed` in stdout. `compile.sh` greps for it
and copies the `.pex` into the package trees on success.

## Import path (`-i`, semicolon-separated)

Include your own `Source/Scripts` plus the source for every framework you call:

- SKSE64 `Scripts/Source` (**required** — without it you get bogus
  "cannot relatively compare variables to None" errors from a stripped
  `Actor.psc` shadowing SKSE's)
- Custom Skills Framework, po3's Papyrus Extender, PapyrusUtil — whichever you
  import
- the compiler's own `scripts` folder (vanilla script sources)

## Traps

| Symptom | Cause | Fix |
|---|---|---|
| mono errors, compiler won't start | system wine has no Mono | use Proton's wine + `WINEDATADIR` (above) |
| "unknown type X" for a vanilla/SKSE class | that `.psc` isn't in the import path | add its source dir, or drop a one-line stub `Scriptname X extends Form Hidden` |
| it compiles, but a call does nothing in game; one line in `Papyrus.0.log` | your stub lacks a default parameter, so the argument count is wrong (PROVEN: MCM pages rendered but never repainted) | copy signatures exactly, all default parameters included |
| error line numbers don't match the file | multibyte UTF-8 in the source | **ASCII only, everywhere** |
| `â€¢`-style garbage in in-game text | non-ASCII in user-facing strings | ASCII only |

## .pex is never hot-swapped (deployment gotcha)

A running game session keeps whatever `.pex` was loaded when the save was made;
installing a new `.pex` mid-session does nothing until a genuine cold load.
SkyUI additionally caches an MCM's `ModName` + `Pages` array from
`OnConfigInit` (runs once per save). To fully apply MCM script changes: cold
restart, and have the script set both again (next section).
Rendered rows regenerate per page-open, so they update on reload alone.

Prove which pex a session runs by grepping the installed file:
`grep -a 'NewString' installed/Foo.pex` — pex keeps its string table in plain
text (this is also what makes the MCM-pex-editor stub feasible).

## An MCM shows its old title or tabs on an existing save

PROVEN (SkyUI 5.2SE, field logs): SkyUI keeps `ModName` and `Pages` in the save. **Working fix: override `OnConfigOpen()` and assign `ModName` and `Pages` there.** It runs on
every open, right before the pages go to Flash.

These all left the old tabs: `setstage SKI_ConfigManagerInstance 1`, raising `GetVersion()` with `OnVersionUpdate`, overriding `OnGameReload`.
`setstage` only makes the config manager look for menus again: use it for a menu that is **missing altogether**, not for old contents. A quest with the
Run Once flag cannot register its menu again.

## Event registrations live in the save

`RegisterForActorAction(0)` (weapon swing) fires for EVERY actor in the loaded area, one script event each. In a big load order the script engine drowns and the frame rate
collapses (PROVEN, and it came back after the fix). Taking the call out of the script does not help an existing save, because registrations
(`RegisterForModEvent`, `RegisterForActorAction`, `RegisterForKey` alike) persist: the update has to call `UnregisterForActorAction(0)` on load. Better: a C++ event sink that
filters for the player.

## Procedure: compile, verify, ship (how MFO and MEO run it)

**Prerequisites**
- Proton Hotfix installed through Steam (its `files/bin/wine` carries Mono).
- `PapyrusCompiler.exe` + `TESV_Papyrus_Flags.flg`. We use the copy bundled in
  the Nemesis mod folder of an installed modlist. The Creation Kit's copy works
  the same.
- Script sources for everything you import: SKSE64 `Scripts/Source`, and po3's
  Papyrus Extender / PapyrusUtil sources if used. Any installed modlist that
  ships those mods has them under `mods/<mod>/.../Source`.
- Each repo's `tools/compile.sh` has these paths at the top. Edit them for
  a new machine.

**Steps**
```bash
tools/compile.sh MFO_Trade       # one script, name without .psc
tools/compile.sh all             # the repo's list
```
`all` is a fixed list per repo, not every `.psc`. MFO's is `MFO_Trade` only.
Its MCM shims (`MFO_MCM`, `MFOP_MCM`) are empty `extends MCM_ConfigBase`
scripts whose `.pex` is committed in `out/Scripts/` and never recompiled. MEO's
is `MEO_StartupQuest MEO_PouchScript MEO_MCM`.

**Import order is first match wins.** MFO puts `Source/Scripts`, then
`Source/Stubs` (compile-only one-line stubs such as `Class.psc`,
`GlobalVariable.psc`, `SKI_ConfigBase.psc` for types missing from the SKSE
dump), then the SKSE sources, then po3 and PapyrusUtil, then the compiler's own
`scripts/`. A stub only satisfies the compiler. It is never shipped.

Without the Creation Kit's sources some base scripts are missing from the SKSE dump, for example `Message.psc` and `GlobalVariable.psc`. The stub must repeat
the signature exactly, such as `int Function Show(float afArg1=0.0, ... float afArg9=0.0) native`, and stand BEFORE the other folders.

**Dead end: Caprica** (a native compiler) did not replace the original here. It resolves imports from `.psc` only, defaults to Starfield (`-g skyrim` for Skyrim) and wants a
flat namespace layout (READ and tried).

**Verify**
1. stdout contains `1 succeeded, 0 failed` for each script (the script prints
   `OK` or `FAIL` plus the error lines).
2. The `.pex` exists in `out/Scripts/` with a fresh mtime.
3. In game after a full restart: `grep -a '<a string you added>' <installed>.pex`
   proves which build the game can load (see the hot-swap note above).

The compiler accepts a Linux absolute path for `-o` (verified with
`MFO_Trade.psc` into a scratch dir, `Batch compile of 1 files finished. 1
succeeded, 0 failed.`).

**Release behavior.** MFO's `release.sh` recompiles when Proton's wine exists
and otherwise ships the committed `.pex` with a WARN, but refuses to package
without `out/Scripts/MFO_Trade.pex` (that script's VMAD would point at nothing).
`MFO_Trade.pex` is gitignored because its embedded timestamp changes every
compile.
