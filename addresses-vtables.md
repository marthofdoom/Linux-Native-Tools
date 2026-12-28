# Skyrim vtables and slots on four builds: actors, combat AI, casters, items

A lookup table: class -> vtable address, and slot -> the engine function in it.
How to read rows, what AE / SE / GOG mean and the trust words: [addresses-by-version.md](addresses-by-version.md#how-to-read-a-row).
Trust is for 1.6.1170; 1.5.97 is READ unless marked PROVEN. **1.7.104 and GOG are READ.**

Slot numbers are the same on all four builds for every class on this page. Only the addresses differ. (VR shifts the Actor
vtable: refuse to hook there.) A slot number means nothing without its class: slot 0x0A is `GetMagicTarget` on a
`CombatMagicCaster` and `CheckCast` on an `ActorMagicCaster`.

## Check a vtable again

`python3 rtti.py ae '\.\?AVCombatMagicCasterRestore@@' 8` in [tools/steamstub-rtti](tools/steamstub-rtti/README.md) finds the vtable by
its RTTI name and prints the slots. Compare the slot targets with the tables. In the running game do NOT demand the vanilla
target in the slot: another plugin may have hooked it before you.

## Character and PlayerCharacter

Character has 298 slots on SE, AE and 1.7, PlayerCharacter has 303.

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | trust (1.6.1170) |
|---|---|---|---|---|---|
| `Character` | 207886 0x18A5558 | 261397 0x165DA40 | 0x1923258 | 0x18A6908 | SHIPPED |
| `Character.ActorValueOwner (sub-object +184)` | 207896 0x18A5FE8 | 261402 0x165E4D0 | 0x1923CE8 | 0x18A7398 | SHIPPED |
| `PlayerCharacter` | 208040 0x18AB9C0 | 261916 0x16635E0 | 0x19296C0 | 0x18ACD70 | SHIPPED |

| class | slot | job | 1.6.1170 | 1.5.97 | 1.7.104 | GOG |
|---|---|---|---|---|---|---|
| `Character` | 0xAD | Update(float) | 0x667D40 | 0x5D6FB0 | 0x67A7E0 | 0x669F70 |
| `Character` | 0x49 | CheckForCurrentAliasPackage | 0x66CB60 | 0x5DB180 | 0x67F620 | 0x66ED90 |
| `Character` | 0xDF | PutCreatedPackage | 0x67EAD0 | 0x5EC760 | 0x691590 | 0x680D00 |
| `Character` | 0xE4 | UpdateCombat | 0x6B6E70 | 0x625700 | 0x6C98F0 | 0x6B90A0 |
| `Character` | 0x99 | IsDead(bool notEssential) | 0x674ED0 | 0x5E3160 | 0x6879A0 | 0x677100 |
| `Character` | 0x73 | GetBoundMin | 0x65EF30 | 0x5CE8A0 | 0x671930 | 0x661160 |
| `Character` | 0x74 | GetBoundMax | 0x65F010 | 0x5CE980 | 0x671A10 | 0x661240 |
| `Character` | 0xC2 | GetEyeVector | 0x6749F0 | 0x5E2C30 | 0x6874C0 | 0x676C20 |
| `Character` | 0xE3 | IsInCombat | 0x6B6DD0 | 0x625660 | 0x6C9850 | 0x6B9000 |
| `Character` | 0x4A | GetCurrentScene | 0x662150 | 0x5D19E0 | 0x674B70 | 0x664380 |
| `Character` | 0xDC | InitiateSpectator | 0x7270E0 | 0x6932D0 | 0x739C10 | 0x729310 |
| `Character` | 0xE5 | StopCombat | 0x6B70A0 | 0x625920 | 0x6C9B20 | 0x6B92D0 |
| `Character` | 0xE1 | SetAlpha | 0x6C1A50 | 0x62FAD0 | 0x6D4510 | 0x6C3C80 |
| `Character` | 0x10F | DrinkPotion | 0x6C2DD0 | 0x630E80 | 0x6D5890 | 0x6C5000 |
| `PlayerCharacter` | 0xAD | Update(float) | 0x732660 | 0x69E580 | 0x745200 | 0x734890 |
| `PlayerCharacter` | 0xE3 | IsInCombat | 0x758430 | 0x6C37C0 | 0x76B0C0 | 0x75A660 |

The slots 0x73, 0x74, 0xAD, 0x49, 0xC2, 0xDC, 0xE1, 0xE4, 0xE5, 0x99 and 0x10F of Character and 0xAD of PlayerCharacter are SHIPPED. The others here
(0x4A, 0xDF, 0xE3) are READ.
More slots, by number only (READ): 0x56 RemoveItem, 0x5C GetMagicCaster,
0xA3 PlayPickUpSound (AE 0x65FE90, SE 0x5CF8E0, 1.7 0x6728B0, GOG 0x6620C0; SHIPPED), 0xA6 draw or sheathe, 0xCB DropObject, 0xCC PickUpObject,
0xDD InitiateFlee, 0xE6 CalcArmorRating, 0xE7 GetArmorBaseFactorSum, 0xE8 CalcUnarmedDamage, 0x121 WornArmorChanged.

### The actor value part of Character

| class | slot | job | 1.6.1170 | 1.5.97 | 1.7.104 | GOG |
|---|---|---|---|---|---|---|
| `Character.ActorValueOwner` | 0x04 | set base value | 0x6B25B0 | 0x621070 | 0x6C5030 | 0x6B47E0 |
| `Character.ActorValueOwner` | 0x05 | modify the value | 0x6B2680 | 0x6210B0 | 0x6C5100 | 0x6B48B0 |
| `Character.ActorValueOwner` | 0x06 | restore a modifier | 0x6B2770 | 0x6210F0 | 0x6C51F0 | 0x6B49A0 |
| `Character.ActorValueOwner` | 0x07 | set value | 0x3C6790 | 0x36D280 | 0x3CD850 | 0x3C68D0 |

## Other classes

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | trust (1.6.1170) |
|---|---|---|---|---|---|
| `TESObjectREFR` | 190259 0x17AE180 | 235511 0x1569A80 | 0x18277C0 | 0x17AF140 | READ |
| `ActorMagicCaster` | 205828 0x187B8B0 | 257613 0x1637490 | 0x18F6150 | 0x187CCF0 | SHIPPED |
| `NonActorMagicCaster (sub-object +16)` | 206007 0x187F378 | 257866 0x163AD70 | 0x18F9D00 | 0x18807B8 | READ |
| `CombatTargetSelectorStandard` | 212096 0x18D7388 | 265605 0x1690A98 | 0x1955950 | 0x18D8738 | SHIPPED |
| `CombatTargetSelectorFixed` | 212098 0x18D73C8 | 265607 0x1690AF8 | 0x1955990 | 0x18D8778 | SHIPPED |
| `CombatAreaStandard` | 210131 0x18C6328 | 264225 0x167EA80 | 0x19448C8 | 0x18C76D8 | SHIPPED |
| `CombatMagicItemData` | 211955 0x18D5120 | 265000 0x1686BF8 | 0x19536E8 | 0x18D64D0 | SHIPPED |
| `CombatMagicItemSkillChecker` | 211957 0x18D5138 | 265001 0x1686C10 | 0x1953700 | 0x18D64E8 | READ |
| `CombatProjectileAimController` | 210081 0x18C59A8 | 264187 0x167E2A8 | 0x1943F48 | 0x18C6D58 | READ |
| `TESActionData` | 188603 0x178C478 | 232777 0x1548198 | 0x18058F8 | 0x178D438 | SHIPPED |
| `bhkWorld` | 238918 0x19E1990 | 288902 0x1798A28 | 0x1A7CDA8 | 0x19E2CB0 | READ |
| `BShkbAnimationGraph` | 232870 0x19881F8 | 282351 0x1741A20 | 0x1A07D78 | 0x19894B8 | READ |
| `hkbBehaviorGraph` | 220287 0x1941450 | 275301 0x16FADB0 | 0x19C09F0 | 0x1942710 | READ |
| `hkbStateMachine` | 226812 0x1964250 | 278793 0x171DB80 | 0x19E37F0 | 0x1965510 | READ |

| class | slot | job | 1.6.1170 | 1.5.97 | 1.7.104 | GOG |
|---|---|---|---|---|---|---|
| `TESObjectREFR` | 0x23 | SetDelete | 0x2DD860 | 0x289D50 | 0x2E3DE0 | 0x2DD690 |
| `TESObjectREFR` | 0x5C | GetMagicCaster | 0x2E2750 | 0x28EA00 | 0x2E8CC0 | 0x2E2580 |
| `TESObjectREFR` | 0x89 | Disable | 0x2EC7E0 | 0x2986B0 | 0x2F2D70 | 0x2EC610 |
| `ActorMagicCaster` | 0x0A | CheckCast | 0x5B1610 | 0x5427B0 | 0x5C0150 | 0x5B3A90 |
| `NonActorMagicCaster` | 0x01 |  | 0x5CA310 | 0x559D40 | 0x5D8E80 | 0x5CC790 |
| `CombatTargetSelectorStandard` | 0x06 | SelectTarget | 0x84CFE0 | 0x7B5E50 | 0x862040 | 0x84F210 |
| `CombatTargetSelectorFixed` | 0x06 | SelectTarget | 0x84DAF0 | 0x7B6920 | 0x862B50 | 0x84FD20 |
| `CombatAreaStandard` | 0x05 | is inside (location) | 0x7F9B90 | 0x7605E0 | 0x80E8E0 | 0x7FBDC0 |
| `CombatAreaStandard` | 0x06 | is inside (point) | 0x7F9B40 | 0x760590 | 0x80E890 | 0x7FBD70 |
| `CombatAreaStandard` | 0x0B | Update | 0x7FA510 | 0x760D70 | 0x80F270 | 0x7FC740 |
| `CombatMagicItemData` | 0x01 | classify one effect | 0x81D830 | 0x7811F0 | 0x832D20 | 0x81FAB0 |
| `CombatMagicItemSkillChecker` | 0x01 | skill test for one effect | 0x81DE80 | 0x781B20 | 0x833370 | 0x820100 |
| `TESActionData` | 0x00 | destructor | 0x23AFA0 | 0x1EDDA0 | 0x240770 | 0x23ADD0 |
| `TESActionData` | 0x05 | Process | 0x77AD30 | 0x6E6120 | 0x78DB80 | 0x77CF60 |
| `bhkWorld` | 0x33 | PickObject | 0xE86560 | 0xDA7580 | 0x104BE80 | 0xE88060 |

## Combat casters (`CombatMagicCaster` family)

One class per kind of spell. What the slots decide: [npc-spellcasting.md](npc-spellcasting.md#decision-start-aim-stop).
Base class vtable: AE 211959 0x18D5150, SE 265002 0x1686C28, 1.7 0x1953718.

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | trust (1.6.1170) |
|---|---|---|---|---|---|
| `CombatMagicCasterOffensive` | 211104 0x18CC4A0 | 265003 0x1686CA0 | 0x194ACC0 | 0x18CD870 | SHIPPED |
| `CombatMagicCasterRestore` | 211142 0x18CC890 | 265007 0x1686DC8 | 0x194B0B0 | 0x18CDC60 | SHIPPED |
| `CombatMagicCasterWard` | 211118 0x18CC638 | 265005 0x1686D38 | 0x194AE58 | 0x18CDA08 | SHIPPED |
| `CombatMagicCasterSummon` | 211146 0x18CCA88 | 265009 0x1686E60 | 0x194B2A8 | 0x18CDE58 | SHIPPED |
| `CombatMagicCasterStagger` | 211154 0x18CCC00 | 265011 0x1686EF0 | 0x194B420 | 0x18CDFD0 | SHIPPED |
| `CombatMagicCasterDisarm` | 211166 0x18CCD38 | 265013 0x1686F88 | 0x194B558 | 0x18CE108 | SHIPPED |
| `CombatMagicCasterCloak` | 211176 0x18CCED0 | 265015 0x1687018 | 0x194B6F0 | 0x18CE2A0 | SHIPPED |
| `CombatMagicCasterLight` | 211186 0x18CD048 | 265017 0x16870A8 | 0x194B868 | 0x18CE418 | SHIPPED |
| `CombatMagicCasterInvisibility` | 211200 0x18CD1E0 | 265019 0x1687138 | 0x194BA00 | 0x18CE5B0 | SHIPPED |
| `CombatMagicCasterBoundItem` | 211210 0x18CD358 | 265021 0x16871D0 | 0x194BB78 | 0x18CE728 | SHIPPED |
| `CombatMagicCasterArmor` | 211222 0x18CD4D0 | 265023 0x1687268 | 0x194BCF0 | 0x18CE8A0 | SHIPPED |
| `CombatMagicCasterTargetEffect` | 211232 0x18CD668 | 265025 0x16872F8 | 0x194BE88 | 0x18CEA38 | SHIPPED |
| `CombatMagicCasterParalyze` | 211270 0x18CD9E0 | 265029 0x1687428 | 0x194C200 | 0x18CEDB0 | SHIPPED |
| `CombatMagicCasterScript` | 211276 0x18CDB78 | 265031 0x16874C0 | 0x194C398 | 0x18CEF48 | SHIPPED |
| `CombatMagicCasterReanimate` | 211973 0x18D5318 | 265027 0x1687390 | 0x19538E0 | 0x18D66C8 | SHIPPED |

| class | slot | job | 1.6.1170 | 1.5.97 | 1.7.104 | GOG |
|---|---|---|---|---|---|---|
| `CombatMagicCasterOffensive` | 0x06 | CheckStartCast | 0x81E7B0 | 0x7824C0 | 0x833CA0 | 0x820A30 |
| `CombatMagicCasterOffensive` | 0x07 | CheckStopCast | 0x81E7F0 | 0x782500 | 0x833CE0 | 0x820A70 |
| `CombatMagicCasterOffensive` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterOffensive` | 0x0B | NotifyStartCast | 0x81EA30 | 0x782780 | 0x833F20 | 0x820CB0 |
| `CombatMagicCasterOffensive` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterRestore` | 0x06 | CheckStartCast | 0x81F980 | 0x7836D0 | 0x834E70 | 0x821C00 |
| `CombatMagicCasterRestore` | 0x07 | CheckStopCast | 0x81FAF0 | 0x7837E0 | 0x834FE0 | 0x821D70 |
| `CombatMagicCasterRestore` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterRestore` | 0x0B | NotifyStartCast | 0x81FC60 | 0x7838F0 | 0x835150 | 0x821EE0 |
| `CombatMagicCasterRestore` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterWard` | 0x06 | CheckStartCast | 0x81EED0 | 0x782D00 | 0x8343C0 | 0x821150 |
| `CombatMagicCasterWard` | 0x07 | CheckStopCast | 0x81EF90 | 0x782DC0 | 0x834480 | 0x821210 |
| `CombatMagicCasterWard` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterWard` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterWard` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterSummon` | 0x06 | CheckStartCast | 0x8203B0 | 0x784080 | 0x8358A0 | 0x822630 |
| `CombatMagicCasterSummon` | 0x07 | CheckStopCast | 0x81DFF0 | 0x781C80 | 0x8334E0 | 0x820270 |
| `CombatMagicCasterSummon` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterSummon` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterSummon` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterStagger` | 0x06 | CheckStartCast | 0x8205D0 | 0x784270 | 0x835AC0 | 0x822850 |
| `CombatMagicCasterStagger` | 0x07 | CheckStopCast | 0x8207A0 | 0x784460 | 0x835C90 | 0x822A20 |
| `CombatMagicCasterStagger` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterStagger` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterStagger` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterDisarm` | 0x06 | CheckStartCast | 0x820AC0 | 0x784730 | 0x835FB0 | 0x822D40 |
| `CombatMagicCasterDisarm` | 0x07 | CheckStopCast | 0x81DFF0 | 0x781C80 | 0x8334E0 | 0x820270 |
| `CombatMagicCasterDisarm` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterDisarm` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterDisarm` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterCloak` | 0x06 | CheckStartCast | 0x820FE0 | 0x784C30 | 0x8364D0 | 0x823260 |
| `CombatMagicCasterCloak` | 0x07 | CheckStopCast | 0x8211D0 | 0x784E30 | 0x8366C0 | 0x823450 |
| `CombatMagicCasterCloak` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterCloak` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterCloak` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterLight` | 0x06 | CheckStartCast | 0x821390 | 0x785000 | 0x836880 | 0x823610 |
| `CombatMagicCasterLight` | 0x07 | CheckStopCast | 0x821400 | 0x785070 | 0x8368F0 | 0x823680 |
| `CombatMagicCasterLight` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterLight` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterLight` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterInvisibility` | 0x06 | CheckStartCast | 0x821650 | 0x785290 | 0x836B40 | 0x8238D0 |
| `CombatMagicCasterInvisibility` | 0x07 | CheckStopCast | 0x81DFF0 | 0x781C80 | 0x8334E0 | 0x820270 |
| `CombatMagicCasterInvisibility` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterInvisibility` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterInvisibility` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterBoundItem` | 0x06 | CheckStartCast | 0x821910 | 0x785570 | 0x836E00 | 0x823B90 |
| `CombatMagicCasterBoundItem` | 0x07 | CheckStopCast | 0x81DFF0 | 0x781C80 | 0x8334E0 | 0x820270 |
| `CombatMagicCasterBoundItem` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterBoundItem` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterBoundItem` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterArmor` | 0x06 | CheckStartCast | 0x821C50 | 0x785920 | 0x837140 | 0x823ED0 |
| `CombatMagicCasterArmor` | 0x07 | CheckStopCast | 0x821CC0 | 0x785990 | 0x8371B0 | 0x823F40 |
| `CombatMagicCasterArmor` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterArmor` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterArmor` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterTargetEffect` | 0x06 | CheckStartCast | 0x8220A0 | 0x785D50 | 0x837590 | 0x824320 |
| `CombatMagicCasterTargetEffect` | 0x07 | CheckStopCast | 0x81DFF0 | 0x781C80 | 0x8334E0 | 0x820270 |
| `CombatMagicCasterTargetEffect` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterTargetEffect` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterTargetEffect` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterParalyze` | 0x06 | CheckStartCast | 0x822D40 | 0x786980 | 0x838230 | 0x824FC0 |
| `CombatMagicCasterParalyze` | 0x07 | CheckStopCast | 0x81DFF0 | 0x781C80 | 0x8334E0 | 0x820270 |
| `CombatMagicCasterParalyze` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterParalyze` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterParalyze` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterScript` | 0x06 | CheckStartCast | 0x823010 | 0x786BC0 | 0x838500 | 0x825290 |
| `CombatMagicCasterScript` | 0x07 | CheckStopCast | 0x81DFF0 | 0x781C80 | 0x8334E0 | 0x820270 |
| `CombatMagicCasterScript` | 0x0A | GetMagicTarget | 0x81E020 | 0x781CB0 | 0x833510 | 0x8202A0 |
| `CombatMagicCasterScript` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterScript` | 0x0C |  | 0x823080 | 0x786C30 | 0x838570 | 0x825300 |
| `CombatMagicCasterScript` | 0x0D | SetupAimController | 0x81E0B0 | 0x781D00 | 0x8335A0 | 0x820330 |
| `CombatMagicCasterReanimate` | 0x06 | CheckStartCast | 0x822490 | 0x7860F0 | 0x837980 | 0x824710 |
| `CombatMagicCasterReanimate` | 0x07 | CheckStopCast | 0x81DFF0 | 0x781C80 | 0x8334E0 | 0x820270 |
| `CombatMagicCasterReanimate` | 0x0A | GetMagicTarget | 0x8222C0 | 0x785F60 | 0x8377B0 | 0x824540 |
| `CombatMagicCasterReanimate` | 0x0B | NotifyStartCast | 0x81E090 | 0x781CE0 | 0x833580 | 0x820310 |
| `CombatMagicCasterReanimate` | 0x0D | SetupAimController | 0x822680 | 0x7862F0 | 0x837B70 | 0x824900 |

## Combat items: weapons, shield, torch

Slot 0x0F `CheckShouldEquip` is the yes / no, slot 0x0C `CalculateScore` the weight.
Base class vtable: AE 210293 0x18C8EC8, SE 264521 0x1681928, 1.7 0x1947468.

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | trust (1.6.1170) |
|---|---|---|---|---|---|
| `CombatInventoryItemMelee` | 210297 0x18C9028 | 264523 0x1681A88 | 0x19475C8 | 0x18CA3D8 | SHIPPED |
| `CombatInventoryItemRanged` | 210299 0x18C90D8 | 264525 0x1681B58 | 0x1947678 | 0x18CA488 | SHIPPED |
| `CombatInventoryItemShield` | 210301 0x18C9188 | 264527 0x1681C28 | 0x1947728 | 0x18CA538 | SHIPPED |
| `CombatInventoryItemTorch` | 210305 0x18C92E8 | 264531 0x1681DD0 | 0x1947888 | 0x18CA698 | SHIPPED |
| `CombatInventoryItemOneHandedBlock` | 210303 0x18C9238 | 264529 0x1681CF8 | 0x19477D8 | 0x18CA5E8 | SHIPPED |

| class | slot | job | 1.6.1170 | 1.5.97 | 1.7.104 | GOG |
|---|---|---|---|---|---|---|
| `CombatInventoryItemMelee` | 0x0C | CalculateScore | 0x8183E0 | 0x77E0A0 | 0x82D2C0 | 0x81A610 |
| `CombatInventoryItemMelee` | 0x0F | CheckShouldEquip | 0x817FC0 | 0x77DC90 | 0x82CEA0 | 0x81A1F0 |
| `CombatInventoryItemRanged` | 0x0C | CalculateScore | 0x8188B0 | 0x77E550 | 0x82D790 | 0x81AAE0 |
| `CombatInventoryItemRanged` | 0x0F | CheckShouldEquip | 0x817FC0 | 0x77DC90 | 0x82CEA0 | 0x81A1F0 |
| `CombatInventoryItemShield` | 0x0C | CalculateScore | 0x818DF0 | 0x77EAC0 | 0x82DCD0 | 0x81B020 |
| `CombatInventoryItemShield` | 0x0F | CheckShouldEquip | 0x817FC0 | 0x77DC90 | 0x82CEA0 | 0x81A1F0 |
| `CombatInventoryItemTorch` | 0x0C | CalculateScore | 0x819480 | 0x77F0E0 | 0x82E360 | 0x81B6B0 |
| `CombatInventoryItemTorch` | 0x0F | CheckShouldEquip | 0x819760 | 0x77F350 | 0x82E640 | 0x81B990 |
| `CombatInventoryItemOneHandedBlock` | 0x0F | CheckShouldEquip | 0x819300 | 0x77EF60 | 0x82E1E0 | 0x81B530 |

`CombatInventoryItemOneHandedBlock` slot 0x0C on AE: 0x819250.
On SE the Shield and Torch slots hold short argument-swapping thunks, and Melee calls a helper that AE has inline. A check that
compares the SE body with the AE body fails there although the slot is right.

## Combat items: magic

Class names are `CombatInventoryItemMagicT<CombatInventoryItem{Magic|Staff|Scroll|Potion|Shout}, CombatMagicCaster{kind}>`. The first word
of a name below is the source, the rest the kind. All magic kinds share ONE slot 0x0C: AE 0x819AA0, SE 0x77F6F0, 1.7 0x82E980, GOG 0x81BCD0.

### Spells

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | 0x0F on 1.6.1170 | 1.5.97 | 1.7.104 | GOG | trust (1.6.1170) |
|---|---|---|---|---|---|---|---|---|---|
| `MagicOffensive` | 211706 0x18D0FF0 | 265385 0x168E628 | 0x194F838 | 0x18D23C0 | 0x834270 | 0x796310 | 0x849760 | 0x8364F0 | SHIPPED |
| `MagicRestore` | 211612 0x18D0570 | 265375 0x168DEA8 | 0x194EDB8 | 0x18D1940 | 0x832650 | 0x7963E0 | 0x847B40 | 0x8348D0 | SHIPPED |
| `MagicWard` | 211658 0x18D0AB0 | 265380 0x168E268 | 0x194F2F8 | 0x18D1E80 | 0x8334D0 | 0x796550 | 0x8489C0 | 0x835750 | SHIPPED |
| `MagicSummon` | 211568 0x18D0010 | 265370 0x168DAE8 | 0x194E858 | 0x18D13E0 | 0x8318F0 | 0x7964B0 | 0x846DE0 | 0x833B70 | SHIPPED |
| `MagicStagger` | 211524 0x18CFAF0 | 265365 0x168D728 | 0x194E338 | 0x18D0EC0 | 0x830AD0 | 0x796480 | 0x845FC0 | 0x832D50 | SHIPPED |
| `MagicDisarm` | 211480 0x18CF590 | 265360 0x168D368 | 0x194DDD8 | 0x18D0960 | 0x82FE30 | 0x796220 | 0x845320 | 0x8320B0 | SHIPPED |
| `MagicCloak` | 211436 0x18CF070 | 265355 0x168CFA8 | 0x194D8B8 | 0x18D0440 | 0x82F040 | 0x7961D0 | 0x844530 | 0x8312C0 | SHIPPED |
| `MagicLight` | 211390 0x18CEB30 | 265350 0x168CBE8 | 0x194D378 | 0x18CFF00 | 0x82E200 | 0x7962C0 | 0x8436F0 | 0x830480 | SHIPPED |
| `MagicInvisibility` | 211346 0x18CE5D0 | 265345 0x168C828 | 0x194CE18 | 0x18CF9A0 | 0x82D5A0 | 0x796270 | 0x842A90 | 0x82F820 | SHIPPED |
| `MagicBoundItem` | 211302 0x18CE070 | 265340 0x168C468 | 0x194C890 | 0x18CF440 | 0x82C760 | 0x796180 | 0x841C50 | 0x82E9E0 | SHIPPED |
| `MagicTargetEffect` | 211204 0x18CD410 | 265330 0x168BCE8 | 0x194BC30 | 0x18CE7E0 | 0x82AA10 | 0x796500 | 0x83FF00 | 0x82CC90 | SHIPPED |
| `MagicParalyze` | 211092 0x18CC518 | 265320 0x168B568 | 0x194AD38 | 0x18CD8E8 | 0x828A70 | 0x796340 | 0x83DF60 | 0x82ACF0 | SHIPPED |
| `MagicScript` | 211050 0x18CBF80 | 265315 0x168B1A8 | 0x194A7A0 | 0x18CD350 | 0x827C30 | 0x796430 | 0x83D120 | 0x829EB0 | SHIPPED |
| `MagicReanimate` | 211148 0x18CCC78 | 265325 0x168B928 | 0x194B498 | 0x18CE048 | 0x829980 | 0x796390 | 0x83EE70 | 0x82BC00 | SHIPPED |
| `MagicArmor` | 211254 0x18CDA98 | 265335 0x168C0A8 | 0x194C2B8 | 0x18CEE68 | 0x82B9D0 | 0x796130 | 0x840EC0 | 0x82DC50 | SHIPPED |

### Staves

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | 0x0F on 1.6.1170 | 1.5.97 | 1.7.104 | GOG | trust (1.6.1170) |
|---|---|---|---|---|---|---|---|---|---|
| `StaffOffensive` | 211688 0x18D0DF0 | 265383 0x168E4A8 | 0x194F638 | 0x18D21C0 | 0x833D20 | 0x7974D0 | 0x849210 | 0x835FA0 | SHIPPED |
| `StaffRestore` | 211608 0x18D03F0 | 265373 0x168DD28 | 0x194EC38 | 0x18D17C0 | 0x832190 | 0x7975A0 | 0x847680 | 0x834410 | SHIPPED |
| `StaffWard` | 211642 0x18D08B0 | 265378 0x168E0E8 | 0x194F0F8 | 0x18D1C80 | 0x832F50 | 0x797710 | 0x848440 | 0x8351D0 | SHIPPED |
| `StaffSummon` | 211552 0x18CFE10 | 265368 0x168D968 | 0x194E658 | 0x18D11E0 | 0x831370 | 0x797670 | 0x846860 | 0x8335F0 | SHIPPED |
| `StaffStagger` | 211508 0x18CF8F0 | 265363 0x168D5A8 | 0x194E138 | 0x18D0CC0 | 0x830590 | 0x797640 | 0x845A80 | 0x832810 | SHIPPED |
| `StaffDisarm` | 211464 0x18CF390 | 265358 0x168D1E8 | 0x194DBD8 | 0x18D0760 | 0x82F8D0 | 0x7973E0 | 0x844DC0 | 0x831B50 | SHIPPED |
| `StaffCloak` | 211420 0x18CEE70 | 265353 0x168CE28 | 0x194D6B8 | 0x18D0240 | 0x82EAC0 | 0x797390 | 0x843FB0 | 0x830D40 | SHIPPED |
| `StaffLight` | 211380 0x18CE950 | 265348 0x168CA68 | 0x194D198 | 0x18CFD20 | 0x82DDC0 | 0x797480 | 0x8432B0 | 0x830040 | SHIPPED |
| `StaffInvisibility` | 211330 0x18CE390 | 265343 0x168C6A8 | 0x194CBB0 | 0x18CF760 | 0x82CF80 | 0x797430 | 0x842470 | 0x82F200 | SHIPPED |
| `StaffBoundItem` | 211284 0x18CDE50 | 265338 0x168C2E8 | 0x194C670 | 0x18CF220 | 0x82C1B0 | 0x797340 | 0x8416A0 | 0x82E430 | SHIPPED |
| `StaffTargetEffect` | 211182 0x18CD100 | 265328 0x168BB68 | 0x194B920 | 0x18CE4D0 | 0x82A390 | 0x7976C0 | 0x83F880 | 0x82C610 | SHIPPED |
| `StaffParalyze` | 211076 0x18CC2A0 | 265318 0x168B3E8 | 0x194AAC0 | 0x18CD670 | 0x828480 | 0x797500 | 0x83D970 | 0x82A700 | SHIPPED |
| `StaffScript` | 211034 0x18CBD80 | 265313 0x168B028 | 0x194A5A0 | 0x18CD150 | 0x827690 | 0x7975F0 | 0x83CB80 | 0x829910 | SHIPPED |
| `StaffReanimate` | 211128 0x18CC948 | 265323 0x168B7A8 | 0x194B168 | 0x18CDD18 | 0x829410 | 0x797550 | 0x83E900 | 0x82B690 | SHIPPED |
| `StaffArmor` | 211234 0x18CD800 | 265333 0x168BF28 | 0x194C020 | 0x18CEBD0 | 0x82B3B0 | 0x7972F0 | 0x8408A0 | 0x82D630 | SHIPPED |

### Potions

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | 0x0F on 1.6.1170 | 1.5.97 | 1.7.104 | GOG | trust (1.6.1170) |
|---|---|---|---|---|---|---|---|---|---|
| `PotionInvisibility` | 211322 0x18CE290 | 265342 0x168C5E8 | 0x194CAB0 | 0x18CF660 | 0x82CD10 | 0x7966E0 | 0x842200 | 0x82EF90 | SHIPPED |
| `PotionBoundItem` | 211278 0x18CDD70 | 265337 0x168C228 | 0x194C590 | 0x18CF140 | 0x82BF00 | 0x7965F0 | 0x8413F0 | 0x82E180 | SHIPPED |
| `PotionScript` | 211028 0x18CBCA0 | 265312 0x168AF68 | 0x194A4C0 | 0x18CD070 | 0x827400 | 0x7968A0 | 0x83C8F0 | 0x829680 | SHIPPED |
| `PotionParalyze` | 211068 0x18CC1A0 | 265317 0x168B328 | 0x194A9C0 | 0x18CD570 | 0x8281E0 | 0x7967B0 | 0x83D6D0 | 0x82A460 | SHIPPED |
| `PotionReanimate` | 211116 0x18CC7D0 | 265322 0x168B6E8 | 0x194AFF0 | 0x18CDBA0 | 0x829100 | 0x796800 | 0x83E5F0 | 0x82B380 | SHIPPED |
| `PotionTargetEffect` | 211168 0x18CCF68 | 265327 0x168BAA8 | 0x194B788 | 0x18CE338 | 0x82A000 | 0x796970 | 0x83F4F0 | 0x82C280 | SHIPPED |
| `PotionArmor` | 211224 0x18CD700 | 265332 0x168BE68 | 0x194BF20 | 0x18CEAD0 | 0x82B0A0 | 0x7965A0 | 0x840590 | 0x82D320 | SHIPPED |
| `PotionLight` | 211364 0x18CE7F0 | 265347 0x168C9A8 | 0x194D038 | 0x18CFBC0 | 0x82DB30 | 0x796730 | 0x843020 | 0x82FDB0 | SHIPPED |
| `PotionCloak` | 211410 0x18CED50 | 265352 0x168CD68 | 0x194D598 | 0x18D0120 | 0x82E820 | 0x796640 | 0x843D10 | 0x830AA0 | SHIPPED |
| `PotionDisarm` | 211452 0x18CF270 | 265357 0x168D128 | 0x194DAB8 | 0x18D0640 | 0x82F5D0 | 0x796690 | 0x844AC0 | 0x831850 | SHIPPED |
| `PotionStagger` | 211500 0x18CF7F0 | 265362 0x168D4E8 | 0x194E038 | 0x18D0BC0 | 0x8302D0 | 0x7968F0 | 0x8457C0 | 0x832550 | SHIPPED |
| `PotionSummon` | 211544 0x18CFD10 | 265367 0x168D8A8 | 0x194E558 | 0x18D10E0 | 0x831060 | 0x796920 | 0x846550 | 0x8332E0 | SHIPPED |
| `PotionRestore` | 211590 0x18D0250 | 265372 0x168DC68 | 0x194EA98 | 0x18D1620 | 0x831EF0 | 0x796850 | 0x8473E0 | 0x834170 | SHIPPED |
| `PotionWard` | 211632 0x18D0790 | 265377 0x168E028 | 0x194EFD8 | 0x18D1B60 | 0x832CB0 | 0x7969C0 | 0x8481A0 | 0x834F30 | SHIPPED |
| `PotionOffensive` | 211678 0x18D0CD0 | 265382 0x168E3E8 | 0x194F518 | 0x18D20A0 | 0x833AE0 | 0x796780 | 0x848FD0 | 0x835D60 | SHIPPED |

### Scrolls and shouts

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | 0x0F on 1.6.1170 | 1.5.97 | 1.7.104 | GOG | trust (1.6.1170) |
|---|---|---|---|---|---|---|---|---|---|
| `ScrollInvisibility` | 211310 0x18CE170 | 265341 0x168C528 | 0x194C990 | 0x18CF540 | 0x82CA00 | 0x796B50 | 0x841EF0 | 0x82EC80 | SHIPPED |
| `ScrollBoundItem` | 211274 0x18CDCB0 | 265336 0x168C168 | 0x194C4D0 | 0x18CF080 | 0x82BCB0 | 0x796A60 | 0x8411A0 | 0x82DF30 | SHIPPED |
| `ShoutInvisibility` | 211338 0x18CE4D0 | 265344 0x168C768 | 0x194CD18 | 0x18CF8A0 | 0x82D290 | 0x796FC0 | 0x842780 | 0x82F510 | SHIPPED |
| `ShoutBoundItem` | 211294 0x18CDF70 | 265339 0x168C3A8 | 0x194C790 | 0x18CF340 | 0x82C450 | 0x796ED0 | 0x841940 | 0x82E6D0 | SHIPPED |

## RTTI type descriptors

An `RTTI_` id points at the type descriptor in .data, NOT at the vtable. Mixing the two up is an easy mistake.

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | trust (1.6.1170) |
|---|---|---|---|---|---|
| `RTTI.MagicCaster` | 393096 0x2044D78 | 513999 0x1E1DB58 | 0x20E8608 | 0x2045D38 | READ |
| `RTTI.CombatInventoryItem` | 395440 0x207ECC8 | 687590 0x1E55718 | 0x21233A8 | 0x207FBC8 | READ |
| `RTTI.CombatMagicCaster` | 395744 0x208C578 | 687618 0x1E56228 | 0x2132BE8 | 0x208D658 | READ |
| `RTTI.Character` | 394334 0x2060420 | 514043 0x1E39330 | 0x2103D50 | 0x2061320 | READ |
| `RTTI.CombatAimController` | 395363 0x207D000 | 687513 0x1E53A48 | 0x2121300 | 0x207DF00 | READ |
| `RTTI.CombatBehaviorTreeNode` | 394204 0x205E120 | 686393 0x1E37020 | 0x2101980 | 0x205F0E0 | READ |
