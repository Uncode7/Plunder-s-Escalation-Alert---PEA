# CHANGELOG_REFACTOR.md — PEARL 1.1.10

This document records refactor interventions from the isolated TEST phase through the current PEARL 1.1.10 production/stable line. PEARL 1.1.0 remains the historical comparison baseline.

## 1. Isolated experimental runtime

### Problem
A radical experiment sharing the same LocalAppData, lock, logs, autostart name and browser profile as stable PEARL could corrupt or rewrite a user's working environment.

### Cause
Historically the application identity was a single production identity.

### Solution
Added `runtime_profile.py` and TEST-specific path/runtime identifiers. Added one-shot, copy-only bootstrap from stable data.

### Files affected
- `app/runtime_profile.py`
- `app/app_paths.py`
- `main.py`
- `app/pathfinder_webview.py`
- `app/autostart.py`
- `PEARL.spec`
- `build_exe.bat`

### Regression risk
Startup, settings, Teamwork history, WebView2/Pathfinder, updater state, single-instance handling and autostart.

---

## 2. Shared compact design system

### Problem
Years of incremental UI additions produced duplicated styles, large minimum widths and controls whose size hints could force the shell wider than the user's window.

### Cause
Styling and density rules lived directly in feature widgets and `MainWindow`.

### Solution
Centralized the green/gold PEARL style and density metrics in `ui_theme.py`. Tabs are allowed to elide long labels while tooltips preserve complete names. Common table/control/splitter/scrollbar density is defined once.

### Files affected
- `app/ui_theme.py`
- `app/main_window.py`
- Industry/Mining/Teamwork/Timers layout minimums

### Regression risk
DPI scaling, translations, ultrawide/small monitors, dense tables, tab discovery and accessibility.

---

## 3. Shared wheel-safe widgets

### Problem
The "mouse wheel must scroll the page, not silently change an unfocused dropdown" rule was implemented repeatedly in unrelated modules.

### Cause
Feature-local subclasses accumulated over time.

### Solution
Created `ui_widgets.py` as the single behavioral source for wheel-safe combo/spin controls and compact status UI. Consumers import the shared classes.

### Files affected
- `app/ui_widgets.py`
- `app/teamwork_widget.py`
- `app/industry_widget.py`
- `app/timers.py`
- `app/map_tool/widget.py`
- compatible consumers/re-exports

### Regression risk
Every combobox/spinbox embedded in scrollable pages.

---

## 4. Pure logic extracted from MainWindow

### Problem
`MainWindow` combines Qt orchestration with business parsing and low-state utility logic, making isolated tests and safe changes harder.

### Cause
Features were historically added directly to the main class.

### Solution
Extracted low-risk pure behavior first:
- market/reply parsing -> `market_logic.py`;
- localization helpers -> `localization.py`;
- route helper -> `navigation_helpers.py`.

Compatibility imports/re-exports are retained where old call sites/tests may depend on them.

### Files affected
- new helper modules
- `app/main_window.py`
- source-path audit classification

### Regression risk
Market reply interpretation, locale choice and route display/segment decisions.

---

## 5. Chatlog discovery off the GUI path

### Problem
Discovering channels and buyer/listener character names could trigger multiple directory scans and header reads from UI-driven refresh paths.

### Cause
Separate discovery helpers served separate widgets.

### Solution
Added one combined discovery pass and execute it through `BackgroundTaskHub`. Character-name consumers reuse the cached result.

### Files affected
- `app/chatlogs.py`
- `app/main_window.py`
- translations for loading state

### Regression risk
Market monitor channel list, private-channel filtering, Intel channel list and buyer character suggestions.

---

## 6. Configuration recovery and write suppression

### Problem
Atomic temp-file replacement protected normal writes but a corrupt primary config could still fall back to defaults. Repeated unchanged saves also generated unnecessary disk I/O.

