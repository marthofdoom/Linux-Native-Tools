# Crafting stations, menus and HUD messages from native code

Replace a crafting menu with your own, know which station is in use, show message boxes and the skill-up banner. Skyrim 1.6.1170, PROVEN unless a line says otherwise.
Drawing your own menu: [imgui-overlay-and-input.md](imgui-overlay-and-input.md). Vendors: [inventory-containers-and-vendors.md](inventory-containers-and-vendors.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Which station is it? Ask the furniture, not the menu

All stations open the one menu "Crafting Menu". An "EnchantConstructMenu" does not exist.

- Native: `player->GetOccupiedFurniture()`, base form `TESFurniture`, `workBenchData.benchType` (`BenchType::kEnchanting` = 3).
- Papyrus: `GetFurnitureReference()` and its keywords. Forge, sharpening wheel and armor table have `Crafting...` keywords. **`CraftingAlchemy` and `CraftingEnchanting` do not
  exist in Skyrim.esm**; use `isAlchemy` and `isEnchanting`.

Crafting XP must be credited by the bench for the same reason.

## Replace a station's menu with your own

1. A `MenuOpenCloseEvent` sink catches "Crafting Menu" opening.
2. Close it through the engine: `RE::UIMessageQueue::GetSingleton()->AddMessage(menuName, RE::UI_MESSAGE_TYPE::kHide, nullptr)`.
3. **At an alchemy table, also take the player out of the furniture:** `player->NotifyAnimationGraph("IdleForceDefaultState")`, when your menu opens and again when it closes.
4. Leave a way to the vanilla menu: a button that leaves the bench and calls `ActivateRef` on the same furniture.

| Trap | Detail |
|---|---|
| The alchemy table opens its menu again about every 5 s while the player sits | vanilla frames flash through your menu. The enchanting table does NOT do this, so a test there proves nothing for alchemy. Test each kind of station |
| Hiding the menu fires its normal CLOSE event | code of the kind "the station closed, so close mine" closes the menu you just opened |
| Quests check "the player used the enchanter" | they listen to OnSit / OnGetUp on benches with `isEnchanting`. Point 4 keeps them alive |
| Quest items | skip inventory entries with `kAliasInstanceArray`; a quest alias holds them |

## Native message box with buttons

```cpp
auto* factory = RE::MessageDataFactoryManager::GetSingleton()
    ->GetCreator<RE::MessageBoxData>(RE::InterfaceStrings::GetSingleton()->messageBoxData);
auto* box = factory->Create();
box->unk4C = 4;  box->unk38 = 10;            // needed; taken from working mods
box->bodyText = "Which one?";
box->buttonText.push_back("First");          // up to about 10 buttons; use pages above 8
box->callback = RE::BSTSmartPointer<RE::IMessageBoxCallback>{ new MyCallback };
box->QueueMessage();
// in MyCallback::Run(Message m): button index = static_cast<int32_t>(m) - 4
```

The `- 4` is what everybody misses.

## Show the vanilla skill-up banner (text, chime and bar)

On the UI thread (`AddUITask`), in the movie of `HUDMenu`, take `_root.HUDMovieBaseInstance.QuestUpdateBaseInstance` and invoke `ShowNotification` with 8 arguments:

| # | Argument | Value for a skill-up |
|---|---|---|
| 1 | text | your text |
| 2 | status | "" |
| 3 | sound editor id | "UISkillIncreaseSD" |
| 4 | objective count | 0 |
| 5 | type | 1 |
| 6 | level | the new level |
| 7, 8 | start and end of the bar | 0 to 1. **Clamp them: NaN hangs the Flash movie** |

The messages of the Custom Skills Framework send text only, which is why they are silent.

Simple text: `RE::DebugNotification` (main thread). Sounds: [sound-engine.md](sound-engine.md).
