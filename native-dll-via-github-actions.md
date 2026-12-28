# Building a CommonLibSSE-NG SKSE DLL from Linux

Keep the source on Linux and never touch Windows. Two roads, used together:

- **Local build:** Microsoft's own compiler under Wine (`msvc-wine`). The first gate: seconds to minutes, no push needed.
  See [Local build](#procedure-local-build-with-msvc-under-wine).
- **GitHub Actions on a Windows runner:** a `git push` is the build button. What players get comes from here, because anybody can trace it.

Policy in these mods: merge on a local green build of the exact commit; **what ships is the CI build of the merged commit.** A diagnostic
build for one's own machine may come from the local build (keep the DLL's checksum and the PDB).

Reference: `native.yml` and `native/` in github.com/marthofdoom/MFO.

## Repo layout (everything under `native/`)

```
native/
  plugin.cpp                  # the plugin
  PCH.h                       # precompiled header (CommonLibSSE includes)
  CMakeLists.txt              # add_commonlibsse_plugin(...)
  CMakePresets.json           # Ninja + cl.exe + static-md triplet, C++23
  vcpkg.json                  # deps: commonlibsse-ng
  vcpkg-configuration.json    # pins vcpkg baseline + the CommonLib registry
```

### CMakeLists.txt (the whole thing)
```cmake
cmake_minimum_required(VERSION 3.21)
project(MyPlugin VERSION 0.1.0 LANGUAGES CXX)
find_package(CommonLibSSE CONFIG REQUIRED)
add_commonlibsse_plugin(${PROJECT_NAME} SOURCES plugin.cpp)
target_compile_features(${PROJECT_NAME} PRIVATE cxx_std_23)
target_precompile_headers(${PROJECT_NAME} PRIVATE PCH.h)
```

### vcpkg-configuration.json -- the key to it building at all
CommonLibSSE-NG is **not in the default vcpkg registry**. Send that one package to a registry that has it, with pinned baselines (bump
deliberately, never float):
```json
{
  "default-registry": { "kind": "git",
    "repository": "https://github.com/microsoft/vcpkg.git",
    "baseline": "d87340acc46bdeda386037b38aca30136e667e47" },
  "registries": [ { "kind": "git",
    "repository": "https://github.com/marthofdoom/vcpkg-registry",
    "baseline": "5ff6150c7e51c77183fbbae5c1c97f6f325576d0",
    "packages": ["commonlibsse-ng"] } ]
}
```
That is the [MIT fork](commonlib-mit-fork.md), port version 25 (state of 2026-12-27). Until autumn 2026 the mods used stock 3.7.0 from
`https://gitlab.com/colorglass/vcpkg-colorglass`, baseline `6309841a1ce770409708a67a9ba5c26c537d2937`; a plugin built from that cannot
load on Skyrim 1.7.x.

### CMakePresets — triplet matters
`VCPKG_TARGET_TRIPLET: x64-windows-static-md`,
`CMAKE_MSVC_RUNTIME_LIBRARY: MultiThreaded$<$<CONFIG:Debug>:Debug>DLL`, Ninja
generator, `cl.exe`. Flags: `/permissive- /Zc:preprocessor /EHsc /MP /W4
-DWIN32_LEAN_AND_MEAN -DNOMINMAX -DUNICODE -D_UNICODE`.

## The workflow

```yaml
name: native
on:
  push: { paths: ["native/**", ".github/workflows/native.yml"] }
  workflow_dispatch:
jobs:
  build:
    runs-on: windows-latest
    defaults: { run: { working-directory: native } }
    steps:
      - uses: actions/checkout@v4
      - uses: ilammy/msvc-dev-cmd@v1
      # SPLIT restore/save -- see "the cache only saves on success" below.
      - name: Restore vcpkg cache
        id: vcpkg-cache
        uses: actions/cache/restore@v4
        with:
          path: ~\AppData\Local\vcpkg\archives
          key: vcpkg-${{ hashFiles('native/vcpkg.json','native/vcpkg-configuration.json') }}
          restore-keys: vcpkg-
      - name: Configure
        run: cmake --preset release
        env: { VCPKG_ROOT: C:\vcpkg }
      - name: Save vcpkg cache
        if: always() && steps.vcpkg-cache.outputs.cache-hit != 'true'
        uses: actions/cache/save@v4
        with:
          path: ~\AppData\Local\vcpkg\archives
          key: vcpkg-${{ hashFiles('native/vcpkg.json','native/vcpkg-configuration.json') }}
      - name: Build
        run: cmake --build build/release
      - uses: actions/upload-artifact@v4
        with:
          name: MyPlugin-dll
          path: |
            native/build/release/MyPlugin.dll
            native/build/release/MyPlugin.pdb
          if-no-files-found: error
```

