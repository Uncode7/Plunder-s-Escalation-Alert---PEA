<<<<<<< HEAD
# PEARL 1.1.0 connected-change contract

PEARL 1.1.0 keeps the connected-change rule as a project-wide requirement: any change must be reviewed across the surrounding category, including UI, data flow, persistence, tooltips/help, map/layers, translations, tests and dependent behavior where relevant.

The map region selector must never collapse below a readable width after being reparented into MainWindow. Tactical map emblems remain one connected category with shared calibration, non-overlapping layout, layers, tooltips and fixed-map help.

For Preview, the critical hotkey path is `WM_HOTKEY -> native foreground switch -> Qt notification`. The Qt event loop must not sit between the physical hotkey and the EVE foreground transfer. The primary WM_HOTKEY path must not use `AttachThreadInput`, `SetFocus`, `SetActiveWindow`, `BringWindowToTop`, sleeps or delayed retries. Those mechanisms may exist only in the separate fallback path used by thumbnail activation or exceptional native failure. Active border/map-follow UI is updated immediately after the native foreground change and native WinEvent notifications also update the border before heavier coalesced Preview work.

Preview thumbnails remain mouse-only and non-focusable. Ctrl/Alt/Shift do not modify thumbnail behavior. Authenticated ESI scopes remain 14.

# PEARL 1.0.7 Industrialist/stability contract

Industrial Works is a location-aware production workspace. A production-category station is both the facility profile used for bonuses and the physical warehouse expected to supply that category. Assets in other configured locations remain usable for planning only when Logistics explicitly accounts for the transfer; PEARL must never silently treat scattered stock as colocated.

Physical station profiles persist by ESI location ID, including detected structure type/system/security, user-selected rigs, facility tax and manual bonus overrides. Official structure role values remain recoverable with **Restore official values**. Blueprint ESI data may provide ME/TE and BPC run availability, while active personal jobs are treated as incoming stock at their actual output location.

Financial planning keeps two meanings separate: economic material value prices all base inputs including owned stock, while ISK to finish prices only missing inputs plus estimated installation fees. Job fees use CCP adjusted prices for EIV, current system cost indices, structure cost modifiers, facility tax and the SCC surcharge; Alpha clone tax is not assumed.

Industry configuration dialogs must remain modeless so the Preview Tool is always usable. Preview left-click activation is modifier-neutral: Ctrl/Alt/Shift must not minimize or reinterpret a thumbnail click. Preview activation must never use synchronous cross-process `BringWindowToTop`. In 1.0.6, primary hotkey delivery uses Windows `RegisterHotKey`/`WM_HOTKEY`; `SetForegroundWindow` + `SetFocus` is allowed because the user's freeze telemetry showed `SetFocus` sub-millisecond while `BringWindowToTop` caused the multi-second stalls. The fallback may attach the PEARL thread to foreground and target input queues only for the immediate activation attempt and must detach both immediately. The hotkey message loop remains on its own Win32 thread so a Qt/UI stall cannot delay system keyboard processing.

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
=======
# PEARL 1.0.6 Industrialist/stability contract

Industrial Works is a location-aware production workspace. A production-category station is both the facility profile used for bonuses and the physical warehouse expected to supply that category. Assets in other configured locations remain usable for planning only when Logistics explicitly accounts for the transfer; PEARL must never silently treat scattered stock as colocated.

Physical station profiles persist by ESI location ID, including detected structure type/system/security, user-selected rigs, facility tax and manual bonus overrides. Official structure role values remain recoverable with **Restore official values**. Blueprint ESI data may provide ME/TE and BPC run availability, while active personal jobs are treated as incoming stock at their actual output location.

Financial planning keeps two meanings separate: economic material value prices all base inputs including owned stock, while ISK to finish prices only missing inputs plus estimated installation fees. Job fees use CCP adjusted prices for EIV, current system cost indices, structure cost modifiers, facility tax and the SCC surcharge; Alpha clone tax is not assumed.

Industry configuration dialogs must remain modeless so the Preview Tool is always usable. Preview left-click activation is modifier-neutral: Ctrl/Alt/Shift must not minimize or reinterpret a thumbnail click. Preview activation must never use synchronous cross-process `BringWindowToTop`. In 1.0.6, primary hotkey delivery uses Windows `RegisterHotKey`/`WM_HOTKEY`; `SetForegroundWindow` + `SetFocus` is allowed because the user's freeze telemetry showed `SetFocus` sub-millisecond while `BringWindowToTop` caused the multi-second stalls. The fallback may attach the PEARL thread to foreground and target input queues only for the immediate activation attempt and must detach both immediately. The hotkey message loop remains on its own Win32 thread so a Qt/UI stall cannot delay system keyboard processing.

Authenticated ESI scopes in 1.0.6: **14** (unchanged from 1.0.0). New scopes are `esi-characters.read_blueprints.v1` and `esi-industry.read_character_jobs.v1`; existing characters require one ESI reconnect to grant them.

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
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
