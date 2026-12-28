# Detection and sneaking: when does an NPC see you, and how to make an NPC sneak

The formula Skyrim uses for "detected", what ends a detection, how to make an NPC really sneak, what noise actors make, and how to test line of sight
yourself. Addresses are 1.6.1170 (AE); SE = 1.5.97, 1.7 = 1.7.104. Trust: READ from the unpacked exe unless marked; the formula was not compared with live
values. 1.5.97 and 1.7.104 were not read for the formula. LIKELY marks a conclusion. Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words). Setting values are defaults in the exe: read them by name.

## The short answer

- NPCs are scored with the same formula as the player and are never easier to detect.
- Score 0 or less = not detected. At once if the watcher looks that way, else within 10 s.
- **The animation event `SneakStart` only crouches an NPC. The engine still sees him as standing.** See [Make an NPC sneak](#make-an-npc-sneak).
- What a combat group does with it: [lost targets](combat-target-selection.md#lost-targets-one-function-decides-for-the-whole-group).

## Call chain (AE ids, RVAs)

- Detection manager job, id 42742 0x7B0710, the ONLY caller of CalculateDetection (call at 0x7B0D8B). Computes a
  pair only if the tdetect byte `[*(0x20F69B0)+1]` is set, neither form has flags 0x820, the observer is within 8192
  units of the player and the target within 8192 of the observer. No player-only test.
- CalculateDetection, id 37774 0x690870. Signature:
  `(Actor* observer, Actor* target, int* level /*caller inits -1000*/, bool* inViewCone, bool* los, int* losResult,
  NiPoint3* where, float* soundOut, float* lightOut, float* skillOut)`. Returns without writing if either actor has
  no currentProcess (AE +0xF8). Re-verify against the binary before hooking (CommonLib declares none of this).
- Three roads, first positive wins: sight formula (id 26365, inside range id 26364), noise event (id 26366, the
  target's newest noise record, within fDetectEventDistanceNPC 512 for NPC targets vs Player 1536, only when either
  actor has a combatController AE +0x160), projectile (fDetectProjectileDistanceNPC 512 vs Player 1024). A sight
  score of exactly 0 becomes level -1.
- Results go to the store (id 42760) and the listeners (id 42704); `CombatGroup::UpdateTargetDetection`
  (0x805090) is the combat group's listener.
- Cached light level of an actor: id 39509 (0x6EC8B0) reads `[AIProcess+0x10] + 0x3A8`. That is the HIGH process data (an older note said middle-high), so only
  actors in high process have a light level. For others the answer is "unknown", not 0. Written only by id 39510
  from id 39946, which recalculates every fLightRecalcTimerPlayer (0.5 s) for the player, fLightRecalcTimer (2 s)
  for NPCs, and only when middleHigh byte +0x328 is set or the actor is in an interior cell (the byte is unidentified).

## The formula, id 26365

O = observer, T = target.
```
alert      = 1 + O.inCombat*fSneakAlertMod(0.2) + O.asleep*fSneakSleepMod(-0.2)
               + O.fightingSomeoneElse*fSneakCombatMod(-0.4) + ambush(+2.5 target / -0.25 non-target)
perception = 10 + (90-10) * O.SneakAV/100                     (fSneakPerceptionSkillMin/Max)
maxDist    = 1500 * (exterior?2) * (flying?2)                 (fSneakMaxDistance, ...ExteriorDistanceMult, ...FlyingDistanceMult)
distF      = max(0,(maxDist-dist)/maxDist)^2                  (fSneakDistanceAttenuationExponent)
sound      = max(0,(fSneakActionMult*T.actionValue + (running?2:1)*moving*max(T.MovementNoiseMult,0)*(12+0.5*T.equippedWeight))
                   * 1.6 * distF * (noLOS && ambush!=1 ? 0.25 : 1) * (O.asleep ? 0.5 : 1))
lightMove  = 1 + 0.01*moving + 0.2*running, then perk entry 48 ModDetectionMovement (owner T)
light      = T.cachedLight (*3 if O has NightEye), minus iLightLevelExteriorMod(0) or min(ambient*100, iLightLevelInteriorMod 50),
             clamp 0..iLightLevelMax(100), then perk entry 47 ModDetectionLight (owner T)
lightTerm  = max(0,(inViewCone && T.Invisibility<=0) * distF * lightMove * light*(exterior?1:1.4)
                   * (O.asleep?0:(100-O.Blindness)/100) * raceSize(0.5/1/1.5/2))
skillTerm  = (distF*alert*perception - (T.IsSneaking ? T.SneakAV after perk entry 57 ModDetectionSneakSkill : 0)) * 0.5
score      = -25 + sound + lightTerm + skillTerm               (fSneakBaseValue)
level      = score>=1 ? int(score) : score>0 ? 1 : int(score)
```
Perk entry 15 IgnoreRunningDuringDetection (owner T) clears `running`, and `moving` too while T sneaks. The only
player branches: `skill*fPlayerDetectionSneakMult+fPlayerDetectionSneakBase` (1, 0) for the player, the noise and
projectile reach above, and fDetectionCombatNonTargetDistanceMult 0.75 for NON-player targets that are not O's combat
target. So an NPC is scored like the player and is never easier to detect.

Range (id 26364 + CalculateDetection): `1500*(ext?2)*(fly?2)`, times 0.75 per the rule above, shrunk past
fDetectionLOSDistanceAngle (60 deg) toward fDetectionLOSDistanceMultExterior 0.5 / Interior 0.75 at 180 deg. View
cone = LOS and angle < fDetectionViewCone(190)/2.

## What the combat group does with it (0x805090; meaning of the flag bytes LIKELY)

CombatTarget: +0x04 detectLevel, +0x08 stealthPoints, +0x90 lastKnownTimeStamp, +0xA6 flags
(bit 0 known, bit 1 lost).
- The group keeps the highest level any member reported.
- While stealthPoints > 0 a positive level notices the target only above iCombatStealthPointSneakDetectionThreshold
  (70) for a sneaking target or iCombatStealthPointDetectionThreshold (25) otherwise.
- Lost after fCombatDetectionLostTimeLimit (10 s) without a positive level.
- Lost AT ONCE on a negative level when the result's byte +0x14 (LIKELY the view-cone out) is set, unless the target
  was known this pass and is visible. An invisible target (AV 54 > 0) is lost at once even when known.
- Lost on a negative level near the last known point (fCombatDetectionLostCheckNoticedDistance 256, check id 47311
  not read).

Practical rule: the engine already hides an NPC that scores <= 0: at once from a foe looking its way, within 10 s
from one that is not. A forced non-detection seat is only needed to remove that timer or if the job does not
compute a pair.

## Make an NPC sneak

Trust: PROVEN that the event alone does not hide him (6 of 6: the graph says sneaking, the engine says no). READ on four builds for the rest; the write below was not seen running.

Detection reads actor state dword 1 bit 9. `NotifyAnimationGraph("SneakStart")` never sets it. Only `SetSneaking` (AE 37951) does, called after a processed Sneak action (default object
0x3B). And `Actor::Update` corrects the bit every frame for a non-player with 3D:

| the actor is | he sneaks when |
|---|---|
| in combat | `controller +0x34` (byte) is not 0 |
| out of combat | `forceSneak` (state dword 2 bit 2), or package flag bit 17, or he is a teammate, near, and the player sneaks |

**So write the input, before `Actor::Update` runs:** hook slot 0xAD, write forceSneak, and the controller byte when he fights, then call the original. In combat forceSneak is not read, so an NPC forced to sneak stands up at the next
update. Both bits are saved: clear yours at [kSaveGame](saving-runtime-state.md). Mounted actors are refused.

| build | Actor::Update | reads the controller byte at | reads forceSneak at |
|---|---|---|---|
| AE | 37348 0x667D40 | +0x54C | +0x4F9 |
| SE | 36357 0x5D6FB0 | +0x579 | +0x528 |
| 1.7 | 0x67A7E0 | +0x55F | +0x50C |
| GOG | 0x669F70 | +0x54C | +0x4F9 |

## Noise

Trust: READ on three builds.

High process data +0x3D8 points to the actor's last DetectionEvent (0x18 bytes): level u32 +0x00, position +0x04, AI clock +0x10, reference handle +0x14. One writer: `AIProcess::SetActorsDetectionEvent`
(AE 39286 0x6DF9B0, SE 38311 0x64CDF0, 1.7 0x6F2560). Seven callers on AE: spell release (34448), projectile launch, impact and hit (43869, 44213, 44216), 34993, 22556, 56152. Sound level to number: AE 0x416070.
The time is AI clock time: compare for a change, not for an age.

`Actor::RequestDetectionLevel` (AE 37764, SE 36748) is limited to the view cone and does its work during the call.

## Line of sight, tested by yourself

Trust: PROVEN on AE.

- `HasLineOfSight` of an NPC viewer returns a stored value that can be old. It does not see cloth tents and some animated objects.
- Own test, main thread: `bhkWorld::PickObject` (slot 0x33) under a read lock on the world's lock, coordinates x the Havok world scale (0.0142875; AE 188105, SE 231896). Filter layer kCharController with the viewer's own
  system group (`GetCollisionFilterInfo() >> 16`), so his own capsule is skipped. The call resets the hit fraction to 1.0 itself.
- **Do not use `GetEyeVector` (slot 0xC2) for the start:** it gave a point just under the floor for NPCs. Take feet z + (GetBoundMax.z - GetBoundMin.z) x base height x 0.9 (slots 0x74, 0x73). If the result is not above 1, take 120.
- Aim at three points: feet +16, 0.55 and 0.90 of the height. One clear ray = visible.
- End each ray before the target by half the horizontal diagonal of his box x scale + 16, at least 48. With a fixed 48 every ray to a giant, mammoth or dragon hit the target itself and read "blocked". A hit whose group
  (info >> 16) is the target's own group has reached him.
- For "is there solid cover": accept only the layers Static, AnimStatic, Trees, Props, Terrain, Ground, ignore phantoms (type 2), go on 8 units after any other hit, at most six times.
- About 10 microseconds per ray on a Steam Deck. What was hit: `TESHavokUtilities::FindCollidableRef`, AE 26003, SE 25466.
