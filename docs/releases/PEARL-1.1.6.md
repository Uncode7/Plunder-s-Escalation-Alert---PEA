# PEARL 1.1.6 — Preview input safety

## P0 fix

Preview client activation is now treated as an input-safety boundary. A hotkey or thumbnail click records switch intent only. PEARL waits until every keyboard key and mouse button is physically released and remains neutral continuously for 60 ms before attempting to foreground another managed client.

If new input appears during that settle window, the timer resets. If the request remains blocked for 3 seconds, it is cancelled. PEARL does not switch later by surprise.

## Forbidden activation behavior

Managed-client activation no longer uses `AttachThreadInput`, `SetActiveWindow`, `SetFocus`, `BringWindowToTop`, activation sleeps or synthetic keyboard events. `WM_HOTKEY` never changes the foreground directly. Crop/configuration dialogs cannot bypass `PreviewManager`. If Windows refuses the conservative `SetForegroundWindow` request, the existing foreground client is left untouched. If a configured hotkey falls back to the low-level hook, PEARL consumes that main key for its entire down/repeat/up lifecycle so no orphan key event reaches EVE.

## Preserved Preview behavior

Direct/shared hotkeys, hotswap/cycle ordering, thumbnail crops/layouts, offline profile retention, active-client border, optional minimize-inactive handling and map-follow bookkeeping remain supported after a confirmed safe switch.

## ESI

No authenticated ESI scope was added, removed or changed. Total remains 14.

## Windows manual gate

Before publication, verify on Windows 10/11 with at least two EVE clients: modifier-hold/release switching, single modifier taps immediately before switching, direct/shared/cycle hotkeys, F1-F12 pressed before a queued switch completes, thumbnail mouse-down/release behavior, repeated rapid swaps, optional minimize-inactive behavior and crop configuration. No modifier must carry into the newly foregrounded client and no Preview path may synthesize gameplay input.