### Cause
No last-known-good recovery contract or serialized-payload guard.

### Solution
Maintain `.bak` from the prior valid config, recover it on JSON/read failure, and skip writes when the serialized payload is unchanged.

### Files affected
- `app/config.py`
- TEST regression suite

### Regression risk
All persisted settings, startup migration, shutdown saves and abnormal termination recovery.

---

## 7. Startup responsiveness

### Problem
The splash had an artificial three-second minimum even when the application was already constructed.

### Cause
A presentation timer was coupled to startup completion.

### Solution
The splash still covers real startup work, but `MainWindow` is revealed on the next Qt event-loop turn once it is ready.

### Files affected
- `main.py`
- startup regression tests

### Regression risk
First launch, tray launch, splash visibility and frozen startup.

---

## 8. Centralized network version identity

### Problem
HTTP User-Agent strings embedded release numbers in several modules, requiring repeated manual edits and creating release mismatch risk.

### Cause
Each integration owned a full literal User-Agent.

### Solution
All relevant clients derive version-aware identities from `runtime_profile.user_agent()`.

### Files affected
- `app/runtime_profile.py`
- `app/universe.py`
- `app/killfeed.py`
- `app/map_live_data.py`
- `app/industry_data.py`
- `app/industry_market.py`

### Regression risk
HTTP requests only. Network behavior/endpoints remain unchanged.

---

## 9. Translation / experimental identity

### Problem
The TEST branch needs to be visually unmistakable without replacing the established PEARL product language.

### Cause
Stable and experimental builds otherwise look nearly identical.

### Solution
Added a localized TEST badge and loading status through the existing translation system. No direct UI strings were added.

### Files affected
- `app/translations_111.py`
- `app/translations.py`
- `app/main_window.py`

### Regression risk
All eight language catalogs and i18n key parity.

---

## 10. Audit policy refresh

### Problem
Source-path tests still classified methods based on their old physical module even after shared components were extracted.

### Cause
The audit intentionally uses an explicit retained list.

### Solution
Updated retained public/callback contracts to their new modules, removed a truly unused path helper and kept legacy public chatlog discovery as a deliberate compatibility API.

### Files affected
- `tools/audit_source_paths.py`
- regression tests

### Regression risk
Dead-code audit only; no runtime behavior.

---

## 11. TEST profile safety hardening

### Problem
A clean TEST install or a direct `ConfigStore()` construction could still inherit the production updater/startup defaults even though the normal bootstrap path sanitized a copied stable config.

### Cause
Isolation logic existed in the first-run bootstrap only, while configuration loading also retained a compatibility fallback that can read the stable profile directly.

### Solution
Centralized TEST config sanitization, applied it to both bootstrap and direct stable-profile fallback, changed the TEST default for automatic update checks to disabled, and added regression coverage proving the stable source file remains untouched.

### Files affected
- `app/app_paths.py`
- `app/config.py`
- `tests/test_pearl_111_refactor.py`

### Regression risk
First launch, source-mode construction, autostart and updater preferences.

---

## 12. Updater identity and documentation consistency

### Problem
The updater still used a generic production User-Agent and README/build wording contained stable-only paths/names.

### Cause
These cross-cutting strings were outside the first network-identity extraction pass.

### Solution
The updater now derives its User-Agent from the TEST runtime profile, README documents the isolated LocalAppData path, and build warnings explicitly identify `PEARL.exe`.

### Files affected
- `app/update_manager.py`
- `README.md`
- `build_exe.bat`

### Regression risk
Updater HTTP headers and release/build documentation only.

---

## 13. Experimental release-channel isolation

### Problem
Stable PEARL 1.1.0 treats normal GitHub tags matching `vX.Y.Z` as production updates. Publishing this fork as `v1.1.1` would therefore advertise an experiment to stable users.

### Cause
The GitHub repository is also the stable updater channel.

