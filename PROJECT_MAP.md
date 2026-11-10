# PROJECT_MAP.md — PEARL 1.1.10

> Architecture map for PEARL 1.1.10, preserving the 1.1.9 instant Preview switch runtime while hardening DWM visual continuity and the Intel/chatlog runtime pipeline.

## 1. Runtime identity and entry points

### `main.py`
Primary desktop entry point.

Responsibilities:
- command-line probes used by packaging/build validation;
- single-instance guard;
- production profile/config initialization;
- logging/crash setup;
- Qt application creation;
- startup splash;
- `MainWindow` construction;
- tray/show/hide lifecycle;
- shutdown.

Important flow:

`process start -> production single-instance guard -> logging -> QApplication -> MainWindow -> event loop`

PEARL reveals the main window as soon as construction is complete. There is no artificial three-second splash delay.

### `app/__init__.py`
Single runtime version source: `1.1.10`.

### `app/runtime_profile.py`
Single source of truth for product/channel identity.

Owns:
- `PEARL` product/display identity;
- production LocalAppData folder;
- production single-instance identifiers;
- production Pathfinder browser profile;
- executable basename;
- version-aware HTTP User-Agent construction.

Every network module should derive its version identity here instead of embedding release numbers.

## 2. High-level architecture

PEARL remains a Qt Widgets desktop application. The refactor deliberately does **not** replace working domain engines with a new framework.

Current layers:

1. **Desktop shell / orchestration**
   - `main.py`
   - `app/main_window.py`
   - `app/ui_theme.py`
   - `app/ui_widgets.py`

2. **Persistence / runtime profile**
   - `app/config.py`
   - `app/app_paths.py`
   - `app/runtime_profile.py`
   - feature-specific ledgers/caches

3. **EVE integrations**
   - `app/esi.py`
   - `app/esi_settings.py`
   - `app/universe.py`
   - `app/chatlogs.py`
   - `app/pathfinder*.py`
   - `app/map_live_data.py`
   - `app/killfeed.py`

4. **Navigation / routing / fuel**
   - `app/navigation.py`
   - `app/navigation_helpers.py`
   - `app/fuel.py`
   - route-related integration methods in `MainWindow`

5. **Market / escalation management**
   - matcher/parsers and escalation modules
   - `app/market_logic.py`
   - copied-Location parser
   - escalation history/alarms

6. **Intel / Danger / map**
   - `app/map_tool/`
   - `app/map_live_data.py`
   - Intel state/orchestration in `MainWindow`
   - environmental overlays and wormhole connections

7. **Preview / multibox**
   - `app/preview_tool.py`
   - Windows DWM thumbnails
   - native hotkeys and foreground switching
   - saved profiles/layouts/crops

8. **Teamwork**
   - `app/teamwork.py`
   - `app/teamwork_widget.py`
   - `app/teamwork_ledger.py`
   - receipts/export/history modules

9. **Industrialist**
   - `app/industry_widget.py`
   - `app/industry_data.py`
   - `app/industry_market.py`
   - `app/industry_mining_widget.py`
   - mining/production/profile/logistics helpers

10. **Build / release**
    - `PEARL.spec`
    - `build_exe.bat`
    - source audits under `tools/`
    - regression suite under `tests/`

## 3. Main shell

### `app/main_window.py`
Still the largest orchestration surface and the highest-risk module.

Approximate current size during the 1.1.3 audit:
- ~16.9k lines;
- one `MainWindow` class;
- hundreds of Qt slots/helpers.

It coordinates:
- top-level tabs;
- market monitor;
- escalation list and navigation;
- Intel/Danger;
- map;
- ESI characters and locations;
- Pathfinder;
- updater;
- Preview integration;
- timers;
- history;
- Teamwork and Industrialist tab integration.

### Why it was not rewritten wholesale

Much of the class is connected by Qt signals, timers, persisted object names, compatibility aliases and old workflows. Replacing it in one pass would violate the project's highest-priority rule: preserve behavior.

The 1.1.3 strategy is therefore strangler-style:
- extract pure logic first;
- centralize repeated UI policy;
- move expensive I/O away from the GUI thread;
- keep compatibility names/re-exports;
- progressively reduce orchestration responsibility.

### Extracted from MainWindow in 1.1.3

#### `app/market_logic.py`
Pure market/reply parsing and decision helpers.

