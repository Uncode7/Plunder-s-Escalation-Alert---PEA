# PEARL 1.1.0 — Windows Validation Checklist

1. Open several EVE clients and PEARL Preview.
2. Use direct/shared hotkeys and Next/Previous repeatedly.
3. Immediately after each hotkey, press a normal EVE command without waiting. Confirm there is no invalid-key beep or visible input dead period.
4. Confirm the active thumbnail border follows the switched client immediately rather than on the 500 ms/1 s safety poll.
5. Confirm shared/hotswap ordering still cycles correctly.
6. Click thumbnails and verify mouse-only behavior remains unchanged; Ctrl/Alt/Shift must not alter thumbnail actions.
7. Open the map and verify full region names such as Tenerifis are readable in the selector at normal window sizes.
8. Recheck tactical icons, active-client map focus and saved map calibration.
9. If any input delay remains, export UI Measures/log immediately after reproducing it; 1.1.0 logs the native WM_HOTKEY switch separately from Qt fallback activation.