### Solution
PEARL-TESTE release documentation requires a non-production tag such as `test-1.1.1`. The stable updater intentionally ignores that tag format. The TEST profile also starts with automatic update checks disabled.

### Files affected
- release documentation
- `app/config.py`

### Regression risk
Distribution/update channel only. Runtime application features are unchanged.

---

## Final regression gates

The TEST branch is not considered complete until all of these pass on the final extracted SOURCE archive:
- `compileall`;
- intra-package import contract audit;
- Qt symbol import audit;
- Pathfinder privacy audit;
- i18n audit;
- source-path audit;
- full non-PySide runtime test suite available in this environment;
- scope file byte comparison against stable 1.1.0;
- ZIP CRC/integrity test.

Windows-only gates such as DWM thumbnail behavior, foreground switching, WebView2 hosting and final PyInstaller executable startup must still be exercised on Windows.


---

## 14. Restore stable visual contract and repair map toolbar sizing

### Problem
The 1.1.1 refactor centralized UI density successfully but changed the visible shell too aggressively: buttons/tabs no longer matched the preferred 1.1.0 appearance. Separately, the map Region selector still rendered as only a few characters despite being configured with a fixed width.

### Cause
The design system used smaller padding/margins and feature widgets reduced several established minimum widths. More importantly, `MainWindow._apply_flexible_widget_sizes()` ran after MapTool construction and reset every `QComboBox` minimum width/content hint, silently overriding the Region selector contract.

### Solution
- `ui_theme.py` now centralizes the exact PEARL 1.1.0 stylesheet (plus only the TEST badge).
- Main shell margins/tab geometry and feature-specific Industry/Mining/Teamwork/Timer dimensions return to the 1.1.0 values.
- The compact HUD post-pass is removed from runtime and its now-unused helper was deleted.
- Map Region/Search controls are excluded from the generic flexible-size pass.
- Region width is 440–560 px with a 28-character contents hint.
- Search/map action controls are placed after a stretch so they occupy the free right side before the fixed `?` help button.

### Files affected
- `app/ui_theme.py`
- `app/main_window.py`
- `app/map_tool/widget.py`
- `app/industry_widget.py`
- `app/industry_mining_widget.py`
- `app/teamwork_widget.py`
- `app/timers.py`
- regression tests

### Risk of regression
DPI scaling, narrow windows, map toolbar reparenting, translated region names, Industry/Mining horizontal sizing, Teamwork/Timer layout and the generic flexible-widget policy.

---

## 1.1.3 — Copied Locations duration notation and clipboard-first import

### Problem
Copied EVE Location labels using compact remaining-time notation such as `13+`, `+13`, `+ 13 hr` and equivalent spacing variants were rejected. In addition, reopening the copied-Locations importer could leave an older preview in place and require a separate **Paste clipboard** click.

### Cause
The Locations parser previously required an hour marker for several forms, and the dialog only auto-read the clipboard when its hidden source buffer was empty.

### Solution
- Normalize compact `+` duration notation independently from escalation type recognition.
- Accept leading/trailing plus, optional spaces, `h`/`hr` variants and full-width `＋` while refusing bare numbers as durations.
- Keep `Date` as the escalation-time anchor and continue ignoring bookmark `Expiry` completely.
- Opening **Import copied Locations** now treats the current clipboard as authoritative and always replaces the previous preview before parsing.
- The explicit **Paste clipboard** action remains available, but is no longer required in the normal workflow.

### Files affected
- `app/location_escalation_import.py`
- `app/main_window.py`
- `app/translations_108.py`
- `tests/test_pearl_113.py`

### Regression risk
Copied-Locations parsing, preview refresh, duplicate detection and manual escalation import only. The normal manual entry parser is unchanged.

---

## 1.1.4 — Windows item-view contrast and map-opacity persistence

