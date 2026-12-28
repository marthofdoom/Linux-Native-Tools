# Casting a spell from code or with a package

What `CastSpellImmediate` really does, how to heal somebody else, cast at a place, summon, and what has never worked. How to let the NPC's own
combat AI cast: [npc-spellcasting.md](npc-spellcasting.md). Builds: AE = 1.6.1170, SE = 1.5.97, 1.7 = 1.7.104. Trust words:
[addresses-by-version.md](addresses-by-version.md#trust-words).

## Which road for what

| you want | use |
|---|---|
| the effect, now, no animation | `CastSpellImmediate` |
| an NPC who really casts, in combat | answer the combat AI's questions: [npc-spellcasting.md](npc-spellcasting.md#decision-start-aim-stop) |
| an NPC who really casts, standing still | a UseMagic package: [actor-ai-and-packages.md](actor-ai-and-packages.md#usemagic-packages) |
| a constant effect on somebody else | `AddSpell` with an ability. A constant or Self effect through CastSpellImmediate does nothing there |

## CastSpellImmediate

Trust: PROVEN on AE, READ on SE.

- **It never plays an animation.** All four casting sources were tried. It uses the "instant" caster and goes around the animation graph.
- It asks neither CheckStartCast nor CheckCast, and it has no cost check. Test `SpellItem::CalculateMagickaCost(actor)` yourself (AE 11321, SE 11213; includes perks).
- **A Self spell hits the CASTER,** whatever target you pass, also a concentration spell.
- For a concentration spell the cost is per SECOND. Charging once per call charges too little (48 % was paid in 44 measured streams).
- A concentration stream runs until `InterruptCast(false)` on the instant caster. Removing the effect from the target does not stop it.
- Do not cast a light spell (Candlelight, Magelight) again while it is up: too many active lights on one actor crash the game.

**OPEN: does it take magicka?** It was seen to take magicka from an NPC and to go on at 0. Later code deducts by hand because direct casts are said to be free.
A concentration stream was never measured. Measure the pool before you deduct, or you charge twice.

## Heal another actor with a Self spell

Trust: PROVEN on AE.

Works: a runtime copy of the spell (`IFormFactory`, main thread) with delivery Target Actor and the original effect pointers, cast by the NPC with CastSpellImmediate.
One copy may serve only one running stream: changing the form while it runs froze the game. Empty the borrowed effect array before you throw the copy away. The copy's keyword array is freed by the engine's own destructor (AE 0x1D2F40, SE 0x187E90, 1.7 0x1D8600), so allocate it
with `RE::malloc`, which uses the same heap (READ). The copy is a 0xFF form:
read [saving-runtime-state.md](saving-runtime-state.md) before you let one near a save.

| tried | result |
|---|---|
| `MagicTarget::AddTarget` with a concentration effect | applied once, magicka drains, health does not move. Fine for an instant effect |
| let the recipient cast it on himself | the recipient pays |
| cast again at every beat, or pin the duration | the effect lives on the caster, the recipient never holds it |
| convert every Self spell | light spells pile up and crash; checks by spell miss the copy |

"Health below 100 %" never ends a heal, the value only comes near 1.0: stop a little below full, not at 1.0. The maximum is permanent plus temporary modifiers; `GetPermanentActorValue` alone
leaves out fortify effects.

## Cast at a place

Trust: READ on SE and AE, not seen running. That an NPC's rune places nothing is PROVEN.

An NPC cannot cast a Target Location spell at a point you choose. The cast core (AE 34410 0x5BC160, SE 33632 0x54CD10) takes the CASTER's own magic node (helper AE 34447 0x5BF350,
SE 33667 0x54FCA0) and never reads `desiredTarget`. Only the player gets the crosshair point (AE 34457 0x5C0470).

What works in the engine's own way (Papyrus `Spell.RemoteCast`, AE 55744, SE 55168):

1. Place an XMarker at the point (`TESDataHandler::CreateReferenceAtLocation`, AE 13723, SE 13625).
2. Take its instant caster: `TESObjectREFR::GetMagicCaster`, slot 0x5C.
3. `InterruptCast(false)`, then `CastSpellImmediate(spell, false, none, 1.0, false, 0.0, blameActor)`.
4. Delete the marker: Disable (slot 0x89) and SetDelete (slot 0x23). It is a 0xFF reference and stays in the save otherwise.

Limits:

- It cannot summon: a summon needs the caster's own actor as target.
- **It launches no projectile.** Runes and traps do nothing, without a message. A projectile starts only after the player's crosshair pick (AE 0x5BD04E, SE 33671 +0x8D). The test
  reads the EFFECT's delivery (EffectSetting +0xDC), so a copy of the spell with another delivery is stopped too.
- The blamed actor does not animate.
- Effects with `kSnapToNavMesh` (every vanilla summon, no rune) move the point to the navmesh.

## Area spells on Self: who is hit

Trust: READ on three builds.

`MagicCaster::FindTargets` for Self: every living actor except the caster whose origin is nearer than effect area x `fMagicUnitsPerFoot` (default 22). Each effect has its own area. The magic effect
flag No Area means none. Center: the caster's magic node; with an explosion on the costliest effect, the caster's origin plus his height x the explosion's vertical
offset (AE 0x5BC9F5, SE 0x54D5D3, 1.7 0x5CB599). A wall up to the middle of the actor protects him, unless the spell ignores line of sight.
An explosion uses its record radius, or the effect area x the setting when there is an area (AE 0x7CF2CA), x the dual-cast scale. It hurts by itself only with damage, an enchantment or a chained explosion.

## Summons

Trust: READ, unless marked.

- Limit: `iMaxSummonedCreatures` (default 1), then perk entry point 68 (caster, spell, &value), rounded half up. It is compared with the number of `commandedActors`, **dead ones
  included**. Place: AE 40056 0x717800, SE 38993 0x683D70. If the object AE 403330 / SE 516851 has bit 1 set at +0x340, the engine skips the limit (SHIPPED).
- "Does he still have his summon?" Count `commandedActors` in his middle-high process on the main thread and test each for alive. A test by active effect did not stop repeated casts (PROVEN).
- The combat AI never casts the same summon again while its effect is on the caster. Whether a second cast of the same spell by code keeps the first creature is UNKNOWN.
- Place (AE 34990 0x5D4620, helper 0x5D50C0): without a point, or with one nearer than `fSummonDistanceCheckThreshold` (750), about 300 units in front of the caster, tested for a path.
  A point 750 or more away is used as given.

## Casting source and hand

- `MagicCaster::GetCastingSource()` is slot 0x15, `GetCasterAsActor()` slot 0x0C.
- CommonLibSSE-NG 3.7.0 has no `MagicCaster::SetCurrentSpell`, only `SetCurrentSpellImpl`, which does nothing for actors. Never write `currentSpell` by hand.
- The cast animation is chosen by idle records: hand, delivery, casting type, ward keyword. The exe has names for the fire events (`MLh_SpellFire_Event`,
  `MRh_SpellFire_Event`, `Voice_SpellFire_Event`) and none for a start event (READ; which spell fields decide is CLAIMED).
- A conjured weapon ends properly when you UNEQUIP it. The bound effect listens for the weapon change and removes its own spell (AE 0x5B4A90, SE 0x545900). No dispel is needed (READ).

## Dead ends for "cast now"

Trust: PROVEN on AE, each one tried in game, unless marked.

| tried | result |
|---|---|
| CastSpellImmediate from each of the four sources | effect, never an animation |
| Papyrus `DoCombatSpellApply` | the same instant effect, not a cast (READ) |
| LaunchSpell from powerofthree's extender for a Self spell | no effect, no magicka spent |
| `MagicCaster::RequestCastImpl` by hand | works only on a caster that is selected already. No released mod uses it to start a cast |
| driving the caster's state by hand | unreliable, dropped |
| a package that casts while the actor moves | not possible. Vanilla mages who move and cast run combat AI, no package |
