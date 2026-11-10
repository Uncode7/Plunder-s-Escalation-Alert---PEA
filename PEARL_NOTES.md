# PEARL 1.1.10 refactor contract

PEARL 1.1.0 remains the preserved historical fallback. PEARL 1.1.10 preserves the 1.1.9 immediate/global Preview switching runtime unchanged. Preview foreground switching remains a P0 input boundary; thumbnail/Intel fixes must never reintroduce an activation cooldown, focus-forcing API, or synthetic keyboard input. The shared theme module must reproduce the established PEARL visual language rather than introduce a second one.

The map toolbar is the intentional visual exception: its Region selector must remain 440–560 px and must be exempt from MainWindow's generic flexible-combobox pass. Search / Locate / Fit map / Refresh are placed after a stretch so the free toolbar area separates them from Region selection and moves them toward the fixed `?` help control.


## 1.1.10 Preview/Intel stability contract

- The 1.1.9 `PreviewSwitchRuntime`, hotkey routing and input-filter semantics are not part of this refactor and must remain unchanged.
- DWM destination host windows remain Qt-opacity `1.0`; Preview image opacity belongs to `DwmUpdateThumbnailProperties` and the name overlay owns its own opacity. Avoid `setWindowOpacity(profile opacity)` on the DWM host.
- `PreviewDisplay.showEvent()` must not force a DWM unregister/register cycle. Healthy registrations survive PEARL minimize/restore and desktop foreground changes.
- Startup monitoring may use saved enabled `channel_profiles` before asynchronous chatlog discovery populates the channel table. A missing table during discovery is not an invalid-channel condition.
- Normal chat monitoring target cadence is 100 ms (500 ms Lite). Filename-only chatlog session discovery is ~0.5 s and must not run a full 600-file discovery on every poll.
- New session files may exist before their EVE header is complete; retry targeted adoption briefly instead of waiting for the long fallback discovery.
- Intel and market runtime delivery use separate worker signals. Intel sound eligibility is evaluated and the sound is claimed before history/map/persistence work.
- Runtime Intel history/map config writes use `save=False` and a short debounced save. Map refreshes are coalesced so a burst of Intel lines cannot queue a separate forced scene refresh for every line.
- Existing Intel rules, Clear/Ignore/Always Trigger semantics, sound volume and repeat cooldown remain behaviorally unchanged.
- No authenticated ESI scope changes; total remains 14.

## 1.1.9 immediate-switch contract

- The hotkey thread resolves direct/shared/cycle targets without entering Qt.
- `PreviewSwitchRuntime` is the only switch arbitrator and the managed runtime still performs one `SetForegroundWindow` attempt.
- For an unmodified Preview-owned hotkey, only that hotkey's main VK may be ignored by the physical-input gate so foreground can move on key-down instead of waiting for key-up. Modifiers and unrelated keyboard/mouse buttons remain blockers.
- `SetForegroundWindow` success is trusted through a transient `foreground=0`; later WinEvents reconcile visual state without retrying focus.
- Hotkeys are global by default; context-only registration is optional.
- 500 ms focus polling, full periodic client scan and DWM watchdog run only when DWM recovery is enabled. The lightweight structural client watcher remains active for hidden/minimized PEARL discovery.
- Preview refresh selection persists as Off/5/12/24/30/60, default 24. It controls PEARL's DWM-property refresh pulse, not the EVE client's own render loop.
- No focus-forcing API or synthetic key recovery may be reintroduced.


## 1.1.4 Windows visual compatibility / map-opacity contract

All item views with row coloring or alternating rows must remain readable independently of the native Windows palette. `QListWidget/QListView`, `QTreeWidget/QTreeView` and `QTableWidget/QTableView` explicitly own normal, alternate, selected and disabled foreground/background roles through the central PEARL stylesheet. Do not rely on `windowsvista`/Windows theme palette roles for row text contrast.

