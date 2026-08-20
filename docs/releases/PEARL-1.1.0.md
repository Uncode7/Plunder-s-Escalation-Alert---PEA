# PEARL 1.1.0

- Native WM_HOTKEY window switching now performs the EVE foreground transfer before Qt/UI dispatch.
- The primary registered-hotkey path avoids input-queue attachment and forced cross-thread focus manipulation.
- Active Preview border/map-follow state is notified immediately after the native switch.
- The map region selector now retains a fixed readable width after MainWindow toolbar reparenting.
- All tactical-map icon, Locations, Teamwork and environmental-overlay behavior from the preceding test rounds is preserved.
- No authenticated ESI scope changes; total remains 14.
