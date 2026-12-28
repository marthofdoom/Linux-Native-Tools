# Settings pages with SKSE Menu Framework

How a native plugin adds a page to the framework's menu, and its traps. Framework 3.14.0 (ImGui 1.90.8), API header from the repository QTR-Modding/SKSE-Menu-Framework-3-API. From its sources (READ); used this way in a released plugin.
An overlay of your own: [imgui-overlay-and-input.md](imgui-overlay-and-input.md). Papyrus-free INI menus: [mcm-helper-config.md](mcm-helper-config.md).

Trust words: **PROVEN** = seen running. **SHIPPED** = in a published mod release used by thousands of players. **READ** = from disassembly, source or a record dump. **CLAIMED** = only stated.

## Add a page

1. Include the one header. You do not link ImGui yourself.
2. In `SKSEPluginLoad`: `SKSEMenuFramework::SetSection("My Mod")`, then `AddSectionItem("Settings", fn)` with `void __stdcall fn()`.
3. Draw in `fn` with the widgets in namespace **`ImGuiMCP`** (the project's usage page still says `ImGui`).

## Traps

- **If the framework is not loaded at the first call, it never works in that session.** Every wrapper keeps the first function pointer it gets, also a null one. Log `GetMenuFrameworkVersion()` right after you register.
- `fn` runs inside the game's UI drawing, in every frame. Read only copies you prepared: no disk, no network, no forms.
- It stores no settings and gives your pages no hotkey. Write your own INI on the close event. There is no on-screen keyboard for text fields.
- The version in MO2's `meta.ini` can be out of date. Read it from the DLL.

## Licenses

API header LGPL-2.1 (may be included); framework source GPL-3.0; the compiled DLL all rights reserved. **Name it as a requirement, never bundle it.** It also needs ImGui Icons (Nexus 114790).
