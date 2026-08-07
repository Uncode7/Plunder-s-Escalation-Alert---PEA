# PEARL 0.6.2

## Audio crash fix

- Replaces QtMultimedia/FFmpeg alert playback with the native Windows WAV player after `pearl-crash.log` captured a fatal abort at multimedia initialization.
- Custom alert audio is now WAV-only. Existing built-in presets are already WAV and continue to work.
- Per-alert volume is preserved with cached PCM WAV copies generated locally when a reduced volume is selected.
- Removes forced PyInstaller collection of QtMultimedia, reducing unnecessary packaged components.

## UI and translation audit

- Fixes the unlabeled detached-map option, now shown as “Zoom to the active client's region” / “Aplicar zoom na região do cliente ativo”.
- Audits button/checkbox context, symbolic tooltips, translation-key references and format placeholders.
- Adds the previously missing `ansiblex_refresh_running` translation key and refreshes recent route/map/audio strings across the eight configured language tables.
- Languages without a dedicated translation for some older/newer strings continue to use the established English fallback.

## Cleanup

- Removes the byte-identical legacy `resources/pea.ico`; `resources/pearl.ico` remains canonical.
- Removes unused `resources/pea.png`.
- Keeps all bundled WAV presets, universe/map data and license files because they are referenced or required.

## Stability and Teamwork

- Keeps the A → B fuel panel stable across periodic ESI refreshes.
- Avoids hidden-map redraws while preserving live refresh when the map is detached and visible.
- Queues WinEvent work through Qt and avoids redundant native TOPMOST calls during tab switching.
- Keeps persistent native/Python crash diagnostics in `%LOCALAPPDATA%\PlunderPEARL\pearl-crash.log`.
- Teamwork FC widens member names, removes the redundant pending-loot column, fixes minimum-loot projection, and adds import/clear/monthly-history support.

## Version

- Internal version and network User-Agent: 0.6.2.
- Portable executable remains `PEARL.exe`.
