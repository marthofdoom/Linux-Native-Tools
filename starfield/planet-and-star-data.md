# Planets, stars, systems, factions

> Valid for `Starfield.exe` **1.16.244.0** only (Steam build 23518663). `0x...` is an RVA (image base 0x140000000), the
> number in brackets its Address Library id, eight hex digits without `0x` a form id. PROVEN, SHIPPED, READ, CLAIMED:
> see [trust words](README.md#trust-words). Check an address before you use it:
> [address table](address-table-1.16.244.md).

## The data is not in the form

Trust: READ. The distance function is PROVEN by a check (Earth to Mars: 78,341 thousand km).

`PNDT` and `STDT` forms keep only their id (+0x54 and +0x68). The loaders write everything else into a component database.
Ask these functions. They take the database's reader guard themselves, so do not build it:

| Need | Function (id) |
|---|---|
| star of a body | 0x231F9B0 (124608) `(u32* out, body)` |
| parent (the star, for a planet) | 0x2332710 (124765) |
| `PNDT` form of a body | 0x7791D0 (51562) |
| surface location, orbit location | 0x786690 (51710), 0x786770 (51711) |
| keyword component of a `PNDT` | 0x48EC60 (43026) `(pndt, void* out[2])`: count +0x20, list +0x28. Release with 0x34ABA0(&out[1]) (37938) |
| day length | 0x1F1AE90 (114911) |
| body by name | 0x231EA90 (124599) |
| distance of two bodies | 0x911190 (56998), see [travel](travel-and-landing.md#which-code-runs-for-a-trip-from-the-star-map) |
| body the player is at | 0x17E2710 (97914) |

Ready when `[0x61E2288]` (938414) is not null. It is built at start-up and is null again inside a
[game reset](saves-and-loads.md).

## The same data in the records

Trust: READ.

| Record | Subrecord | Content |
|---|---|---|
| `PNDT` | `GNAM` | system id, parent number, own number |
| `PNDT` | `ENAM`, 72 bytes | f64 semi-major axis in km +0, semi-minor +8, mean distance +40; f32 spin +52, in **turns per 24 h** (not the day length) |
| `PNDT` | `FNAM` | f32 mass in kg at +8 |
| `STDT` | `BNAM` | position in parsecs |
| `STDT` | `DNAM` | system id. **System id 0 is Sol** |

- `LCTN` `XNAM` (system id) is not loaded by the game. Climb the parents (+0xC0) until a location has `LocTypeStarSystem`.
  Location keywords: u32 count +0x68, pointer to the array of keyword pointers +0x70.
- 1,765 `PNDT` = 691 planets, 1,001 moons, 73 stations. 120 real systems and 2 tests.

## Who owns a system

Trust: READ (record dump of `Starfield.esm` and the official add-ons).

The owner keyword sits on the system's **`LCTN`**, not on the star:

| Keyword | Systems |
|---|---|
| `LocSystemFactionUnitedColonies` | Sol, Alpha Centauri, Wolf, Toliman |
| `LocSystemFactionFreestarCollective` | Cheyenne, Volii, Valo, Narion |
| `LocSystemFactionCrimsonFleet` | Kryx |
| `LocSystemFactionHouseVaruun` | Serpentis |

The other 110 systems have none.

- Hostile groups: `GroupFactionCrimsonFleet`, `GroupFactionEcliptic`, `GroupFactionSpacers`, `GroupFactionVaruun`,
  `GroupFactionStarborn`, `GroupFactionSyndicate`, `GroupFactionTerranArmada` (add-on).
- `LocTypeNoHumanPresence` (001EF941) is on 30 `LCTN` and 5 `PNDT`. It is read by 3 `CNDF`, 6 `PCBN`, 4 `SMBN`, 1 `SMQN`, 3
  `QUST` and 2 `WRLD`. **Removing it from a system also changes quests and the story manager**, not only the sites.
- Build such tables from what is loaded, not from a list made from `Starfield.esm`: [other-mods.md](other-mods.md).
