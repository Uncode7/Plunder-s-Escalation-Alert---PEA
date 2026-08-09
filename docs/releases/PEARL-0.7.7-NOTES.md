# PEARL 0.7.7 technical notes

The Windows 0.7.6 build proved that the source environment can build PEARL but the one-file executable failed its WebView2 self-test. qtwebview2 0.5 resolves its managed assemblies differently when frozen: `get_absolute_path()` uses `sys._MEIPASS` as the base and then requests `lib/Microsoft.Web.WebView2.*`. Its bundled PyInstaller hook, however, collects the package data under `qtwebview2/lib`. PEARL 0.7.7 explicitly mirrors the package `lib` directory to the root `lib/` location expected by the frozen resolver and removes the duplicate package copy after Analysis.

The bundle audit now checks exact root paths for `Microsoft.Web.WebView2.Core.dll`, `Microsoft.Web.WebView2.WinForms.dll`, and the x64 `WebView2Loader.dll`. The final `PEARL.exe --pathfinder-webview-probe` also writes stage markers to a temporary report consumed by `build_exe.bat`, so a windowed executable can explain a failed frozen probe without exposing browser URLs, cookies, tokens or credentials.

A separate UI regression was also fixed: returning the live map from `DetachedMapWindow` now removes the QGraphicsView from the detached `QStackedLayout` before reparenting it, explicitly shows both the view and its viewport, refreshes the splitter geometry and fits the map on the next event-loop turn.
