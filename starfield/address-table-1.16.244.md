# Address table for Starfield.exe 1.16.244.0

> For `Starfield.exe` **1.16.244.0** (Steam build 23518663) and **no other version**. RVAs, image base 0x140000000. Ids are of
> `versionlib-1-16-244-0.bin`. Trust words: [README](README.md#trust-words).

## Check the table against your files

```
python3 check_addresses.py <Starfield.exe> <versionlib-1-16-244-0.bin>
```

[check_addresses.py](check_addresses.py) needs only Python. With the library of this version it compares every row below: id to
RVA, first bytes, and for a call its distance, its written target and where it goes. A row that it cannot read, or a missing
row, fails too. On 27 December 2026 the id and
first bytes of every row matched the exe of this version; the stricter comparison of the call rows has not been run on it yet.

## After a game update

1. **Until you have checked, assume that every row is wrong.** The code must refuse to run on another version.
2. Keep a copy of the old exe before the update.
3. Run the script with the **new** exe and the **new** library file. It lists the rows that moved with the same code apart from
   those that changed. It exits with 0 when rows have only moved: the written RVAs are still wrong then.
4. A row that only moved still needs its call sites checked: the function may be the same and its caller not.
5. Read a changed row again in the disassembly ([reading-method.md](reading-method.md)). Never take over a new number unread.
6. Structure offsets on the other pages have no row of their own unless a "checked, not called" row covers the code that proves
   them. Read the others again.

## How to use a row in code

At load, for each row that you need: resolve the id, compare with the RVA in your source, compare the bytes, for a call compare the
target. **On any mismatch do not install that feature, and write one log line that names the row.** Check again at data load, since
another plugin may have patched the place. More: [known-hooks.md](known-hooks.md#how-to-patch-safely).

## How to read the columns

- "First bytes" are those in the unpatched exe. Data addresses have none; for them only the id can be compared.
- "Checked, not called": a plugin compares a stretch of code there as proof of an offset or a rule. It does not patch or call it.
- Names are descriptions by the readers, not engine symbols.
- The trust word is about the **address**. PROVEN: a log or an effect in game shows that it was used and did what the name says.
  SHIPPED: used by marth Loot Fix 1.0.0. READ: compared with the exe, and for most rows also at every start of a plugin in the
  running game. Whether a statement about behavior is right is said on the page of the subject.

## Table 1: addresses that a plugin checks before it installs

| RVA | Id + offset | First bytes | Calls | What it is | Trust |
|---|---|---|---|---|---|
| 0x4E7B0 | 4053 | `48 83 EC 28 41 B8 02 00` |  | registration of uPlanetContentMinRequestsPerBlock (checked, not called) | READ |
| 0x4E7E0 | 4054 | `48 83 EC 28 41 B8 03 00` |  | registration of uPlanetContentMaxRequestsPerBlock (checked, not called) | READ |
| 0x4E930 | 4061 | `48 83 EC 28 41 B8 0A 00` |  | registration of uPlanetContentMinWorldspaceRequestsPoints (checked, not called) | READ |
| 0x4E960 | 4062 | `48 83 EC 28 41 B8 1E 00` |  | registration of uPlanetContentMaxWorldspaceRequestsPoints (checked, not called) | READ |
| 0x4E990 | 4063 | `48 83 EC 28 C5 FA 10 15` |  | registration of fPlanetContentMaxNewWorldspacesPerScan (checked, not called) | READ |
| 0x4EA50 | 4067 | `48 83 EC 28 41 B8 64 00` |  | registration of uPlanetContentMaxSavedOverlays (checked, not called) | READ |
| 0x4FB90 | 4131 | `48 83 EC 28 41 B8 03 00` |  | registration of uLandingKeepBufferSize (checked, not called) | READ |
| 0x82EB0 | 5256 | `48 83 EC 28 C5 FA 10 15` |  | register fSpaceshipFarTravelTimePassedScale (checked, not called) | READ |
| 0x8C750 | 5890 | `48 83 EC 28 C5 FA 10 15` |  | register fCalendarTimeScaleSpace (checked, not called) | READ |
| 0x2B6720 | 35640 | `8B 41 04 48 8B D1 48 83 C1 04` |  | site manager unlock | READ |
| 0x2B7070 | 35650 | `4C 8B 49 08 44 39 42 24` |  | reference lookup functor: handle at +0x24 (checked, not called) | READ |
| 0x2B7320 | 35657 | `48 8B 02 4C 8B CA 4C 8B` |  | a sink's second function takes the event and its source (checked, not called) | READ |
| 0x2BAD20 | 35786 | `4C 8B DC 49 89 4B 08 53 48 83 EC 30 48 8B D9 48` |  | reference of a handle | READ |
| 0x2C45A0 | 35983 | `8B 41 04 48 8B D1 48 83` |  | WriteUnlock | SHIPPED |
| 0x34ABA0 | 37938 | `48 83 EC 28 48 8B C1 48 8B 09` |  | release a component | READ |
| 0x35ABA0 | 38129 | `48 89 5C 24 08 57 48 83` |  | Queue3DUpdate | SHIPPED |
| 0x384600 | 38742 | `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48` |  | give a reference back; ReleaseRef | SHIPPED |
| 0x3A3850 | 39317 | `48 89 5C 24 10 48 89 74 24 18 57 41 54 41 55 41` |  | the path of a course | READ |
| 0x3A5A2F | 39355 +0x9F | `8B 05 DB 0D B0 05 44 8B` |  | the clamp of a landing position around the origin (checked, not called) | READ |
| 0x3AD788 | 39515 +0x5F8 | `80 7D 77 00 0F 95 C0 41` |  | a yes/no option: the value at +0x68 (checked, not called) | READ |
| 0x3AD812 | 39515 +0x682 | `0F B6 4D 7F 85 C9 74 32` |  | a record of kind 0 makes a yes/no option (checked, not called) | READ |
| 0x3ADD30 | 39518 +0x100 | `0F 97 C0 88 47 68 48 83` |  | a yes/no option takes its saved value (checked, not called) | READ |
| 0x3ADD81 | 39519 +0x31 | `0F B6 41 69 88 41 68 48` |  | a yes/no option without a saved value takes its default (checked, not called) | READ |
| 0x3ADDF0 | 39521 | `40 53 48 83 EC 30 48 0F BE 41 7C` |  | gameplay option setter (layout witness) | READ |
| 0x48EC60 | 43026 | `48 89 5C 24 08 57 48 83 EC 30` |  | keyword component of a PlanetData form | READ |
| 0x4997E2 | 43510 +0x32 | `48 8B 0D 3F 03 B4 05 48` |  | the loaded files by kind at data handler +0x1580 (checked, not called) | READ |
| 0x50A840 | 44761 | `48 89 5C 24 08 48 89 74 24 10` |  | marker data | READ |
| 0x565C60 | 45851 | `48 89 5C 24 08 57 48 83 EC 20` |  | worldspace of a reference | READ |
| 0x565C6A | 45851 +0xA | `48 8B 91 B0 00 00 00 33` |  | the worldspace of a reference without an attached cell (checked, not called) | READ |
| 0x5857D9 | 46100 +0x1C9 | `48 8B 01 48 8B 58 30 80` |  | the cell walk takes attached cells only (+0x4F is 10) (checked, not called) | READ |
| 0x585CB0 | 46103 | `48 8B C4 48 89 58 08 48` |  | walk over the attached cells | READ |
| 0x585D2E | 46103 +0x7E | `49 8B 06 48 8B 16 49 8B` |  | the cell walk calls its second function (this, cell), 1 = go on (checked, not called) | READ |
| 0x593280 | 46349 | `48 89 5C 24 08 48 89 6C 24 10` |  | visit every form of a type | READ |
| 0x5932A2 | 46349 +0x22 | `0F B6 C2 48 83 C0 05 48` |  | the form array of a type (checked, not called) | READ |
| 0x5932E1 | 46349 +0x61 | `48 8B 13 48 85 D2 74 0F` |  | a visitor's third function takes each form, 0 stops (checked, not called) | READ |
| 0x598430 | 46372 | `48 89 6C 24 18 57 48 83` |  | LookupFileByName | SHIPPED |
| 0x598460 | 46372 +0x30 | `48 8B 33 48 85 F6 74 24` |  | file name at +0x38 (checked, not called) | READ |
| 0x5B62A0 | 1015183 | `44 8B C2 4C 8B C9 41 C1 E8` |  | FileOfId; file of an id (checked, not called) | READ |
| 0x5B78C0 | 1015184 | `44 8B 02 4C 8B D2 45 85 C0` |  | LocalToRuntime; local id to run-time id (checked, not called) | READ |
| 0x5C8EDA | 47081 +0xA | `48 8B DA 48 8D 79 F8 49` |  | a location's keywords: count +0x68, pointers +0x70 (checked, not called) | READ |
| 0x5DE3B0 | 47401 | `89 4C 24 08 53 48 83 EC` |  | LookupFormByID | PROVEN, SHIPPED |
| 0x63CF10 | 48483 | `48 89 5C 24 10 48 89 6C` |  | MakeItemHandle | SHIPPED |
| 0x63D720 | 48490 | `48 89 5C 24 08 48 89 74` |  | ReleaseItemHandle | SHIPPED |
| 0x63E4E0 | 48502 | `48 89 5C 24 10 48 89 4C` |  | MakeItem | SHIPPED |
| 0x63FAF0 | 48520 | `48 83 EC 28 8B 41 10 85` |  | IsQuestItem | READ |
| 0x6424E0 | 48556 | `40 56 57 41 56 48 83 EC` |  | DestroyStacks | SHIPPED |
| 0x643360 | 48566 | `48 89 5C 24 08 44 88 4C` |  | AddEntry | SHIPPED |
| 0x76E18A | 51387 +0x25A | `E8 D1 DB 13 01` | 0x18ABD60 (99803) | block creation call | PROVEN |
| 0x76E380 | 51390 | `48 8B 0D F9 39 A7 05 E9` |  | ContentPlacement vfunc +0x20 is the planet content wait (checked, not called) | READ |
| 0x76EC81 | 51401 +0x81 | `41 8B 44 24 28 41 89 44` |  | a body id is its form's id, at PlanetData +0x54 (checked, not called) | READ |
| 0x7791D0 | 51562 | `48 89 5C 24 08 48 89 6C 24 20` |  | PlanetData form of a body id | PROVEN |
| 0x77927F | 51562 +0xAF | `48 8B D8 48 85 C0 74 06` |  | PlanetData form of a body id: type 0xBA or null; planet form of a body id: type 0xBA or null (checked, not called) | READ |
| 0x77D97A | 51597 +0x1A | `8B 1D A0 1E 71 05 85 DB` |  | the landing buffer is read at the object's +8 (checked, not called) | READ |
| 0x77DA3A | 51597 +0xDA | `E8 51 B2 BA 00` | 0x1328C90 (83309) | CanRemove call (R5, first loop) | READ |
| 0x77DA65 | 51597 +0x105 | `E8 26 B2 BA 00` | 0x1328C90 (83309) | CanRemove call (R5, second loop) | READ |
| 0x77FCA4 | 51611 +0x84 | `4D 85 F6 0F 85 E1 03 00` |  | no ship and bOnlyForShip:Landing set: no landing overlay (checked, not called) | READ |
| 0x786690 | 51710 | `48 89 5C 24 08 48 89 6C 24 18` |  | surface location of a body | READ |
| 0x7866FE | 51710 +0x6E | `8B 08 E8 AB 7C E5 FF 48` |  | the surface location is a location form or null (checked, not called) | READ |
| 0x787332 | 51719 +0xF2 | `48 3B B7 C0 00 00 00 74` |  | a location's parent at +0xC0 (checked, not called) | READ |
| 0x78B077 | 51740 +0x47 | `E8 34 40 00 00 49 8D 4E` |  | the planet setter takes the planet state write lock +0x24 (checked, not called) | READ |
| 0x78B52D | 51740 +0x4FD | `C5 F8 10 4D E8 C4 C1 78` |  | the planet setter keeps the coordinates at +0xB0; origin coords at planet state +0xB0, origin key at +0xC8 (checked, not called) | READ |
| 0x78D370 | 51762 | `48 89 5C 24 10 48 89 6C` |  | place a longitude and latitude on the planet | READ |
| 0x78D417 | 51762 +0xA7 | `8B 8C 24 B0 00 00 00 8B` |  | the position is 100 x the cells from the origin (checked, not called) | READ |
| 0x78D447 | 51762 +0xD7 | `E8 B4 FC FF FF 48 8B F8` |  | the height is the loaded terrain's, else 0 (checked, not called) | READ |
| 0x911190 | 56998 | `48 8B C4 48 89 58 08 48 89 70 10` |  | distance of two bodies | PROVEN |
| 0x911444 | 56998 +0x2B4 | `41 83 EE 01 74 14 41 83` |  | the units of the distance function (checked, not called) | READ |
| 0x91149C | 56998 +0x30C | `C5 F9 2E FE 74 37 C5 F9` |  | the same star: the difference of the mean orbits (checked, not called) | READ |
| 0x911600 | 57000 | `48 89 5C 24 08 55 56 57 48 83 EC 30 8B D9 E8 9D` |  | form of a body, for an event | READ |
| 0x95190A | 57617 +0x5A | `48 8D 1D DF 7B 8C 05 48` |  | the galaxy pointer is stored at start-up and by a reset (checked, not called) | READ |
| 0x951CCA | 57618 +0x4A | `48 8B 0D B7 05 89 05 48` |  | a reset nulls the galaxy pointer (checked, not called) | READ |
| 0x96ECFF | 57896 +0x4F | `C5 FB 10 42 08 41 8B F0` |  | coordinates are radians, longitude first (checked, not called) | READ |
| 0x96EFD5 | 57898 +0x25 | `44 8B 4F 14 32 D2 44 8B` |  | the origin key is snapped to a half tile (checked, not called) | READ |
| 0xAC18B0 | 62144 | `48 89 5C 24 08 48 89 6C 24 10` |  | walk a location's references | READ |
| 0xAC18C4 | 62144 +0x14 | `8B 81 F8 00 00 00 48 8B` |  | the walk over a location's references (checked, not called) | READ |
| 0xAC7920 | 62211 | `48 8B 49 08 48 8B 41 08` |  | a location's entry begins with its type form (checked, not called) | READ |
| 0xAD0692 | 62317 +0x42 | `49 8B D6 48 8D 8C 24 90` |  | the instance maker names the instance by them (checked, not called) | READ |
| 0xAD3440 | 62342 | `48 83 EC 28 0F B6 51 48` |  | cell: interior +0x48, exterior data +0x58, worldspace +0x110; cell: interior +0x48, cell coords [+0x58], worldspace +0x110: its overlay (checked, not called) | READ |
| 0xAD3520 | 62344 | `48 89 5C 24 08 48 89 6C 24 18` |  | placed worldspace at a cell | PROVEN |
| 0xAD3581 | 62344 +0x61 | `48 85 ED 74 2E 48 8B D5` |  | the placed worldspace at a cell; the overlay at a cell: the worldspace itself, or the placed one, or null (checked, not called) | READ |
| 0xAD55C2 | 62370 +0x12 | `C5 FB 10 22 48 8B F9 C5` |  | a site is named by its latitude +8 and longitude +0 (checked, not called) | READ |
| 0xB1E190 | 63054 | `48 89 5C 24 10 55 56 57` |  | walk over a cell's refs | READ |
| 0xB1E328 | 63054 +0x198 | `48 83 B9 98 00 00 00 00` |  | the ref walk calls its third function (this, &ref), 1 = go on (checked, not called) | READ |
| 0xB21656 | 63114 +0x6 | `48 8B 01 48 8B DA FF 90` |  | Actor vfunc +0x558 calls +0x560 (checked, not called) | READ |
| 0xB58D50 | 63482 | `48 89 5C 24 10 55 56 57 48 83 EC 40 40 32 F6 48` |  | a reference is in space | READ |
| 0xB5C350 | 63520 | `48 89 5C 24 20 55 56 57` |  | InventoryChanged | SHIPPED |
| 0xB612E8 | 63548 +0x498 | `49 8B 04 24 4C 8D 44 24` |  | NPC loot: vfunc +0x458 call (checked, not called) | READ |
| 0xB614A1 | 63549 +0xD1 | `E8 FA 0C BD 00 84 C0 0F` |  | NPC loot visitor: shown, lootable, quest item (checked, not called) | READ |
| 0xB6B750 | 63619 | `48 89 5C 24 10 44 88 4C` |  | WornCount | SHIPPED |
| 0xB84890 | 63893 | `48 89 5C 24 08 55 56 57` |  | ResolveItemHandle | SHIPPED |
| 0xB9BF40 | 64215 | `48 83 EC 28 65 48 8B 04 25 58 00 00 00` |  | source of ObjectScannedEvent | READ |
| 0xB9C020 | 64217 | `48 83 EC 28 65 48 8B 04 25 58 00 00 00` |  | source of MapMarkerDiscoveredEvent | PROVEN |
| 0xBF5E84 | 65320 +0xF4 | `48 83 C1 50 48 8B 01 4C` |  | condition 860 asks a location's keyword base at +0x50 (checked, not called) | READ |
| 0xC0B0FC | 65713 +0x1C | `4C 8B 12 4D 85 D2 0F 84` |  | the keyword component: count +0x20, pointers +0x28 (checked, not called) | READ |
| 0xC1120E | 65797 +0x8E | `8B C8 E8 9B D1 9C FF 48` |  | a quest has form type 0x5B (checked, not called) | READ |
| 0xC28CB9 | 65973 +0x69 | `41 8B 4F 20 8B C1 C1 E8` |  | Disable skips a reference with form flag 0x800 (checked, not called) | READ |
| 0xC32580 | 66066 +0x70 | `74 0B 80 78 2E 0A 75 05` |  | GetGlobalValue: a TESGlobal (type 0x0A) holds its float at +0x48 (checked, not called) | READ |
| 0xC6753F | 66838 +0xF | `8B 05 CB 97 24 05 85 C0` |  | PickLastRef reads the last-created list (checked, not called) | READ |
| 0xC68FBF | 66849 +0x45F | `33 C0 89 44 24 28 88 44` |  | cow calls Land(out, body, &coords, 0, false, 0) (checked, not called) | READ |
| 0xC8A664 | 67179 +0x94 | `E8 D7 00 BB 00 4C 8D 84` |  | the console load names its file in the save folder (checked, not called) | READ |
| 0xD09FE0 | 68516 +0x30 | `83 C9 42 89 8B 14 01 00` |  | a failed quest has bits 1 and 6 (checked, not called) | READ |
| 0x1306E80 | 83007 | `40 53 55 56 57 41 56 48 81 EC` |  | scan state of a reference | PROVEN |
| 0x1306F9E | 83007 +0x11E | `0F B6 84 24 B0 00 00 00` |  | the scan state of a reference is 1 or 2 (checked, not called) | READ |
| 0x13070C0 | 83008 | `48 89 5C 24 18 48 89 74` |  | scan of a reference | PROVEN |
| 0x1328C90 | 83309 | `40 55 53 56 57 41 56 48 8B EC` |  | CanRemove | READ |
| 0x141CE3E | 85045 +0x16E | `48 8B 0D EB CD BB 04 C5` |  | the game places a longitude and latitude (state, &out, &coords) (checked, not called) | READ |
| 0x147D34D | 86514 +0x29D | `48 8B 16 48 83 C2 70 48` |  | quick-loot take: count and request (checked, not called) | READ |
| 0x147D589 | 86514 +0x4D9 | `4C 8D 45 A0 48 8D 54 24` |  | quick-loot take: vfunc +0x458 with the request (checked, not called) | READ |
| 0x14915A0 | 86800 | `48 83 EC 28 65 48 8B 04 25 58 00 00 00` |  | source of the HUD message event | READ |
| 0x15452E4 | 89240 +0x164 | `0F B7 41 20 66 89 03 0F` |  | marker type at +0x20, category at +0x22 (checked, not called) | READ |
| 0x1551C28 | 89277 +0x6F8 | `4C 8D 4D C7 41 B0 01 41` |  | the HUD asks whether a landing from the orbit is allowed (checked, not called) | READ |
| 0x1551C33 | 89277 +0x703 | `E8 98 57 29 00` | 0x17E73D0 (1016672) | the HUD asks for a landing from the orbit | READ |
| 0x1560110 | 89355 | `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48` |  | course: end | READ |
| 0x1599D32 | 90506 +0x7D2 | `E8 09 22 60 FF 48 85 DB` |  | the scanned event carries its reference at +0, its kind at +0x12 (checked, not called) | READ |
| 0x16841A4 | 93981 +0x184 | `8B 48 18 8B C1 C1 E8 04` |  | the star map's test of a marker (checked, not called) | READ |
| 0x16866DF | 93991 +0x6DF | `4C 8D 4C 24 60 41 B0 01` |  | the surface map asks whether a landing from the orbit is allowed: a place (checked, not called) | READ |
| 0x16866F1 | 93991 +0x6F1 | `E8 DA 0C 16 00` | 0x17E73D0 (1016672) | the surface map asks for a landing from the orbit at a place | READ |
| 0x1686DFD | 93993 +0xAD | `4C 8D 4D 9F 44 0F B6 C6` |  | the surface map asks whether a landing from the orbit is allowed: a marker (checked, not called) | READ |
| 0x1686E10 | 93993 +0xC0 | `E8 BB 05 16 00` | 0x17E73D0 (1016672) | the surface map asks for a landing from the orbit at a marker | READ |
| 0x1689370 | 94004 | `40 55 53 56 57 41 54 41` |  | the surface map lands (checked, not called) | READ |
| 0x1689C87 | 94005 +0x187 | `4C 8D 4C 24 40 41 B0 01` |  | the surface map asks whether a landing from the orbit is allowed: a free place (checked, not called) | READ |
| 0x1689C9D | 94005 +0x19D | `E8 2E D7 15 00` | 0x17E73D0 (1016672) | the surface map asks for a landing from the orbit at a free place | READ |
| 0x16B6ADA | 94652 +0xA | `8B 41 70 48 8B DA 89 02` |  | a course: its cost +0x70 (checked, not called) | READ |
| 0x16B776B | 94657 +0x7AB | `C7 83 C0 12 00 00 01 00` |  | a course: the kind of its route +0x68 (checked, not called) | READ |
| 0x16BA600 | 94689 | `89 54 24 10 55 53 56 57` |  | the star map makes a course (checked, not called) | READ |
| 0x16BA62E | 94689 +0x2E | `4C 89 6C 24 60 BB 01 00` |  | the star map asks with an empty string (checked, not called) | READ |
| 0x16BA64D | 94689 +0x4D | `E8 7E CD 12 00` | 0x17E73D0 (1016672) | the star map asks whether fast travel is allowed | READ |
| 0x16BA652 | 94689 +0x52 | `45 39 AE 80 12 00 00 75` |  | the star map asks only for an empty course (checked, not called) | READ |
| 0x16BA65B | 94689 +0x5B | `84 C0 75 1B` |  | the star map's branch on the answer | READ |
| 0x16BA65F | 94689 +0x5F | `48 8D 4C 24 60 66 83 7C` |  | a string: its text inline, or behind a pointer (checked, not called) | READ |
| 0x16BA67A | 94689 +0x7A | `4D 8D BE 58 12 00 00 49` |  | the star map clears its course first (checked, not called) | READ |
| 0x16BA68E | 94689 +0x8E | `E8 5D A9 A4 00` | 0x2104FF0 (119781) | the star map adds the body to its course | READ |
| 0x16BA693 | 94689 +0x93 | `44 8B E0 89 44 24 48 49` |  | the star map keeps the adding's answer (checked, not called) | READ |
| 0x16BA69D | 94689 +0x9D | `E8 4E B2 A4 00` | 0x21058F0 (119784) | the star map asks the course's cost | READ |
| 0x16BA6A2 | 94689 +0xA2 | `41 8B B6 40 13 00 00 8B` |  | the star map keeps the course's verdict (checked, not called) | READ |
| 0x16BAD0E | 94689 +0x70E | `48 8D 4D E8 E8 79 57 12` |  | the star map tries explored systems only when the course fails (checked, not called) | READ |
| 0x16BAE5D | 94689 +0x85D | `85 F6 40 0F 94 C6 EB 0D` |  | the star map accepts a course with verdict 0 (checked, not called) | READ |
| 0x16BB6C0 | 94696 | `40 53 56 57 41 54 41 55` |  | the star map's travel button (checked, not called) | READ |
| 0x16BB709 | 94696 +0x49 | `BA 00 40 00 00 48 8B 0D` |  | the travel button asks two travel controls (checked, not called) | READ |
| 0x16BB77E | 94696 +0xBE | `41 8B 9E 58 12 00 00 4D` |  | a course: legs +0x28, +0x30, 0x28 bytes each (checked, not called) | READ |
| 0x16BB7A2 | 94696 +0xE2 | `3B FB 74 05 45 84 E4 75` |  | the travel button: what they allow (checked, not called) | READ |
| 0x16BB7F3 | 94696 +0x133 | `80 3D B4 ED 7E 04 00 0F` |  | the travel button: cruising needs power in the grav drive (checked, not called) | READ |
| 0x16BBDE0 | 94697 | `40 55 53 56 57 41 54 41` |  | the star map travels (checked, not called) | READ |
| 0x16BC159 | 94697 +0x379 | `33 C9 E8 40 45 12 00 49` |  | the star map makes the ship of the trip the home ship (checked, not called) | READ |
| 0x16BC1C0 | 94697 +0x3E0 | `48 8B CE E8 48 D6 A7 00` |  | the star map undocks a docked ship first (checked, not called) | READ |
| 0x16BC1D4 | 94697 +0x3F4 | `49 8D 8E 58 12 00 00 E8` |  | the star map counts the cost again and pays with it (checked, not called) | READ |
| 0x16BC20C | 94697 +0x42C | `E8 4F 2B A5 00` | 0x210ED60 (119844) | the star map pays the fuel | READ |
| 0x16BC5A6 | 94697 +0x7C6 | `E8 C5 26 12 00` | 0x17DEC70 (97897) | Land call (star map course) | READ |
| 0x16BC5AB | 94697 +0x7CB | `8B CF E8 4E 50 25 FF 4C` |  | the star map tells the game of the trip (checked, not called) | READ |
| 0x16CDD8A | 94894 +0x6A | `48 8D 54 24 30 48 8B 0F` |  | a PlanetData form's keywords are borrowed and released (checked, not called) | READ |
| 0x16D4C7A | 94930 +0x3CA | `E8 B1 2B 39 00` | 0x1A67830 (102937) | travel request call (body trip, first) | READ |
| 0x16D4F5F | 94930 +0x6AF | `E8 CC 28 39 00` | 0x1A67830 (102937) | travel request call (body trip, second) | READ |
| 0x17321A0 | 96189 | `48 89 5C 24 10 48 89 6C` |  | IsItemShownInUI | READ |
| 0x1732205 | 96189 +0x65 | `F6 47 20 07 74 6E 48 8B` |  | IsItemShownInUI worn-armor clause (checked, not called) | SHIPPED |
| 0x1732350 | 96190 | `48 89 5C 24 10 55 56 57` |  | LootableCount | READ |
| 0x17323A8 | 96190 +0x58 | `80 78 2E 22 0F 85 23 01` |  | LootableCount worn-armor clause (checked, not called) | SHIPPED |
| 0x173245E | 96190 +0x10E | `E8 9D 61 80 FF` | 0xF38600 (73733) | LootableCount worn-piece test (IsArmorRack call) | PROVEN, SHIPPED |
| 0x17BD0BB | 97619 +0x1EB | `C5 FA 10 05 F5 F4 6D 04` |  | the flight end: meters / max(scale, 1) real seconds in xmm1, the calendar in rcx (checked, not called) | READ |
| 0x17BD0E6 | 97619 +0x216 | `E8 F5 A7 0B 00` | 0x18778E0 (99158) | calendar call (flight end) | READ |
| 0x17C68BD | 97702 +0x3D | `48 8B 05 6C 33 81 04 8B` |  | current body id at planet state +0x80; the current body id at planet state +0x80 (checked, not called) | READ |
| 0x17DEC70 | 97897 | `48 89 5C 24 10 48 89 4C 24 08 55 56 57 41 54 41` |  | Land (travel to a planet surface) | PROVEN |
| 0x17DEE48 | 97897 +0x1D8 | `4C 8D 4C 24 50 44 8B C7` |  | Land sets the planet and tests the null cell handle (checked, not called) | READ |
| 0x17DEEB0 | 97897 +0x240 | `4D 85 ED 0F 84 E0 02 00` |  | Land makes no travel request when the cell does not resolve (checked, not called) | READ |
| 0x17DEF2D | 97897 +0x2BD | `41 F6 45 48 01 74 07 48` |  | cell +0x48 bit 0 interior, +0x110 worldspace (checked, not called) | READ |
| 0x17DEF75 | 97897 +0x305 | `45 84 F6 75 2B 48 83 7C` |  | Land makes none either with a home ship and no marker (checked, not called) | READ |
| 0x17DEFBC | 97897 +0x34C | `4D 85 FF 49 8D 87 8C 00` |  | a ref's position at +0x8C (checked, not called) | READ |
| 0x17DF155 | 97897 +0x4E5 | `48 8B 0D D4 40 76 04 48` |  | Land hands the travel request to player +0xA08 (checked, not called) | READ |
| 0x17DF199 | 97897 +0x529 | `C5 FC 10 45 00 48 8B 7D` |  | Land returns 40 bytes (checked, not called) | READ |
| 0x17DF266 | 97898 +0x56 | `48 8B 1D C3 A9 7F 04 48` |  | planet update: planet state write lock (checked, not called) | READ |
| 0x17DF2BF | 97898 +0xAF | `B9 3A 00 00 00 E8 E7 F0` |  | the calendar writes TimeScale (GLOB 0x3A) from fCalendarTimeScaleGround or Space (checked, not called) | READ |
| 0x17DF2D8 | 97898 +0xC8 | `B9 3A 00 00 00 E8 CE F0` |  | an arrival in space sets TimeScale from [0x5EA6500] (checked, not called) | READ |
| 0x17DF629 | 97898 +0x419 | `B2 01 48 8B 0D FE A5 7F` |  | planet update: 0x788E70 under that lock (checked, not called) | READ |
| 0x17E0080 | 97901 | `48 89 54 24 10 53 56 57 41 54 41 55 41 56 41 57` |  | what the count of a course runs: for the paying ship | READ |
| 0x17E0490 | 97902 | `4C 8B DC 49 89 4B 08 53 55 56 57 48 83 EC 48 48` |  | the ship that pays | READ |
| 0x17E05B0 | 97903 | `48 89 5C 24 20 57 48 83 EC 30 48 8B D9 C7 01 00` |  | the system a course starts in | READ |
| 0x17E06A0 | 97904 | `40 53 56 57 48 83 EC 40 0F B6 F1 48 8D 4C 24 78` |  | the home ship of a trip | READ |
| 0x17E261F | 97913 +0xF | `C7 01 00 00 00 00 4C 8B` |  | the current body in space is 0 until a ship is found, and needs a player (checked, not called) | READ |
| 0x17E2710 | 97914 | `40 53 48 83 EC 40 48 8B D9 48 8B 0D 10 0B 76 04` |  | the body the player is at; body the player is at | READ |
| 0x17E2719 | 97914 +0x9 | `48 8B 0D 10 0B 76 04 48` |  | the current body: on the ground by the player, in space by the ship (checked, not called) | READ |
| 0x17E27F1 | 97914 +0xE1 | `48 8D 4C 24 68 E8 15 FE` |  | the current body in space (checked, not called) | READ |
| 0x17E2810 | 97915 | `48 89 5C 24 08 57 48 83` |  | the ship may land from the orbit (checked, not called) | READ |
| 0x17E2842 | 97915 +0x32 | `B2 01 48 8B CB E8 F4 3F` |  | the star map lands from a ship in space that does not jump, while the orbit landing control is on (checked, not called) | READ |
| 0x17E3E90 | 1016669 | `48 89 5C 24 08 55 56 57 48 83 EC 20 8B D9 40 32` |  | a body has an incursion | READ |
| 0x17E71F0 | 97937 | `40 53 48 83 EC 20 48 8B D9 E8 02 39 FF FF 8B 5B` |  | the list of the closed bodies | READ |
| 0x17E72D0 | 1016671 | `48 89 5C 24 20 56 48 83 EC 20 8B D9 84 D2 74 24` |  | a body is open to fast travel | READ |
| 0x17E73D0 | 1016672 | `48 89 5C 24 08 48 89 74 24 18 48 89 7C 24 20 88` |  | the game allows fast travel to a body | READ |
| 0x17E8560 | 97944 | `48 89 5C 24 08 55 56 57 41 54 41 55 41 56 41 57` |  | make a ship the home ship | READ |
| 0x17EAEA0 | 97971 | `48 89 5C 24 10 48 89 6C 24 18 48 89 74 24 20 57` |  | a ship may become the home ship | READ |
| 0x17EC4A0 | 98004 | `40 53 55 56 57 41 54 41 56 41 57 48 83 EC 40 4C` |  | a lock on fast travel: who is near the ship | READ |
| 0x1817821 | 98380 +0x2201 | `B0 01 C5 F8 28 B4 24 10` |  | the save reader's one return is true (checked, not called) | READ |
| 0x182BD55 | 98495 +0x275 | `48 8B 0D 9C 10 7B 04 48` |  | GameDaysPassed at calendar +0x30 (checked, not called) | READ |
| 0x183A77C | 98614 +0x3C | `4C 8D 05 DD 9A 79 04 FF` |  | the save folder: My Games folder + sLocalSavePath (checked, not called) | READ |
| 0x183C5FD | 98622 +0x6D | `48 89 87 50 09 00 00 33` |  | a save stores its start time (checked, not called) | SHIPPED |
| 0x183C60E | 98622 +0x7E | `33 D2 48 8B CF E8 D8 A8` |  | every save asks whether it may be made (checked, not called) | READ |
| 0x183C942 | 98623 +0x112 | `E8 F9 DD FF FF 4C 8D 85` |  | a save names its file in the save folder (checked, not called) | READ |
| 0x183C987 | 98623 +0x157 | `E8 44 5C 00 00` | 0x18425D0 (98647) | SaveGame part 1 call | PROVEN |
| 0x184150D | 98640 +0xAD | `48 89 83 50 09 00 00 C7` |  | a load stores its start time (checked, not called) | SHIPPED |
| 0x184177A | 98642 +0x16A | `E8 A1 3E FD FF` | 0x1815620 (98380) | read the save call | PROVEN |
| 0x184177F | 98642 +0x16F | `44 0F B6 F0 88 85 C0 06` |  | a load skips the after-load work when the reader fails (checked, not called) | READ |
| 0x18417EF | 98642 +0x1DF | `E8 3C 33 00 00` | 0x1844B30 (98652) | after-load work call | PROVEN |
| 0x1846EF0 | 98657 | `48 89 5C 24 08 48 89 74` |  | may a save be made (checked, not called) | READ |
| 0x1846F31 | 98657 +0x41 | `48 8B 05 F8 C2 6F 04 48` |  | no save: the player is asked (checked, not called) | READ |
| 0x1846F6E | 98657 +0x7E | `F6 80 64 0F 00 00 01 0F` |  | no save while bit 0 of the player's +0xF64 is set (checked, not called) | READ |
| 0x18501C4 | 98691 +0x14 | `4C 8B 35 1D D5 61 04 4C` |  | save/load requests are handled on the manager (checked, not called) | SHIPPED |
| 0x185020F | 98691 +0x5F | `41 8B 46 54 85 C0 74 0B` |  | a save waits for its passes (checked, not called) | READ |
| 0x1850222 | 98691 +0x72 | `41 8B 46 50 A9 D4 40 00` |  | save/load requests: the load group 0x40D4 (checked, not called) | SHIPPED |
| 0x1851F47 | 98699 +0x147 | `81 4F 50 00 40 00 00 48` |  | console load requests with bit 0x4000 (checked, not called) | SHIPPED |
| 0x1877790 | 99154 | `33 C0 48 39 05 77 9F 5F` |  | engine main thread getter (checked, not called) | READ |
| 0x18778E0 | 99158 | `48 89 5C 24 08 48 89 6C 24 18` |  | advance the calendar | PROVEN |
| 0x18778F2 | 99158 +0x12 | `48 8B 41 38 48 8B F1 C5` |  | the clock takes real seconds x TimeScale / 3600 hours (checked, not called) | READ |
| 0x187FDD0 | 99355 | `40 56 48 83 EC 20 BE 08` |  | is a game reset running | READ |
| 0x187FE52 | 99355 +0x82 | `48 8B 0D AF 57 73 04 48` |  | a posted game reset is running: state 1, its event not set (checked, not called) | READ |
| 0x18846B5 | 99392 +0x205 | `E8 F6 BA FC FF 41 80 BE` |  | the save/load request handler call (checked, not called) | SHIPPED |
| 0x1885D72 | 99398 +0xC2 | `E8 89 5A 00 00 E8 54 A0` |  | the frame pass asks for a running reset after the tasks (checked, not called) | READ |
| 0x1886317 | 99398 +0x667 | `E8 14 20 01 00 84 C0 74` |  | the pass runs the console line queue (checked, not called) | READ |
| 0x1886327 | 99398 +0x677 | `E8 04 CE 61 00` | 0x1EA3130 (113579) | console queue drain call (pass) | PROVEN |
| 0x1888504 | 99406 +0xF4 | `E8 C7 FA 04 01` | 0x28D7FD0 (139493) | main-loop pass: command-queue run call | PROVEN, SHIPPED |
| 0x18889CB | 99406 +0x5BB | `E8 E0 BA FF FF 49 8B CD` |  | main loop runs the save/load requests after the frame hook (checked, not called) | SHIPPED |
| 0x1888ACC | 99406 +0x6BC | `FF 05 9E CD 04 04 C7 05` |  | main loop counts frames (checked, not called) | SHIPPED |
| 0x1898895 | 99482 +0x25 | `FF 15 7D 6B 1A 02 89 05` |  | startup stores the engine main thread id (checked, not called) | SHIPPED |
| 0x18ABA73 | 99802 +0x1A3 | `45 33 C9 4D 8B C6 49 8B` |  | CreateSite passes its 16 bytes to the instance maker (checked, not called) | READ |
| 0x18ABB4D | 99802 +0x27D | `C4 C1 78 10 06 C5 F8 11` |  | CreateSite writes the site record (checked, not called) | READ |
| 0x18ACC1A | 99803 +0xEBA | `E8 81 0B 00 00` | 0x18AD7A0 (99805) | request count call | READ |
| 0x18AD67F | 99804 +0x3CF | `E8 4C E2 FF FF` | 0x18AB8D0 (99802) | CreateSite call (block) | PROVEN |
| 0x18AD81A | 99805 +0x7A | `8B 0D 90 18 5E 04 85 C9` |  | request count reads Max (checked, not called) | READ |
| 0x18AD83C | 99805 +0x9C | `8B 3D 4E 18 5E 04 2B CF` |  | request count reads Min (checked, not called) | READ |
| 0x18AEDAA | 99811 +0xEA | `E8 21 CB FF FF` | 0x18AB8D0 (99802) | CreateSite call (scan) | PROVEN |
| 0x18B0DE9 | 99819 +0x29 | `48 8D 99 00 03 00 00 48` |  | the walk over the bodies of the site manager (checked, not called) | READ |
| 0x18B1323 | 99821 +0x243 | `80 78 30 00 75 04 C6 40` |  | the scanned mark of a site record (checked, not called) | READ |
| 0x18B1B52 | 99826 +0x12 | `8B 87 4C 03 00 00 90 85` |  | planet content wait: loops while +0x34C or +0x348; planet content wait: loop while +0x34C or +0x348 (checked, not called) | READ |
| 0x18B1DCB | 99827 +0x16B | `E8 E0 22 00 00` | 0x18B40B0 (99840) | RemoveOne call (R2) | PROVEN |
| 0x18B3165 | 99833 +0x95 | `8B F0 2B 35 E3 C0 5D 04` |  | the count limit is read at the object's +8 (checked, not called) | READ |
| 0x18B31BA | 99833 +0xEA | `E8 F1 0E 00 00` | 0x18B40B0 (99840) | RemoveOne call (R1) | READ |
| 0x18B3FEF | 99838 +0x1BF | `48 8B 47 10 48 85 C0 74` |  | the location of a site's instance (checked, not called) | READ |
| 0x18B40B0 | 99840 | `48 89 5C 24 18 57 48 83 EC 30` |  | RemoveOne | READ |
| 0x18B40BA | 99840 +0xA | `48 8B F9 48 8B 51 10 48` |  | a site record holds its instance at +0x10 (checked, not called) | READ |
| 0x18B9E88 | 99898 +0x1B8 | `E8 23 A2 FF FF` | 0x18B40B0 (99840) | RemoveOne call (R3) | READ |
| 0x18B9FF5 | 99899 +0x115 | `E8 B6 A0 FF FF` | 0x18B40B0 (99840) | RemoveOne call (R4, never visited) | READ |
| 0x18BA02B | 99899 +0x14B | `E8 80 A0 FF FF` | 0x18B40B0 (99840) | RemoveOne call (R4, old) | PROVEN |
| 0x18BA947 | 99908 +0xF7 | `E8 84 0F FF FF` | 0x18AB8D0 (99802) | CreateSite call (landing) | PROVEN |
| 0x18BAA16 | 99909 +0x16 | `48 8B 69 20 45 33 FF 4C` |  | the walk over the tiles and records of a body (checked, not called) | READ |
| 0x18BBC46 | 99938 +0x6 | `48 8B 39 8B 4A 08 E8 5F` |  | a location's entry holds the reference's form id at +8 (checked, not called) | READ |
| 0x18BBC8B | 99938 +0x4B | `F7 43 20 20 08 00 00 75` |  | the engine shows the markers of a site: bits 4, 0 and 1 (checked, not called) | READ |
| 0x18BBC94 | 99938 +0x54 | `48 8B 8B C8 00 00 00 E8` |  | marker data from the extra data at reference +0xC8 (checked, not called) | READ |
| 0x18BBF15 | 99940 +0x15 | `48 8B 35 14 DD 71 04 48` |  | planet content request: planet state read lock, then +0x348 - 1 (checked, not called) | READ |
| 0x18BD322 | 99962 +0x12 | `48 8D 0D 9F 6A 68 04 48` |  | deferred-command drain takes the lock the kill compares (checked, not called) | READ |
| 0x18BEC3F | 99976 +0x15F | `80 3D 18 6C 01 04 00 0F` |  | kill acts at once only inside the deferred-command drain (checked, not called) | READ |
| 0x18DA76D | 100459 +0x10D | `E8 9E 01 00 00` | 0x18DA910 (100460) | DeathDropWornArmor 10% roll call | PROVEN, SHIPPED |
| 0x18E5650 | 100538 | `48 89 4C 24 08` |  | worn-visibility mask function | PROVEN, SHIPPED |
| 0x18E5680 | 100538 +0x30 | `48 8B 99 28 02 00 00 48` |  | mask function dead early-out (checked, not called) | SHIPPED |
| 0x18E6770 | 100540 | `40 55 53 56 57 41 54 41` |  | ApplyWornVisibility | SHIPPED |
| 0x19480B0 | 101136 | `48 89 5C 24 10` |  | Actor::RemoveItem | PROVEN, SHIPPED |
| 0x19A20C0 | 101949 | `48 89 5C 24 18 48 89 4C` |  | Equip | PROVEN, SHIPPED |
| 0x19A2780 | 101951 | `48 89 5C 24 18 48 89 4C` |  | Unequip | PROVEN, SHIPPED |
| 0x1A20411 | 102632 +0x91 | `49 8B 86 B0 00 00 00 48` |  | player: parent cell +0xB0, travel request flag +0xA9D; a reference's parent cell at +0xB0 (checked, not called) | READ |
| 0x1A20454 | 102632 +0xD4 | `41 80 BE 9D 0A 00 00 00` |  | a travel request waits: player +0xA9D (checked, not called) | READ |
| 0x1A23C99 | 102635 +0x99 | `C7 43 54 03 00 00 00 40` |  | an arrival asks for its autosave three passes ahead (checked, not called) | READ |
| 0x1A28CE9 | 102646 +0x19 | `48 8D 6C 24 C1 48 81 EC` |  | a trip to a place: who asked for it (checked, not called) | READ |
| 0x1A28E27 | 102646 +0x157 | `40 88 75 08 C7 45 03 05` |  | a trip to a place: the request holds it (checked, not called) | READ |
| 0x1A28E49 | 102646 +0x179 | `E8 E2 E9 03 00` | 0x1A67830 (102937) | travel request call (place trip) | READ |
| 0x1A29000 | 102648 | `48 89 5C 24 08 44 88 4C 24 20 44 88 44 24 18 55` |  | the locks on fast travel for another | READ |
| 0x1A29510 | 102649 | `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57` |  | the locks on fast travel for the player | READ |
| 0x1A33D3B | 102678 +0x8B | `8B 0D CF 2A 47 04 03 C9` |  | the playable border around the origin (checked, not called) | READ |
| 0x1A46D45 | 102765 +0x405 | `0F B6 86 64 0F 00 00 88` |  | a save holds that byte (checked, not called) | READ |
| 0x1A491F0 | 102766 +0x2A0 | `49 8D 96 64 0F 00 00 41` |  | a load reads that byte back (checked, not called) | READ |
| 0x1A4C151 | 102770 +0x1D1 | `44 88 A6 64 0F 00 00 4C` |  | a reset clears that byte (checked, not called) | READ |
| 0x1A600DB | 102866 +0x44B | `41 8B 4E 18 F6 C1 01 74` |  | the discovery loop sets marker flag bit 5 (checked, not called) | READ |
| 0x1A6026C | 102866 +0x5DC | `E8 AF BD 13 FF 48 B9 01` |  | the discovered event carries its reference at +0 (checked, not called) | READ |
| 0x1EA1E10 | 113576 | `48 89 54 24 10 4C 89 44` |  | ExecuteConsoleLine | PROVEN |
| 0x1EA22D0 | 113576 +0x4C0 | `48 8B C6 83 E0 1F 48 69` |  | console line executor queues each statement (checked, not called) | READ |
| 0x1EA247F | 113576 +0x66F | `48 8D 46 01 49 23 C5 48` |  | a console statement is published once it is whole (checked, not called) | READ |
| 0x1EA3240 | 113579 +0x110 | `48 8B C7 83 E0 1F 4C 69` |  | a console statement's text in its slot (checked, not called) | READ |
| 0x1EA3383 | 113579 +0x253 | `45 33 C0 48 8D 54 24 38` |  | the console queue drain walks the attached cells (checked, not called) | READ |
| 0x1EA8BA0 | 113609 | `40 53 48 83 EC 20 48 8B` |  | the console drain takes the next statement (checked, not called) | READ |
| 0x1EA8C43 | 113609 +0xA3 | `4C 8B 42 08 49 8B 80 00` |  | the console drain goes to the next block (checked, not called) | READ |
| 0x1EAE022 | 113674 +0xC2 | `E8 D9 A5 08 FF` | 0xF38600 (73733) | container menu filter, mode 1 (IsArmorRack call) | SHIPPED |
| 0x1EAF3D2 | 113690 +0x2C2 | `E8 89 7B 00 00` | 0x1EB6F60 (113792) | container menu Take All per-item call | SHIPPED |
| 0x1F17B54 | 114883 +0x4 | `C5 F8 57 C0 48 8D 44 24` |  | Planet.GetDayLength: the store and its two arguments (checked, not called) | READ |
| 0x1F18950 | 114892 | `48 83 EC 28 41 8B 48 54` |  | PlanetData +0x54 is the body id (checked, not called) | READ |
| 0x1F1AE90 | 114911 | `48 89 5C 24 20 55 56 57 41 56` |  | day length of a body | READ |
| 0x1F1AF3B | 114911 +0xAB | `C5 FA 10 05 19 9C FE 02` |  | a day is 24 / turns of the body at form +0x54 (checked, not called) | READ |
| 0x20034FE | 117306 +0x1E | `48 8B 0D AB F1 1D 04 48` |  | Debug.ExecuteConsole tail jump into the console line executor (checked, not called) | READ |
| 0x2003AAE | 117311 +0x4E | `48 8D 4C 24 20 48 89 8C` |  | Debug.Notification sends its text (checked, not called) | READ |
| 0x20149C0 | 117497 | `4C 8B 05 69 E8 F2 03 41` |  | SetInChargen sets that bit (checked, not called) | READ |
| 0x206C400 | 118275 | `48 89 5C 24 08 48 89 6C 24 10` |  | EnableFastTravel (vm, stack, reference, on) | READ |
| 0x206C435 | 118275 +0x35 | `48 8B 8F C8 00 00 00 E8` |  | a marker is a target of fast travel: bit 1, and an event for the maps (checked, not called) | READ |
| 0x2075F00 | 118356 | `40 53 48 83 EC 20 49 8B` |  | Is3DLoaded | READ |
| 0x2075F1C | 118356 +0x1C | `48 83 38 00 0F 95 C3 48` |  | Is3DLoaded: whether the ref has 3D (checked, not called) | READ |
| 0x2076660 | 118370 | `48 83 EC 28 49 8B C8 E8` |  | a reference is scanned when its state is 2 (checked, not called) | READ |
| 0x2080440 | 118457 | `48 89 5C 24 08 48 89 74 24 10` |  | SetMarkerDiscovered (vm, stack, reference) | READ |
| 0x2080455 | 118457 +0x15 | `49 8B 88 C8 00 00 00 8B` |  | a marker is discovered: bit 5, and no event (checked, not called) | READ |
| 0x2080560 | 118459 | `48 89 5C 24 08 48 89 6C 24 10` |  | SetMarkerVisibleOnStarMap (vm, stack, reference, on) | READ |
| 0x2080591 | 118459 +0x31 | `48 8B 8F C8 00 00 00 E8` |  | a marker is shown on the star map: bit 4 (checked, not called) | READ |
| 0x208145D | 118472 +0x1D | `45 33 C9 41 B0 0D 40 0F` |  | SetScanned stores through (ref, scanned, 0x0D, false) (checked, not called) | READ |
| 0x20CDC30 | 119066 | `41 8B 80 14 01 00 00 D1` |  | a quest is completed: flags +0x114, bit 1 (checked, not called) | READ |
| 0x2104D10 | 119778 | `48 89 5C 24 08 48 89 6C 24 18 48 89 74 24 20 48` |  | course: copy | READ |
| 0x2104ED0 | 119779 | `48 89 5C 24 18 48 89 4C 24 08 57 48 83 EC 20 48` |  | course: make | READ |
| 0x2104F26 | 119779 +0x56 | `8B 10 89 53 04 48 8D 4C` |  | a course: star +0, body +4, verdict +0xE8 (checked, not called) | READ |
| 0x2104FF0 | 119781 | `48 89 5C 24 08 48 89 74 24 10 57 41 54 41 55 41` |  | course: add a body | READ |
| 0x2105740 | 119782 | `48 89 5C 24 10 48 89 6C 24 18 56 57 41 54 41 56` |  | which legs of a course are within reach | READ |
| 0x2105850 | 119782 +0x110 | `45 84 C0 75 09 41 3B DF` |  | a course: whether a leg is within reach +8 (checked, not called) | READ |
| 0x21058F0 | 119784 | `48 89 5C 24 08 57 48 83 EC 20 33 C0 48 8B F9 48` |  | course: cost and range | READ |
| 0x210D845 | 119839 +0x95 | `48 8B 15 E4 59 E3 03 4C` |  | the jump asks for the route only when the player flies (checked, not called) | READ |
| 0x210D9DC | 119839 +0x22C | `8B 05 6E C6 E2 03 85 C0` |  | the jump takes the last entry of the route, 8 bytes each (checked, not called) | READ |
| 0x210DCCA | 119839 +0x51A | `4C 3B 3D 5F 55 E3 03 75` |  | the jump frees the route when the player flies the ship, and only then (checked, not called) | READ |
| 0x210E400 | 119842 +0x1C0 | `48 8D 50 04 4C 8B C0 48` |  | a route entry begins with its star id (checked, not called) | READ |
| 0x210ED60 | 119844 | `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 40 48` |  | pay the fuel | READ |
| 0x2110180 | 119851 | `48 8B C4 44 89 48 20 48 89 50 10 55 53 56 57 41` |  | what the count of a course runs: the fuel and the range of each jump | READ |
| 0x21105C0 | 119852 | `48 89 5C 24 08 55 56 57 41 54 41 55 41 56 41 57` |  | what the count of a course runs: what a system on the way adds | READ |
| 0x2110B40 | 119853 | `48 83 EC 38 C5 F8 29 74 24 20 C5 F8 28 F1 E8 5D` |  | how far a ship's fuel takes it | READ |
| 0x2110B80 | 119854 | `48 89 5C 24 10 57 48 83 EC 40 48 8B DA 48 8B F9` |  | how far a ship can jump | READ |
| 0x2110CB0 | 119855 | `40 53 48 83 EC 50 48 8B 15 A3 F3 D8 03 48 8B D9` |  | the fuel of a light year | READ |
| 0x21125F5 | 119862 +0x2D5 | `E8 B6 B1 FF FF` | 0x210D7B0 (119839) | jump call (ship update) | READ |
| 0x21159BA | 119876 +0xA | `48 8B 1D 6F D8 E2 03 48` |  | the player flies a ship: +0x37C bit 4 (checked, not called) | READ |
| 0x2116840 | 119881 | `40 53 48 83 EC 40 48 8B 81 B0 00 00 00 48 85 C0` |  | ship the player is in | READ |
| 0x211A7B0 | 119914 | `40 53 48 83 EC 30 8B 41 28 89 44 24 40 E8 7E 4E` |  | a ship is in a grav jump | READ |
| 0x2138E90 | 120228 | `48 89 4C 24 08 53 56 57 41 54 41 55 41 56 41 57` |  | undock | READ |
| 0x2139810 | 120230 | `48 89 5C 24 18 57 48 83 EC 20 48 8B D9 48 8B 15` |  | a ship is docked | READ |
| 0x21507A0 | 120411 | `48 89 5C 24 08 57 48 83 EC 20 8B 79 60 48 8B D9` |  | power of a ship part | READ |
| 0x21577D0 | 120471 | `48 89 5C 24 10 48 89 74 24 18 57 48 83 EC 50 C5` |  | take the fuel from the ship | READ |
| 0x215A6E0 | 120484 | `48 89 5C 24 10 57 48 83 EC 30 48 8B FA 33 DB 8B` |  | ship part of an actor value | READ |
| 0x215F4D0 | 120529 | `48 8B C4 48 83 EC 58 48 89 50 C8 89 48 D0 C5 F8` |  | send a grav jump event | READ |
| 0x2160430 | 120553 | `48 83 EC 28 65 48 8B 04 25 58 00 00 00 BA B8 00` |  | who listens to far travel | READ |
| 0x22C7560 | 123786 | `48 89 5C 24 10 48 89 74 24 18 57 48 83 EC 20 48` |  | free a string | READ |
| 0x22C8D10 | 123819 | `48 89 6C 24 18 48 89 74 24 20` |  | site manager lock | READ |
| 0x22C8E80 | 123821 | `48 89 5C 24 08 48 89 54 24 10` |  | add an event sink | PROVEN |
| 0x22C9300 | 123824 | `48 8B C4 48 89 58 10 48 89 48 08` |  | send an event | READ |
| 0x22CC3D0 | 123863 | `48 89 6C 24 18 56 57 41` |  | WriteLock | SHIPPED |
| 0x22CC3E0 | 123863 +0x10 | `FF 15 32 30 77 01 8B E8` |  | write lock: owner thread at +0, word at +4 (checked, not called) | READ |
| 0x22F72E0 | 124215 | `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57` |  | orbit landing control | READ |
| 0x22F7380 | 124216 | `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57` |  | travel control | READ |
| 0x231F9B0 | 124608 | `48 89 5C 24 10 48 89 6C 24 18` |  | star of a body | READ |
| 0x2332710 | 124765 | `48 89 5C 24 10 48 89 6C 24 18` |  | parent of a body | READ |
| 0x2334530 | 124785 | `89 54 24 10 89 4C 24 08 4C 8B DC 48 83 EC 68 C5` |  | the light years between two systems | READ |
| 0x2334A80 | 124792 | `48 89 5C 24 08 48 89 6C 24 20 56 57 41 56 48 83` |  | a system is explored | READ |
| 0x23FF640 | 126578 | `48 83 EC 28 BA B8 00 00 00` |  | component store | READ |
| 0x28CAEA0 | 139340 | `41 54 48 83 EC 40 48 83 39 00` |  | release a pooled string | READ |
| 0x28CBA80 | 1186742 | `44 88 44 24 18 48 89 54 24 10` |  | make a pooled string | READ |
| 0x28CCC40 | 139363 | `48 89 5C 24 08 48 89 6C` |  | LookupRefHandle | PROVEN |
| 0x28CCC60 | 139363 +0x20 | `8B C2 23 41 68 74 5D 44` |  | LookupRefHandle: slot, entry and functor call (checked, not called) | READ |
| 0x4C7E350 | 442192 |  |  | vtable of the HUD message carrier | READ |
| 0x4D46B40 | 466075 |  |  | vtable of a far travel event's carrier | READ |
| 0x58D585E | 810305 |  |  | kill defers off the drain | READ |
| 0x58D5870 | 810311 |  |  | engine frame counter | PROVEN, SHIPPED |
| 0x5904168 | 820576 |  |  | sLocalSavePath value | READ |
| 0x5912818 | 825711 |  |  | text: closed to fast travel | READ |
| 0x5912858 | 1133202 |  |  | text: no power in the grav drive | READ |
| 0x5912878 | 1133206 |  |  | text: incursion | READ |
| 0x59129D8 | 825755 |  |  | text: no grav jump | READ |
| 0x59129F8 | 825759 |  |  | text: no far travel | READ |
| 0x5918CD0 | 828591 |  |  | far travel: meters flown | READ |
| 0x591DC08 | 830410 |  |  | console line queue | READ |
| 0x591DC20 | 830413 |  |  | console line queue: published | PROVEN |
| 0x591DC40 | 830416 |  |  | console line queue: run | PROVEN |
| 0x5E60380 | 883285 |  |  | reference handle registry pointer | READ |
| 0x5E608C0 | 883301 |  |  | item handle registry pointer | SHIPPED |
| 0x5E61438 | 883420 |  |  | second player pointer | SHIPPED |
| 0x5E6D6E8 | 883588 |  |  | save/load manager pointer | PROVEN, SHIPPED |
| 0x5E716F8 | 883589 |  |  | TES pointer | READ |
| 0x5E71700 | 883601 |  |  | engine main thread id | PROVEN, SHIPPED |
| 0x5E7171C | 883592 |  |  | player handle | READ |
| 0x5E88644 | 888450 |  |  | handle of the last ship the player flew | READ |
| 0x5E8F088 | 890474 |  |  | setting uPlanetContentMinRequestsPerBlock | READ |
| 0x5E8F0A8 | 890477 |  |  | setting uPlanetContentMaxRequestsPerBlock | READ |
| 0x5E8F188 | 890498 |  |  | setting uPlanetContentMinWorldspaceRequestsPoints | READ |
| 0x5E8F1A8 | 890501 |  |  | setting uPlanetContentMaxWorldspaceRequestsPoints | READ |
| 0x5E8F1C8 | 890504 |  |  | setting fPlanetContentMaxNewWorldspacesPerScan | READ |
| 0x5E8F248 | 890514 |  |  | setting uPlanetContentMaxSavedOverlays | READ |
| 0x5E8F818 | 890661 |  |  | setting uLandingKeepBufferSize | READ |
| 0x5E9C5B8 | 892384 |  |  | fSpaceshipFarTravelTimePassedScale value | READ |
| 0x5EA0F28 | 893109 |  |  | actor value of the grav drive | READ |
| 0x5EA64E0 | 893878 |  |  | fCalendarTimeScaleGround value | READ |
| 0x5EA6500 | 893881 |  |  | fCalendarTimeScaleSpace value | READ |
| 0x5EAA5AE | 1141301 |  |  | the player cruises | READ |
| 0x5EB0D10 | 896581 |  |  | last-created list: count | PROVEN |
| 0x5EB0D18 | 896583 |  |  | last-created list: handles | PROVEN |
| 0x5EFCB78 | 910131 |  |  | keyword slot: ShowWornItemsKeyword | SHIPPED |
| 0x5EFD258 | 910162 |  |  | map marker type form pointer | READ |
| 0x5F00800 | 910853 |  |  | keyword slot: spacesuit | SHIPPED |
| 0x5F00858 | 910855 |  |  | keyword slot: helmet | SHIPPED |
| 0x5F008B0 | 910857 |  |  | keyword slot: pack | SHIPPED |
| 0x5F00908 | 910859 |  |  | keyword slot: body apparel | SHIPPED |
| 0x5F00960 | 910861 |  |  | keyword slot: head apparel | SHIPPED |
| 0x5F3A050 | 922261 |  |  | plotted route: count | READ |
| 0x5F3A058 | 922263 |  |  | plotted route: entries pointer | READ |
| 0x5F43230 | 922868 |  |  | player pointer; player pointer (landing); player pointer (route) | SHIPPED |
| 0x5F43DC8 | 923104 |  |  | deferred-command drain lock owner | READ |
| 0x5FD4260 | 937452 |  |  | My Games folder | READ |
| 0x5FD9B28 | 937572 |  |  | data handler pointer | SHIPPED |
| 0x5FD9C30 | 937609 |  |  | planet state pointer (landing); planet state pointer | READ |
| 0x5FDCDF8 | 937673 |  |  | calendar pointer | READ |
| 0x61DF328 | 938036 |  |  | control map pointer | READ |
| 0x61E1D80 | 938329 |  |  | site manager pointer; planet content manager pointer | READ |
| 0x61E2288 | 938414 |  |  | galaxy pointer | READ |
| 0x61E2540 | 938503 |  |  | equip manager pointer | SHIPPED |
| 0x61E26B0 | 938528 |  |  | console object pointer | READ |
| 0x61FAE90 | 944496 |  |  | null reference handle | READ |
| 0x61FAEB0 | 944502 |  |  | null cell handle | READ |

## Table 2: other addresses named on these pages

Trust: READ for the address, unless the page says more. Nobody checks these at run time yet, so add a check when you use one. The id is
the nearest one at or below the address in the library file, and the bytes are read from the exe.

| RVA | Id + offset | First bytes | Calls | Named on |
|---|---|---|---|---|
| 0x2B75D0 | 35677 | `B0 01 C3 CC CC CC CC CC` | | [console-from-native-code](console-from-native-code.md) |
| 0x3A5990 | 39355 | `48 8B C4 48 89 58 10 48` | | [travel-and-landing](travel-and-landing.md) |
| 0x3A6500 | 39360 | `48 89 5C 24 08 48 89 6C` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x531970 | 45114 | `48 89 5C 24 10 55 56 57` | | [moving-references](moving-references.md) |
| 0x54E020 | 45595 | `48 89 5C 24 10 48 89 6C` | | [text-and-terminals](text-and-terminals.md) |
| 0x54E640 | 45598 | `48 89 5C 24 10 48 89 6C` | | [text-and-terminals](text-and-terminals.md) |
| 0x54E980 | 45600 | `48 89 5C 24 10 48 89 6C` | | [text-and-terminals](text-and-terminals.md) |
| 0x58D6A0 | 46254 | `48 89 5C 24 10 57 48 83` | | [settings-globals-options](settings-globals-options.md) |
| 0x59F2B2 | 1015177 +0x12B2 | `81 BE 74 01 00 00 45 44` | | [settings-globals-options](settings-globals-options.md) |
| 0x5A0520 | 46570 | `48 8B C4 4C 89 40 18 48` | | [forms-files-and-ids](forms-files-and-ids.md), [open-questions](open-questions.md) |
| 0x5CD7A0 | 47133 | `48 85 C9 0F 84 B7 04 00` | | [moving-references](moving-references.md) |
| 0x6944C0 | 49589 | `48 89 5C 24 20 55 56 57` | | [navmesh](navmesh.md) |
| 0x6986A0 | 49631 | `48 89 5C 24 08 48 89 6C` | | [navmesh](navmesh.md) |
| 0x6A94C0 | 49750 | `48 89 5C 24 10 48 89 6C` | | [navmesh](navmesh.md) |
| 0x6AE320 | 49831 | `44 88 4C 24 20 48 89 4C` | | [navmesh](navmesh.md) |
| 0x7678A0 | 51290 | `48 89 5C 24 08 57 48 83` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x768260 | 51294 | `48 8B C4 55 57 48 8D 68` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x76DF30 | 51387 | `48 89 4C 24 08 55 53 56` | | [known-hooks](known-hooks.md) |
| 0x77D960 | 51597 | `48 89 5C 24 08 55 56 57` | | [known-hooks](known-hooks.md), [planet-sites-deletion-and-identity](planet-sites-deletion-and-identity.md) |
| 0x786770 | 51711 | `48 89 5C 24 08 48 89 6C` | | [planet-and-star-data](planet-and-star-data.md) |
| 0x789FE9 | 51734 +0x309 | `B2 01 E8 80 EE FF FF 4C` | | [travel-and-landing](travel-and-landing.md) |
| 0x78B030 | 51740 | `48 8B C4 48 89 58 18 55` | | [travel-and-landing](travel-and-landing.md) |
| 0x791970 | 51825 | `48 89 54 24 10 53 56 57` | | [navmesh](navmesh.md) |
| 0x7B7EB0 | 52160 | `4C 8B DC 49 89 5B 10 55` | | [planet-sites-deletion-and-identity](planet-sites-deletion-and-identity.md) |
| 0x7B8030 | 52161 | `48 89 5C 24 10 48 89 74` | | [planet-sites-deletion-and-identity](planet-sites-deletion-and-identity.md) |
| 0x91D280 | 57089 | `48 8B C4 48 89 50 10 48` | | [navmesh](navmesh.md) |
| 0x96EFB0 | 57898 | `48 89 5C 24 18 55 57 41` | | [travel-and-landing](travel-and-landing.md) |
| 0xAD0400 | 62316 | `48 89 5C 24 20 4C 89 44` | | [planet-sites-creation](planet-sites-creation.md) |
| 0xAD0650 | 62317 | `48 89 5C 24 08 48 89 6C` | | [planet-sites-creation](planet-sites-creation.md) |
| 0xAD55B0 | 62370 | `48 89 5C 24 08 48 89 74` | | [planet-sites-creation](planet-sites-creation.md) |
| 0xAD80D0 | 62400 | `40 53 48 83 EC 20 48 8B` | | [planet-sites-deletion-and-identity](planet-sites-deletion-and-identity.md) |
| 0xB048D0 | 62774 | `48 8B C4 48 89 58 10 48` | | [moving-references](moving-references.md) |
| 0xB1C430 | 63042 | `48 85 C9 0F 84 5B 01 00` | | [moving-references](moving-references.md) |
| 0xB47F75 | 63380 +0x655 | `0F 85 F1 03 00 00 4C 8D` | | [moving-references](moving-references.md) |
| 0xB5F8F0 | 63535 | `88 54 24 10 53 55 56 57` | | [inventory-death-and-worn-gear](inventory-death-and-worn-gear.md) |
| 0xB66680 | 63579 | `48 8B C4 48 89 58 08 4C` | | [inventory-death-and-worn-gear](inventory-death-and-worn-gear.md) |
| 0xB987F0 | 64092 | `4C 8B DC 53 48 83 EC 30` | | [inventory-death-and-worn-gear](inventory-death-and-worn-gear.md) |
| 0xB98890 | 64093 | `4C 8B DC 53 48 83 EC 30` | | [inventory-death-and-worn-gear](inventory-death-and-worn-gear.md) |
| 0xBF6620 | 65325 | `48 89 5C 24 18 4C 89 4C` | | [planet-sites-creation](planet-sites-creation.md) |
| 0xBF7550 | 65328 | `48 89 5C 24 08 55 56 57` | | [planet-sites-creation](planet-sites-creation.md) |
| 0xC0C880 | 65725 | `40 53 56 57 41 56 48 83` | | [planet-sites-creation](planet-sites-creation.md) |
| 0xC0CB20 | 65727 | `48 89 5C 24 18 55 56 57` | | [planet-sites-creation](planet-sites-creation.md) |
| 0xC1DD60 | 65877 | `48 89 5C 24 08 48 89 74` | | [console-from-native-code](console-from-native-code.md) |
| 0xC1E640 | 65878 | `48 8B C4 48 89 58 08 48` | | [console-from-native-code](console-from-native-code.md) |
| 0xC217B0 | 65916 | `48 89 5C 24 08 48 89 74` | | [console-from-native-code](console-from-native-code.md) |
| 0xC22190 | 65919 | `48 89 5C 24 08 48 89 6C` | | [console-from-native-code](console-from-native-code.md) |
| 0xC22F10 | 65928 | `40 55 48 8D AC 24 70 FC` | | [console-from-native-code](console-from-native-code.md) |
| 0xC28C50 | 65973 | `4C 8B DC 49 89 5B 08 49` | | [console-from-native-code](console-from-native-code.md) |
| 0xC299D0 | 65982 | `48 8B C4 48 89 58 08 48` | | [console-from-native-code](console-from-native-code.md) |
| 0xC3B320 | 66213 | `48 89 5C 24 08 48 89 74` | | [console-from-native-code](console-from-native-code.md) |
| 0xC3BFF0 | 66214 | `48 83 EC 38 49 8B C0 4D` | | [console-from-native-code](console-from-native-code.md) |
| 0xC3C070 | 66215 | `48 89 5C 24 08 48 89 74` | | [console-from-native-code](console-from-native-code.md) |
| 0xC43900 | 66329 | `4C 89 44 24 18 53 48 83` | | [console-from-native-code](console-from-native-code.md) |
| 0xC557B0 | 66571 | `48 89 5C 24 08 48 89 7C` | | [console-from-native-code](console-from-native-code.md) |
| 0xC56F00 | 66593 | `4C 8B DC 53 48 83 EC 70` | | [console-from-native-code](console-from-native-code.md) |
| 0xC65530 | 66822 | `48 89 5C 24 08 48 89 6C` | | [console-from-native-code](console-from-native-code.md) |
| 0xC65C40 | 66826 | `48 89 5C 24 08 57 48 83` | | [console-from-native-code](console-from-native-code.md) |
| 0xC673B0 | 66837 | `48 83 EC 78 48 C7 44 24` | | [console-from-native-code](console-from-native-code.md) |
| 0xC68810 | 66847 | `48 89 5C 24 08 48 89 6C` | | [console-from-native-code](console-from-native-code.md) |
| 0xC68B60 | 66849 | `48 89 5C 24 08 48 89 74` | | [console-from-native-code](console-from-native-code.md) |
| 0xC69D40 | 66853 | `48 89 5C 24 08 48 89 74` | | [console-from-native-code](console-from-native-code.md) |
| 0xC6A450 | 66855 | `48 89 5C 24 08 48 89 74` | | [console-from-native-code](console-from-native-code.md) |
| 0xC6B780 | 66864 | `48 83 EC 28 80 3D EC 85` | | [console-from-native-code](console-from-native-code.md) |
| 0xC7BAC0 | 67024 | `48 81 EC 68 02 00 00 48` | | [console-from-native-code](console-from-native-code.md) |
| 0xC7C280 | 67030 | `48 89 5C 24 08 48 89 74` | | [console-from-native-code](console-from-native-code.md) |
| 0xCC9190 | 67981 | `45 32 C0 83 FA 06 77 75` | | [crime-and-factions](crime-and-factions.md) |
| 0xCDB650 | 68156 | `48 89 5C 24 10 48 89 74` | | [combat-ai-data](combat-ai-data.md) |
| 0xD7DE10 | 69444 | `84 D2 74 12 C5 FA 10 05` | | [combat-ai-data](combat-ai-data.md) |
| 0xD7E2A0 | 69447 | `48 8B C4 48 89 58 08 56` | | [combat-ai-data](combat-ai-data.md) |
| 0xD81360 | 69479 | `40 53 48 83 EC 50 C5 F8` | | [combat-ai-data](combat-ai-data.md) |
| 0xD82160 | 69489 | `48 8B C4 41 54 41 56 41` | | [combat-ai-data](combat-ai-data.md) |
| 0xD825D1 | 69489 +0x471 | `C3 CC CC CC CC CC CC CC` | | [combat-ai-data](combat-ai-data.md) |
| 0xD834A0 | 69504 | `48 89 5C 24 18 55 56 57` | | [inventory-death-and-worn-gear](inventory-death-and-worn-gear.md) |
| 0xE6AD80 | 71758 | `48 85 D2 0F 84 30 01 00` | | [moving-references](moving-references.md) |
| 0xE6AEC0 | 71759 | `48 85 D2 0F 84 40 07 00` | | [moving-references](moving-references.md) |
| 0xF38600 | 73733 | `40 53 48 83 EC 20 33 C0` | | [inventory-death-and-worn-gear](inventory-death-and-worn-gear.md), [known-hooks](known-hooks.md) |
| 0xFF7CB0 | 75363 | `40 53 48 83 EC 20 65 48` | | [combat-ai-data](combat-ai-data.md) |
| 0x10890C0 | 76899 | `40 53 55 56 57 41 54 41` | | [combat-ai-data](combat-ai-data.md) |
| 0x13088B0 | 83018 | `48 83 EC 28 65 48 8B 04` | | [events](events.md) |
| 0x1401CA0 | 84770 | `40 55 53 56 57 41 54 41` | | [saves-and-loads](saves-and-loads.md) |
| 0x155EF90 | 89341 | `48 8B D1 E9 E8 FD FF FF` | | [console-from-native-code](console-from-native-code.md) |
| 0x159A470 | 90513 | `48 89 5C 24 20 55 56 57` | | [dead-ends](dead-ends.md) |
| 0x15E3270 | 91534 | `48 89 5C 24 18 48 89 74` | | [text-and-terminals](text-and-terminals.md) |
| 0x15F653C | 91875 +0x1C | `E8 8F 27 43 00 48 83 C4` | | [known-hooks](known-hooks.md) |
| 0x166C190 | 93661 | `40 53 48 83 EC 20 8B 59` | | [dead-ends](dead-ends.md) |
| 0x16D3CD2 | 94926 +0xB2 | `E8 F9 4F 35 00 48 8B 5C` | | [known-hooks](known-hooks.md) |
| 0x16D3EA2 | 94928 +0x112 | `41 F7 47 18 20 01 00 00` | | [map-markers-and-scans](map-markers-and-scans.md) |
| 0x16D48B0 | 94930 | `48 89 5C 24 08 4C 89 44` | | [known-hooks](known-hooks.md), [travel-and-landing](travel-and-landing.md) |
| 0x16F8A70 | 95326 | `48 89 5C 24 10 48 89 74` | | [text-and-terminals](text-and-terminals.md) |
| 0x173802F | 96247 +0x62F | `E8 1C 12 00 00 0F B6 D8` | | [known-hooks](known-hooks.md) |
| 0x17BCED0 | 97619 | `40 53 55 56 57 41 54 41` | | [known-hooks](known-hooks.md), [travel-and-landing](travel-and-landing.md) |
| 0x17BDD80 | 97629 | `48 8B C4 48 89 58 08 55` | | [travel-and-landing](travel-and-landing.md) |
| 0x17BED40 | 97632 | `48 8B C4 48 89 58 18 55` | | [travel-and-landing](travel-and-landing.md) |
| 0x17DF210 | 97898 | `48 8B C4 55 53 56 57 41` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x1814050 | 98375 | `48 85 D2 0F 84 C3 01 00` | | [saves-and-loads](saves-and-loads.md) |
| 0x1815620 | 98380 | `48 8B C4 44 88 48 20 44` | | [known-hooks](known-hooks.md), [saves-and-loads](saves-and-loads.md) |
| 0x18278C0 | 98481 | `4C 8B DC 49 89 5B 08 49` | | [saves-and-loads](saves-and-loads.md) |
| 0x1827960 | 98482 | `48 89 5C 24 18 48 89 74` | | [saves-and-loads](saves-and-loads.md) |
| 0x183A740 | 98614 | `40 53 48 81 EC 40 02 00` | | [saves-and-loads](saves-and-loads.md) |
| 0x183C590 | 98622 | `48 89 5C 24 10 48 89 6C` | | [saves-and-loads](saves-and-loads.md) |
| 0x183C830 | 98623 | `48 89 5C 24 08 44 89 4C` | | [known-hooks](known-hooks.md), [saves-and-loads](saves-and-loads.md) |
| 0x1840F50 | 98638 | `48 89 5C 24 10 44 89 4C` | | [saves-and-loads](saves-and-loads.md) |
| 0x1841460 | 98640 | `48 89 5C 24 08 48 89 6C` | | [saves-and-loads](saves-and-loads.md) |
| 0x1841610 | 98642 | `48 89 5C 24 20 44 89 44` | | [known-hooks](known-hooks.md), [main-loop-threads-and-locks](main-loop-threads-and-locks.md), [saves-and-loads](saves-and-loads.md) |
| 0x18425D0 | 98647 | `40 55 53 56 57 41 54 41` | | [README](README.md), [known-hooks](known-hooks.md), [main-loop-threads-and-locks](main-loop-threads-and-locks.md), [saves-and-loads](saves-and-loads.md) |
| 0x1842C50 | 98648 | `48 89 5C 24 20 48 89 4C` | | [saves-and-loads](saves-and-loads.md) |
| 0x1844B30 | 98652 | `48 8B C4 48 89 58 10 48` | | [known-hooks](known-hooks.md), [saves-and-loads](saves-and-loads.md) |
| 0x18501B0 | 98691 | `40 53 55 56 57 41 54 41` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md), [saves-and-loads](saves-and-loads.md) |
| 0x18842A0 | 99386 | `48 83 EC 28 48 8B 05 65` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x1884350 | 99390 | `40 53 48 83 EC 40 48 8B` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x18844B0 | 99392 | `40 55 53 56 57 41 54 41` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x1884785 | 99392 +0x2D5 | `E8 56 31 FF FF 48 8B 35` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x1885CB0 | 99398 | `40 55 53 56 57 41 54 41` | | [known-hooks](known-hooks.md), [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x1885D77 | 99398 +0xC7 | `E8 54 A0 FF FF 84 C0 0F` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x1886508 | 99398 +0x858 | `E8 C3 6C 03 00 E8 4E 19` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x1887C90 | 99403 | `48 89 5C 24 18 55 56 57` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x1888410 | 99406 | `48 89 4C 24 08 53 55 56` | | [known-hooks](known-hooks.md), [main-loop-threads-and-locks](main-loop-threads-and-locks.md), [sfse-and-address-library](sfse-and-address-library.md) |
| 0x1889115 | 99406 +0xD05 | `E8 96 CB FF FF 65 48 8B` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x18891E0 | 99408 | `48 89 5C 24 18 48 89 74` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x188B800 | 99417 | `48 89 5C 24 10 48 89 74` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x1896280 | 99468 | `48 89 4C 24 08 55 53 56` | | [saves-and-loads](saves-and-loads.md) |
| 0x18A9350 | 99791 | `48 89 5C 24 10 48 89 6C` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x18AB486 | 99800 +0x1B6 | `8B 05 24 3D 5E 04 85 C0` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x18AB8D0 | 99802 | `48 89 5C 24 08 4C 89 4C` | | [known-hooks](known-hooks.md), [main-loop-threads-and-locks](main-loop-threads-and-locks.md), [planet-sites-creation](planet-sites-creation.md) |
| 0x18ABA20 | 99802 +0x150 | `41 8B 45 20 C1 E8 02 4C` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x18ABA6E | 99802 +0x19E | `4D 8B FD EB 6B 45 33 C9` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x18ABD60 | 99803 | `48 89 54 24 10 48 89 4C` | | [known-hooks](known-hooks.md), [planet-sites-creation](planet-sites-creation.md) |
| 0x18AD2B0 | 99804 | `48 89 5C 24 10 48 89 4C` | | [known-hooks](known-hooks.md) |
| 0x18AD7A0 | 99805 | `48 8B C4 48 89 50 10 48` | | [known-hooks](known-hooks.md), [planet-sites-creation](planet-sites-creation.md) |
| 0x18AD85E | 99805 +0xBE | `8D 0C 38 48 8B BD 90 01` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x18ADFA7 | 99805 +0x807 | `83 F8 03 7D 0D 41 8B C0` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x18AE790 | 99809 | `48 89 5C 24 20 44 89 44` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x18AECC0 | 99811 | `48 89 5C 24 10 48 89 74` | | [known-hooks](known-hooks.md) |
| 0x18AF8E0 | 99817 | `48 89 54 24 10 48 89 4C` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x18B1B40 | 99826 | `48 89 5C 24 10 48 89 74` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x18B1C60 | 99827 | `40 53 55 56 57 41 54 41` | | [known-hooks](known-hooks.md), [planet-sites-deletion-and-identity](planet-sites-deletion-and-identity.md) |
| 0x18B30D0 | 99833 | `48 89 5C 24 20 55 56 57` | | [known-hooks](known-hooks.md), [planet-sites-deletion-and-identity](planet-sites-deletion-and-identity.md) |
| 0x18B6CB0 | 99850 | `48 89 5C 24 08 48 89 74` | | [planet-sites-creation](planet-sites-creation.md) |
| 0x18B79C0 | 99873 | `48 89 5C 24 08 48 89 6C` | | [open-questions](open-questions.md) |
| 0x18B98B0 | 99896 | `48 89 5C 24 10 55 56 57` | | [open-questions](open-questions.md) |
| 0x18B9CD0 | 99898 | `44 88 44 24 18 55 53 56` | | [known-hooks](known-hooks.md), [planet-sites-deletion-and-identity](planet-sites-deletion-and-identity.md) |
| 0x18B9EE0 | 99899 | `48 89 5C 24 10 44 88 44` | | [known-hooks](known-hooks.md), [planet-sites-deletion-and-identity](planet-sites-deletion-and-identity.md) |
| 0x18BA850 | 99908 | `48 89 5C 24 10 48 89 6C` | | [known-hooks](known-hooks.md) |
| 0x18BBF00 | 99940 | `48 89 5C 24 08 48 89 74` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x18BD1D0 | 99961 | `48 89 5C 24 10 55 56 57` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x18BD310 | 99962 | `48 89 5C 24 10 48 89 74` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x18BEAE0 | 99976 | `48 85 D2 0F 84 6F 02 00` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x18DA660 | 100459 | `48 89 5C 24 18 55 56 57` | | [inventory-death-and-worn-gear](inventory-death-and-worn-gear.md), [known-hooks](known-hooks.md) |
| 0x18DA910 | 100460 | `40 53 56 57 41 56 41 57` | | [inventory-death-and-worn-gear](inventory-death-and-worn-gear.md), [known-hooks](known-hooks.md) |
| 0x1906250 | 100770 | `48 8B C4 48 89 58 18 44` | | [crime-and-factions](crime-and-factions.md) |
| 0x191F1F0 | 100888 | `48 89 5C 24 10 44 88 44` | | [crime-and-factions](crime-and-factions.md) |
| 0x192E980 | 101009 | `48 8B C4 44 89 48 20 4C` | | [crime-and-factions](crime-and-factions.md) |
| 0x1930240 | 101013 | `48 89 5C 24 10 48 89 74` | | [crime-and-factions](crime-and-factions.md) |
| 0x1930C50 | 101015 | `44 88 44 24 18 48 89 54` | | [crime-and-factions](crime-and-factions.md) |
| 0x19316C0 | 101016 | `48 89 54 24 10 48 89 4C` | | [crime-and-factions](crime-and-factions.md) |
| 0x19336D0 | 101019 | `44 89 4C 24 20 44 88 44` | | [crime-and-factions](crime-and-factions.md) |
| 0x1940C10 | 101102 | `48 8B C4 44 89 48 20 55` | | [combat-ai-data](combat-ai-data.md) |
| 0x1949090 | 101150 | `40 56 57 41 54 48 83 EC` | | [crime-and-factions](crime-and-factions.md) |
| 0x19ED082 | 102298 +0x1402 | `41 8B 86 70 05 00 00 89` | | [inventory-death-and-worn-gear](inventory-death-and-worn-gear.md) |
| 0x19EF2B5 | 102299 +0x1085 | `48 8B 56 08 48 81 C2 70` | | [inventory-death-and-worn-gear](inventory-death-and-worn-gear.md) |
| 0x1A1C890 | 102612 | `48 89 5C 24 08 48 89 74` | | [dead-ends](dead-ends.md), [map-markers-and-scans](map-markers-and-scans.md) |
| 0x1A20380 | 102632 | `48 8B C4 55 53 56 57 41` | | [travel-and-landing](travel-and-landing.md) |
| 0x1A27D80 | 102645 | `48 8B C4 48 89 58 08 4C` | | [travel-and-landing](travel-and-landing.md) |
| 0x1A27DF2 | 102645 +0x72 | `E8 39 10 F3 FF 84 C0 0F` | | [known-hooks](known-hooks.md) |
| 0x1A28CD0 | 102646 | `48 89 5C 24 08 48 89 74` | | [known-hooks](known-hooks.md), [travel-and-landing](travel-and-landing.md) |
| 0x1A33CB0 | 102678 | `48 8B C4 48 89 58 08 55` | | [travel-and-landing](travel-and-landing.md) |
| 0x1A36560 | 102688 | `40 55 53 56 57 41 54 41` | | [moving-references](moving-references.md) |
| 0x1A367C0 | 102688 +0x260 | `E8 DB 00 00 00 90 48 85` | | [moving-references](moving-references.md) |
| 0x1A367DC | 102688 +0x27C | `E8 BF 00 00 00 44 0F B6` | | [moving-references](moving-references.md) |
| 0x1A368A0 | 102689 | `48 89 54 24 10 55 53 56` | | [moving-references](moving-references.md) |
| 0x1A5FC90 | 102866 | `48 8B C4 48 89 58 08 55` | | [events](events.md), [map-markers-and-scans](map-markers-and-scans.md) |
| 0x1A67830 | 102937 | `48 89 5C 24 08 57 48 83` | | [known-hooks](known-hooks.md) |
| 0x1ADD328 | 103910 +0x1D8 | `C5 F8 29 74 24 30 C5 C8` | | [combat-ai-data](combat-ai-data.md) |
| 0x1BA6AB0 | 105765 | `48 8B C4 48 89 58 08 48` | | [combat-ai-data](combat-ai-data.md) |
| 0x1BE2DA0 | 106648 | `4C 8B DC 49 89 5B 18 55` | | [combat-ai-data](combat-ai-data.md) |
| 0x1C45B00 | 107504 | `48 8B C4 55 53 56 57 41` | | [combat-ai-data](combat-ai-data.md) |
| 0x1DF2E10 | 111395 | `48 8B C4 55 53 56 57 41` | | [combat-ai-data](combat-ai-data.md) |
| 0x1DFAFA0 | 111442 | `40 55 53 56 57 41 54 41` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E7D6B0 | 113239 | `40 53 48 83 EC 50 C5 F8` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E7D780 | 113241 | `48 89 5C 24 18 55 56 57` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E7F5B0 | 113276 | `48 83 EC 28 E8 07 28 DA` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E7F610 | 113277 | `40 57 48 83 EC 50 48 8B` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E7F8B0 | 113279 | `48 83 EC 38 C5 F8 29 74` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E7F9F0 | 113280 | `48 89 5C 24 08 57 48 83` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E7FEC0 | 113283 | `48 89 5C 24 10 48 89 74` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E80679 | 113285 +0x189 | `48 8B D3 48 8B CF E8 BC` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E80840 | 113286 | `48 89 5C 24 08 48 89 74` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E817D0 | 113296 | `48 89 5C 24 08 57 48 83` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E81E10 | 113301 | `48 83 EC 28 E8 87 42 B0` | | [combat-ai-data](combat-ai-data.md) |
| 0x1E9DCF0 | 113534 | `48 89 5C 24 08 55 56 57` | | [text-and-terminals](text-and-terminals.md) |
| 0x1EA3130 | 113579 | `40 55 53 56 57 41 54 41` | | [console-from-native-code](console-from-native-code.md), [known-hooks](known-hooks.md), [main-loop-threads-and-locks](main-loop-threads-and-locks.md) |
| 0x1EADF60 | 113674 | `48 89 5C 24 08 55 56 57` | | [known-hooks](known-hooks.md) |
| 0x1EAF110 | 113690 | `40 55 53 56 57 41 54 41` | | [known-hooks](known-hooks.md) |
| 0x1EB6F60 | 113792 | `48 89 5C 24 18 55 56 57` | | [known-hooks](known-hooks.md) |
| 0x1F219B0 | 115001 | `48 89 5C 24 08 48 89 6C` | | [crime-and-factions](crime-and-factions.md) |
| 0x20034E0 | 117306 | `48 83 EC 28 49 8B 09 48` | | [console-from-native-code](console-from-native-code.md) |
| 0x2003A60 | 117311 | `48 89 5C 24 08 57 48 83` | | [events](events.md) |
| 0x2003B0C | 117311 +0xAC | `E8 EF 57 2C 00 90 48 8D` | | [events](events.md), [other-mods](other-mods.md) |
| 0x200FA50 | 117446 | `48 89 5C 24 08 57 48 83` | | [saves-and-loads](saves-and-loads.md) |
| 0x2014A80 | 117502 | `48 8B 0D A9 E7 F2 03 41` | | [crime-and-factions](crime-and-factions.md) |
| 0x20493A0 | 117953 | `49 8B C8 41 0F B6 D1 41` | | [crime-and-factions](crime-and-factions.md) |
| 0x20493B0 | 117954 | `41 8B 48 68 BA 02 00 00` | | [crime-and-factions](crime-and-factions.md) |
| 0x20684D0 | 118228 | `48 89 5C 24 08 48 89 74` | | [text-and-terminals](text-and-terminals.md) |
| 0x2068790 | 118230 | `48 89 5C 24 08 48 89 74` | | [text-and-terminals](text-and-terminals.md) |
| 0x2068BB8 | 118233 +0x68 | `83 E1 BB 81 C9 01 01 00` | | [map-markers-and-scans](map-markers-and-scans.md) |
| 0x2078B20 | 118392 | `48 8B C4 48 89 58 08 4C` | | [forms-files-and-ids](forms-files-and-ids.md) |
| 0x2079E10 | 118394 | `48 8B C4 48 89 58 08 48` | | [forms-files-and-ids](forms-files-and-ids.md) |
| 0x2083390 | 118487 | `48 8B C4 48 89 58 08 48` | | [moving-references](moving-references.md) |
| 0x20C1A00 | 118963 | `48 89 5C 24 08 48 89 74` | | [moving-references](moving-references.md) |
| 0x210D7B0 | 119839 | `40 55 53 56 57 41 54 41` | | [known-hooks](known-hooks.md), [travel-and-landing](travel-and-landing.md) |
| 0x210DFF0 | 119841 | `48 89 5C 24 08 48 89 74` | | [travel-and-landing](travel-and-landing.md) |
| 0x210EA50 | 119843 | `48 89 5C 24 08 48 89 74` | | [travel-and-landing](travel-and-landing.md) |
| 0x21103EF | 119851 +0x26F | `B8 02 00 00 00 44 0F 47` | | [known-hooks](known-hooks.md) |
| 0x211045A | 119851 +0x2DA | `41 BE 03 00 00 00 80 7C` | | [known-hooks](known-hooks.md) |
| 0x211058E | 119851 +0x40E | `41 BE 01 00 00 00 E9 C7` | | [known-hooks](known-hooks.md) |
| 0x2112320 | 119862 | `48 8B C4 48 89 58 10 55` | | [known-hooks](known-hooks.md) |
| 0x22C9010 | 123822 | `48 89 5C 24 08 48 89 54` | | [events](events.md) |
| 0x22CC350 | 123862 | `48 89 5C 24 10 57 48 83` | | [main-loop-threads-and-locks](main-loop-threads-and-locks.md), [open-questions](open-questions.md) |
| 0x231EA90 | 124599 | `48 89 5C 24 20 55 56 57` | | [planet-and-star-data](planet-and-star-data.md) |
| 0x23321F0 | 124761 | `48 83 EC 78 C6 01 04 33` | | [travel-and-landing](travel-and-landing.md) |
| 0x2357D20 | 125023 | `48 89 6C 24 10 48 89 74` | | [moving-references](moving-references.md) |
| 0x2542320 | 130455 | `4C 89 44 24 18 48 89 54` | | [saves-and-loads](saves-and-loads.md) |
| 0x28D7FD0 | 139493 | `48 89 5C 24 10 57 48 83` | | [known-hooks](known-hooks.md), [main-loop-threads-and-locks](main-loop-threads-and-locks.md), [sfse-and-address-library](sfse-and-address-library.md) |
| 0x4CB9248 | 451614 |  | | [known-hooks](known-hooks.md) |
| 0x4CB9BE8 | 451614 +0x9A0 |  | | [known-hooks](known-hooks.md) |
| 0x58CEB00 | 809219 |  | | [forms-files-and-ids](forms-files-and-ids.md) |
| 0x5ED3D77 | 896992 |  | | [travel-and-landing](travel-and-landing.md) |
| 0x5F47130 | 924144 |  | | [events](events.md) |
| 0x5FDCE88 | 937691 |  | | [moving-references](moving-references.md) |
