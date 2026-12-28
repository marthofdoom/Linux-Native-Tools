# Assetto Corsa Rally: what mods can do, and how stages are built

Steam build 25170642 (game version 0.6.0), Unreal 5.6.1. Not Skyrim. READ unless a line says otherwise; **a game update can change any of it.**
Packing and unpacking: [unreal-cooked-packages.md](unreal-cooked-packages.md).

Trust words: **PROVEN** = seen running in the game. **READ** = decoded from the files and checked (exact byte count, byte-identical rewrite, or the output of a working exporter). **CLAIMED** = only stated.

## How a mod is loaded

- There is no mod folder, no signature and no loader. A mod is three files in `acr/Content/Paks`: `pakchunkNN-Name_P.pak` (a 347-byte stub), `.utoc`, `.ucas`. Container: indexed, uncompressed, mount point `../../../`, header version SoftPackageReferencesOffset.
- PROVEN: one `_P` pack replaces stock tables.
- **A pack that ships a stock table replaces the WHOLE table.** Two mods with their own `DT_Tracks` cannot both work. Way out: one generated base pack with the stock rows plus the rows of all installed rallies, and content packs with unique package names.
  Build the base again after every game update, because it hides new stock rows.
- `DA_DBMain` maps table names to assets (149 tables). Possible ways to add rows without a full copy, not tested: `DBProfile.Parent`, `DBTable.Sources`, a CompositeDataTable.
- Which of two `_P` packs wins is standard Unreal behavior and was not tested here.
- Saves store the ROW NAMES of locations and variants. Keep them the same between versions of your mod.
- The only official mod support is car liveries: `<Documents>/My Games/acr/Liveries/<Car>/<name>/` with `livery.json` and DDS files, at most 25 per car; folders that begin with `_` are ignored.

## A stage in the menu (the entry is PROVEN in game)

`DT_TracksLocations` (location) -> `DT_Tracks` (one level each, through `DT_Levels`) -> `DT_TracksVariants`. A new stage also needs rows in `DT_TracksTextures` and in the logo and background tables.
- A variant's `Length` (km), `Elevation`, sector lengths and pictures are typed-in values. Nothing is calculated from the road. `StartLocation` = degrees x 360000.
- `RaceEventTypes` is empty on all stock rally tracks and `[FreePractice]` on tracks seen only there. "Empty = all modes" is probable, not proven. Rally and Championship also need a `DT_RallyWeekendCalendarPreset` row.
- Names can be plain invariant text; no locres is needed.

| Picture | Size |
|---|---|
| variant map | 800x800 |
| elevation | 306x142 (not divisible by 4: store it as BGRA8, not block-compressed) |
| logo / background | 485x218 / 406x737 |
| track image / banner / lobby | 1325x922 / 1720x448 / 170x100 |

## Levels: what the car can drive on

- **The car collides ONLY with the baked asset `DA_<Stage>BakedData`** (own terrain and collision PROVEN in game). It holds meshes of f32 positions and u32 indices with a physical material. Coordinates are (X, Z, Y)/100 of the Unreal position: meters, Y up. Mesh BodySetups need no Chaos data.
  - Visible, but no entry: the car drives through it. An entry, but nothing visible: an invisible wall (seen in game).
  - Bridges can be PROP entries. Leave the props out, and the car falls through.
  - Generate terrain collision of mixed cell sizes in one call, or the tile edges have cracks.
- Terrain is static mesh tiles; there is no Landscape. The road can be a second section in the tile.
- Materials: clone an instance of the stock `M_Simple` and change only textures and scalars. A pack has no shader code, so a changed static switch asks for a shader that does not exist.
- One level per track. A variant is two data layers, `<V>GameplayActors` and `<V>RallyProps`. **A cooked actor has no layer field:** it belongs to a layer because its World Partition cell lists that layer. This works with streaming off too. Direction = its own `SplinesActor`.
- Per variant: start trigger, start point, RaceSectors (number of sectors + 1), PacenoteSetupActor, RespawnPlanes. Per direction: splines, end trigger, cameras.

## Pacenotes

From 44 stock tables; the timing in game was not tested. Row struct PacenoteSplineEntry, rows `R0000...`: `SplineDistanceM`, `LengthM`, `TokenList` (names from the 280 rows of `DT_PacenoteTokens_EA`), `LinkToNext`.
- The table is linked only from the level's PacenoteSetupActor.
- Distance calls are rows of their own (Dist40 to Dist400). There is one Finish row; the last row is SlowDown + StopAtMarshals.
- Shorter variants keep the distances of the full stage.
- **Open:** where distance 0 lies relative to the start line.

## Cars

18 cars; no changed car was tested in game.
- Physics, about 31 KB per car: `DA_<Car>` (AcrCarData: mass, inertia, engine and turbo, three differentials, suspension, brakes). Gears by tooth count in `DT_Gears` ("35//11"). Default setup in `DA_<Car>Presets`.
- Aero is inside the car's blueprint, not in the data asset. There is no hybrid or battery field. `CgLocation` = front weight share.
- A new car needs a cloned blueprint, because the blueprint points straight at its physics asset.
