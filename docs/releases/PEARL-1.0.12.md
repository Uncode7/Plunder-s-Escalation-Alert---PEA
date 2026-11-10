# PEARL 1.0.12 TEST

PEARL 1.0.12 is a Windows test round focused on map readability and true immediate input ownership when switching EVE clients through Preview. PEARL 1.0.9 remains the stable baseline.

## Map

- Full region names receive a wider dynamic selector.
- Incursion skulls, Metaliminal Storm lightning clouds and Thera/Turnur warning emblems share one tactical layout system.
- Multiple tactical markers on the same node fan into deterministic slots instead of overlapping.
- Persistent global tactical Size, Offset X/Y and Spacing controls are available in Map adjustments and are referenced by the fixed `?` help.
- Active-client follow targets the exact solar system and can apply a deterministic close zoom.

## Preview / input

- Native activation attaches the PEARL thread to foreground and target input queues before foreground/active/focus transfer and detaches immediately afterward.
- Existing target-thread focus is preserved when it belongs to the target EVE window, allowing a child/render surface to retain keyboard focus.
- A switch is considered complete only after both foreground and GUI-thread focus/active ownership are verified for the target root HWND.
- EVE-to-EVE switches do not recycle registered global hotkeys while the hotkey context remains active.
- Active Preview borders and map-follow notification update in the same turn after verified activation.
- Preview thumbnails never accept focus and are mouse-only: left click activates, right drag moves, middle drag resizes. Ctrl/Alt/Shift do not alter thumbnail behavior.
- `BringWindowToTop` and artificial sleeps remain forbidden.

## ESI

No authenticated ESI scope changed. Total remains 14.