#### `app/localization.py`
Language and primary-region helpers.

#### `app/navigation_helpers.py`
Route segment helper(s) that do not require Qt state.

This keeps the former import surface available where compatibility requires it.

## 4. Shared UI system

### `app/ui_theme.py`
Central visual/density policy.

Purpose:
- preserve PEARL's dark green/gold identity;
- make the HUD denser without reducing semantic information;
- prevent translation length from forcing oversized tabs;
- standardize controls that were previously styled independently.

Owns:
- common spacing metrics;
- group-box density;
- buttons and line edits;
- tab dimensions/elision;
- table density;
- splitters;
- scrollbars;
- state selectors used by map/market/Intel UI.

### `app/ui_widgets.py`
Shared behavior components.

Owns:
- wheel-safe combo boxes;
- wheel-safe spin boxes;
- compact status label;
- completer behavior.

Systemic rule:
If wheel behavior changes, change it here and retest all consumers rather than patching Teamwork/Industry/Map separately.

## 5. Persistence and data isolation

### Production profile
`%LOCALAPPDATA%\PlunderPEARL`

PEARL 1.1.6 reads and writes the established production profile directly. The former `PlunderPEARL-Test` profile is obsolete and is not imported automatically.

### `app/app_paths.py`
All production data paths are centralized here.

Production-owned files include:
- `config.json`;
- `config.bak`;
- `universe_data.json`;
- `teamwork_ledger.json`;
- Teamwork backup/monthly folders;
- updater state;
- `pearl.log`;
- `pearl-crash.log`.

### Legacy first-run migration
If `%LOCALAPPDATA%\PlunderPEARL\config.json` does not exist, `ConfigStore` may import the older PEA `%LOCALAPPDATA%\PlunderEscalationAlert\config.json` once and save it into the production profile. No PEARL-TESTE profile is consulted.

### `app/config.py`
Central JSON settings store.

1.1.3 reliability behavior:
- temporary-file replacement remains atomic;
- last known good config is maintained in `.bak`;
- corrupt primary config can recover from backup;
- redundant writes are suppressed if serialized data did not change;
- old migrations remain in place.

Configuration changes must be reviewed across:
`DEFAULT_CONFIG -> load -> migrations -> runtime consumer -> save -> import/export/reset -> tests`.

## 6. Chatlog flow

### `app/chatlogs.py`
Reads EVE chatlogs with bounded header reads and incremental tails.

1.1.3 adds a combined discovery pass:

`directory scan -> recent files -> header read -> channels + Listener names`

Previously different consumers could independently scan the same directory for channels and character names.

### GUI flow

`refresh requested -> BackgroundTaskHub(chatlog_discovery) -> worker scans -> GUI completion applies channels/cache`

The GUI thread does not perform the full discovery scan.

## 7. Background execution

### Principle
Qt widgets are GUI-thread-only. File/network/CPU work should run through existing background infrastructure where possible, then deliver bounded completion work back to Qt.

### `BackgroundTaskHub`
Used by the main shell for network/cache/discovery work.

Important release contract inherited from Preview freeze work:
- do not allow a large burst of completion callbacks to monopolize the GUI event loop;
- long completion callbacks are diagnostic events;
- location updates should update only dependent UI rather than globally rebuilding unrelated controls.

## 8. Preview / multibox

### `app/preview_tool.py`
High-risk Windows-specific module. All managed EVE foreground changes must converge here through `PreviewManager`; feature dialogs must not activate clients directly.

### `app/preview_input_safety.py`
Pure, platform-independent input-neutrality gate used before every managed-client foreground hand-off.

Provides:
- EVE window enumeration;
- DWM thumbnails;
- crop profiles;
- saved layouts;
- direct/shared hotkeys;
- hotswap/cycle;
- custom windows;
- active-client border;
- mouse-only thumbnail manipulation.

