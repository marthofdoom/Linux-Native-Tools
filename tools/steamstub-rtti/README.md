# steamstub-rtti: read the game exe offline

First step for any address work: make a readable copy of the exe once, then decode ids and walk vtables from it.
The step-by-step procedure is in [hook-site-verification.md](../../hook-site-verification.md#procedure-checklist-verify-an-address-vfunc-or-hook-site).

| Tool | Does |
|---|---|
| `unpack_steamstub.py <SkyrimSE.exe> <out.exe>` | removes the SteamStub encryption of `.text`. PROVEN on 1.5.97 and 1.6.1170; the result is a normal PE file that capstone, llvm-objdump and Ghidra read |
| `addrlib.py ae:<id> se:<id> ae:0x<rva>` | Address Library decoder: id to RVA, RVA to id (formats 1 and 2). Checks one known id first and prints `WRONG FILE` when you gave it the wrong library |
| `rtti.py ae\|se '<regex of the mangled name>' [slots]` | RTTI name to vtables and their slot targets. Works on the packed exe too, because `.rdata` is not encrypted |
| `img.py` | small PE reader used by `rtti.py` |

1.7.104 and the GOG build 1.6.1179 are not encrypted: use their exe as it is.

## Setup

No path is built in. Set the variables from [lnt_env.py](../lnt_env.py), a missing one is named in the error message:

```bash
export ADDRLIB_AE=<folder>/versionlib-1-6-1170-0.bin     # not -0-1.bin
export ADDRLIB_SE=<folder>/version-1-5-97-0.bin
export RTTI_BINARIES_DIR=<folder with 1.6.1170/SkyrimSE.unpacked.exe, 1.5.97/..., 1.7.104/SkyrimSE.exe>
python3 addrlib.py ae:38048 se:37020
python3 rtti.py ae '\.\?AVCombatMagicCasterRestore@@' 8
```

`unpack_steamstub.py` needs `pip install cryptography`. **The exe, an unpacked copy and the Address Library files are other people's
copyrighted work: keep them outside every repository**, and never commit caches made from them.

## Facts read with these tools

SCAR (AE) rewrites the two StartAttack call sites and writes `Character` vtable [2] slot 1 (READ, from its DLL). Do not put a hook of
your own on those sites. Only this fact is kept here, not the disassembly of another author's DLL.
