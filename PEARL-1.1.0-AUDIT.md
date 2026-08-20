# PEARL 1.1.0 — Audit

## Reported issues
- Map region selector was still visually compressed after the 1.0.12 fix.
- Hotkey switching visually raised the target EVE immediately, but active-border/input ownership could still feel delayed.

## Root causes and corrections
- The map toolbar is reparented into MainWindow. A minimum width on the combo alone was insufficient under the outer layout. 1.1.0 uses a fixed region-combo width derived from the longest region name and gives the embedded toolbar a matching minimum width.
- Registered hotkeys were delivered on the native hotkey thread, then queued through Qt before target selection/activation. 1.1.0 resolves shared/cycle targets from a lock-protected snapshot and performs the primary `SetForegroundWindow` directly inside the `WM_HOTKEY` message turn. Qt receives only the post-switch notification.
- The WM_HOTKEY primary path deliberately does not call `AttachThreadInput`, `SetFocus`, `SetActiveWindow`, `BringWindowToTop` or `sleep`. The existing focus transaction remains a separate fallback path.

## Connected behavior preserved
Shared/hotswap keys, cycle order, active-border/map-follow signals, mouse-only thumbnails, tactical map emblems, icon calibration, layers/help/persistence and active-system map focus remain connected.

## ESI
`app/esi_settings.py` is byte-identical to 1.0.12. Authenticated scope count remains 14.