### Current stable Preview interaction contract — P0 input boundary
- thumbnails themselves remain mouse-only and non-focusable;
- Ctrl/Alt/Shift/Win do not modify thumbnail semantics;
- direct/shared hotkeys may be reused by multiple clients;
- offline client profiles retain settings;
- unrelated desktop windows must not become managed EVE clients;
- a hotkey/click records only **intent** to switch; it must not change foreground from inside `WM_HOTKEY` or while the thumbnail mouse button is still down;
- every managed-client switch waits until **all keyboard keys and mouse buttons** are released continuously for at least 60 ms;
- any new input during that settle period resets the gate; a request still blocked after 3 seconds is cancelled;
- the final activation attempt is `SetForegroundWindow` only (plus restore if minimized) and must be verified before UI/minimize bookkeeping;
- `AttachThreadInput`, `SetFocus`, `SetActiveWindow`, `BringWindowToTop`, artificial activation sleeps and synthetic keyboard recovery are forbidden in managed-client switching;
- if Windows refuses foreground activation, PEARL leaves the current client untouched rather than forcing focus;
- crop/configuration dialogs cannot bypass `PreviewManager` to activate a client;
- a hotkey handled by the low-level fallback is consumed for its complete key-down/auto-repeat/key-up lifecycle; only non-Preview keys continue to the foreground application.

### Flow

`hotkey or thumbnail intent -> PreviewManager pending request -> all keyboard/mouse input released -> 60 ms continuously neutral -> SetForegroundWindow -> verify target foreground -> inactive-client minimization / active border / map/UI bookkeeping`

There is deliberately no force-focus fallback. Safety is preferred over a switch that Windows refuses.

## 9. Map / Intel / Danger

### Map engine
`app/map_tool/widget.py`

Responsibilities:
- universe/region scenes;
- zoom/pan;
- system nodes and route lines;
- live metric overlays;
- tactical icons;
- route/connection rendering.

### Live data
`app/map_live_data.py`

Includes:
- public map metrics;
- Incursion normalization;
- Metaliminal Storm parsing/tracking;
- related external-data normalization/cache.

### Visual semantic contract
- Incursion: skull/hostile threat;
- Storm: lightning cloud/environmental phenomenon;
- Thera/Turnur: warning emblem plus existing semantic ring;
- tactical-icon scale/offset/spacing are one connected setting family;
- map help/legend must describe any new map category;
- detached map uses the same scene but does not duplicate fixed main-map help UI.

### Intel
Intel selected channels, trigger patterns, clear/ignore patterns, Danger characters and sound choices are persistent and auto-saved. A startup refresh must never overwrite persisted selections merely because a list widget is not populated yet.

## 10. Market and escalation flow

Typical chat flow:

`EVE writes log -> incremental chat reader -> monitored channel profile -> matcher -> offer/history state -> regional sound gate -> map/event UI`

Important distinction:
- recognized offers may be shown/history-tracked outside the selected sound region;
- selected region governs regional sound/monitoring behavior;
- ignored systems remain ignored;
- acquisition outside monitoring is permitted and visually differentiated.

### Copied EVE Locations
Separate import path, preserving manual-entry behavior.

Flow:
`clipboard TSV -> tolerant label parser -> preview table -> validation/dedup -> active escalation`

Identity of a copied ping is not just its solar system. Multiple real escalations may exist in one system.

Bookmark `Expiry` belongs to the bookmark only and is never used as escalation lifetime.

## 11. Navigation / routing / fuel

### `app/navigation.py`
Core graph/routing data structures and planners.

### `app/navigation_helpers.py`
Extracted low-state helper(s).

### `app/fuel.py`
Jump/fuel calculations and ship profiles.

Key contract:
- gate route and jump/Black Ops behavior remain separate where the UI promises separate profiles;
- cyno/conduit rules must be respected;
- route display, waypoint sending, map highlight and fuel accounting are connected consumers of route state.

## 12. ESI

### `app/esi_settings.py`
Authenticated scope contract.

PEARL 1.1.6 intentionally uses the exact stable PEARL 1.1.0 ESI scope file.

Current authenticated scope count: 14.

No scope may be changed without:
1. code audit;
2. `PEARL-ESI-SCOPES.md` update;
3. explicit release notice.

### ESI-dependent areas
- location;
- mail;
- contacts;
- fleet;
- assets;
- skills;
- blueprints;
- industry jobs;
- structure search/details;
- waypoint UI.

## 13. Teamwork

### Main components
- `teamwork.py`: calculations/netting;
- `teamwork_widget.py`: UI;
- `teamwork_ledger.py`: history and settlement persistence;
- receipt/export helpers.

Connected-state requirements:
- active run state;
- participants;
- payer(s);
- finished/failed escalation state;
- ledger archive;
- monthly export;
- EVE Mail receipt.

Archive contract:
history snapshot must succeed before completed active escalations are removed from the active source.

