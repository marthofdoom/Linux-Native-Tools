# Music engine: how Skyrim stores, picks and plays music

Skyrim 1.6.1170 under Proton and MO2, three in-game probes over about 215 music types (PROVEN), unless a line says otherwise. Native Windows was not tested.

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Replace a music file while the game runs

This works (9 of 9 tries, PROVEN):
1. The file must EXIST when the game starts. Create one second of silence for each missing slot at plugin load. **Files that are created
   during the session are never played**: the engine starts and skips them in every tick. (Probable reason, inferred: file paths are resolved
   against the state at start.)
2. Format: loose 16-bit PCM WAV.
3. `MoveFileExW(tmp, slot, MOVEFILE_REPLACE_EXISTING)` over the file, even while it is playing. The engine opens the file again for each play, so
   the new content is heard the next time. On Windows expect error 32 (sharing violation) and have a retry.

To add tracks of your own: a light plugin with fixed MUST records, and let entries of the WINNING music type point to them in memory. An
override plugin for MUSC fights with every other music mod.

## The objects

`BGSMusicType` (MUSC) -> `BSIMusicType::tracks` (array at +0x30) -> `BGSMusicTrackFormWrapper` (MUST, inner `track` at +0x30) -> a Single, Palette or
Silence track.

- In a Single track `trackID` (+0x20) is a hash of the file path, calculated when the record is loaded. The path cannot be changed at
  runtime; the file at that path can. `\Data\Music\...` and `Data\Music\...` give the same hash.
- MUST records have no editor ids at runtime.
- `BSMusicManager` has `musicQueue` and `current`. The queue can hold `BSIMusicType` objects that are not forms: check before you cast.

| Address | 1.5.97 | 1.6.1170 | Trust |
|---|---|---|---|
| `BSMusicManager` singleton | 514738, 0x2EC5CE0 | 400896, 0x30FDB20 | 1.6.1170: SHIPPED (Harbinger) and PROVEN; 1.5.97: READ |

## Which track is playing, and which is next

- Read the status on the INNER track (`trackStatus`). The wrapper's `wrapperStatus` stays Inactive for ever.
- `trackStatus` can stay Playing across two plays. To notice a new play, compare the sound handle id or `currentTrackIndex`.
- The engine keeps `currentTrackIndex` per music type and goes on from there.
- With CycleTracks the next pick is known: after a play, `trackHistory[0]` is the index of the next one (4 of 4). The same wrapper can
  be picked twice in a row.
- After combat the engine resumes the interrupted track where it stopped, with the same sound handle. `lastKnownPlaybackPosition` stays 0.

## Changing the track list safely

- Other mods append tracks after your `kDataLoaded` handler (107 entries became 125, 30 became 38). Change the arrays at the first tick of the
  main menu or later, and check them again.
- Best: replace entries in place and keep the array's size, and only while that music type is neither current nor queued.
- If you make the array shorter, reset the index and `trackHistory`, or the engine reads past the end.

## Combat music

One decision per combat group (READ on 1.5.97, 1.6.1170, 1.7.104): the byte at `CombatGroup` +0x15C is 0xFF at birth; the group's update sets it to 0 a second
after its first run, then to 1 when the strength ratio against the targets is between 0.5 and 2.0, and never changes it again. For a group
that does not target the player, battle music plays only while the byte is 1. Merging two groups copies a decided value, and the save keeps it.

## Not a music fault

Stalls of the main thread of about 3 s every 5 minutes in a test log are the timed autosave.
