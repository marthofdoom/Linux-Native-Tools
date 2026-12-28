# Theft, trespass and crime alarms: what the engine calls a crime, and who pays

When Skyrim raises a crime alarm, why a follower's theft gives the PLAYER a bounty, and the one place to stop it. Read on 1.6.1170, with spot checks on
1.5.97 and 1.7.104. Trust: READ unless marked; no hook on an alarm has run. Trust words: [addresses-by-version.md](addresses-by-version.md#trust-words).

## The short answer

- **A crime of a teammate is charged to the player.** `StealAlarm` and `TrespassAlarm` replace the thief by the player when the thief has the teammate bit
  (boolBits bit 26: +0xE8 AE, +0xE0 SE). The witness test then asks "does anybody see the PLAYER?".
- An NPC who is neither player nor teammate raises no steal alarm at all.
- **Moving items with `RemoveItem` or `AddObjectToContainer` never raises an alarm** (followed 7 calls deep). Picking up a loose item and activating things does.
- `IsOffLimits()` in CommonLib asks for the PLAYER, whoever you think you ask about.
- Before an NPC takes something, ask `IsAnOwner(ref, npc, true, false)` yourself.

## Is it a crime?

- `IsCrimeToActivate` (this is `IsOffLimits()`) has the player built in (id 403521). Default rule: crime = `!IsAnOwner(ref, player, useFaction = 1, requiresOwner = 0)`.
- Locks count only for doors. Furniture and people have their own branches. A locked container without an owner is no crime.
- Owner chain, the same in `GetOwner` and `IsAnOwner`: ExtraOwnership of the reference; the original reference (11688) and its ownership; 20202 (not for furniture, doors, activators); the owner
  of the parent cell (18982).
- No owner: `IsAnOwner` returns `!requiresOwner`, so no crime. With an owner: true when the owner is the actor's base, or a faction in which he has the needed rank (11695, 37676). The player gets one more
  test (40670).
- **An item inside a container can have its own ExtraOwnership.** RemoveItem does not look at it, and the item keeps it: a stolen copy moves without a crime and stays stolen. Look at the extra list of the copy you take.

## Who raises which alarm

| action | road | judged for |
|---|---|---|
| pick up a loose item | `ActivateRef` 19796 -> base object slot 0x37 -> 17670 (weapons 18101 -> 17670) -> actor slot 0xCC `PickUpObject` 37521: `!IsAnOwner(item, PICKER, 1, 0)` -> StealAlarm, and the item is marked owned (11609) | the one who picks up |
| the player picks up | 40533 (PlayerCharacter slot 0xCC) | player |
| harvest a plant, take a coin purse | `TESFlora::Activate` 17369 -> 14864: per item `IsAnOwner(flora, PLAYER)` -> StealAlarm(PLAYER) | player |
| open a container | `TESObjectCONT::Activate` 17887 | player |
| activate an activator | 17702 -> TrespassAlarm | |
| open a locked, owned door without the key | `TESObjectDOOR::Activate` 17922 (AE 0x27DA50): an NPC tries the lock (37528). If he succeeds and the door is owned: TrespassAlarm, and the door is unlocked | |
| teammate told to use a locked container or door | 37496 (AE 0x6754A0), from 39436: unlocks, then TrespassAlarm(PLAYER), unless follower or player is an owner. An owned NPC as target can raise an attack alarm | player |
| pick a lock in the menu | 51981 | player |

Not mapped: callers 40076, 40814, 22434, 54740 of TrespassAlarm; 38626 (looks like furniture or beds, from the actor update 36991, 38586, 34335; ends in 44673); 22681 (probably the script command SendStealAlarm); 40359 and 51125 (player only); 56221
(probably Papyrus).

A bounty of 5 gold in vanilla is the TRESPASS amount (`iCrimeGoldTrespass`), not theft. So look for a door, container or furniture before you search the loot code. (LIKELY: concluded from the settings; an overhaul can
use other numbers.)

## Ids

| function | AE id / RVA | SE id / RVA | 1.7 RVA |
|---|---|---|---|
| `IsCrimeToActivate` | 19827 / 0x2EE480 | 19400 / 0x29A330 | 0x2F4A50 |
| `IsAnOwner(ref, actor, useFaction, requiresOwner)` | 20210 / 0x2FA6F0 | 19805 / 0x2A6EE0 | 0x300CF0 |
| `GetOwner` | 20194 / 0x2F9E40 | 19789 / 0x2A6670 | 0x300440 |
| `GetLock` | 20223 / 0x2FAD60 | 19818 / 0x2A74C0 | |
| `ActivateRef` | 19796 / 0x2EAC20 | 19369 / 0x296C00 | 0x2F11B0 |
| `Character::PickUpObject`, slot 0xCC | 37521 / 0x678600 | 36521 / 0x5E6580 | 0x68B0E0 |
| StealAlarm | 37422 / 0x66F320 | 36427 / 0x5DD770 | 0x681DE0 |
| TrespassAlarm(this, ref, owner, crime = -1) | 37427 / 0x6711B0 | 36432 / 0x5DF630 | 0x683C70 |

- StealAlarm: rcx thief, rdx reference, r8 object, r9d count, then on the stack total (+0x28), owner (+0x30), allowWarning (+0x38). Gold = item value (14978) x count, at least 1. For a teammate allowWarning becomes 1.
- **CommonLib says `PickUpObject` is slot 0xCE on AE. The vtable has it at 0xCC**; 0xCE holds 38541.
- Alarm family: 37422 steal (type 0), 37423 (type passed in, probably pickpocket), 37425 attack (3), 37426 murder (4), 37427 trespass (2), 37428 (not mapped). All build a crime (42502, AE 0x7A2350) and register it
  (**41349**, also called by 37681 and 22206).
- Witnesses and report: 37679, 37680, 37682, 38094, 38145, 38305, 39361, 39557, 42506. How guards are triggered was not traced.

`ActivateRef` is SHIPPED on AE, READ on SE. The other ids are not used by a release we know.

## Where to stop an alarm

Trust: READ. Not built, so not proven.

**At the start of each `Actor::*Alarm` function.** Only there you still see who did it. After the exchange everything says "player". One "no" there covers theft, trespass, assault, murder and pickpocketing from every road, also by
engine AI and other mods. It does not cover crimes of the player, `ModCrimeGold` from scripts, or people who react without a crime (attack, talk).

Hooking 41349 alone would be one place for all, but it stops the player's own crimes too, and the follower is not visible any more.

## Before your code starts a fight: would this be a crime?

Trust: READ on AE.

- `IsHostileToActor` (0x679F10; faction reaction 0x689F30) means "would attack": aggression and faction reaction. With a bounty, or as a vampire or werewolf, every guard and townsman counts as hostile.
- Leave out: creatures commanded by the player or a teammate, actors with a crime faction (`GetCrimeFaction` is null for EVERY commanded actor, so ask his commander), restrained or bleeding-out actors, actors with an Ignore Combat package.
- Faction reaction by hand: the actor's factions with rank 0 or higher, their reaction lists; ally or friend beats enemy; no entry = neutral. The engine looks at the personal relationship first.
- The player's crime gold: PlayerCharacter slots 0x12B (violent, AE 0x746620) and 0x12C (non-violent, AE 0x7466C0), argument the faction, no side effects.