The central stylesheet is applied at QApplication scope so top-level dialogs/popups receive the same visual contract. Feature-specific QSS may override semantic colors but must provide a readable selected foreground whenever it overrides selection background.

`detached_map_background_opacity` is a local UI/display preference and must persist exactly across restarts, including valid value 0. Slider change and normal close/save are both persistence paths. The escalation transfer payload intentionally does not carry this preference because it is machine/layout state rather than escalation data.


# PEARL 1.1.6 refactor contract

PEARL 1.1.6 is the normal production continuation of the completed 1.1.x refactor and adds the current Preview input-neutrality contract. The connected-change rule remains mandatory: every change must be reviewed across UI, state, persistence, translations, tooltips/help, integrations, build and regression tests where applicable.

# PEARL 1.1.0 connected-change contract

PEARL 1.1.0 keeps the connected-change rule as a project-wide requirement: any change must be reviewed across the surrounding category, including UI, data flow, persistence, tooltips/help, map/layers, translations, tests and dependent behavior where relevant.

The map region selector must never collapse below a readable width after being reparented into MainWindow. Tactical map emblems remain one connected category with shared calibration, non-overlapping layout, layers, tooltips and fixed-map help.

For Preview, the P0 contract is `switch intent -> native worker -> physical input release if needed -> immediate verified SetForegroundWindow -> asynchronous UI bookkeeping`. There is no artificial settle/cooldown window. `WM_HOTKEY` must only report switch intent; it must never change foreground while a hotkey chord can still be physically pressed. Thumbnail presses use the same gate, so foreground cannot move before the mouse button is released. Any keyboard key or mouse button appearing during the 60 ms settle period resets the gate; an unresolved request expires after 3 seconds.

Managed-client activation must not use `AttachThreadInput`, `SetFocus`, `SetActiveWindow`, `BringWindowToTop`, activation sleeps, `SendInput`, `keybd_event`, `SetKeyboardState` or synthetic key-up recovery. If Windows refuses `SetForegroundWindow`, do not force the switch. `CropSelectionDialog` and other feature dialogs must not activate EVE directly; all such requests go through `PreviewManager`. A Preview hotkey handled by the low-level fallback must consume its complete main-key down/repeat/up lifecycle; never pass an orphan auto-repeat or key-up to EVE after consuming the matching key-down. Preview thumbnails remain mouse-only and non-focusable. Authenticated ESI scopes remain 14.

# PEARL 1.0.7 Industrialist/stability contract

Industrial Works is a location-aware production workspace. A production-category station is both the facility profile used for bonuses and the physical warehouse expected to supply that category. Assets in other configured locations remain usable for planning only when Logistics explicitly accounts for the transfer; PEARL must never silently treat scattered stock as colocated.

Physical station profiles persist by ESI location ID, including detected structure type/system/security, user-selected rigs, facility tax and manual bonus overrides. Official structure role values remain recoverable with **Restore official values**. Blueprint ESI data may provide ME/TE and BPC run availability, while active personal jobs are treated as incoming stock at their actual output location.

Financial planning keeps two meanings separate: economic material value prices all base inputs including owned stock, while ISK to finish prices only missing inputs plus estimated installation fees. Job fees use CCP adjusted prices for EIV, current system cost indices, structure cost modifiers, facility tax and the SCC surcharge; Alpha clone tax is not assumed.

Industry configuration dialogs must remain modeless so the Preview Tool is always usable. The historical 1.0.6/1.0.7 focus implementation (including `SetFocus`/`AttachThreadInput` fallback behavior) is retained only as release history and is **superseded by the PEARL 1.1.6 P0 Preview contract above**. It must not be reintroduced into current code.

Authenticated ESI scopes in 1.0.7: **14** (unchanged from 1.0.0). New scopes are `esi-characters.read_blueprints.v1` and `esi-industry.read_character_jobs.v1`; existing characters require one ESI reconnect to grant them.

## Preserved 0.9.8/0.9.9 Industrial Works contract

