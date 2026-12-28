# sdis.py: quick annotated disassembly of an unpacked SkyrimSE image

`python3 sdis.py id:<AE id> [count]` or `python3 sdis.py <rva hex> [count]` prints capstone x64 disassembly with:
- call / jmp targets named by Address Library id,
- rip-relative loads annotated with the target's id, the GameSetting NAME when the target is a `Setting` value
  (the name pointer sits 8 bytes after the value), and the float image default.

Needs `pip install capstone pefile` and two variables, see [lnt_env.py](../lnt_env.py): `ADDRLIB_AE`, and `RTTI_BINARIES_DIR` or `RTTI_EXE`
(an unpacked exe, made with [steamstub-rtti](../steamstub-rtti/README.md)). It works on 1.6.1170; for another build give that build's exe
in `RTTI_EXE` and its library in `ADDRLIB_AE`. It caches the id table in `ids.pkl` beside itself: delete that file when you change the
library. The file is ignored by git and must stay so, because it is made from an Address Library file.

Do NOT name a script `dis.py` next to it: capstone imports the stdlib `dis` module and a local `dis.py` shadows it
(a "partially initialized module capstone" error).

Used for the 2026-11-11 CalculateDetection read ([stealth-detection.md](../../stealth-detection.md)).