## 14. Industrialist

The Industrialist workflow remains deliberately modular because it is already one of the better-separated parts of PEARL.

Major connected concepts:
- product/blueprint;
- ME/TE;
- production quantity;
- character skills;
- station profiles;
- category-specific production/reaction/reprocessing locations;
- material warehouse/assets;
- acquired materials;
- mining/reprocessing;
- market estimates;
- logistics;
- industry jobs.

The refactor keeps practical compact minimum widths while preserving full dropdown contents/tooltips.

## 15. Update system

The updater and GitHub release parsing remain part of the stable feature set.

Release notes should contain:

`### Update highlights`

The updater may display a bounded list of bullets from that section.

PEARL 1.1.6 uses the normal stable updater channel. Only releases tagged `vX.Y.Z` are eligible for automatic update discovery.

## 16. Build and packaging

### `PEARL.spec`
Production executable name:
`PEARL`

### `build_exe.bat`
Expected Windows output:
`dist\PEARL.exe`

Build gate includes source/import checks before PyInstaller and frozen WebView2 probes afterward.

Important frozen resources:
- Qt/PySide resources;
- icons/images/map icons;
- WebView2/.NET bridge files required by Pathfinder;
- dynamic imports covered by build checks.

## 17. Functional inventory / regression checklist

Every item below is considered preserved functionality unless explicitly documented otherwise.

### Core shell
- startup splash;
- tray/minimize behavior;
- update checks;
- language switching;
- persistent window/splitter configuration;
- logs and diagnostics;
- donation/release links.

### Escalations / market
- multi-channel monitoring;
- channel sound profiles;
- faction/type triggers;
- tolerant 10/10 notation;
- active offers;
- acquisition;
- timers/expiry;
- manual escalation creation;
- copied Locations import;
- active escalation history;
- price/investment/profit tracking.

### Navigation
- A>B routes;
- escalation routes;
- regional-gate mode;
- Ansiblex;
- Pharolux;
- Black Ops/cyno/conduit;
- fuel estimates/accounting;
- waypoint sending;
- favorites;
- route persistence.

### Intel / Danger
- channel selection;
- trigger/clear/ignore/always-trigger rules;
- history;
- sound;
- Danger characters;
- jump radius;
- map markers.

### Map
- region/universe view;
- detached view;
- follow active character;
- zoom/pan/search;
- layers;
- live metrics;
- sovereignty/ADM;
- kills/pods/activity;
- routes;
- Pathfinder connections;
- Thera/Turnur;
- observatory/WH;
- ice;
- Incursions;
- Metaliminal Storms;
- tactical icon calibration;
- help legend.

### Preview / multibox
- live DWM thumbnails;
- layouts;
- crops;
- profiles;
- direct/shared hotkeys;
- hotswap/cycle;
- offline profile retention;
- active border;
- custom windows;
- mouse-only thumbnail interactions;
- Lite Mode behavior.

### ESI / mail
- character login;
- location;
- contacts;
- assets;
- skills;
- blueprints;
- industry jobs;
- structure access;
- mail read/send;
- navigation destination.

### Teamwork
- members;
- run escalations;
- payer selection;
- split/net settlement;
- reimbursements/tax logic;
- bulk member replacement;
- bulk remove;
- history/archive;
- receipts;
- Discord copy;
- CSV/Excel/monthly flows.

### Industrialist
- Production;
- Mining/collection;
- Logistics;
- blueprints;
- ME/TE;
- station profiles;
- rigs/bonuses;
- assets by location;
- acquired items;
- mining/reprocessing;
- PI/reactions/material chains;
- market valuation;
- jobs;
- copy/multibuy outputs.

## 18. Critical risk areas

### P0
- corruption or overwrite of stable/user persistence;
- ESI token/config loss;
- Teamwork history loss;
- window/input freezes or modifier/key-state leakage caused by foreground switching across physical input boundaries.

### P1
- GUI-thread disk/network work;
- Preview foreground/hotkey regressions;
- startup settings being overwritten before widgets are populated;
- updater/build frozen-only breakage.

### P2
- `MainWindow` size/coupling;
- repeated source-level UI policies;
- version identity duplicated outside runtime profile;
- tests that assert implementation location rather than behavior/contract.

### P3
- compactness consistency;
- translations producing width pressure;
- tooltips/help missing when map categories are added.


