# What other installed mods touch

> Own record comparison of 36 Starfield mods, versions installed in December 2026, game **1.16.244**. Trust: READ. A newer
> version of a mod may differ. See [trust words](README.md#trust-words).

## The rule that came out of it

**Build tables of factions, sites, leveled lists and systems from what is loaded**, never from a list made from
`Starfield.esm`. Mods change all four.

## Record changes that matter for planet content and enemies

| Mod | Touches |
|---|---|
| PoI Faction Diversity | 14 factions, 25 dungeon locations, the eight `LCharHumanHostile*` lists |
| POI Variations | adds 43 site layouts (87 `PCCN`); 51 locations, about 420,000 references |
| Dark Universe - Takeover | adds 50 site layouts (9 `PCBN`, 150 `PCCN`); overrides `PCM_BlockCreation_DRsRLs` 00061914 and `PCM_RequestLocation_Overlays_HumanHabitation` |
| Immersive Planet Density | ten `PCM_*` globals. Six are biome densities that multiply the request count |
| POI Cooldown | a placed object in 132 base game sites and 28 of Free Lanes |
| Unofficial Patch | the `LCTN` of Toliman, Valo and Maheo |
| Improved Combat AI | 29 `GMST` |

Two counts in this table do not fit together yet: [open-questions.md](open-questions.md#5-two-mods-two-counts).

## Code changes

- One UI mod redirected the last call inside `Debug.Notification` (0x2003B0C). Call the event send function, not the native, and
  leave that call out of a byte check. See [events.md](events.md#show-a-hud-message).
- What other SFSE plugins patch: [known-hooks.md](known-hooks.md#what-other-sfse-plugins-patch).
