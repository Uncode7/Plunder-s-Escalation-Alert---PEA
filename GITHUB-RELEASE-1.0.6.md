# PEARL 1.0.6

PEARL 1.0.6 repairs the Preview hotkey/hotswap regression exposed by real Windows logs from 1.0.5.

The logs showed that hotkeys were captured and the correct client target was selected, but Windows repeatedly rejected the foreground transfer. Preview now uses Windows `RegisterHotKey` / `WM_HOTKEY` as the primary hotkey mechanism, with the low-level keyboard hook retained only when a key cannot be registered.

Client activation restores `SetForegroundWindow` + `SetFocus` and a tightly scoped AttachThreadInput fallback for the foreground and target threads. The blocking `BringWindowToTop` call remains completely removed because previous telemetry showed it causing multi-second UI and input freezes.

Shared direct hotkeys/hotswap and global client cycling now have separate diagnostics while preserving shared-key cycle order and offline-profile persistence.

No authenticated ESI scope was added, removed or changed. PEARL still uses 14 authenticated scopes.
