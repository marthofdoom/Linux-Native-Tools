# Known hook sites

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## Before you hook

- A site that is only **installed** may never fire. Do not build a feature on it before you have a log line.
- Check the bytes at load **and** again at data load. Another plugin may patch the same place in between.
- Hook a call site or a function entry. Do not take the vtable slot 0x4CB9BE8: Starfield Engine Fixes replaces it.

State words: **PROVEN** = a log line from the running game. **SHIPPED** = in marth Loot Fix 1.0.0. **Installed** = bytes
matched and patched in the running game, no hit logged yet.

## Frame, console, save and load

| Call site | In function (id) + offset | Bytes | Callee (id) | Runs | State |
|---|---|---|---|---|---|
| 0x1888504 | 0x1888410 (99406) +0xF4 | `E8 C7 FA 04 01` | 0x28D7FD0 (139493) command queue | once per pass, main thread | PROVEN, SHIPPED |
| 0x1886327 | 0x1885CB0 (99398) +0x677 | `E8 04 CE 61 00` | 0x1EA3130 (113579) console drain | main thread; the safe place to call [`Land`](travel-and-landing.md) | PROVEN |
| 0x183C987 | 0x183C830 (98623) +0x157 | `E8 44 5C 00 00` | 0x18425D0 (98647) save, part 1 | before every save, before sites are cleaned and anything is written | PROVEN |
| 0x184177A | 0x1841610 (98642) +0x16A | `E8 A1 3E FD FF` | 0x1815620 (98380) read the save | a load begins. Arguments rcx, rdx, r8b, r9b; returns bool in `al` | PROVEN |
| 0x18417EF | 0x1841610 (98642) +0x1DF | `E8 3C 33 00 00` | 0x1844B30 (98652) after-load work | a load is done. Arguments rcx, edx | PROVEN |

## Items and dead bodies

| Place | In function (id) + offset | Bytes | Callee (id) | What it decides | State |
|---|---|---|---|---|---|
| 0x173245E | 0x1732350 (96190) +0x10E | `E8 9D 61 80 FF` | 0xF38600 (73733) is it an armor rack | loot count of worn pieces | PROVEN, SHIPPED |
| 0x1EAE022 | 0x1EADF60 (113674) +0xC2 | `E8 D9 A5 08 FF` | the same | container menu filter, mode 1 | SHIPPED, installed. **Mode 1 was never seen**; corpses open in mode 0 |
| 0x1EAF3D2 | 0x1EAF110 (113690) +0x2C2 | `E8 89 7B 00 00` | 0x1EB6F60 (113792) | container menu "Take All", per item | SHIPPED. The place was seen running in a probe; the replaced call has no log line of its own |
| 0x18DA76D | 0x18DA660 (100459) +0x10D | `E8 9E 01 00 00` | 0x18DA910 (100460) | the 10 % worn-armor roll at death | PROVEN, SHIPPED |
| 0x18E5650, function entry | (100538) | `48 89 4C 24 08` | | worn-visibility mask (Actor vtable 0x4CB9248, slot 0x134) | PROVEN, SHIPPED |
| 0x19480B0, function entry | (101136) | `48 89 5C 24 10` | | `Actor::RemoveItem`, vtable +0x458 | PROVEN, SHIPPED |

## Sites: creation

| Call site | In function (id) + offset | Bytes | Callee (id) | Runs | State |
|---|---|---|---|---|---|
| 0x18AD67F | 0x18AD2B0 (99804) +0x3CF | `E8 4C E2 FF FF` | 0x18AB8D0 (99802) create a site | queued sites, outside 3 km | PROVEN |
| 0x18AEDAA | 0x18AECC0 (99811) +0xEA | `E8 21 CB FF FF` | the same | sites made at once, and the planet scan | PROVEN |
| 0x18BA947 | 0x18BA850 (99908) +0xF7 | `E8 84 0F FF FF` | the same | **any** arrival of the player, also after a load, not only a ship landing. Rebuilds sites whose record has no instance | PROVEN |
| 0x76E18A | 0x76DF30 (51387) +0x25A | `E8 D1 DB 13 01` | 0x18ABD60 (99803) block creation | a whole landing area | PROVEN, in a test build only |
| 0x18ACC1A | 0x18ABD60 (99803) +0xEBA | `E8 81 0B 00 00` | 0x18AD7A0 (99805) request count | requests per block | test build only, no hit recorded here |

## Sites: deletion

