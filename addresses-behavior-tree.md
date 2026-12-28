# Combat behavior tree nodes: vtable addresses on four builds

A lookup table for the 95 acting nodes of Skyrim's combat AI. How the nodes run, and how to block one without crashing the game:
[combat-behavior-tree.md](combat-behavior-tree.md).
How to read rows and the trust words: [addresses-by-version.md](addresses-by-version.md#how-to-read-a-row).

- Every name is a class `CombatBehaviorTreeNodeObject<Name>`. The RTTI name is `.?AV?$CombatBehaviorTreeNodeObject@V<Name>@@@@`.
- Trust is for 1.6.1170; 1.5.97 is READ unless marked PROVEN. SHIPPED: Harbinger v0.20.5 hooks slots 0x02 and 0x03 of all 95 vtables. This says the
  vtables are right. It does not say that every node runs often.
- 1.7.104 and GOG are READ.
- Slots are the same for all: 0x02 act, 0x03 pop, 0x04 update, 0x05 interrupted.
- CommonLibSSE-NG has ids for these vtables but no C++ classes.
- Base class `CombatBehaviorTreeNode`: AE 212199 0x18D9138, SE 265775 0x1692510, 1.7 0x1957700.

## 70 nodes without parameters

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | trust (1.6.1170) |
|---|---|---|---|---|---|
| `CombatBehaviorAdvance` | 212694 0x18DC6C0 | 266096 0x16960B0 | 0x195AC88 | 0x18DDA70 | SHIPPED |
| `CombatBehaviorAttack` | 213789 0x18E4048 | 266747 0x169E5A0 | 0x1962610 | 0x18E53F8 | SHIPPED |
| `CombatBehaviorAttackFromCover` | 214395 0x18E8C80 | 267194 0x16A37A8 | 0x1967270 | 0x18EA030 | SHIPPED |
| `CombatBehaviorAttackLow` | 213640 0x18E2DA8 | 266654 0x169D210 | 0x1961370 | 0x18E4158 | SHIPPED |
| `CombatBehaviorBackoff` | 212785 0x18DCB90 | 266103 0x1696580 | 0x195B158 | 0x18DDF40 | SHIPPED |
| `CombatBehaviorBash` | 212595 0x18DB618 | 265986 0x1694DD8 | 0x1959BE0 | 0x18DC9C8 | SHIPPED |
| `CombatBehaviorBlock` | 212608 0x18DB6C8 | 265987 0x1694E88 | 0x1959C90 | 0x18DCA78 | SHIPPED |
| `CombatBehaviorBlockAttack` | 212582 0x18DB568 | 265985 0x1694D28 | 0x1959B30 | 0x18DC918 | SHIPPED |
| `CombatBehaviorCastConcentrationSpell` | 213735 0x18E3868 | 266707 0x169DD98 | 0x1961E30 | 0x18E4C18 | SHIPPED |
| `CombatBehaviorCastImmediateSpell` | 213720 0x18E3760 | 266705 0x169DC90 | 0x1961D28 | 0x18E4B10 | SHIPPED |
| `CombatBehaviorCastShout` | 214280 0x18E7E60 | 267116 0x16A28E0 | 0x1966450 | 0x18E9210 | SHIPPED |
| `CombatBehaviorChase` | 213109 0x18DF408 | 266336 0x16991F0 | 0x195D9D0 | 0x18E07B8 | SHIPPED |
| `CombatBehaviorCheckUnreachableTarget` | 213917 0x18E5410 | 266866 0x169F9C8 | 0x19639D8 | 0x18E67C0 | SHIPPED |
| `CombatBehaviorChildSelector_ConditionalChildSelector_` | 212668 0x18DC560 | 266094 0x1695F50 | 0x195AB28 | 0x18DD910 | SHIPPED |
| `CombatBehaviorChildSelector_RandomValueChildSelector_` | 212746 0x18DC980 | 266100 0x1696370 | 0x195AF48 | 0x18DDD30 | SHIPPED |
| `CombatBehaviorChildSelector_ValueChildSelector_` | 212424 0x18DA640 | 265919 0x1693DB0 | 0x1958C08 | 0x18DB9F0 | SHIPPED |
| `CombatBehaviorCircle` | 212772 0x18DCAE0 | 266102 0x16964D0 | 0x195B0A8 | 0x18DDE90 | SHIPPED |
| `CombatBehaviorCircleDistant` | 212720 0x18DC820 | 266098 0x1696210 | 0x195ADE8 | 0x18DDBD0 | SHIPPED |
| `CombatBehaviorDiveBomb` | 213551 0x18E25B8 | 266624 0x169C930 | 0x1960B80 | 0x18E3968 | SHIPPED |
| `CombatBehaviorDodgeThreat` | 212546 0x18DAFD0 | 265954 0x16947B8 | 0x1959598 | 0x18DC380 | SHIPPED |
| `CombatBehaviorDrinkPotion` | 214430 0x18E8F80 | 267213 0x16A3B40 | 0x1967570 | 0x18EA330 | SHIPPED |
| `CombatBehaviorDynamicConditionalNode` | 212411 0x18DA590 | 265918 0x1693D00 | 0x1958B58 | 0x18DB940 | SHIPPED |
| `CombatBehaviorEquipObject` | 212437 0x18DA6F0 | 265920 0x1693E60 | 0x1958CB8 | 0x18DBAA0 | SHIPPED |
| `CombatBehaviorEquipRangedWeapon` | 212450 0x18DA7A0 | 265921 0x1693F10 | 0x1958D68 | 0x18DBB50 | SHIPPED |
| `CombatBehaviorEquipShout` | 212478 0x18DA958 | 265924 0x16940C8 | 0x1958F20 | 0x18DBD08 | SHIPPED |
| `CombatBehaviorEquipSpell` | 212463 0x18DA850 | 265922 0x1693FC0 | 0x1958E18 | 0x18DBC00 | SHIPPED |
| `CombatBehaviorExitWater` | 213943 0x18E5570 | 266868 0x169FB28 | 0x1963B38 | 0x18E6920 | SHIPPED |
| `CombatBehaviorFallback` | 212759 0x18DCA30 | 266101 0x1696420 | 0x195AFF8 | 0x18DDDE0 | SHIPPED |
| `CombatBehaviorFallbackSelector_NextChildSelector_` | 205291 0x1873240 | 256698 0x162FBD0 | 0x18ED320 | 0x1874510 | SHIPPED |
| `CombatBehaviorFallbackSelector_WeightedRandomChildSelector_` | 213512 0x18E23A8 | 266621 0x169C720 | 0x1960970 | 0x18E3758 | SHIPPED |
| `CombatBehaviorFallbackToRanged` | 212681 0x18DC610 | 266095 0x1696000 | 0x195ABD8 | 0x18DD9C0 | SHIPPED |
| `CombatBehaviorFindAllyAttackLocation` | 212925 0x18DDDB0 | 266196 0x16978C0 | 0x195C378 | 0x18DF160 | SHIPPED |
| `CombatBehaviorFindAttackLocation` | 212912 0x18DDD00 | 266195 0x1697810 | 0x195C2C8 | 0x18DF0B0 | SHIPPED |
| `CombatBehaviorFindCover` | 214365 0x18E8A70 | 267190 0x16A3598 | 0x1967060 | 0x18E9E20 | SHIPPED |
| `CombatBehaviorFindLateralAttackLocation` | 212899 0x18DDC50 | 266194 0x1697760 | 0x195C218 | 0x18DF000 | SHIPPED |
| `CombatBehaviorFindWeapon` | 212262 0x18D99D0 | 265838 0x1692F60 | 0x1957F98 | 0x18DAD80 | SHIPPED |
| `CombatBehaviorFlank` | 213096 0x18DF358 | 266335 0x1699140 | 0x195D920 | 0x18E0708 | SHIPPED |
| `CombatBehaviorFlankDistant` | 213122 0x18DF4B8 | 266337 0x16992A0 | 0x195DA80 | 0x18E0868 | SHIPPED |
| `CombatBehaviorFlee` | 213321 0x18E0EA0 | 266497 0x169AEB8 | 0x195F468 | 0x18E2250 | SHIPPED |
| `CombatBehaviorFleeThroughDoor` | 213295 0x18E0D40 | 266495 0x169AD58 | 0x195F308 | 0x18E20F0 | SHIPPED |
| `CombatBehaviorFleeToAlly` | 213282 0x18E0C90 | 266494 0x169ACA8 | 0x195F258 | 0x18E2040 | SHIPPED |
| `CombatBehaviorFleeToCover` | 213308 0x18E0DF0 | 266496 0x169AE08 | 0x195F3B8 | 0x18E21A0 | SHIPPED |
| `CombatBehaviorFlyingAttack` | 213577 0x18E2718 | 266626 0x169CA90 | 0x1960CE0 | 0x18E3AC8 | SHIPPED |
| `CombatBehaviorForceFail` | 214228 0x18E7928 | 267085 0x16A22A0 | 0x1965F18 | 0x18E8CD8 | SHIPPED |
| `CombatBehaviorForceSuccess` | 213405 0x18E13C8 | 266506 0x169B3E0 | 0x195F990 | 0x18E2778 | SHIPPED |
| `CombatBehaviorGroundAttack` | 213525 0x18E2458 | 266622 0x169C7D0 | 0x1960A20 | 0x18E3808 | SHIPPED |
| `CombatBehaviorHide` | 213364 0x18E1160 | 266502 0x169B178 | 0x195F728 | 0x18E2510 | SHIPPED |
| `CombatBehaviorHover` | 213538 0x18E2508 | 266623 0x169C880 | 0x1960AD0 | 0x18E38B8 | SHIPPED |
| `CombatBehaviorLand` | 213609 0x18E2980 | 266631 0x169CCF8 | 0x1960F48 | 0x18E3D30 | SHIPPED |
| `CombatBehaviorMaintainOptimalRange` | 214013 0x18E5E58 | 266933 0x16A0630 | 0x1964420 | 0x18E7208 | SHIPPED |
| `CombatBehaviorOrbit` | 213499 0x18E22F8 | 266620 0x169C670 | 0x19608C0 | 0x18E36A8 | SHIPPED |
| `CombatBehaviorOrbitDistant` | 213486 0x18E2248 | 266619 0x169C5C0 | 0x1960810 | 0x18E35F8 | SHIPPED |
| `CombatBehaviorParallel` | 212197 0x18D9068 | 265772 0x1692468 | 0x1957630 | 0x18DA418 | SHIPPED |
| `CombatBehaviorPause` | 212491 0x18DAA08 | 265925 0x1694178 | 0x1958FD0 | 0x18DBDB8 | SHIPPED |
| `CombatBehaviorPerchAttack` | 213564 0x18E2668 | 266625 0x169C9E0 | 0x1960C30 | 0x18E3A18 | SHIPPED |
| `CombatBehaviorPrepareDualCast` | 213705 0x18E3658 | 266703 0x169DB88 | 0x1961C20 | 0x18E4A08 | SHIPPED |
| `CombatBehaviorPursueTarget` | 213653 0x18E2E58 | 266655 0x169D2C0 | 0x1961420 | 0x18E4208 | SHIPPED |
| `CombatBehaviorRangedAttack` | 205304 0x18732F0 | 256699 0x162FC80 | 0x18ED3D0 | 0x18745C0 | SHIPPED |
| `CombatBehaviorRepeat` | 205278 0x1873190 | 256697 0x162FB20 | 0x18ED270 | 0x1874460 | SHIPPED |
| `CombatBehaviorReposition` | 212733 0x18DC8D0 | 266099 0x16962C0 | 0x195AE98 | 0x18DDC80 | SHIPPED |
| `CombatBehaviorReturnToCombatArea` | 213930 0x18E54C0 | 266867 0x169FA78 | 0x1963A88 | 0x18E6870 | SHIPPED |
| `CombatBehaviorSearchInvestigateDoor` | 214241 0x18E79D8 | 267086 0x16A2350 | 0x1965FC8 | 0x18E8D88 | SHIPPED |
| `CombatBehaviorSequence` | 212249 0x18D9920 | 265837 0x1692EB0 | 0x1957EE8 | 0x18DACD0 | SHIPPED |
| `CombatBehaviorSpecialAttack` | 213776 0x18E3F98 | 266746 0x169E4F0 | 0x1962560 | 0x18E5348 | SHIPPED |
| `CombatBehaviorStalk` | 213083 0x18DF2A8 | 266334 0x1699090 | 0x195D870 | 0x18E0658 | SHIPPED |
| `CombatBehaviorStrafe` | 214026 0x18E5F08 | 266934 0x16A06E0 | 0x19644D0 | 0x18E72B8 | SHIPPED |
| `CombatBehaviorSurround` | 212707 0x18DC770 | 266097 0x1696160 | 0x195AD38 | 0x18DDB20 | SHIPPED |
| `CombatBehaviorTakeoff` | 213460 0x18E20E8 | 266617 0x169C460 | 0x19606B0 | 0x18E3498 | SHIPPED |
| `CombatBehaviorTrackTarget` | 213338 0x18E1000 | 266500 0x169B018 | 0x195F5C8 | 0x18E23B0 | SHIPPED |
| `CombatBehaviorWaitBehindCover` | 214382 0x18E8BD0 | 267193 0x16A36F8 | 0x19671C0 | 0x18E9F80 | SHIPPED |

## 4 search nodes

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | trust (1.6.1170) |
|---|---|---|---|---|---|
| `CombatBehaviorSearch` | 214189 0x18E7718 | 267082 0x16A2090 | 0x1965D08 | 0x18E8AC8 | SHIPPED |
| `CombatBehaviorSearchCenter` | 214215 0x18E7878 | 267084 0x16A21F0 | 0x1965E68 | 0x18E8C28 | SHIPPED |
| `CombatBehaviorSearchLocation` | 214176 0x18E7668 | 267081 0x16A1FE0 | 0x1965C58 | 0x18E8A18 | SHIPPED |
| `CombatBehaviorSearchWander` | 214202 0x18E77C8 | 267083 0x16A2140 | 0x1965DB8 | 0x18E8B78 | SHIPPED |

## 21 nodes with parameters

These are `CombatBehaviorTreeNodeObject1`, `2` or `3`; a type in `<>` is a parameter.

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | trust (1.6.1170) |
|---|---|---|---|---|---|
| `CombatBehaviorIdle<float>` | 205318 0x18733B0 | 256701 0x162FD40 | 0x18ED490 | 0x1874680 | SHIPPED |
| `CombatBehaviorRepeat<float>` | 212223 0x18D97C0 | 265835 0x1692D50 | 0x1957D88 | 0x18DAB70 | SHIPPED |
| `CombatBehaviorAcquireResource<3>` | 212275 0x18D9A80 | 265839 0x1693010 | 0x1958048 | 0x18DAE30 | SHIPPED |
| `CombatBehaviorDisableAim` | 212288 0x18D9B30 | 265840 0x16930C0 | 0x19580F8 | 0x18DAEE0 | SHIPPED |
| `CombatBehaviorFollowPath<AcquireWeapon>` | 212301 0x18D9BE0 | 265841 0x1693170 | 0x19581A8 | 0x18DAF90 | SHIPPED |
| `CombatBehaviorAcquireItem<AcquireWeapon>` | 212314 0x18D9C90 | 265842 0x1693220 | 0x1958258 | 0x18DB040 | SHIPPED |
| `CombatBehaviorAcquireResource<2>` | 212372 0x18DA380 | 265915 0x1693AF0 | 0x1958948 | 0x18DB730 | SHIPPED |
| `CombatBehaviorSpawnParallel` | 212385 0x18DA430 | 265916 0x1693BA0 | 0x19589F8 | 0x18DB7E0 | SHIPPED |
| `CombatBehaviorSetBlackboardData` | 212938 0x18DDE60 | 266197 0x1697970 | 0x195C428 | 0x18DF210 | SHIPPED |
| `CombatBehaviorWatchTarget<float>` | 213135 0x18DF568 | 266338 0x1699350 | 0x195DB30 | 0x18E0918 | SHIPPED |
| `CombatBehaviorFlee<float>` | 213323 0x18E0EF8 | 266498 0x169AF10 | 0x195F4C0 | 0x18E22A8 | SHIPPED |
| `CombatBehaviorFaceAngle<float,bool>` | 213351 0x18E10B0 | 266501 0x169B0C8 | 0x195F678 | 0x18E2460 | SHIPPED |
| `CombatBehaviorEnableBlackboardFlag` | 213392 0x18E1318 | 266505 0x169B330 | 0x195F8E0 | 0x18E26C8 | SHIPPED |
| `CombatBehaviorDynamicSelector<Conditional,float>` | 213473 0x18E2198 | 266618 0x169C510 | 0x1960760 | 0x18E3548 | SHIPPED |
| `CombatBehaviorRepeat<FLAGS>` | 213579 0x18E2770 | 266627 0x169CAE8 | 0x1960D38 | 0x18E3B20 | SHIPPED |
| `CombatBehaviorLand<float>` | 213594 0x18E2878 | 266629 0x169CBF0 | 0x1960E40 | 0x18E3C28 | SHIPPED |
| `CombatBehaviorLandNearby<float>` | 213607 0x18E2928 | 266630 0x169CCA0 | 0x1960EF0 | 0x18E3CD8 | SHIPPED |
| `CombatBehaviorCastImmediateSpell<bool>` | 213718 0x18E3708 | 266704 0x169DC38 | 0x1961CD0 | 0x18E4AB8 | SHIPPED |
| `CombatBehaviorCastConcentrationSpell<bool>` | 213733 0x18E3810 | 266706 0x169DD40 | 0x1961DD8 | 0x18E4BC0 | SHIPPED |
| `CombatBehaviorIdle<GameSetting>` | 214161 0x18E7560 | 267079 0x16A1ED8 | 0x1965B50 | 0x18E8910 | SHIPPED |
| `CombatBehaviorRepeat<float,FLAGS>` | 214367 0x18E8AC8 | 267191 0x16A35F0 | 0x19670B8 | 0x18E9E78 | SHIPPED |

## Context nodes and movement links

Context nodes create the melee, block or magic context. Link nodes answer "do I want to run" in slot 0x0A.

| class | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | trust (1.6.1170) |
|---|---|---|---|---|---|
| `CreateContextNode, Melee` | 213763 0x18E3EE8 | 266745 0x169E440 | 0x19624B0 | 0x18E5298 | READ |
| `CreateContextNode, Block` | 212569 0x18DB4B8 | 265984 0x1694C78 | 0x1959A80 | 0x18DC868 | READ |
| `link node, EssentialDown` | 213963 0x18E5740 | 266897 0x169FEF0 | 0x1963D08 | 0x18E6AF0 | READ |
| `link node, Flee` | 213967 0x18E5800 | 266899 0x169FFB0 | 0x1963DC8 | 0x18E6BB0 | READ |
| `link node, Hide` | 213655 0x18E2EB0 | 266656 0x169D318 | 0x1961478 | 0x18E4260 | READ |
| `link node, Return` | 213969 0x18E5860 | 266900 0x16A0010 | 0x1963E28 | 0x18E6C10 | READ |
| `link node, Flight` | 213965 0x18E57A0 | 266898 0x169FF50 | 0x1963D68 | 0x18E6B50 | READ |
| `link node, ExitWater` | 213971 0x18E58C0 | 266901 0x16A0070 | 0x1963E88 | 0x18E6C70 | READ |
| `link node, base class` | 212176 0x18D8EB8 | 265758 0x1692240 | 0x1957480 | 0x18DA268 | READ |

| class | slot | job | 1.6.1170 | 1.5.97 | 1.7.104 | GOG |
|---|---|---|---|---|---|---|
| `CreateContextNode, Melee` | 0x02 | act | 0x8A5100 | 0x80E900 | 0x8BA5D0 | 0x8A7330 |
| `CreateContextNode, Block` | 0x02 | act | 0x86C3B0 | 0x7D52B0 | 0x8815F0 | 0x86E5E0 |
| `link node, EssentialDown` | 0x0A | wants to run | 0x8AE6E0 | 0x817BF0 | 0x8C3C50 | 0x8B0910 |
| `link node, Flee` | 0x0A | wants to run | 0x8AE670 | 0x817B70 | 0x8C3BE0 | 0x8B08A0 |
| `link node, Hide` | 0x0A | wants to run | 0x89E8F0 | 0x807FD0 | 0x8B3D90 | 0x8A0B20 |
| `link node, Return` | 0x0A | wants to run | 0x8AE710 | 0x817C20 | 0x8C3C80 | 0x8B0940 |

| node | 1.6.1170 id, RVA | 1.5.97 id, RVA | 1.7.104 RVA | GOG RVA | trust (1.6.1170) |
|---|---|---|---|---|---|
| magic context, `CombatBehaviorTreeCreateContextNode1<CombatBehaviorContextMagic>` | 213692 0x18E35A8 | 266702 0x169DAD8 | 0x1961B70 | 0x18E4958 | READ |
| its base class | 213681 0x18E3550 | 550933 0x169DA80 | 0x1961B18 | 0x18E4900 | READ |

## Check again after a game update

Search the RTTI names above in the new exe with [tools/steamstub-rtti](tools/steamstub-rtti/README.md). All 95 names exist on all four builds.
