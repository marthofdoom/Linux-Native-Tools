# In-process ImGui overlay + input (native UI beyond the message box)

Draw a full ImGui UI inside the game's own DX11 present: no external overlay, no UI framework, for menus richer than the native message box
([instance-data-and-events.md](instance-data-and-events.md)). Reference code: `native/Board.cpp` in github.com/marthofdoom/MFO.

**Trust:** what is described here is in the released MFO. PROVEN in game on 1.6.1170; 1.5.97 is READ (the released MFO carries its addresses); READ for 1.7.104 and 1.6.1179 (GOG). Points with
another word say so.

## Symptoms

| You see | Go to |
|---|---|
| controls lock, but no window and no cursor | [1](#1-draw-hook-present-on-the-swapchains-vtable): you hooked or lost the wrong swapchain, and the input lock is not tied to "ready" |
| the window is off center | [3](#3-iodisplaysize-lies-under-protonupscalers-linux-specific) |
| one click fires twice | [4](#4-action-rows-must-fire-single-shot-via-isitemactivated) |
| B on the gamepad closes two levels, or stops working | [6](#6-gamepad) |
| the cursor jumps between two places, clicks miss | [2](#2-the-window-text-and-mouse) |
| a cursor lies over the whole game | [2](#2-the-window-text-and-mouse) |
| non-English letters come out wrong or not at all | [2](#2-the-window-text-and-mouse) |
| crash at a small odd address right after another mod touched the window | [2](#2-the-window-text-and-mouse): the old WndProc was called directly |
| a game menu opens while yours is open | [5](#5-blocking-game-input-only-emptying-the-event-array-is-complete) |
| `SkyrimSE.exe+0xCD509D` minutes after a menu | [5](#5-blocking-game-input-only-emptying-the-event-array-is-complete), last point |

---

## 1. Draw: hook Present on the swapchain's vtable

Works for any D3D11 game and needs no game address: slots 8 (`Present`) and 13 (`ResizeBuffers`) of `IDXGISwapChain` are fixed by the COM ABI.

1. At kDataLoaded take the object from `RE::BSGraphics::Renderer::GetSingleton()->data.renderWindows[0].swapChain`. Poll through `AddTask` with a retry limit
   until it is not null.
2. `VirtualProtect`, then swap both slots.
3. Initialize ImGui lazily in the first Present of THAT swapchain. **The vtable is shared by every swapchain of the class** (overlays, frame generation, upscaler
   proxies): compare `a_this` with the captured pointer and pass everything else straight through, in ResizeBuffers too. Otherwise a foreign swapchain steals your
   init, window handle or render target (READ from the code after a user's report).
4. You draw BEFORE the real Present, so bind your own render target view of buffer 0 (`OMSetRenderTargets`). Release it before ResizeBuffers, create it again after,
   and log a failed creation.
5. If the game later presents another swapchain, say so in the log and switch the overlay off.

**An open menu whose input lock works while nothing is drawn is the worst failure: tie the input lock to "ready".**

**Threading:** Present runs on the render thread. Read a **mutex-guarded snapshot** only; hand every change of the engine to
`GetTaskInterface()->AddTask` (and see the worker-thread caveat in [skse-plugin-basics.md](skse-plugin-basics.md)).
`io.IniFilename = nullptr`: never write `imgui.ini` into the game folder.

vcpkg: `imgui` with features `dx11-binding`, `win32-binding`; link `imgui::imgui d3d11`. With the [CommonLib fork](commonlib-mit-fork.md) the renderer pointers are `REX::W32`
types: cast them to the real D3D11/DXGI types first.

<details><summary>Older way: three call-site trampolines at plugin load (MEO v0.12 on, MFO before v2.0.2)</summary>

| Hook | Site | Job |
|---|---|---|
| D3DInit | `RELOCATION_ID(75595, 77226)` at `VariantOffset(0x9, 0x275, 0x0)` | take device, context, swapchain; init the ImGui backends |
| DXGIPresent | `RELOCATION_ID(75461, 77246)` at `Offset(0x9)` | draw, on the render thread |
| InputDispatch | `RELOCATION_ID(67315, 68617)` at `Offset(0x7B)` | see section 5: this one is still the right way for input |

Installed in `SKSEPluginLoad`, before the renderer exists, after `SKSE::AllocTrampoline(64)`. They worked, but the first two depend on instruction offsets that have
to be proven for every game build.
</details>

## 2. The window, text and mouse

- **WndProc:** install with `SetWindowLongPtr`, and pass on with `CallWindowProc`, **never by calling the old pointer**. When another mod subclassed the window with the
  other character set, you get a handle (a value like `0xFFFF1409`), not a function, and calling it crashes (PROVEN, crash report). Use the W variants for both,
  so that `WM_CHAR` arrives as UTF-16 (`AddInputCharacterUTF16`); with the A variants it arrives in the ANSI code page and non-ASCII text breaks. (READ: W is on
  MFO's main, its release 2.11.10 still has the A pair.)
- Clear ImGui's keys on `WM_KILLFOCUS`.
- **Mouse:** `ImGui_ImplWin32_NewFrame()` queues the OS cursor every frame, because your hook feeds it no `WM_MOUSEMOVE`. Push your own `AddMousePosEvent` after it and before
  `ImGui::NewFrame()`, or the cursor flips between two positions and clicks miss (PROVEN).
- Set `io.MouseDrawCursor` every frame from the open state of your window. Set once at start in an overlay that draws every frame (a HUD), it shows a cursor over
  the whole game (PROVEN).
- One lock for all access to ImGui's IO (input, window and render threads).
- `<windows.h>` defines `GetObject` as a macro and breaks `RE::` calls of that name: `#undef GetObject`, or keep windows.h in one file.
- Drag and drop: a "pending press" with a threshold of 14 px separates a click from a drag. Save window rectangles as fractions of the screen.
- Japanese and Chinese names need a merged fallback font (for example Noto Sans JP). The ASCII-only rule is for Papyrus, not for native UI text.

## 3. `io.DisplaySize` lies under Proton/upscalers (Linux-specific)

`ImGui_ImplWin32_NewFrame()` sets `io.DisplaySize` from `GetClientRect`, which
under Proton + an upscaler (DLSS / FSR / Community Shaders) can differ from the
actual backbuffer — a "centered" window renders visibly off-center. The layout
math is correct; the reported viewport is wrong, so it breaks **only on the
target platform**.

**Fix:** cache `sd.BufferDesc.{Width,Height}` from the swapchain desc at init and
overwrite `io.DisplaySize` every frame **between** `ImGui_ImplWin32_NewFrame()`
and `ImGui::NewFrame()`. Never trust `io.DisplaySize` on Linux; drive it from the
DXGI backbuffer.

## 4. Action rows must fire single-shot via `IsItemActivated()`

`IsItemClicked` reports the PRESS frame; a `Selectable` return reports the
RELEASE frame — OR-ing them is **two fires per physical click**. A `busy`-disable
only masks the echo if a disabled frame is actually *drawn* (ImGui clears
ActiveId in `ItemHoverable` on a disabled draw), but the SKSE task pump usually
beats the next present, so no disabled frame renders and the release re-fires
against the rebuilt snapshot — a render-thread/task-pump timing race (one click
socketed two units of a 0-XP stack). An epoch/idempotence check can't catch it —
the echo is stale in *intent*, not data.

**Fix:** use `ImGui::IsItemActivated()` for action rows; also claim `busy` via an
`exchange` so two rows activated in one frame can't both queue.

## 5. Blocking game input: only emptying the event array is complete

**Working (PROVEN, two rounds in the field):** a call-site trampoline on the call inside PollInputDevices. After copying the events into ImGui, write null into the head
pointer, `*a_events = nullptr`: the game sees no input at all. Signature: `void(RE::BSTEventSource<RE::InputEvent*>*, RE::InputEvent**)`.

| Build | Function | Call at +0x7B | Callee | Trust |
|---|---|---|---|---|
| 1.5.97 | id 67315 = 0xC150B0 | 0xC1512B `E8 D0 0C 00 00` | 0xC15E00 | READ |
| 1.6.1170 | id 68617 = 0xCD8F40 | 0xCD8FBB `E8 40 0E 00 00` | 0xCD9E00 | PROVEN |
| 1.7.104 | id 68617 = 0xCF95F0 | 0xCF966B `E8 rel32` | 0xCFA650 | READ |

rcx is the BSInputDeviceManager as event source; rdx is the address of the caller's stack slot with the head of the queue, so writing null there touches no global of
the engine. The callee is the generic `BSTEventSource` notify body (sink count +0x28, lock +0x48, reentry flag +0x50). On 1.7.104 event types 0 to 5 are unchanged, 6 to 8
are new at the end.

- Keep swallowing for a short time after closing, so that the release of the closing button does not reach the game.
- While you swallow everything, your own hotkey never reaches the game either, so "cast the power again to close" cannot work: compare the event with the Shout binding of `RE::ControlMap` inside the
  hook (PROVEN). One press can fire several `TESSpellCastEvent`s; ignore repeats for about 400 ms.

**Dead end:** a `BSTEventSink<InputEvent*>` plus switching controls off through `ControlMap`. The sink cannot stop the event, and the control flags do not cover everything:
Favorites still opened on D-pad up, and the closing button leaked to the Tween menu. Use it only as a fallback on builds you have not verified.

**Trap:** `ControlMap::ToggleControls` of stock CommonLib 3.7.0 writes to the wrong member on 1.6.1130 and later. Offset +0x118 is `enabledControls` on 1.5.97 but the size of the context
stack on 1.6.1130+. The crash comes minutes later, on a key or gamepad event, at `SkyrimSE.exe+0xCD509D` (PROVEN; 1.5.97 is not affected). Call the engine's own
function, `RELOCATION_ID(67245, 68545)`, `void(this, u32 flags, bool enable, bool storeState)`, or use the [fork](commonlib-mit-fork.md).

## 6. Gamepad

- **Analog triggers arrive as `RE::ButtonEvent`s** with synthetic IDs
  `RE::BSWin32GamepadDevice::Key::kLeftTrigger` (0x0009) / `kRightTrigger`
  (0x000A) (header comments them "arbitrary values … meant to be used with
  ButtonEvent"). `value` is the analog magnitude, so standard `IsDown()`/`IsUp()`
  edge logic works. Map to `ImGuiKey_GamepadL2`/`R2`.
- **Face/dpad/shoulder codes are XInput bitmasks** (`kA=0x1000`,
  `kRightShoulder=0x200`, `kUp=0x1` …), but each ButtonEvent carries **exactly
  one** code — use an exact-match `switch`, **not** a bit test.
- **The Win32 backend polls XInput itself.** `ImGui_ImplWin32_NewFrame()` feeds `ImGuiKey_GamepadFaceRight` (nav cancel) on the render thread, besides whatever your input hook
  feeds. So every B arrives twice and closes two levels (PROVEN). Emptying the game's event list does not touch this path. Two designs:

  | Design | State |
  |---|---|
  | the backend owns B, your hook drops it, and you decide "close" at the end of the frame on the render thread | worked in the field; goes deaf when Steam Input switches the controller mode on a Steam Deck (PROVEN both) |
  | your hook is the only source, the backend is built with `IMGUI_IMPL_WIN32_DISABLE_GAMEPAD` | needs `imgui_impl_win32.cpp` compiled in your own project (the vcpkg build has the polling on); not field-tested |

  With the second, set `ImGuiBackendFlags_HasGamepad` yourself: the backend clears that flag every frame unless its own XInput check passed, and it checks again only on
  `WM_DEVICECHANGE`, which Skyrim may not forward.
- **Left stick as menu navigation:** turn it into D-pad presses with an edge at +-0.5, not into analog navigation.
- **Focus stuck in a child window:** focus inside a `BeginChild` leaves only by nav-cancel, which a menu that closes with B never sends. `ImGuiChildFlags_NavFlattened` on the children is the
  fix in the source (READ, ImGui 1.92.8).
- **Two scrolling panes side by side:** NavFlattened, `SetKeyboardFocusHere` and the built-in navigation were unreliable. Working: your own selection index and D-pad handling, with `NoNav` on
  the parent AND both children (PROVEN, third attempt).
