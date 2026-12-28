# The player is thrown out of chairs: a quest alias with a package

What to check when a character sits down, plays the whole animation and is ejected at once, and how to empty a quest alias without causing it. Skyrim 1.6.1170, PROVEN unless a line says otherwise.
Packages for NPCs: [actor-ai-and-packages.md](actor-ai-and-packages.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Cause and fix

A follower mod emptied a quest alias by forcing THE PLAYER into it. The alias carried a Travel package, so the player inherited that package. **An active travel package aborts the transition into sitting,
leaning or crouching.**

**Rule: to empty an actor alias, force a non-actor into it**, for example a placed vanilla XMarker (STAT, Skyrim.esm 0x3B). A marker runs no package. Never use the player.
After this change the eject was gone in game.

## Signs that it is this and not something else

- Only the player is affected.
- Furniture that opens a quick menu (forge, enchanting table) works; chairs, walls to lean on and the like eject.
- It survives resurrect, disable/enable and taking everything off.
- **`player.tai` in the console stops it**: with AI off, no package runs.
- Alias contents are stored in the save, so removing an unrelated mod changes nothing.

## Dead end: "changing worn gear caused it"

For a while the eject was blamed on an unequip/equip cycle of enchanted gear after a load, and an older version of this handbook said so as a fact. It still happened with that mod's DLL switched off, and
it ended when the follower mod was fixed.
The guard that came from it, "no equip cycle while the actor is in or entering furniture", is kept as a precaution only: [equip-from-code.md](equip-from-code.md).

Lesson: the plausible story in the source code lost against a plain test in game with the suspect switched off.
