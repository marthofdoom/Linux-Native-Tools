# Lights, decal recolors and faction marks in the records

> Read from `Starfield.esm` **1.16.244** and tested on all records of the type. Trust: READ, unless a line says otherwise. Nothing here was
> checked in the running game. Eight hex digits are form ids in `Starfield.esm`. See [trust words](README.md#trust-words).
> Material swaps on walls: [kit-geometry.md](kit-geometry.md#wall-finishes-one-piece-many-looks).

## `LIGH`, subrecord `DAT2`

76 bytes in all 1,575 records. Words are 32 bits, counted from 0.

| Word | Meaning | What supports it |
|---|---|---|
| 0 | always -1 | |
| 1 | radius, float | with the reference's `XRDS` the sum is above 0 in 98.3% of 89,257 placed lights |
| 2 | color, bytes R G B and one more | lights named Warm have r > b in 243 of 245, Cool in 3 of 208, Red in 154 of 154, Blue in 0 of 12 |
| 5 | cone angle in degrees, float | 150, 90, 45 and 120 are the commonest values |
| 13 (byte 52) | brightness in lumens, unsigned integer | equals the number in the name for 1,092 of 1,228 lights named `_<n>k` |
| byte 56 | type: 0 omni, 1 spot with shadow, 2 spot without shadow | 282 of 285 named `Omni`, 402 of 402 `Spot_SS`, 344 of 357 `Spot_NS` |

- Words 6 to 9 look like near distance and flicker values, by their range and the lights that have them (CLAIMED). The rest is not decoded.

## A placed light stores differences, not values

| Field on the `REFR` | Add it to | What supports it |
|---|---|---|
| `XRDS` | radius | see above |
| `XLIG`, first float | cone angle | 100,495 of 100,503 sums lie within 0 to 180 |
| `XLCD`, first word | color, **as one 32-bit number with wraparound** | the fourth byte comes back to 0 in 61,592 of 62,712 |
| `XLVD` | `FVLD` of the base (volumetric amount) | 20% of 54,688 sums are exactly 0 |

- `color = (base + xlcd) mod 2^32`. Of the sums, 14.1% land on a color that some base light has. Byte-by-byte addition gives 6.6%, and reading
  the field as a plain color gives 12 hits in all. **So `XLCD` is not an RGB value.** Read it as an unsigned integer, never as a float.
- The second word of `XLCD` is 0 in 93.5%. Its meaning is open.

## Biomes recolor ground decals

- 386 of 431 `BIOM` records list material swaps (`LMSW`) in `NAM1`, one form id each, for up to five neutral ground decals: `DecalDirtPacked04`,
  `DecalDirtPacked04_Flat`, `DecalSandRough02`, `DecalSandRough02_Flat`, `DecalGravelRoughSmall01`.
- The swap's suffix is the soil color: Gray, Tan, Brown, Volcanic, Pale, Frozen, Red, Olivine, Rust, Blue, Mars, Purple.
- So use the neutral decal, and do not look for a colored one. Projected decals almost never carry a swap of their own: 2 of 309,021 references.
- When the engine applies the biome's swap, and whether it does for references made at run time, is not known.

## Whose place is it

- Entries of leveled actor lists can carry a condition with function 562 on a location keyword: `LocEncCrimsonFleet_Exclusive` 00023305 and
  `LocEncEcliptic_Exclusive` 00283581 in `LCharHumanHostile_Assault` 00259DC6. Entry and keyword together give the faction of a place. Leave out
  [corpses](people-and-guards.md#how-many-people) when you judge by the people.
- One neutral banner model becomes a faction's banner by swap: `akbannerfreestar01_To_crimsonfleetbanner01_Swap` 0033B267. `ShatteredSpace.esm` has
  swaps of the same model for the Va'ruun houses and the zealots.
- `Proj_Decal_EclipticLogoBlack01` 00067721 and `..._White01` 00067722 exist, but `Starfield.esm` places neither.
