# PEARL 1.0.4

Preview/input stability release focused on multi-client foreground switching.

- Removes the synchronous `BringWindowToTop`/`SetFocus` path responsible for multi-second Windows foreground stalls.
- Isolates the global keyboard hook on a dedicated Win32 message-loop thread.
- Makes periodic ESI location UI updates incremental instead of rebuilding unrelated workspaces.
- Adds bounded GUI callback draining and slow-callback/location-stage diagnostics.
- Reduces unnecessary Preview polling, map animation pressure and crop-editor compositor pressure.
- Preserves PEARL 1.0 Industrialist/Logistics and the 1.0.3 truthful stock display.
- No authenticated ESI scope changes; total remains 14.
