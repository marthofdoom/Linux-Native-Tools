# Saving your mod's data, and what a load does to it

SKSE co-save records, globals, runtime forms, and the order of events around saving and loading. Skyrim SE/AE.
What the .ess itself holds: [save-file-facts.md](save-file-facts.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## The order of events

| Moment | What is safe to do |
|---|---|
| message `kSaveGame` | sent BEFORE the engine writes its data. **Put back here whatever must not get into the save** (runtime spells, temporary equips) (PROVEN) |
| co-save SAVE callback | runs AFTER the engine has written its data; only for writing your own records |
| `kPreLoadGame` | a load begins |
| REVERT callback | clear everything that belongs to a save |
| co-save LOAD callback | read your records; do not look up references yet |
| `kPostLoadGame` | references exist. `message->data` is a bool: **false means the load FAILED**, and the message still comes (READ, SKSE documentation) |
| Loading Menu closes | first moment at which worn gear and other 3D-related work holds |

Work that is put off until after a load needs a generation number, not one "pending" flag. Otherwise the fallback timer of an earlier load uses up
the work of the next (PROVEN).

## Procedure: add or change a co-save record

```cpp
auto* s = SKSE::GetSerializationInterface();   // once, at plugin load
s->SetUniqueID('MFO0');                        // the plugin's id, frozen for ever
s->SetSaveCallback(SaveCallback);
s->SetLoadCallback(LoadCallback);
s->SetRevertCallback(RevertCallback);
```

Each record is a four-character code with its own version number. Worked example: `native/Serialization.h` and `Serialization.cpp` in
[MFO](https://github.com/marthofdoom/MFO).

1. **Append, never reorder.** New fields go at the end, behind a higher version. Changing order, type or count of a field, renaming the code, or renumbering a saved
   enum damages every save in use.
2. Raise that record's version and write only the newest layout.
3. **Keep a reader for every version that ever shipped:** `if (version >= N) read the field, else default`.
4. **A record newer than this DLL is skipped with a loud log line, not a return.** In the `GetNextRecordInfo` loop use `continue`: the next call skips the unread body. Returning early
   drops the sibling records too, and the next save writes them back empty. Tell the user as well: SKSE does not carry unread records over, so
   saving with the older DLL destroys them. Never log "kept as unread".
5. **Resolve every stored FormID** with `ResolveFormID` (next section).
6. **Revert before load.** The revert callback runs on every load and new game. Stop and drain worker threads that write this state first, then clear.
7. Bound every count, stop at a short read, and clamp values as you read them. A damaged level 0 once indexed `level - 1` two systems away.
8. **Test the round trip:** save, quit the game's exe, start, load, compare the log's load summary with what was saved. Then load the same save once with the previous
   release's DLL.

What to store: stable text ids (names from your own catalog), never positions in a list. For single items `(baseFormID, uniqueID)`, and expect the unique id to change:
[instance-data-and-events.md](instance-data-and-events.md). A one-time gift may set its "done" flag only when it really was given.

## FormIDs must go through ResolveFormID

The first byte of a FormID is the plugin's place in the load order. Users change that. A raw stored id then points into another plugin, silently.
- Every stored id, 0xFF ids included, goes through `SerializationInterface::ResolveFormID(stored, out)`.
- Cannot be resolved: drop the record and log it. Never guess, never keep the raw id.

## Created forms (0xFF ids) do not keep their identity

After a load the same 0xFF id can belong to a different form, of another class (PROVEN: a crash 0.8 s after a load, inside another mod that read the hand slot).
- Never store the id of a potion brewed at a bench, or of a spell made at runtime, as if it were stable.
- Selected spells, hand forms, the power slot, added spells and active effects are all saved by id. Before the save, take your runtime forms out of
  all of them, on the casters and on the targets.
- `DeselectSpell` clears a hand only when the process's equipped forms hold the spell; `RemoveSpell` deselects only spells that are among the actor's added
  spells. Check each slot after the call.
- A copied spell that borrows `Effect*` pointers from its original must let go of them before the engine purges forms at load.

## Globals: the save beats your plugin

GlobalVariables are stored in the save and restored over the plugin's new default, and over whatever a DLL wrote at `kDataLoaded` (PROVEN).
- Globals that a DLL owns: write them again at `kPostLoadGame` and `kNewGame`.
- Never change the unit or the meaning of an existing global. Use a new record.

## Names and effects written onto a FORM last for the session, not for the save

They are seen by every instance of the form, and they stay when the player loads another save. On each load write the forms you changed AND reset those that this
save does not change.

## Leave no trace on uninstall

Give powers and spells from the DLL (`HasSpell` / `AddSpell` at `kPostLoadGame` and `kNewGame`, after the co-save is read) instead of by a start-up quest script.
