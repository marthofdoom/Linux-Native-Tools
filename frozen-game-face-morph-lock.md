# The game freezes for good after a load or a cell change: a leaked lock in face morphing

An engine bug: one head part with the wrong .tri file stops the whole game without a crash log. Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104.
Trust: PROVEN on AE (stacks and lock read in a live frozen process), READ on SE and 1.7. Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words).

## What happens

1. The function that applies a face morph locks the head's shape (`BSDynamicTriShape`: owner thread +0x168, count +0x16C).
2. It compares the number of vertices of the shape (u16 +0x15A) with the morph's (u32 +0x30).
3. If the shape has FEWER, it jumps to the end of the function and never unlocks.
4. The next worker that touches this shape waits forever. The frame job "Face morphing" (AE 0x6D36B0) waits for the worker, and the main loop waits for the job.

**Cause in the data:** a head part mesh and a .tri file that do not belong together (195 against 4183 vertices in the field case). Any placed NPC can carry it, also a corpse.

| | AE | SE | 1.7 |
|---|---|---|---|
| apply the morph | 26917 0x42FCC0 | 26342 0x3D6410 | 0x437050 |
| the jump that leaks | 0x42FD40 (`jb`) | 0x3D6495 (`je`) | 0x4370D0 (`jb`) |
| end of the function | 0x430165 | 0x3D68B5 | 0x4374F5 |
| lock / unlock | 70950 0xD38C60 / 70952 0xD38CC0 | 69566 0xC723C0 / 69568 0xC72420 | 0xEFD6B0 / 0xEFD710 |

## Cure

- In the data: find the head part and give it the right .tri.
- In code (READ, the patch had no field test when this was written): send the jump through a stub that calls the unlock (rdi = shape; all volatile registers are free there), then goes to the end.
- SSE Engine Fixes' `FaceGenMorphDataHeadNullptrCrash` patches the neighbor function (26918 + 0x30). It does not cover this.

A second leak of the same kind, never seen running: 77483 0xE54370 (SE 0xD79400, 1.7 0x1019C00), when a hit was found and the first two integers of the settings struct are 1.

## How it was found, and the dead end before it

**Dead end:** the first explanation, made from logs only, was "StopCombat ran on the wrong thread" (thought 70 % sure). That was fixed, and the freeze stayed. The cause of an older freeze, in a build that ran StopCombat inside combat jobs, is still open. For a hang, take the stacks first:
[deploy-and-logs.md](deploy-and-logs.md#the-game-is-frozen-not-crashed).

A `BSSpinLock` is {u32 owner thread, u32 count}. An owner that is nowhere inside the locked code means a leaked lock. Look for an early return between lock and unlock. Useful places on AE: the spin wait 0x1AF7D0, the job join 0x5FC210.
From the shape to the actor: NiAVObject user data (+0xF8) on the actor's root, form id at +0x14.