Notes:
- `windows-latest` ships `C:\vcpkg` (`VCPKG_ROOT`). `msvc-dev-cmd` puts `cl.exe`
  on PATH.
- The **vcpkg archive cache** turns a ~15-min cold build into ~1.5–2.5 min once
  warm; key it on the manifest hashes.
- **`actions/cache` only saves in its post-step when the job SUCCEEDS**
  (verified MFO 2026-07-21: `gh cache list` was empty after three runs, every
  one of which had paid a ~30 min cold build). Every failed compile therefore
  throws the vcpkg build away. That is backwards for early development, which
  is mostly failed builds — **the cache matters MOST when the build is
  broken.** Split into `cache/restore` + `cache/save`, put the save
  immediately after `Configure` (the step that actually builds the
  dependencies) and before the compile that might fail, guarded by
  `if: always()`. First green build after the split: 2m24s.
- **Anything hashed into the cache key is a build-time cost.** `vcpkg.json`'s
  own `version-string` affects nothing at build time but IS in the key, so
  stamping a release version into it invalidates the cache every release.
  (`restore-keys: vcpkg-` prefix-matches an older entry and softens this — a
  key-churn build came back in 3m30s rather than 30 min — but don't design
  around the fallback.)
- Add a **`concurrency` group with `cancel-in-progress`**: without it, several
  ~30 min cold builds run in parallel racing to populate the same cache and
  none of them wins.
  ```yaml
  concurrency:
    group: native-${{ github.ref }}
    cancel-in-progress: true
  ```
- `paths:` filter means only `native/**` changes trigger a build — doc/script
  commits don't waste CI.
- **First-build gotcha: your PCH must supply what the GENERATED file needs.**
  `add_commonlibsse_plugin` generates `__<Project>Plugin.cpp` using `"..."sv`
  string-view literals and force-includes your PCH into it. Without
  `using namespace std::literals;` in the PCH the build dies with
  `error C3688: invalid literal suffix 'sv'` **in a file you never wrote**.
  MEO's and MAO's PCHs both end with that line; MFO copied the structure,
  missed the last line, and lost its first build to it (2026-07-21).
- **Release gating: compare the `native/` TREE, not the commit sha.** A
  release script that refuses unless the last green run built `HEAD` will
  block on any docs- or script-only commit and force a pointless rebuild.
  `git rev-parse HEAD:native` vs the run's native tree is exact.

## The Linux-side loop

```bash
git push                                   # triggers the build
gh run watch <id> --exit-status            # wait for green
gh run download <id> -n MyPlugin-dll -D /tmp/out
cp /tmp/out/MyPlugin.dll ".../mods/MyMod/SKSE/Plugins/"
```

Always verify the deployed copy: `sha256sum` the artifact vs the live file. Keep
a timestamped backup of the previous DLL before overwriting.

## Procedure: local build with MSVC under Wine