### Problem
On at least one Windows 10 machine using Qt's `windowsvista` style, alternating rows in Intel/channel lists inherited a light native `AlternateBase` while PEARL kept light text, making multiple rows unreadable. Detached-map opacity also did not reliably survive application restarts for the user's chosen value.

### Cause
PEARL's QSS defined a dark base and selection background but did not define the item-view alternate-background or selected foreground roles explicitly. Qt could therefore source those roles from the native Windows palette. Map opacity was saved from the slider callback, but it was not part of the application's bulk close/save contract and startup used a truthiness fallback that treated a valid `0` as “missing”.

### Solution
- Define base, alternate, normal, selected and disabled text/background roles for QList/QTree/QTable views centrally.
- Apply the same stylesheet at QApplication scope so top-level dialogs/popups cannot fall back to a different native palette.
- Normalize persisted map opacity without truthiness fallback.
- Save the current slider value both immediately and through the normal application settings/close path.
- Preserve `0..100` exactly and keep reset-to-default behavior only behind the explicit detached-map reset action.

### Files affected
- `app/ui_theme.py`
- `main.py`
- `app/main_window.py`
- `app/config.py`
- `tests/test_pearl_114.py`

### Regression risk
Item-view colors across Intel, regions, market channels, Teamwork, Industry, Timers, Preview and dialogs; detached-map display settings, startup/shutdown persistence and explicit reset behavior.


---

## 1.1.5 — Promote completed refactor to production runtime

### Problem
The refactor branch had completed its isolated TEST phase, but production-only behavior was still wrapped in a temporary PEARL-TESTE identity and duplicate profile/bootstrap policy. Keeping those paths after acceptance would create two competing application identities and unnecessary configuration branches.

### Solution
- Promote runtime identity to normal `PEARL` / stable channel.
- Return persistence to `%LOCALAPPDATA%\PlunderPEARL`.
- Remove the stable-to-TEST bootstrap and test-only config sanitization.
- Restore production executable, autostart, single-instance, log and Pathfinder profile names.
- Remove the TEST badge and its translation/style keys.
- Restore production automatic-update defaults.
- Keep all refactors and fixes that proved useful during 1.1.1–1.1.4.

### Connected files
- `app/runtime_profile.py`
- `app/app_paths.py`
- `app/config.py`
- `app/main_window.py`
- `app/ui_theme.py`
- `app/translations_111.py`
- `app/autostart.py`
- `main.py`
- `PEARL.spec`
- `build_exe.bat`
- regression tests and release documentation

### Safety contract
The obsolete `%LOCALAPPDATA%\PlunderPEARL-Test` profile is not copied into production automatically. Existing `%LOCALAPPDATA%\PlunderPEARL` user data remains authoritative.


---

## 1.1.6 — P0 Preview input-neutral foreground safety

### Problem
After switching EVE clients through Preview thumbnails/hotkeys, modifier state could cross the foreground boundary. A following F1/F2/F3/F4 could therefore be interpreted by EVE together with Ctrl/Alt/Shift, potentially toggling heat or changing module state. The exact user sequence was intermittent, so the repair must protect the input boundary rather than a single reproduction.

### Root causes / unsafe boundaries found
1. `WM_HOTKEY` could change foreground before the physical hotkey chord was fully released.
2. Thumbnail activation was requested on mouse press, so the target could become foreground while the mouse button was still physically down.
3. The fallback focus transaction used `AttachThreadInput`/`SetActiveWindow`/`SetFocus`, coupling input queues during active input.
4. `CropSelectionDialog` could call Windows activation directly and bypass manager-level policy.
5. Failure handling could previously attempt stronger focus manipulation instead of preserving the current foreground client.
6. The low-level hotkey fallback consumed the first matching key-down but could pass auto-repeat key-downs and the matching key-up onward, creating an unmatched key lifecycle in EVE.

