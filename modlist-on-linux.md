# Running a big Skyrim mod list on Linux: faults outside your own code

Case-sensitive tools, empty files after unpacking, slow motion, crashes that several people explained wrongly, and heavy builds on a file server. PROVEN unless a line says otherwise.
Deploying and reading logs: [deploy-and-logs.md](deploy-and-logs.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Animations missing after Pandora: upper and lower case

Pandora Behaviour Engine+ under Proton and MO2 on ext4 skips files whose names have another casing (`.HKX`, `Meshes/Actors`). The only sign is `Missing animation file ... SKIPPED` in `Engine.log`.
- **Lower-case the standard folders and `.hkx` in the actors tree of the mods BEFORE the run.**
- Dead end: changing the casing of the OUTPUT. It does not matter.
- A log of about 10 lines means that it did nothing.
- Take the whole `meshes` output. A filter by file time drops copied animations that keep their old dates.

## A mod is half dead: empty files after unpacking a .rar

7z without the rar codec writes the files of a .rar with 0 bytes; if the error output is hidden, nobody notices. One 0-byte `.pex` killed a whole mod while its MCM Helper menu still worked, because that menu is drawn from `config.json`.
Use `bsdtar` or `unrar`, keep the errors visible, and before installing run `find <mod> -type f -size 0`.

## The game runs in slow motion

SSE Display Tweaks, `[HAVOK] MinimumFramerate = 60`: on a device that often runs below 60 frames, game time slows down and feels like lag. Set it below the real frame rate, 30 on a Steam Deck. (CLAIMED: applied, no measurement recorded.)

## Open: crash in the shadow light code with Community Shaders

Skyrim 1.6.1170 on a Steam Deck, crash in `CalculateActiveShadowCasterLights` / `ShadowSceneNode`, later a call to address 0. **The cause is not known.** An early note named Community Shaders as the root cause; later tests did not support that. These did not fix it:
- updating Community Shaders (1.6.1 to 1.8.2),
- switching off its particle lights,
- the render pass and shadow settings of Engine Fixes.

The next useful test is one session without Community Shaders.
With several Proton prefixes, pick the crash log by DATE over all of them, or an old prefix answers.

## A heavy asset build stops the machine

An 8-worker build took a bcachefs array with several devices down. The burst was READS, about 15 GB in 25 s while unpacking, not writes. (The crash and the load were measured; the cause is not proven.)
- `ionice` does nothing with the NVMe scheduler `none`.
- What helped: work in `/dev/shm`, copy results out at a limited speed, read archives in steps.
- Set bcachefs options only on NEW, empty folders. On a folder with contents the option goes down to all of it and starts a rewrite.