### Production release channel

PEARL 1.1.6 is back on the normal updater channel. Stable GitHub releases use `vX.Y.Z` tags, which are the only tags accepted by the updater.

## 19. Refactor direction after 1.1.4

Do not split `MainWindow` merely to reduce line count.

Preferred order:
1. pure logic modules;
2. background/service boundaries;
3. feature controllers with explicit state inputs/outputs;
4. UI panels only when their dependencies are known;
5. replace giant widget tables with model/view only where profiling shows a real benefit.

The stable behavior is always more important than an aesthetically elegant class diagram.


### Copied Locations import flow (1.1.4)

`User copies EVE Locations rows → clicks Import copied Locations → current clipboard replaces previous hidden buffer/preview → location_clipboard_preview_rows() builds the read-only table → user confirms recognized escalations → parse_locations_clipboard() → duplicate identity check → add_history()`

Duration recognition is deliberately independent from escalation-type recognition and supports `+`/hour notation variants. Bookmark `Expiry` is never an escalation-timer source; `Date` remains the source timestamp.

### Windows item-view palette contract (1.1.4)
All QList/QTree/QTable views use explicit PEARL colors for Base, AlternateBase, normal text, selected text/background and disabled text. This is applied at QApplication scope as well as MainWindow scope because native top-level popups/dialogs on Windows may otherwise inherit `windowsvista` light-palette roles. Feature code may still assign semantic row backgrounds/foregrounds; selection remains globally readable.

### Detached map opacity persistence (1.1.4)
`detached_map_background_opacity` is a local UI preference in `ConfigStore` with range 0..100. Slider changes save immediately, `MainWindow.save_settings()` persists the current visible slider again on normal close/minimize flows, and startup reads the exact persisted value without treating zero as false/missing. The escalation transfer import/export intentionally does not include this setting because it is a machine/UI-layout preference rather than escalation data.


### Production runtime contract (1.1.6)
`runtime_profile.py` is the single source for PEARL product identity, stable channel, `%LOCALAPPDATA%\PlunderPEARL`, single-instance names, `PEARL.exe`, WebView2 profile and versioned User-Agent. Test-only bootstrap/sanitization paths are intentionally absent.


### Preview input-neutral foreground contract (1.1.6)

`InputNeutralityGate` is intentionally pure logic. `PreviewManager.activate_client()` creates a pending request instead of changing the OS foreground immediately. The manager polls physical virtual-key state (keyboard and mouse), requires a 60 ms continuous all-clear period, then performs exactly one conservative activation attempt. Any new physical input resets the all-clear timer. A request expires after 3 seconds.

The purpose is not to manufacture a clean modifier state. PEARL must **never synthesize key-up/key-down events** to repair keyboard state. Instead it avoids moving the EVE input boundary until the user has physically released all input. This guarantees that `Ctrl`/`Alt`/`Shift`/Win and `F1`-`F12` down/up events are not intentionally split across two EVE clients by PEARL.

Source regression tests treat calls to `AttachThreadInput`, `SetFocus`, `SetActiveWindow`, `BringWindowToTop`, synthetic keyboard APIs, foreground changes inside `WM_HOTKEY`, or feature-dialog activation bypasses as failures. Windows-only manual testing still remains mandatory for DWM/foreground behavior before release.


## Preview native switch runtime (1.1.7)

`app/preview_switch_runtime.py` is the latency-critical foreground engine. It owns no Qt objects. `GlobalKeyboardHook` resolves switching hotkeys from a thread-safe HWND routing snapshot and submits them directly to `PreviewSwitchRuntime`; this path does not enter the PEARL GUI event loop. `PreviewSwitchRuntime` waits only while physical input is actually down, polls at ~1 ms, performs one conservative `SetForegroundWindow`, and reports completion asynchronously. Pending requests are latest-wins while blocked by physical input, so rapid switching cannot create a delayed backlog.

Qt `PreviewDisplay`/DWM widgets remain GUI-thread objects because Qt widgets are not thread-safe. Thumbnail activation is emitted on left-button release. Active-border/topmost/map bookkeeping follows the native switch asynchronously and must never be moved back in front of the foreground transaction. The retired `preview_input_safety.py` 60 ms gate must not be reintroduced.


## Preview visual continuity / hidden-window discovery (1.1.8)

