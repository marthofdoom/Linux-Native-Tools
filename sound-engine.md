# Sound engine: play, silence and trace sounds from native code

Skyrim 1.6.1170 unless a line says otherwise. Music has its own page: [music-engine.md](music-engine.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Play a UI sound

Easiest: `RE::PlaySound("UIMenuOKSD")` (in `RE/M/Misc.h`), with an editor id, **on the main thread**. `RE::DebugNotification` is in the
same header. A hand-made relocation for it, called from the thread of a mod event, crashed at id 20166 +0x9 (PROVEN).

By descriptor (heard in game, PROVEN): `BSAudioManager::BuildSoundDataFromDescriptor(handle, descriptor, 0x1A)`, then `SetVolume`, then
`Play`, with no position. 0x1A forces 2D.

| Sound (SNDR, Skyrim.esm) | Editor id |
|---|---|
| 0x0C8C71 | UIEnchantingItemCreate |
| 0x0C8C77 | UIEnchantingLearnEffect |
| 0x03C751 | UIMenuOKSD |
| 0x03C752 | UIMenuCancelSD |
| 0x03C7CF | UISkillIncreaseSD |
| 0x03F2BD | UIMenuBladeOpenSD |

Traps:
- Some "sounds" are SOUN records (`TESSound`), not SNDR. 0x18538 UISkillIncrease is one: `LookupByID<BGSSoundDescriptorForm>(0x18538)` is
  null; its `->descriptor` is 0x3C7CF.
- `Play()` returning true does not mean that anybody heard something.
- Papyrus `Sound.Play` on a 2D UI sound is silent.
- `BSAudioManager::GetSoundHandle` does not exist in CharmedBaryon's CommonLibSSE-NG; CommonLibVR has it.
- "ITMGemUp" and "ITMGemDown" do not exist in Skyrim.esm.

**Open:** an earlier test in another mod found that playing through descriptor and `BSSoundHandle` was not audible. The recipe above is the newer
result and was heard on a big load order. The two routes may have differed in the flags; nobody compared them.

## Function ids

| Function | 1.5.97 | 1.6.1170 | 1.7.104 RVA | Trust (1.6.1170) |
|---|---|---|---|---|
| `BSAudioManager::BuildSoundDataFromDescriptor` | 66404, 0xBEF0B0 | 67666, 0xCB11A0 | 0xCCB320 | SHIPPED (MFO) |
| `BSSoundHandle::SetOutputModel` | 66363 | 67624, 0xCAF660 | 0xCC97E0 | SHIPPED (MFO) |
| `BSAudioManager::Play` (two overloads) | | 67663, 67665 | | PROVEN as call targets |
| `BSSoundHandle::Play` | | 67616 | | PROVEN as call target |
| `PlaySound` (by editor id) | 52054 | 52939, 0x97AC50 | 0x9920A0 | READ |
| the UI sound helper that takes the `BGSSoundDescriptorForm*` | 52055 | 52940, 0x97AD20 | | READ |
| `ShowHUDMessage` | | 51646 | | PROVEN as call target |

The 1.5.97 and 1.7.104 columns are READ.

52939 looks up the editor id, then builds and plays the sound; it is `RE::PlaySound` (`RELOCATION_ID(52054, 52939)`). 52940 takes the form instead. 52941 is another
function, not `PlaySound`, although some notes give that number.

## The descriptor pointer is not the form pointer

`BGSSoundDescriptorForm` inherits `BSISoundDescriptor` at **+0x20** (+0x28 is its member `soundDescriptor`). The audio functions take the `BSISoundDescriptor*` (PROVEN by a crash).
- Compare with `static_cast<RE::BSISoundDescriptor*>(form)`, never as `void*`.
- Never go from an unknown descriptor back to a form by subtracting 0x20. Physics impact sounds use descriptors that are not forms, and
  `GetFormID` on them crashes. Check the vtable first (`BGSSoundDescriptorForm`: ids 191106, 191108).

## Dead end: entry detours on sound functions

`write_branch<5>` on the entry of these functions crashes to desktop (PROVEN). Their prologues begin with `mov r11,rsp` or
`mov [rsp+10h],rbx`; moved into a trampoline they save the wrong stack pointer, and a C++ thunk that leaves out the float parameters loses
the xmm arguments. **`write_call<5>` at the call site is safe.** Do not take a mutex on this path: it froze the game at exit.

## The hum of enchanted gear

When a mod equips or converts many enchanted items at once, the vanilla "unsheathe" hum plays for each of them. Even armor makes it.

**What works: mute the sound itself for a time window** (PROVEN). On the four descriptors 0x1037D6 (fire), 0x1037D7 (frost), 0x1037D8 (shock) and
0x1037D9 (other), `MAGEnchantedUnsheathe*`, set `BGSStandardSoundDef::soundCharacteristics.staticAttenuation = 0xFFFF`, keep the old value, and
restore it afterwards. It does not matter who plays the sound, and normal weapon draws outside the window sound as always.
- Start it synchronously at `kPreLoadGame`; restore about 4 s after `kPostLoadGame`.
- If windows can overlap, test the deadline again under the mutex before restoring.
- A silent loose wav at the sound's path works too, but it silences real unsheathing as well.

**Where the hum comes from** (PROVEN for this path, 90 of 90 armor glows muted): the SNDR is the `ambientSound` of an effect shader (EFSH), which is the `enchantShader`
of the magic effect. It plays when the effect's 3D attaches, one or more frames after the enchantment was put on, from
`ShaderReferenceEffect::Init`: a direct call to `BuildSoundDataFromDescriptor` at id 34912 +0x113.

| At that call | Value |
|---|---|
| effect object | rdx - 0xC0 (rdx = its `soundHandle`) |
| `.target` | +0x38 |
| `.soundHandle` | +0xC0 |
| `.wornObject` | +0x100, null at this moment |
| `.effectData` (`TESEffectShader`) | +0x108 |
| controller vtable 190287, `RE::OwnedController` | constant-effect ARMOR |
| controller vtable 206025, `RE::WeaponEnchantmentController`, or no controller | WEAPON |
| controller vtable 205809, `ActiveEffectReferenceEffectController` | at `ActiveEffect` +0x08 |

The effect's constructor sets the sound id to invalid, so leaving out the build call is safe.

**Dead end: finding who plays the hum after a save load.** Nine attempts. It is not `ShaderReferenceEffect::Init`, not one of the 40 call sites
of `BuildSoundDataFromDescriptor`, not one of the 66 of `BSSoundHandle::Play`, and not another plugin. Do not repeat this by hooking call
sites; use the mute window.

## 2D, 3D and sounds that ignore distance

READ on 1.5.97, 1.6.1170 and 1.7.104.
- The low three bits of the flags of `BuildSoundDataFromDescriptor`, if set, replace the descriptor's mode: 1 = 3D HRTF, 2 = 2D, 4 = defined
  speakers. 0x11 forces 3D. 0x1A forces 2D, and a later `SetPosition` has no effect; it is CommonLib's default.
- `Actor::PlayPickUpSound` (vtable slot 0xA3; 1.6.1170 id 37196, 1.5.97 id 36216, 1.7.104 0x6728B0) builds with 0x11 and follows the actor's 3D. The
  player's override uses 0x1A.
- All vanilla item pickup sounds (`ITMGoldUpSD` 0x03E952 and the other `ITM*Up`) use an output model that does not get quieter with distance:
  `SOMMono01400Player1st` 0x0B4058 or `SOMUIDefault` 0x0B75FB. So an NPC far away who picks something up sounds as if you did it yourself.
- Fix: between Build and Play call `SetOutputModel` with a model that does attenuate (`SOMMono01400` 0x05A28A), passing the FORM + 0x20.