Production and Mining share one production plan and one selected ESI inventory snapshot. Final item/quantity edits are only applied when **Calculate chain** is pressed. Heavy Production/Mining calculations stay off the GUI thread. Background ESI/asset refresh is silent and must not show/hide progress widgets or move the layout; visible progress is reserved for explicit user actions.

Mining only auto-selects predictable normal sources. Border/A0 ores (Ducinium, Eifyrium, Mordunium, Ytirium) and Spodumain remain available as reference/SDE data but are never chosen automatically. Prismaticite and Unrefined Mineral mechanics remain excluded. Space filters prefer normal sources and use the Where to obtain view for outside-space alternatives; null-sec Tritanium can explicitly mention ratting-loot reprocessing as a practical alternative.

Raw ore/ice estimates use the selected reprocessing station profile, rig/security modifiers, manual reprocessing implant, ESI Reprocessing + Reprocessing Efficiency and the current grouped ore/moon/ice processing skill for each family. The grade selector uses non-compressed variants and the selected grade name is shown directly in the Mining table.

Gas is a first-class collection resource. Raw gas already owned is handled by the Production inventory-aware chain; compressed gas stock is additionally converted with the selected refinery's gas decompression bonus plus the character's ESI Gas Decompression Efficiency. Fullerites are treated as wormhole gas; Mykoserocin as k-space gas; Cytoserocin as low/null-oriented gas for the broad space filter.

Copy actions use tab-separated Item/Quantity as the first two fields with raw integer quantities and no translated section headers, making the clipboard usable in Excel and EVE Multi-Buy. Construction copies may contain additional tab-separated production columns after the first two fields.

Station profiles/favorites remain persistent per location. Known Upwell structure types may be detected from ESI structure type data, while rigs remain user-configured.

Authenticated ESI scopes in 0.9.8: 12. No scope changed in this release.

## Preserved route contract
The cyno travels independently by gates/Ansiblex while the conduit/Black Ops route remains a separate output.
## 1.0.7 Intel persistence and first-run map layout

Intel/Danger monitored-channel choices are persistent configuration. A global save that runs before chat discovery must preserve the stored Intel channel selection until the Intel list has actually been populated. Intel rules, sound selection, channel selection and Danger controls save automatically; there is no manual Intel save button.

The map workspace applies first-open defaults only when no splitter layout existed at process startup. The intended initial proportions are approximately 15% Intel/ZKill, 60% map and 25% route/panel controls, while ZKill and Intel share their left column evenly. Generic saves during startup must not promote hidden-tab geometry to a user preference. Once a real saved layout exists, the user's splitter sizes remain authoritative.


## 1.1.8 stable Preview / Industrialist contract

- `PreviewSwitchRuntime` is unchanged as the foreground/input transaction boundary. Visual state may lag behind switching; it must never be allowed to delay switching.
- A transient `GetForegroundWindow()==0` is not an instruction to hide previews or clear the active client. Keep the last valid foreground until Windows supplies another non-zero HWND.
- Transient `DwmUpdateThumbnailProperties` failures are retried on the existing registration. Recreate a DWM thumbnail only after repeated failure proves the handle stale.
- New EVE-window discovery must remain off the Qt/DWM thread. `PreviewClientWatcher` may observe HWND metadata only and must hand actual UI refresh back through a queued Qt signal.
- An Industrial SDE refresh must preserve product type ID, category, quantity, ME and TE; a Calculate request made before SDE readiness must resume automatically after refresh rather than require a second click.
- Mining storage location selections are persistent and category-specific (`asteroid`, `moon`, `ice`, `gas`). Asset locations containing the category are presented first and highlighted.
- Ore/moon/ice raw and compressed variants remain in the same mining family for stock accounting. Gas compressed stock is not 1:1 raw stock and must continue through `gas_decompression_efficiency()`.
- These features use the existing asset scope only; no ESI scope change is permitted without the normal scope-file/update notice process.
