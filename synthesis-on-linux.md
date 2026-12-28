# Synthesis patchers on Linux: version coupling and silent failures

How to write a patcher that works on any load order is in [load-order-agnostic-esp.md](load-order-agnostic-esp.md); this page is about getting it found, built and
run. PROVEN on the installs of the MEO and MFO patchers: each point broke one.

## Versions move together

The patcher's `TargetFramework` and its Mutagen packages must match the user's Synthesis. Raise all three at once.

| Synthesis | Mutagen.Bethesda.Skyrim | .NET |
|---|---|---|
| 0.36.6 | 0.54.4 | net10.0 |
| 0.36.5 | 0.54.2 | net9.0 |

A mismatch shows as `Compiled git patcher executable not found`.

## Symptoms

| You see | Cause |
|---|---|
| `Compiled git patcher executable not found` | the versions above, or a build that failed. `MSB1003` (no project found) does not contain "error CS", so a search for that misses it |
| the project list in Synthesis is empty | the patcher's repository is private (the log has a 404), or the project path in the `.sln` differs from `SelectedProject` in the `.synth` file, backslashes included |
| the settings page is blank, no error | "Default" versioning takes the latest TAG, and that tag has no settings class |
| the mod's real plugin is gone | a Synthesis GROUP is named like the mod and writes `<Mod>.esp` over it. Check at start that a known record of your mod resolves |
| the patch grows with every run | your own output is in the input load order: exclude it |
| content of Creation Club plugins is missing | Synthesis's own load order leaves them out: read `Skyrim.ccc` |
| too many open files on a big load order | `ulimit -n 8192` |

## Running it

- A rootless .NET SDK (`~/.dotnet`) builds and runs the command line version. No Windows needed.
- **Headless `run-patcher`:** the ESL flag is set only when the output file has exactly the expected name. Otherwise set header flag 0x200 afterwards.
- MO2's `modlist.txt` may have CRLF line ends: strip them when you read it.
- An output calibrated to a load order belongs to that load order. Never ship it in the mod.
- Users stay on the commit or tag they have until they update.
- To be listed in the browser of Synthesis, the repository's dependency graph must be on and `SynthesisMeta.json` present. The list comes from an hourly scrape of
  GitHub's dependents page: check yours with `gh api repos/<owner>/<repo>/dependency-graph/sbom`; the manual way is a pull request to `mutagen-manual-dependents.json`.
- Test in CI that the project path in the `.sln` and `SelectedProject` in the `.synth` file are equal.

`Reqtificator.dll` is said to run as `dotnet Reqtificator.dll` because it is portable IL (CLAIMED, not tried). xEdit, xLODGen and DynDOLOD are Windows programs: run
them under Proton.
