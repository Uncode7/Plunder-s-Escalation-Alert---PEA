# PEARL 1.0.6 — Preview hotkey / hotswap activation audit

## Windows evidence from PEARL 1.0.5

The 1.0.5 diagnostic log proves that the keyboard event was reaching PEARL and a target client was selected, but Windows repeatedly refused the actual foreground transfer. The fast and attached `SetForegroundWindow` attempts returned immediately while `GetForegroundWindow()` remained on the previous client, producing repeated `Preview foreground activation was not confirmed` warnings.

This means the remaining regression was not primarily the root-HWND context filter introduced in 1.0.5. The hotkey pipeline reached `activate_client`; the foreground authorization/activation strategy was insufficient.

Shared/direct hotkeys (hotswap) and global cycle hotkeys both ultimately use `_cycle_candidates()` -> `activate_client()`, so the same activation failure could break both behaviors.

## 1.0.6 hotkey delivery

- Primary hotkey delivery now uses Windows `RegisterHotKey` + `WM_HOTKEY` on a dedicated Win32 message-loop thread.
- This mirrors the mechanism used by EVE-O Preview for its registered client/cycle hotkeys.
- Registrations are enabled only while the configured PEARL/EVE/Preview context is active, preserving the PEARL rule that ordinary applications must not lose Tab/NumPad/etc.
- A `WH_KEYBOARD_LL` hook remains only for combinations that Windows refuses to register.
- Successfully registered hotkeys are never duplicated through the low-level fallback.
- Shared/direct hotkeys retain precedence over global cycle bindings and still cycle only through online clients sharing the same key, ordered by `cycle_order`.
- Diagnostics now distinguish `hotkey:shared` from `hotkey:cycle`.

## 1.0.6 activation

- `BringWindowToTop` remains completely absent from the activation path. The user's 1.0.3 telemetry showed it blocking for multiple seconds, including a 15.26 s call.
- `SetForegroundWindow` remains the primary foreground API.
- `SetFocus` is restored immediately after `SetForegroundWindow`; previous freeze telemetry showed focus calls were sub-millisecond while `BringWindowToTop` was the blocking operation.
- The fallback temporarily attaches the PEARL thread to the current foreground thread and, when distinct, to the target EVE thread.
- The fallback performs only the immediate `SetForegroundWindow` + `SetFocus` attempt and detaches both queues in `finally` blocks.
- Thread IDs are retrieved with explicit `DWORD` output pointers rather than null pointers, so the Windows-only fallback does not rely on ctypes coercion behavior.
- Foreground success is confirmed against the target root HWND.

## Preserved anti-freeze changes

The 1.0.4 stability work remains in place: bounded background completion draining, incremental ESI location UI updates, reduced foreground polling, reduced map animation pressure and lower crop-editor capture frequency.

## ESI

`app/esi_settings.py` is byte-identical to PEARL 1.0.5 (SHA-256 `b1df37250d784e2412b9df2ea239e2d1b884c046c44c3707bb9aaae66bfd2d46`). Authenticated scope count remains **14**. No ESI registration change is required.
