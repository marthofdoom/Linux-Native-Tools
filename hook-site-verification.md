# Proving a hook site is safe (Linux, no debugger)

A hook is only safe if the target address really holds what you expect. Work in this order:

1. **Unpack the exe once** ([tools/steamstub-rtti](tools/steamstub-rtti/README.md)). The Steam exe of 1.5.97 and 1.6.1170 is encrypted on disk: static reads of its
   code return garbage. 1.7.104 and the GOG build 1.6.1179 are plain.
2. **Prove every site offline** in the unpacked file: the [checklist](#procedure-checklist-verify-an-address-vfunc-or-hook-site).
3. **Write the proof into a table the DLL checks at start:** [verified-address table](#a-verified-address-table-generated-from-your-own-exe-checked-at-start).
4. **See it run** before you build on it: [passive probes](#passive-observation-probes-the-rules-that-keep-them-passive).
5. Attach to the running game only for what the file can't show: **what other DLLs have patched at runtime.**

Carrying a proven address to another game build is a page of its own: [porting-between-runtimes.md](porting-between-runtimes.md). Sites that are proven already:
[known-hooks.md](known-hooks.md), [addresses-by-version.md](addresses-by-version.md).

## The live check: reading the running game

Before the exe could be unpacked, this was the only way to read real code, and hours went into a false MISMATCH from the encrypted file.
Today it answers one question: does the site still hold the original bytes in *this* setup, or has another plugin patched it?
Two tools of the MRO repo (github.com/marthofdoom/MRO, `tools/`):

### `verify_hook_site.py <AL-ID> <hex-offset> <expected-hex>`
Parses the local **Address Library** `.bin` (decode logic ported from
CommonLibSSE-NG's `REL::IDDatabase::unpack_file`) to map an ID -> this build's
RVA. Useful for the **ID->address mapping**. Its byte comparison means something only
on an unpacked exe; on the packed file it is **inconclusive** for code
sections.

### `verify_hook_site_live.py <AL-ID> <hex-insn-offset> <expected-hex>`
The authoritative check. Finds the running `SkyrimSE.exe` wine process
(`pgrep -f 'SkyrimSE\.exe'`), reads `/proc/<pid>/mem` at
`module_base + AL_RVA + offset`, and compares to your expected bytes -
the code as it is now, patches of other DLLs included. Requires the game to be
running. It reuses the ID->RVA decode from `verify_hook_site.py` by importing it.

Typical session:
```bash
# game running:
tools/verify_hook_site_live.py 34526 0x20B E8      # -> MATCH => ship it
```

Without the unpacker, the decrypted code can also be dumped from the running game (PROVEN, 1.6.1170): the image sits at 0x140000000, `.text` from 0x140001000 to 0x14174F000 in
`/proc/<pid>/maps`; read it from `/proc/<pid>/mem`. This needs `kernel.yama.ptrace_scope` 0, which is back at its old value after a reboot.

## Address Library DB pitfalls

- **Multiple `versionlib-*.bin` can exist for one game version** (e.g.
  `-1-6-1170-0.bin` vs `-0-1.bin` for a different binary revision). The wrong one
  parses cleanly and yields **plausible-but-shifted** addresses - we lost half a
  day "proving" a function inlined that wasn't.
- **GOG 1.6.1179 has its own file, `versionlib-1-6-1179-0.bin`,** with the ids of 1.6.1170. 1.7.104 has none.
- **Validate the DB against crash-log ground truth first.** A crash line like
  `38785+0x16D => exe+0x6C4EFD` pins ID 38785 to `0x6C4D90`; confirm
  `load_database(...)[38785]` matches before trusting anything else.

## Does another plugin carry the default object bug?

This byte pattern in a compiled third-party DLL is the broken `GetObject` of CommonLibSSE-NG 3.7.0 (PROVEN;
[what it does](commonlibsse-ng-traps.md#9-default-objects-getobject-reads-the-wrong-memory-on-every-build)):
`b8 a8 0b 00 00 74 05 b8 80 0b 00 00 48 8b 04 18 80 7c 07 13 00`

## Finding an initial candidate site

- Start from a **maintained reference mod** that hooks the same pipeline
  (Valhalla Combat for combat damage, po3's extender for magic apply) and reuse
  its *published* address - the Address Library ID + offset - as your candidate
  site. That address is a fact about the game binary, not the mod's code: you
  still verify it live (below) and write your own thunk. Don't invent sites.
- To hunt a relocated site, dump live memory around the AL address and
  disassemble with **capstone** (`pip install --user --break-system-packages
  capstone`).

## Confirming the hook fires (runtime)

Add a temporary `spdlog::info` line dumping the values you care about; reproduce
in-game; read the plugin log. This "instrument, don't eyeball" approach resolved
MRO's absorb scaling definitively (logged `frac`/magnitude per hit instead of
squinting at the health bar). Strip the diagnostic before release.

If you can't find the log, see the log-directory gotcha in
[native-dll-via-github-actions.md](native-dll-via-github-actions.md).

`verify_hook_site.py` has the path of the library and the exe written into it: change them for your setup.

---

## The vtable-hook guard pattern (five layers, shipped and field-proven)

Everything above is about **call-site** thunks, where the question is "does this
address hold the `call` I expect". A `write_vfunc` hook has a different failure
mode: the address resolves fine, but the object behind the vtable is not the
class you think, or the runtime is not the one your offsets came from. This is
the pattern that survived contact, in install order. Skipping any layer has cost
a crash at least once.

1. **Refuse runtimes you have not verified - first, before anything else.**
   `REL::Module::IsVR()` -> log a warning and return; VR shifts vtables. And if
   your offsets were only read off one runtime's disassembly, refuse the others
   too (`!REL::Module::IsAE()`), rather than guessing that a struct layout
   carries across. **Refusing to install and saying so beats installing and
   being wrong** - an "UNSUPPORTED" report is data; a wrong answer is a week.
2. **INI kill-switch, read once at install, default OFF for anything
   diagnostic.** One key per seat, so a single seat can be disabled in the field
   without a rebuild. (`GetPrivateProfileIntA` usually has to be declared by hand
   - a CommonLib PCH does not pull in `<Windows.h>`.)
3. **Install-time RTTI verification. Never a blind vtable write.** Two idioms:
   - no CommonLib class for the type: walk `vtableAddr - sizeof(void*)` ->
     `CompleteObjectLocator*` -> `typeDescriptor->mangled_name()` and `strcmp`
     against the literal you read out of the disassembly
     (e.g. `".?AVCombatMagicItemData@@"`);
   - a CommonLib `RTTI_X` symbol exists: walk the class hierarchy and confirm it
     actually **derives** the base you are typing it as.
   A mismatch must refuse the install outright. The usual case is a `VTABLE_` or
   `RTTI_` name that you read as another class than it is. (An older note named
   `VTABLE_CombatMagicCasterArmor` as a symbol without a class. That was wrong:
   the class exists, only its C++ declaration is missing.)
4. **Per-call vtable-identity re-test inside the thunk.** One thunk usually
   serves many concrete vtables, so store the originals in a map keyed by the
   **vtable address**, and recover with
   `*reinterpret_cast<uintptr_t*>(a_this)`. If the live vptr is not one you
   recorded at install, do not touch the object.
5. **Lookup-miss recovery = call the LIVE original. Never fabricate a return.**
   On a miss, read the current function pointer straight out of the vtable slot
   and call it, after logging an `error` (the path should be unreachable, so it
   should be loud when it is not). Returning an invented `false`/`nullptr`/`0.0f`
   turns a hook bug into a behavior change you will chase for weeks.

Supporting rules that belong with the five:

- **`static_assert(offsetof(...))` every member a thunk reads.** And on
  1.6.1170 keep combat-thread `CombatController` reads **below 0x68**
  ([why](commonlibsse-ng-traps.md#2-combatcontroller-members-from-0x68-are-8-bytes-off-on-ae)).
- **A field with no CommonLib class gets all three of** the INI switch, the
  install-time RTTI check and the per-call identity re-test - not one of them.
- **No allocation, no locks, no file I/O inside a thunk** on an engine thread.
  Push to a fixed-size lock-free queue and drain it on your main-thread pump.
- **Read fields, do not call vfuncs, from an observation thunk**
  ([why](commonlibsse-ng-traps.md#6-a-declared-virtual-function-is-not-the-abi-the-hidden-return-slot)).

## Call-site patches: traps

- **Somebody may have patched it already.** Compare the original bytes before you patch, and do not install when they differ. A second `write_call<5>` on a site that SCAR and Valhalla
  Combat patch (the call of `TESActionData::Process`: 1.6.1170 id 49170 + 0x435, 1.5.97 id 48139 + 0x4D7) crashed the game with a jump into garbage (PROVEN).
- **Two rows per hook in the address table:** the site (the bytes before the call including `E8`, without the rel32, because other plugins rewrite it) and the callee (the function the call reaches in the
  unmodified game, without a byte check, because other plugins hook its entry). If the call goes elsewhere, another plugin has it: log the module's name and chain, or
  stand down (PROVEN, MRO).
- **A row that carries a byte offset verifies the use site, not the function start.** Asking "is this address verified?" with the function start then always answers no: one hook was
  refused on every build while everything looked fine (PROVEN).
- A weak pattern can hit twice inside ONE function.
- **`_ReturnAddress()` is the address AFTER the call:** add the length of the call instruction (`E8` = 5, `FF 50 xx` = 3, `FF 90 xx xx xx xx` = 6). A DLL that wraps the slot after
  you with a calling thunk hides the engine's return address from you; one that tail-jumps does not (READ).
- **A 6-byte virtual call** (`call [rax+98h]`): `write_call<6>` writes `FF 15 disp32`, so the return address stays right, but its RETURN VALUE is meaningless. Take the
  original from the object: `(*(fn**)(*(char**)rcx + 0x98))`. A generic thunk for four registers is right only if the callee reads no fifth argument and no xmm argument
  (READ; the probe built on it ran).
- To keep game bytes out of a public repository, store an FNV-1a hash of the site's bytes and compare the hash.
- Trampoline space: 14 bytes per `E8` site with its own thunk, 8 more per 6-byte target.
- **If an engine object already does what you need, call its method through its vtable.** Rebuilding the call from its decompiled shape crashed although the address was right
  (PROVEN).

## Call-site patches: traps

- **Somebody may have patched it already.** Compare the original bytes before you patch, and do not install when they differ. A second `write_call<5>` on a site that SCAR and Valhalla
  Combat patch (1.6.1170 id 49170 + 0x435, 1.5.97 id 48139 + 0x4D7) crashed the game with a jump into garbage (PROVEN). That call targets `CombatAnimation::Execute`
  (0x7F9470 / 0x75FF10), which jumps to `TESActionData::Process` (READ).
- **Two rows per hook in the address table:** the site (the bytes before the call including `E8`, without the rel32, because other plugins rewrite it) and the callee (the function the call reaches in the
  unmodified game, without a byte check, because other plugins hook its entry). If the call goes elsewhere, another plugin has it: log the module's name and chain, or
  stand down (PROVEN, MRO).
- **A row that carries a byte offset verifies the use site, not the function start.** Asking "is this address verified?" with the function start then always answers no: one hook was
  refused on every build while everything looked fine (PROVEN).
- A weak pattern can hit twice inside ONE function.
- **`_ReturnAddress()` is the address AFTER the call:** add the length of the call instruction (`E8` = 5, `FF 50 xx` = 3, `FF 90 xx xx xx xx` = 6). A DLL that wraps the slot after
  you with a calling thunk hides the engine's return address from you; one that tail-jumps does not (READ).
- **A 6-byte virtual call** (`call [rax+98h]`): `write_call<6>` writes `FF 15 disp32`, so the return address stays right, but its RETURN VALUE is meaningless. Take the
  original from the object: `(*(fn**)(*(char**)rcx + 0x98))`. A generic thunk for four registers is right only if the callee reads no fifth argument and no xmm argument
  (READ; the probe built on it ran).
- Trampoline space: 14 bytes per `E8` site with its own thunk, 8 more per 6-byte target.
- **If an engine object already does what you need, call its method through its vtable.** Rebuilding the call from its decompiled shape crashed although the address was right
  (PROVEN).

## Passive observation probes: the rules that keep them passive

A probe exists to tell you **which stage of an engine pipeline stopped
considering your subject**, cheaply, so that expensive disassembly can be aimed.
It is not there to explain. Rules learned the expensive way:

- **No hotkeys, no toggles, no writes.** Config-gated (default OFF) and
  always-on-when-enabled. A probe that changes behavior produces a result about
  the probe.
- **Always chain the original, always return exactly what it returned.**
- **Instrument the stage that runs BEFORE the decision, not the stage that
  consumes it.** A probe placed downstream of a rejection reports silence, and
  silence is ambiguous between "never enumerated" and "enumerated then dropped".
  Find the site the engine runs **once per candidate, before deciding** - log
  both the key it computed and the verdict it returned. This one choice was the
  difference between a two-cycle investigation and a one-run answer.
- **Emit a per-site invocation counter every session, including zero.** If a
  hooked site never fired, every conclusion drawn from its silence is void, and
  the log must say `UNPROVEN` rather than implying a negative. Five correct
  engine seats were once built, reviewed and shipped onto a code path the engine
  never runs; nothing in the output said so.
- **Dedup by STATE TRANSITION, not by a time throttle.** A time throttle
  re-prints a stable condition forever - in one measured 10-minute session a
  single unchanging "package stable" condition emitted 37 identical lines through
  a 1.5 s throttle, and one three-line diagnostic triplet accounted for 171 of
  634 lines. Keep a per-subject high-water mark and log only when it advances.
- **Scope to the actors you actually track.** A classifier or behavior-tree
  site fires for every NPC in the cell; the same probe is a handful of lines for
  four tracked followers and thousands for a town.
- **Budget the volume explicitly and cap it.** A real session baseline was
  ~40-65 lines/minute per plugin; a probe that doubles that hides its own signal.
  Cap the session, self-disable at the cap, and print that you did.

More rules, each from a case (PROVEN):

- A probe needs no action by the user. It writes to the log by itself, rate limited, with the build id in the first line.
- **Gate it on state, not on distance**, for example on membership in the combat group.
- Dev-only code belongs behind a build option. Prove that it is out of the release: search a string that exists only in the dev code. It
  must be absent in the release DLL AND present in the dev DLL, else the search proves nothing.
- Log the zero case. A path that logs only on success looks dead when it runs and finds nothing.

Tests of the game without a person are in [testing-without-the-game.md](testing-without-the-game.md).

## A verified-address table, generated from your own exe, checked at start

SHIPPED (MFO and Harbinger; 1.6.1170. Both releases also carry it for 1.5.97, READ there). **Rule: an address is derived from the executable** (an RTTI walk, a byte signature that occurs
exactly once, or a known call site) **and THEN the Address Library must agree.** The generator refuses to write the header if they differ. The generated
header holds id, RVA and expected bytes per exact game version. A signature that matches 0 or 2 and more times is NOT FOUND, never "take the first".

What the DLL checks before it installs anything:

| Kind of site | Check |
|---|---|
| whole-function hook | the first N bytes of the function equal the expected bytes |
| call-site patch | the exact instruction (`E8 rel32`) and that its target is the expected function |
| vtable slot | the table's address by id; the slot holds a code address inside the game module's `.text`. Do NOT require the vanilla target: another DLL may have hooked first |
| struct offset | `static_assert(offsetof(...))` at build time |
| game version | the exact version is known, else refuse; never "the newest known layout" |

- **No fallback.** A failed check turns that one feature off and logs one line per feature: `installed` or `REFUSED <why>`.
- **Test the check:** corrupt one expected byte and see the refusal.
- On 1.7.104 some classes have extra base classes: pick a class's vtables by the base-subobject NAME from RTTI, not by their order.
- **Trap:** a row may verify `rva + offset` (an instruction inside the function). Asking "is this address verified?" with the function's start then
  always answers no, and the hook is refused on every build while everything looks fine (PROVEN). Log each refused hook by name at warn
  level, and log the first real call of every installed one.
- **Trap:** `_ReturnAddress()` gives the address AFTER the call. Add the length of the call instruction (`E8` = 5, `FF 50 xx` = 3,
  `FF 90 xx xx xx xx` = 6) before you compare (READ).

Ready to copy: `tools/verified_addresses/gen_verified_addresses.py` in github.com/marthofdoom/MFO and /APMF, and the public skill
[verified-game-addresses](https://github.com/marthofdoom/claude-modding-skills).

## Unpacking SkyrimSE.exe (SteamStub), and ids that point at a jump

- Steam ships SkyrimSE.exe with SteamStub v3.1.2 (`.text` AES-encrypted, entropy 8.00). `.rdata` (vtables,
  RTTI, strings) is PLAINTEXT, so vtable/slot/id work never needed the unpack; instruction-level work does.
- `tools/steamstub-rtti/unpack_steamstub.py <packed> <out>`: reads the stub header at EP-0xF0 (XOR-rolled),
  signature 0xC0DEC0DE/0xC0DEC0DF, AES-256 key + ECB-decrypted IV, CBC-decrypts .text with the 16 stolen
  header bytes prepended, restores the OEP, keeps the file layout (raw = 0x400 + rva - 0x1000 for .text).
  Flags & 0x04 = NoEncryption -> the image is already plaintext (1.7.104 ships that way).
- Keep the unpacked copy as `<folder>/<version>/SkyrimSE.unpacked.exe`, outside every repository or ignored by git: it is copyrighted game content.
- **TRAP:** Address Library ids for many "impl" functions land on a 5-byte `E9 rel32` thunk padded with INT3,
  not the body. Read the first byte; if E9, body = rva + 5 + rel32. Example:
  IAnimationGraphManagerHolder::NotifyAnimationGraph AE 38048 0x6a35f0 -> 0x54c450; SE 37020 0x60f240 -> 0x4f12c0.
- Tail-jump vtable dispatch shows up as `48 8b 01 48 ff 60 NN` (`mov rax,[rcx]; jmp [rax+NN]`) = slot NN/8;
  seen at CombatAnimation::Execute (AE 0x7f9470 / SE 0x75ff10, slot 5 = TESActionData::Process).
- Ids of the NPC attack choice: [npc-attacks-and-bows.md](npc-attacks-and-bows.md).

---

## Procedure checklist: verify an address, vfunc or hook site

**When:** before writing any hook, trampoline, vtable write or raw offset, and
before trusting any address a note, a header or another agent gave you. The
sections above explain the why. This is the order to do it in.

**Prerequisites:** the game exe for the runtime you target, the matching
Address Library file, `llvm-objdump` (or capstone), Python 3 with
`cryptography` (for the unpacker). Tools live in
[tools/steamstub-rtti/](tools/steamstub-rtti/README.md). They have no built-in paths: set
`ADDRLIB_AE` / `ADDRLIB_SE` (Address Library files) and `RTTI_BINARIES_DIR`
(or `RTTI_EXE` for one exe), as its README shows.

1. **Pick the right Address Library file for the exe build.** AE ships two:
   `versionlib-1-6-1170-0.bin` (exe 1.6.1170.0) and
   `versionlib-1-6-1170-0-1.bin` (exe 1.6.1170.1). The wrong one decodes
   cleanly about 0x930 off. Self-check before anything else: id `38048` must
   give `0x6A35F0` (`-0.bin` does, `-0-1.bin` gives `0x6A2CC0`). SE 1.5.97
   uses `version-1-5-97-0.bin`. The running game always loads the matching
   file, so this trap is offline-only.
2. **Unpack the exe once and keep it.** `.text` is SteamStub-encrypted on disk.
   ```bash
   python3 unpack_steamstub.py SkyrimSE.exe SkyrimSE.unpacked.exe
   ```
   `.text` entropy near 8.0 means still encrypted, about 6.0 means clean. A
   stub with flag `0x04` (NoEncryption) is already plaintext (1.7.104).
   `.rdata` (vtables, RTTI, strings) is plaintext even when packed.
3. **Decode the id.**
   ```bash
   python3 addrlib.py ae:38048 se:37020 ae:0x54c450   # id -> rva, rva -> containing id
   ```
4. **Map rva to file offset** in the unpacked image (layout preserved):
   `raw = 0x400 + rva - 0x1000` for `.text`.
5. **Follow a jmp thunk.** If the first byte at the id is `E9`, the id is a
   5-byte thunk and the body is at `rva + 5 + rel32`. Example: AE `0x6A35F0`
   holds `e9 5b 8e ea ff`, body `0x54C450`.
6. **Disassemble the real bytes.** The image base is `0x140000000`.
   ```bash
   llvm-objdump -d -M intel --no-show-raw-insn \
     --start-address=0x14054c450 --stop-address=0x14054c4a0 SkyrimSE.unpacked.exe
   ```
   For a call-site hook, the byte at `site` must be `E8` (call) or `E9` (jmp)
   as your thunk expects.
7. **For a vfunc, find the slot from the vtable, not from a header.**
   ```bash
   python3 rtti.py ae '\.\?AVCombatMagicCasterRestore@@' 8   # regex of the full RTTI name
   ```
   It prints the vtable rva and each slot's target rva and id. Disassemble the
   slot target and read the signature from register use: which of
   `rcx/rdx/r8/r9` it reads, and whether it writes through `rdx` and returns it
   in `rax` (a hidden `sret` out-slot that the CommonLib declaration may omit,
   see [the hidden return slot](commonlibsse-ng-traps.md#6-a-declared-virtual-function-is-not-the-abi-the-hidden-return-slot)). Only then
   compare with the pinned CommonLib header. (Fixed: `rtti.py` used to crash
   with `re.PatternError` for some classes, e.g. `Character`, because it fed
   raw rva bytes to `re.finditer` unescaped; they are `re.escape`d now.)
8. **Do it per runtime.** Every id and offset is verified separately on AE and
   SE. A layout valid on one is not assumed on the other.
9. **Check the live game when another DLL may sit there.** `verify_hook_site_live.py`
   (MRO repo, above) reads `/proc/<pid>/mem` of the running exe.
10. **Observe it running before building on it.** A path that exists in the
    disassembly may never execute. Add a passive, rate-limited log at the site
    (see the passive-probe rules above) and confirm it fires in a real session.

Record what you verified (id, rva, bytes, runtime, which .bin) next to the code
or in the repo's address table, so the next person does not redo it.
