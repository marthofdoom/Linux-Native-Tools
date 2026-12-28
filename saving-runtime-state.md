# Runtime changes and the save file: what must be undone before a save

Which runtime changes end up in the .ess, why a 0xFF form crashes the next load, and when to clean up. The co-save (your own data) is described in
[cosave-and-loading.md](cosave-and-loading.md). Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words).

## Clean up in the kSaveGame message, not in the save callback

Trust: PROVEN on 1.6.1170 (a save with a runtime form in an actor's hand crashed on load; moving the cleanup fixed it).

The order is: SKSE message `kSaveGame` -> the engine writes its change forms -> your serialization SAVE callback. In the callback the .ess is already written. So everything that must not be
in the .ess is put back in the MESSAGE.

On load: revert callback -> load callback (do not look up references there) -> `kPostLoadGame` -> first update.

## 0xFF forms: the next load gives the id to somebody else

Trust: PROVEN (crash 0.8 s after a load, in another mod that read the hand), READ for the list.

A form made at runtime has an id 0xFF...... It is not in any plugin. After a load the same id can belong to a form of another class. The engine saves these by id:

- selected spells and equipped hand forms, the power slot;
- added spells;
- active effects, on the TARGETS too (saved as spell id + effect index);
- references you placed (markers).

Before the save clear all of them, on casters and on targets. Then check each slot, because the calls do less than their names say:

- `DeselectSpell` clears the hand only when the process's equipped forms hold the spell.
- `RemoveSpell` deselects only a spell that is in the actor's added spells.
- A copied spell that borrows effect pointers from the original must drop them before the engine deletes forms at load.
- Do not free or shrink a form's keyword array while the game runs: `HasKeyword` reads the count once and the pointer in every round.

**Check a save:** decompress the change forms and search the 3-byte reference id of the created form: byte 0 = 0x80 | bits 16-21, then bits 8-15, then bits 0-7.

## What else is saved, and must be undone or repaired

| state | trust |
|---|---|
| quest alias fills. A fixed plugin finds the old fill in old saves: sweep it on load ([packages](actor-ai-and-packages.md#take-the-package-away-again)) | PROVEN |
| the sneaking bit and `forceSneak` ([stealth-detection.md](stealth-detection.md#make-an-npc-sneak)) | READ |
| the music byte of a combat group | READ |
| package overrides of PapyrusUtil | PROVEN |
| GlobalVariables: a load brings the old value back. Write your value again at kPostLoadGame and kNewGame | PROVEN |

Not saved: `TESNPC::AddPerk` (but it stays in memory over a load in the same session), changes to names and effects of a form.
