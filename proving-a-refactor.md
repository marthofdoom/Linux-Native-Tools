# Proving that a refactor or a file split changed nothing

A mechanical move is exactly the change whose breakage shows up in the field. "It builds" proves that it compiles, not that it behaves the same. This
method compares the two DLLs function by function. PROVEN: used for the file splits of MFO, where 31,601 of 31,601 functions were identical.

Tools: `tools/splitcheck/` in github.com/marthofdoom/MFO (README, `linecheck.py`, `splitcheck.py`, `cosave_roundtrip.py`, `selftest.py`). MSVC x64.

1. **Text.** After a pure move the code lines are the same ones in the same order (`linecheck.py`).
2. **Binary.** Pair every function of the old and the new DLL through their PDBs (`llvm-pdbutil`, `pefile`, `capstone`) and compare the instructions with
   addresses normalized.
   - **Build BOTH sides `/Od`.** Without link-time optimization MSVC inlines differently per file, so a comparison at `/O2` reports false
     differences; `/Ob0` still left 7. Even two builds of the same source at `/O2` differ in about 2 of 10,136 functions.
3. **Save data.** Feed real `.skse` co-saves through load and save of both DLLs in an emulator (unicorn) and compare the written bytes.
4. **Self-test of the checker.** Plant known defects (a swapped operand, a changed constant, a dropped call) and require that it finds them. Run this
   before you trust a pass.
5. **Provenance.** Record commit and flags of both DLLs in a build-info file, so nobody compares the wrong pair.

Watch out for a variable that each file gets its own copy of. Copies of a constant are harmless; a copy of something that changes splits the state.

**Is this build that source?** Equal tree ids mean equal code: compare `git rev-parse <commit>:native` of both commits. For a commit that touched only
comments see [git-review-hygiene.md](git-review-hygiene.md#comment-only-commits).