### Solution
- Add pure `InputNeutralityGate` logic in `app/preview_input_safety.py`.
- Hotkeys/clicks queue intent only; `PreviewManager` owns every managed-client foreground hand-off.
- Poll physical keyboard+mouse virtual keys and require 60 ms of continuous all-clear before switching.
- Reset the settle timer on any new input and cancel requests still blocked after 3 seconds.
- Use one conservative `SetForegroundWindow` activation attempt (with minimized-window restore where needed), verify the target foreground, and only then perform minimization/UI bookkeeping.
- Remove `AttachThreadInput`, `SetActiveWindow`, `SetFocus`, `BringWindowToTop` and direct crop-dialog activation from the switching path.
- Never synthesize modifier/F-key input or key-up recovery.
- When the low-level fallback owns a hotkey, consume its complete down/repeat/up lifecycle so no orphan repeat/key-up reaches EVE.
- Add regressions that fail if unsafe APIs, WM_HOTKEY foreground changes, synthetic keyboard input or dialog bypasses return.

### Files affected
- `app/preview_tool.py`
- `app/preview_input_safety.py`
- `tests/test_pearl_116.py`
- historical Preview regression tests updated to assert the new safety contract
- `PROJECT_MAP.md`
- `PEARL_NOTES.md`
- release/version documentation

### Regression risk
Windows DWM thumbnail activation, direct/shared hotkeys, cycle/hotswap ordering, active-client border, optional minimize-inactive behavior, crop capture and foreground-follow map state. Windows 10/11 manual validation remains mandatory because the Linux gate cannot reproduce real Win32 foreground/input queue behavior.


---

## 1.1.8 — Stable Preview continuity, SDE resume and Mining storage scopes

### Preview problem
The native 1.1.7 switch transaction was fast, but Windows could briefly report foreground HWND 0 during hand-off. Qt-side visibility policy could interpret that sample as “no EVE active”, hide every preview, then show them again. A single transient `DwmUpdateThumbnailProperties` error could also cause immediate unregister/register flicker. Newly opened EVE clients could additionally be missed while the PEARL shell stayed hidden until a later UI-driven rescan.

### Preview solution
- Preserve the 1.1.7 switch runtime unchanged.
- Cache the last valid non-zero foreground for visual policy; a zero sample schedules a retry but does not clear visibility or active state.
- Keep a DWM thumbnail registered through isolated update errors; retry after 24 ms and rebuild only after three consecutive failures.
- Add `PreviewClientWatcher`, a non-Qt daemon observer that detects EVE HWND signature changes while PEARL is hidden and queues the normal GUI-thread rescan.

### Industrial SDE problem
The first Calculate click on a machine without a ready SDE initiated the download/build, but rebuilding the catalog reset the chosen item so the user had to select/calculate again.

### Industrial SDE solution
Capture the exact type ID, market group, quantity, ME and TE before refresh. Reopen the database and rebuild selectors, restore the exact product by type ID, then automatically resume the pending calculation.

### Mining storage problem
Raw mineable assets may be spread across many stations and may exist as base, grade and compressed variants. The Mining planner previously saw only Production's current warehouse scope and gave no category-specific station picker.

### Mining storage solution
- Persist independent multi-location selections for asteroid ore, moon ore, ice and gas.
- Batch-classify published Asteroid-category SDE products and show locations with matching stock first/highlighted.
- Aggregate selected-location quantities into the planner while retaining SDE outputs per concrete variant.
- Keep compressed ore/moon/ice within the same family stock accounting.
- For compressed gas, aggregate both raw and compressed assets but credit compressed units only through the existing structure/skill decompression efficiency.
- Fall back to the Production warehouse scope when no explicit Mining locations are selected, preserving prior behavior.

### ESI
No scope change. The feature reuses `esi-assets.read_assets.v1`; authenticated scope count remains 14.

### Regression risk
Preview visibility/topmost/DWM recovery and hidden-main-window client discovery; SDE selector restoration and pending calculations; Industry asset snapshots; Mining family classification/stock deduction; gas decompression; config/i18n persistence.


