# How sites are deleted, and how to recognize one again

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## Short answers

- **No rule keeps a discovered site.** Leaving the planet deletes most sites, and age deletes the rest. Whether a hand scan
  protects a site on leaving is [open](open-questions.md#1-does-a-hand-scan-protect-a-site-when-the-player-leaves); the age
  route R4 ignores the scan byte.
- Raising `uPlanetContentMaxSavedOverlays` alone cannot keep sites. Route R4 below has no count limit.
- **Never store the form id of a site.** Store body, longitude, latitude and template.

## The five routes that delete placed sites

Trust: READ. R2 and R4 are PROVEN in game (33 or 34 of 38 removed on leaving, 3 of 7 by age). R5 was watched and not seen to
ask. R1's count limit and R3 were not seen.

| Route | Function (id) | When | Rule |
|---|---|---|---|
| R1 | 0x18B30D0 (99833) | every save | of the younger sites on other planets, the oldest above `uPlanetContentMaxSavedOverlays` (100) |
| R2 | 0x18B1C60 (99827) | leaving a planet | sites whose record byte +0x30 is 0 and that pass the state filter below |
| R3 | 0x18B9CD0 (99898) | Papyrus `RemoveRequestedPCMQuestLocations` | sites requested by that quest |
| R4 | 0x18B9EE0 (99899), inside R1 | every save, other planets | after the state filter: never-visited flagged sites; and sites of a block not visited for `iHoursToRespawnCell` (168) x `HoursToRespawnCellMult_DO` game hours. **No count limit** |
| R5 | 0x77D960 (51597) | leaving a planet | landing places above `uLandingKeepBufferSize` (3) |

- **State filter of R2 and R4** (before `RemoveOne`): when the instance has form flag bit 2 or a pointer at +0x388, its state
  is asked from the engine's store (0xADA760). A state that is there and is not 2 keeps the site, and `CanRemove` is not
  asked. With no state there, or neither of the two marks, the site passes.
- R1 to R4 call `RemoveOne` 0x18B40B0 (99840), which has five callers. It asks `CanRemove` 0x1328C90 (83309), except when form
  flag bit 2 is set and an instance entry exists. It queues the delete with 0xAD80D0 (62400).
- So a hook on `CanRemove` alone misses cases. The call sites per route are on
  [known-hooks.md](known-hooks.md#sites-deletion).
- `CanRemove` says no only in three cases: a copied cell is not settled; a reference in the site is promoted (extra data 0x84
  `ExtraPromotedRef`: held by a quest alias, a package or a script); a player ship stands there. **It asks nowhere whether
  the site was discovered or scanned.**
- Discovered sites often survive because quests hold their people (CLAIMED, inferred). Nothing promises it.
- One more kept site costs about 1.6 KB of save (PROVEN: 1,206,272 / 1,270,448 / 1,515,216 bytes with 1 / 50 / 200 sites).

What a scan with the **hand scanner** does to R2 is an
[open question](open-questions.md#1-does-a-hand-scan-protect-a-site-when-the-player-leaves).

## Run-time form ids of sites do not survive

Trust: PROVEN over two sessions.

- A load keeps the id only of sites that are in the world when it begins. In a new run of the game every site has a new id.
- An old `FF......` id can belong to a completely different form.
- Identify a site by **body, longitude and latitude** (and template).
- The engine stores scans per body under a 12-byte key of its own (0x7B7EB0, 0x7B8030). They follow the site: the same site
  was FF019A70, then FF0353BA, then FF042936, and still scanned.
- Markers of sites on other planets do resolve after a load (61 sites on 21 bodies).