PROVEN: hundreds of builds of three plugins; merges gate on it since 2026-11. Versions that work together: msvc-wine (`d8a499e`) with MSVC tools
14.52.37025 and Windows SDK 10.0.26100.0, Debian's Wine 10.0, cmake 3.31.6, ninja. The public skill
[windows-mod-build-on-linux](https://github.com/marthofdoom/claude-modding-skills) has a ready script.

**Setup, once.** One folder outside every repository, `T=<toolchain folder>`, with `msvc/` (unpacked by msvc-wine; you accept Microsoft's license
yourself), `vcpkg/`, `vcpkg-bincache/` and `triplets/x64-windows-static-md.cmake`. The own triplet is needed because the stock one looks for Visual
Studio, and vcpkg cleans the environment, so `PATH` must be set inside it:

```cmake
set(VCPKG_TARGET_ARCHITECTURE x64)
set(VCPKG_CRT_LINKAGE dynamic)
set(VCPKG_LIBRARY_LINKAGE static)
set(VCPKG_BUILD_TYPE release)
set(VCPKG_CHAINLOAD_TOOLCHAIN_FILE ${VCPKG_ROOT_DIR}/scripts/toolchains/windows.cmake)
set(ENV{CC} cl.exe)
set(ENV{CXX} cl.exe)
set(ENV{WINEDEBUG} -all)
set(ENV{PATH} "<toolchain folder>/msvc/bin/x64:$ENV{PATH}")
```

**Build.** `cl.exe` is msvc-wine's wrapper in `msvc/bin/x64`; no Windows paths are needed. Match the flags to the project's CMakePresets.

```bash
export VCPKG_ROOT=$T/vcpkg VCPKG_OVERLAY_TRIPLETS=$T/triplets VCPKG_DEFAULT_BINARY_CACHE=$T/vcpkg-bincache
export PATH=$T/msvc/bin/x64:$PATH WINEDEBUG=-all
cmake -S native -B <build> -G Ninja -DCMAKE_SYSTEM_NAME=Windows -DCMAKE_C_COMPILER=cl.exe -DCMAKE_CXX_COMPILER=cl.exe \
  -DCMAKE_BUILD_TYPE=Release "-DCMAKE_CXX_FLAGS=/permissive- /Zc:preprocessor /EHsc /W4 -DWIN32_LEAN_AND_MEAN -DNOMINMAX -DUNICODE -D_UNICODE" \
  -DCMAKE_TOOLCHAIN_FILE=$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake -DVCPKG_TARGET_TRIPLET=x64-windows-static-md \
  -DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreadedDLL
cmake --build <build> -j 8
```

**Verify.** Prove the setup once on a commit whose CI is green before you trust it. After that a green build says "it compiles", nothing more.

**Traps**

| Symptom | Cause | Do |
|---|---|---|
| `error C1001` (internal compiler error) | under Wine usually the environment | retry ONCE, then treat it as real |
| a push went out after a failed build | a pipe into `tee` or `tail` hides the exit code | `${PIPESTATUS[0]}`; write `build && push`, never `build ; push` |
| `C1085 No space left on device` | TMPDIR on a tmpfs that another build filled | set TMPDIR to a real disk |
| old version string in a new DLL | a stamp from configure time in an old build folder | a fresh folder after changing CMake options or the version |
| two builds disturb each other | shared build folder | one folder per worktree AND variant |
| a `flock` is never released after a build | `mspdbsrv.exe` stays alive and inherits open file descriptors | close the descriptor for the child (`9>&-`) |

**The same bytes twice.** `/Brepro` for compiler and linker removes the time stamps; two clean builds *in the same folder* are then byte-identical
(PROVEN). Built from another folder about 56 bytes differ, because the build path goes in: rebuild at the same path when you compare hashes.

## Confirm it actually loaded in-game

`skse64.log` (in the game's SKSE log dir) prints `plugin MyPlugin.dll ... loaded
correctly`. Your own plugin's log confirms hook install lines. **Gotcha:** on
some setups `SKSE::log::log_directory()` resolves to an oddly-named `My
Games/<X>/SKSE/` folder (we saw `Skyrim.INI` instead of `Skyrim Special
Edition`). If your log is "missing", `find <proton-prefix> -iname MyPlugin.log`.
The prefix for a non-Steam shortcut is under
`~/.local/share/Steam/steamapps/compatdata/<appid>/pfx`.

---

## Procedure: compile a DLL and prove the green run is yours

**When:** any change under `native/` that is to be shipped, or when there is no local toolchain.

**Prerequisites:** `gh` authenticated (`gh auth status`), a push remote, the
workflow file at `.github/workflows/native.yml`. All five mods use the
workflow name `native` and upload an artifact named `<Mod>-dll` holding
`<Mod>.dll` + `<Mod>.pdb`. MFO uploads more: see "Repo differences" below.

**Steps**

```bash
git push -u origin <branch>                 # the push IS the build button
SHA=$(git rev-parse HEAD)
gh run list --workflow=native --commit "$SHA" \
   --json databaseId,status,conclusion,headSha
gh run watch <id> --exit-status             # blocks until done, non-zero on failure
gh run view <id> --json headSha,status,conclusion,headBranch
gh run download <id> -n MFO-dll -D /tmp/mfo-dll   # MFO.dll + MFO.pdb
```

**Verify success.** All three must hold. Anything else is not green.
1. The run's `headSha` equals `git rev-parse HEAD` of the commit you mean to ship.
2. `status` is `completed`.
3. `conclusion` is `success`. `cancelled` means a newer push on the same ref
   superseded it (the workflow sets `cancel-in-progress`), so look for the
   newer run. `queued` / `in_progress` means keep waiting.

`gh run view <id> --exit-status` returns 0 for a run that is still pending.
Use `gh run watch` to wait, and read `conclusion` to decide.

With `cancel-in-progress`, never note a run id once and poll it to the end: read the newest run for the commit again each time.
Right after `gh run watch` returns, "newest green run on main" may still list the PREVIOUS run, so compare the run id you waited on.

**The `paths:` filter.** The workflow only fires for `native/**` and the
workflow file itself. A docs-only commit has no run at all. Two ways to handle
a tip with no run:
- Prove the tree is identical to a green commit, then use that run:
  `git diff --quiet <green-sha> HEAD -- native/ && echo IDENTICAL`.
  The release scripts compare `git rev-parse HEAD:native` against the run's
  `native` tree for exactly this reason.
- Or force a build of the tip: `gh workflow run native --ref <branch>` (the
  workflow has `workflow_dispatch`). Then find the new run with
  `gh run list --workflow=native --branch <branch> --limit 1`.

**The PDB.** Always keep the `.pdb` from the SAME run as the DLL you deployed.
It is the only way to turn a crash offset into a source line (see
[deploy-and-logs.md](deploy-and-logs.md#symbolize-a-crash-frame)). A PDB from
any other run gives wrong lines, silently. MFO and APMF add `/Zi` and
`/DEBUG /OPT:REF /OPT:ICF` in `native/CMakeLists.txt` so a Release build writes
the PDB. MEO's CMakeLists does not, so its artifact may carry no PDB (its
release script copies one only "if CI produced one"). An early MFO build had
the same gap and its first crash could not be symbolized.

**Common failures**

| Symptom | Cause | Fix |
|---|---|---|
| `gh run list --commit` is empty | commit touched nothing under `native/` | tree-compare to a green commit, or `gh workflow run native --ref <branch>` |
| green run, wrong code | you read the newest run on ANY branch | filter by `--commit "$SHA"` and check `headSha` |
| run `cancelled` | a newer push on the same ref | wait for the newer run |
| compile error | read it with `gh run view <id> --log-failed` | fix, push again |
| `error C3688: invalid literal suffix 'sv'` in a file you never wrote | PCH lacks `using namespace std::literals;` | see the first-build gotcha above |
| unresolved or unknown CommonLib symbol | the symbol does not exist in the library commit your baseline names | verify it (next section) before writing it |
| a push of `.github/workflows/*` is refused | the `gh` or git OAuth token lacks the `workflow` scope | the repository's owner pushes that commit |
| a missing standard header, for example `<unordered_set>`, in CI only | the file relied on what the PCH happens to include | include what you use; two tagged versions had a red CI from this |
| an old library build hides the new one | `vcpkg-configuration.json` is not in the cache key | hash both vcpkg files into the key |
| cold build takes ~30 min | vcpkg cache miss (manifest hash changed) | expected once. Never stamp versions into `vcpkg.json` |

**Repo differences** (READ, the workflow files of 2026-12-27). MFO and APMF split the cache into `cache/restore` + `cache/save` and set a
`concurrency` group. MEO, MAO and MRO still use the combined `actions/cache@v4` without a `concurrency` group, so they lose the cache on
red builds. MFO uploads three artifacts: `MFO-dll` (release), `MFO-dll-DEV-SELFTEST` (a developer build, never ship it) and
`MFO-build-info`, one line `built=<sha> noinline= noopt= dll_sha256=`. Its manual run takes `source_ref`, `noinline` and `noopt`.
**The build-info artifact is worth copying:** it names the commit and the DLL's hash, so a script can check where a DLL comes from.

---

## Procedure: where CommonLibSSE-NG comes from, and verifying a symbol

**How the build gets it.** `native/vcpkg.json` lists `commonlibsse-ng` with no version. `native/vcpkg-configuration.json` sends that one
package to a git registry at a pinned `baseline`, and the baseline decides the version. State of 2026-12-27, in all five mods (READ):

| Registry | Baseline |
|---|---|
| default, `github.com/microsoft/vcpkg` | `d87340acc46bdeda386037b38aca30136e667e47` |
| `github.com/marthofdoom/vcpkg-registry` (package `commonlibsse-ng`) | `5ff6150c7e51c77183fbbae5c1c97f6f325576d0` = port version 25 = fork commit `90bc1c4d61c177033c95943eaa1e2fe24d6c4c1f` |

Read each repository's own `vcpkg-configuration.json` to learn what a given build compiled against.

**Verify a symbol before you write it**, against the fork at the commit the baseline names:

```bash
git clone https://github.com/marthofdoom/CommonLibSSE-NG fork
git -C fork grep -n "GetGoldAmount" 90bc1c4d -- include src     # declared? defined?
git -C fork show 90bc1c4d:include/RE/A/Actor.h                  # read it as that build sees it
```

- Not in that tree means it does not exist for our build. Do not use it.
- Do not verify against the upstream 3.7.0 tree (`c4ab853d`), it is only the ancestor, nor against alandtse's 7.x, which has other bindings.
- Present in the header is still not proof of the ABI. For any vfunc, offset or struct layout, check the disassembly of the real binary. See
  [hook-site-verification.md](hook-site-verification.md) and [commonlibsse-ng-traps.md](commonlibsse-ng-traps.md).
- Read the implementation in `src/`, not only the declaration.

**Changing a baseline** is a deliberate, reviewed change of its own. Any edit to either vcpkg file changes the cache key and costs one cold
build. What a newer port brings is in [commonlib-mit-fork.md](commonlib-mit-fork.md#port-versions).
