# PEARL 1.0.6 — Windows Preview acceptance checklist

## Hotkeys while EVE owns foreground

- [ ] Start at least 3 EVE clients and PEARL.
- [ ] Click directly inside EVE client A. Do not click a PEARL thumbnail afterward.
- [ ] Press Next/Previous repeatedly and confirm A -> B -> C -> A changes foreground every time.
- [ ] Click inside the newly focused client between presses and confirm hotkeys remain active.
- [ ] Repeat with rapid presses and normal mouse interaction in EVE.

## Shared direct hotkey / hotswap

- [ ] Assign the same direct hotkey (for example NumPad1) to at least 2 online clients.
- [ ] From PEARL foreground, press it repeatedly and confirm it cycles only those clients.
- [ ] Click directly inside one of those EVE clients and repeat; hotswap must continue without clicking a thumbnail.
- [ ] Confirm configured cycle order is respected.
- [ ] Confirm an offline profile sharing the hotkey is skipped but keeps its saved configuration.

## External application isolation

- [ ] Switch to browser/Discord/OBS and confirm PEARL hotkeys do not steal Tab/NumPad when “only while EVE/PEARL active” is enabled.
- [ ] Return to EVE by mouse and confirm hotkeys register again automatically.

## Freeze/input regression

- [ ] Rapidly alternate thumbnail clicks, cycle hotkeys and shared hotkeys while clicking/typing normally in EVE.
- [ ] Confirm no multi-second freeze, no stuck mouse clicks and no game-input lockup.
- [ ] If a switch fails, export UI Measures immediately; the log should identify `hotkey:shared` or `hotkey:cycle`, delivery (`wm_hotkey` or low-level fallback), and foreground activation steps.
- [ ] Confirm no log entry contains a `bring_to_top_ms` stage in the 1.0.6 session.

## Package/startup

- [ ] Build using the official `build_exe.bat` / Python 3.13 x64 workflow.
- [ ] Let the existing `app.main_window` import gate and frozen WebView2 probe pass.
- [ ] Test the packaged PEARL.exe, not only source/run.bat.

## ESI

- [ ] Existing 1.0.5 login remains valid.
- [ ] Scope count remains 14; no new EVE Developers permission is required.
