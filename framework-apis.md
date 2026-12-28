# Third-party frameworks: what their documentation does not say

Custom Skills Framework and Seasons of Skyrim, as used from Papyrus or a DLL. If a framework call has no visible effect, read its source: both entries came from that.
Papyrus Extender events: [papyrus-at-runtime.md](papyrus-at-runtime.md). Menus: [mcm-helper-config.md](mcm-helper-config.md), [skse-menu-framework.md](skse-menu-framework.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Custom Skills Framework: the skill never levels up

`IncrementSkill` returns without a word when the skill's JSON has no **`"level"`** entry (a GlobalVariable) (READ in its source, and PROVEN). `"levelCount"` is not a key it knows. It stops at 100.
Own the global yourself: write the level with `SetValue`, and use the framework only for its menu and its message.
Its messages use text only, so they are silent. A banner with the chime: [crafting-stations-and-menus.md](crafting-stations-and-menus.md#show-the-vanilla-skill-up-banner-text-chime-and-bar).

## Seasons of Skyrim: which season is it, and how to set it

| Function | Meaning (READ) |
|---|---|
| `GetCurrentSeason()` | the season now |
| `SetSeasonOverride(int)` | 1 winter, 2 spring, 3 summer, 4 autumn |
| `ClearSeasonOverride()` | back to the calendar |
| event `OnSeasonChange` | |

- The season follows the in-game month; the global `gamemonth` counts from 0 (PROVEN).
- A change shows after going from an interior to an exterior.
- Form swaps are built again when the NUMBER of mods changes, not when the season changes.
