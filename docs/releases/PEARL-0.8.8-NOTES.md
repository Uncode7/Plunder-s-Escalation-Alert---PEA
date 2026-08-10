# PEARL 0.8.8 — Preview switching hotfix

PEARL 0.8.8 fixes the shared Preview client-switch path. In 0.8.7, DWM thumbnails remained live and movable, but thumbnail clicks, direct/shared hotkeys and hotswap could all fail to change the foreground EVE client on affected Windows systems.

All three features converge on `WindowsApi.activate_window()`. The broader activation hardening introduced in 0.8.5 remained in place after the 0.8.7 mouse-timing fix, so 0.8.7 corrected the click event timing without correcting the common foreground-switch implementation.

0.8.8 restores the known-good activation routine used in 0.8.4 and keeps the synchronous thumbnail click behavior. No Teamwork, routing, map, capture, crop, layout or Pathfinder behavior is intentionally changed.

No authenticated ESI scope was added, removed or changed.