The routes R1 to R5 are explained on
[planet-sites-deletion-and-identity.md](planet-sites-deletion-and-identity.md#the-five-routes-that-delete-placed-sites).

| Call site | In function (id) + offset | Bytes | Callee (id) | Route | State |
|---|---|---|---|---|---|
| 0x18B31BA | 0x18B30D0 (99833) +0xEA | `E8 F1 0E 00 00` | 0x18B40B0 (99840) remove one site | R1, count limit at a save | installed |
| 0x18B1DCB | 0x18B1C60 (99827) +0x16B | `E8 E0 22 00 00` | the same | R2, leaving a planet | PROVEN |
| 0x18B9E88 | 0x18B9CD0 (99898) +0x1B8 | `E8 23 A2 FF FF` | the same | R3, Papyrus | installed |
| 0x18B9FF5 | 0x18B9EE0 (99899) +0x115 | `E8 B6 A0 FF FF` | the same | R4, never visited | installed |
| 0x18BA02B | 0x18B9EE0 (99899) +0x14B | `E8 80 A0 FF FF` | the same | R4, old block | PROVEN |
| 0x77DA3A | 0x77D960 (51597) +0xDA | `E8 51 B2 BA 00` | 0x1328C90 (83309) can it be removed | R5, landing places, first loop | installed, not seen to ask |
| 0x77DA65 | 0x77D960 (51597) +0x105 | `E8 26 B2 BA 00` | the same | R5, second loop | installed, not seen to ask |

When you replace a removal: return true only if you called the original. A false "removed" makes R4 erase the record and
R1 count a delete that did not happen (READ).

## Travel: all installed, none ever seen to fire

These six matched and were patched in the running game. No log shows a hit, because no test trip used the star map.

| Call site | In function (id) + offset | Bytes | Callee (id) | Meant to catch |
|---|---|---|---|---|
| 0x17BD0E6 | 0x17BCED0 (97619) +0x216 | `E8 F5 A7 0B 00` | 0x18778E0 (99158) advance the calendar | end of a flight inside a system. The second argument is a float in xmm1 |
| 0x21125F5 | 0x2112320 (119862) +0x2D5 | `E8 B6 B1 FF FF` | 0x210D7B0 (119839) execute a grav jump | the plotted route is complete here |
| 0x16D4C7A | 0x16D48B0 (94930) +0x3CA | `E8 B1 2B 39 00` | 0x1A67830 (102937) hand in a travel request | trip to a body |
| 0x16D4F5F | 0x16D48B0 (94930) +0x6AF | `E8 CC 28 39 00` | the same | trip to a body, second place |
| 0x16BC5A6 | 0x16BBDE0 (94697) +0x7C6 | `E8 C5 26 12 00` | 0x17DEC70 (97897) `Land` | landing from the star map |
| 0x1A28E49 | 0x1A28CD0 (102646) +0x179 | `E8 E2 E9 03 00` | 0x1A67830 (102937) | trip to a reference |

## What other SFSE plugins patch

Trust: READ in their DLLs, as installed in December 2026.

| Plugin | Places |
|---|---|
| SFSE 0.2.21 | entry of 0x28D7FD0. Its save hooks are compiled out |
| Starfield Engine Fixes | vtable slot 0x4CB9BE8 (the worn-visibility function), only while it still holds the vanilla pointer |
| the same, option `bDisableFastTravelRestrictions` (off by default) | all nine calls of 0x17E73D0, the five of 0x1A29000, and 0x173802F, 0x1A27DF2, 0x16D3CD2, 0x15F653C |
| the same, option `bNoGravJumpLimit` | 0x21103EF, 0x211045A, 0x211058E |
| Baka Achievement Enabler | finds a place in 0x1844B30 (98652) by pattern |

StarUI HUD adds "take all" to quick loot through the menu file, not through code. The vanilla quick-loot menu has none.

## How to patch safely

Trust: PROVEN and SHIPPED (marth Loot Fix 1.0.0). Code:
[PatchMemory.cpp](https://github.com/marthofdoom/marth-Loot-Fix/blob/main/native/src/PatchMemory.cpp). The general method
for Skyrim and Starfield is on [../hook-site-verification.md](../hook-site-verification.md).

1. Resolve the id to an RVA, compare it with the RVA written in your source, compare the first bytes, compare the function
   that the `rel32` points to. On any miss do not install, and write one log line that names the site.
2. Group sites by feature. Install a group whole or not at all.
3. Write with **one 8-byte compare-exchange** when the changed bytes lie inside one aligned 8 bytes or one 64-byte cache
   line. The `rel32` of every call site above does. A failed exchange means that somebody else wrote first.
4. Check code that you only **read** as proof of an offset too (for example, the instruction that shows "+0x54 is the body
   id"). When the game is patched, the offset is refused together with the code that proved it.
5. Run all rows against the exe on disk in a host test. Then a wrong row fails in the build and never in the game.