---

## 1.1.9 — Immediate global hotkey hand-off and recovery isolation

### Problem
The 1.1.7/1.1.8 switch runtime removed the artificial 60 ms settle window, but its physical-input gate still treated the Preview hotkey's own main key as a blocker. Real diagnostic traces showed SetForegroundWindow itself completing in fractions of a millisecond while the runtime commonly waited roughly 70–160 ms for the NumPad key release. A near-simultaneous mouse command could then enter the gate and postpone/cancel the intended switch. Periodic recovery timers also remained present around an otherwise event-driven switch path.

### Solution
- Extend switch requests with a small immutable `ignored_vks` set.
- Only unmodified Preview-owned hotkeys may ignore their own main VK; modifier keys and unrelated keyboard/mouse input continue to block.
- Keep complete low-level-fallback down/repeat/up suppression for the owned hotkey.
- Trust a successful SetForegroundWindow result through the documented/transient zero-foreground hand-off state instead of classifying it as a failure.
- Make Preview hotkeys global by default and migrate existing settings once; context-only operation remains opt-in.
- Move foreground polling, full periodic scans and DWM watchdog under the existing recovery toggle.
- Add persistent fixed Preview refresh choices Off/5/12/24/30/60, default 24, without moving Qt/DWM work into the native switch thread.

### Safety boundary
No `AttachThreadInput`, `SetFocus`, `SetActiveWindow`, `BringWindowToTop`, `SendInput`, `keybd_event` or synthetic modifier release is introduced.

### ESI
No scope changes; authenticated scope count remains 14.

---

## 1.1.10 — DWM destination stability and Intel runtime separation

### Preview problem
The DWM image could disappear while PEARL was minimized/inactive even though the independent text/name overlay remained visible. Reactivating PEARL or switching clients could make the image reappear, indicating a destination-host/registration lifecycle issue rather than a foreground-switch latency regression.

### Preview solution
- Leave the destination QWidget's native Qt opacity at 1.0 instead of turning the DWM host into a layered window with `setWindowOpacity(profile opacity)`.
- Apply user/profile image opacity through DWM thumbnail properties and keep the separate name overlay opacity independent.
- Do not force-unregister/re-register the thumbnail from `showEvent`; reuse a healthy registration.
- Leave the 1.1.9 `PreviewSwitchRuntime` and hotkey transaction unchanged.

### Startup channel problem
`monitor_on_start` could run before asynchronous chatlog discovery populated the channel table, so an already-saved enabled channel appeared invalid for a brief startup window.

### Startup channel solution
- Let `selected_channels()` temporarily read enabled persisted channel profiles while discovery is incomplete.
- Defer automatic monitoring until the chatlog discovery completion callback applies the real channel list.
- Show the invalid-channel popup only for a genuinely invalid interactive/manual start after discovery.

### Intel/chatlog problem
Normal monitoring used a 750 ms loop, and session-file rediscovery could wait up to 60 seconds. A fallback full chatlog discovery could itself consume roughly 300 ms. Intel processing also performed multiple synchronous config saves and map/history work around each message before the user-visible pipeline had fully completed.

### Intel/chatlog solution
- Run incremental chat tails every ~100 ms normally (500 ms Lite).
- Watch chatlog filenames every ~0.5 s and adopt only newly-created matching sessions, retrying briefly when the new file's header is not complete yet.
- Keep only a bounded 120-file recovery discovery as a rare fallback.
- Split Intel and market delivery signals at the worker boundary.
- Evaluate an Intel event and play an eligible sound before history/map persistence work.
- Use `save=False` for runtime history/map mutations and debounce the actual config save by 250 ms.
- Coalesce forced map refreshes through a 16 ms single-shot timer.
- Preserve existing Intel rule semantics and sound cooldown.

### ESI
No authenticated scope was added, removed or changed; total remains 14.