`PreviewSwitchRuntime` remains the only latency-critical foreground path and is deliberately unchanged. `PreviewManager._effective_foreground()` filters transient Win32 zero samples from Qt-side visibility/active-state decisions. `DwmThumbnail` keeps a native registration through isolated update failures and only marks it stale after repeated failures. `PreviewClientWatcher` is a daemon observer that enumerates EVE HWND metadata outside Qt; it never touches a widget or DWM handle and emits only a queued rescan request.

Flow for a new EVE client while PEARL is hidden:

`watcher thread detects HWND signature change → clientScanRequested (queued) → debounce → refresh_clients on Qt thread → create/update PreviewDisplay/DWM`

## Industrial SDE resume contract (1.1.8)

`Calculate → capture type_id/category/quantity/ME/TE → SDE refresh/build if needed → reopen IndustryDatabase → rebuild catalog → restore exact type_id → resume the pending calculation on the Qt event loop`. A database refresh may rebuild selectors, but it must not consume the user's Calculate intent.

## Mining multi-location raw-stock contract (1.1.8)

Mining stores four persistent location sets: asteroid ore, moon ore, ice and gas. The selector consumes `IndustryWidget.inventory_by_location()` from the existing ESI assets cache. `IndustryDatabase.mining_products()` provides a batch Asteroid-category catalog so locations can be classified without per-asset SQL queries. Locations with stock for the selected category sort first and are visually highlighted.

For asteroid/moon/ice, `source_family_name()` and `variants_by_family()` keep base, grade and compressed variants in one mining family while each SDE source retains its own actual reprocessing outputs. For gas, raw and `Compressed <gas>` asset quantities are gathered from the selected locations, then compressed gas is converted through `gas_decompression_efficiency()` before reducing the mining deficit.


## Preview immediate-switch / optional recovery contract (1.1.9)

Critical path:

`RegisterHotKey/LL fallback -> native immutable hotkey routing -> PreviewSwitchRuntime -> physical-input filter -> one SetForegroundWindow -> queued Qt visual bookkeeping`

- Plain Preview-owned hotkeys pass their main VK as `ignored_vks` so the switch does not wait for the key-up of NumPad/direct switching keys.
- Modified hotkeys do not receive this exemption; Ctrl/Alt/Shift/Win remain physical blockers. Mouse buttons and unrelated keys remain blockers.
- Runtime requests remain latest-wins; no delayed switch backlog is permitted.
- The switch runtime never touches QWidget or DWM.
- Windows `foreground=0` after an accepted SetForegroundWindow is treated as a transient undefined sample rather than a switch failure.
- Global hotkeys are the production default; the optional context-only setting can restrict them back to EVE/PEARL.
- `scan_timer`, `focus_timer`, `watchdog_timer` and the 30 ms foreground retry are recovery-only and stay stopped unless DWM recovery is enabled.
- `WindowsEventBridge` and `PreviewClientWatcher` remain event/structure sources; the watcher is required to discover clients while the PEARL shell is hidden.
- `frame_refresh_timer` is GUI-thread-only and may refresh visible DWM relationships at Off/5/12/24/30/60. It must never enter the foreground-switch transaction.

## Preview DWM continuity / Intel low-latency contract (1.1.10)

### Preview visual path

`PreviewDisplay QWidget host (native opacity 1.0) -> DWM thumbnail registration -> DWM thumbnail opacity/profile -> independent name overlay`

- `PreviewSwitchRuntime` and the 1.1.9 native foreground transaction remain unchanged.
- Minimize/restore or PEARL activation must not force a healthy DWM thumbnail registration to be destroyed/recreated.
- Qt top-level opacity is intentionally not used on the DWM destination host because Windows may turn it into a layered window whose DWM thumbnail surface can disappear while the separate overlay remains visible.

### Chat/Intel runtime path

`EVE appends chatlog line -> ChatMonitorWorker ~100 ms incremental tail -> dedicated intel_message_found -> process_intel_message -> classify/rules -> immediate eligible sound -> history/map event -> debounced config persistence / coalesced map refresh`

Session discovery has two tiers:
- lightweight filename watch every ~0.5 s, with targeted header retry for newly-created files;
- bounded 120-file recovery discovery only as a rare fallback.

Startup monitoring may preserve enabled saved channel profiles until async channel discovery finishes. Only a genuinely invalid manual start after discovery should show the invalid-channel warning.

