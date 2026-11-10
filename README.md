# PEARL 1.1.10

**PEARL - Plunder's Escalation Alerts, Routes and Locals** is the production continuation of PEA. Version 1.1.10 preserves the 1.1.9 instant Preview switching path while hardening DWM thumbnail continuity, startup channel restoration and the Intel detection/alert pipeline.



## PEARL 1.1.10

PEARL 1.1.10 keeps the proven 1.1.9 foreground-switch runtime unchanged and focuses on visual continuity plus low-latency Intel monitoring.

- Preview DWM host windows remain natively opaque; user opacity is applied through DWM thumbnail properties and the separate name overlay, avoiding layered-window disappearance when PEARL is minimized or inactive.
- Showing a Preview window no longer force-unregisters/re-registers an otherwise healthy DWM thumbnail.
- A saved monitored chat channel remains valid while asynchronous startup discovery is still loading, preventing the false **Select at least one valid chat channel** warning on startup.
- Intel polling is reduced to about 100 ms in normal mode (500 ms in Lite Mode).
- New EVE chatlog session files are detected by a lightweight filename watch every 0.5 s, with a short retry window for files whose header is still being written.
- Intel and market messages are routed independently at the worker boundary. Eligible Intel sound is triggered before history/map persistence work, while runtime JSON saves are debounced and map animation refreshes are coalesced.
- No authenticated ESI scope changes; total remains 14.

## PEARL 1.1.9

PEARL 1.1.9 focuses on the remaining Preview latency boundary. The native switch worker stays isolated from Qt/DWM bookkeeping, but a plain Preview-owned hotkey no longer waits for its own key-up before the EVE foreground hand-off. This makes sequences such as `1 → command → 2 → command → 3 → command` practical at human input speed while retaining modifier/input safety.

- Plain direct/shared/cycle hotkeys can hand foreground over immediately on hotkey press.
- Ctrl/Alt/Shift/Win and unrelated input still block a hand-off until released.
- Hotkeys are global by default and keep working while a browser or other desktop application is foreground.
- Managed minimized clients remain hotkey targets and are restored before activation.
- Periodic foreground polling/full scans/DWM watchdog are disabled unless **DWM recovery** is explicitly enabled.
- Normal operation remains event-driven and keeps the lightweight client watcher needed to discover EVE clients while PEARL is hidden.
- Preview refresh cadence is persistent with fixed Off/5/12/24/30/60 choices; default 24. DWM can only display frames the source EVE window is actually rendering.
- No authenticated ESI scope changes; total remains 14.

## PEARL 1.1.6 Preview input safety (historical; superseded by 1.1.7)

The Preview Tool no longer changes the foreground client from inside `WM_HOTKEY`, while a thumbnail mouse button is still down, or through a focus-forcing `AttachThreadInput` transaction. Hotkeys and thumbnail clicks now record only the intent to switch. `PreviewManager` waits until every keyboard/mouse virtual key is released continuously for 60 ms, then performs one conservative `SetForegroundWindow` attempt. If Windows refuses the foreground transfer or input never becomes neutral within 3 seconds, PEARL cancels the request rather than forcing focus.

PEARL never synthesizes `Ctrl`, `Alt`, `Shift`, Windows keys, `F1`-`F12`, or any other keyboard input as part of Preview switching. `AttachThreadInput`, `SetFocus`, `SetActiveWindow`, `BringWindowToTop`, artificial sleeps and synthetic key-up recovery are forbidden from the managed-client activation path. Crop/configuration dialogs also cannot bypass `PreviewManager` to activate a client directly.

This safety contract intentionally trades a small post-release switching delay for deterministic input ownership: a key/button pressed before or during a requested switch remains with the old foreground client, and the new client is not selected until input is neutral. If Windows forces a configured hotkey onto the low-level-hook fallback, the Preview-owned main key is consumed for its complete down/repeat/up lifecycle instead of leaking orphan repeat/key-up events to EVE.

No authenticated ESI scope was added, removed or changed; the total remains 14.

## PEARL 1.1.5 refactor

This release keeps the successful internal refactors and Windows fixes from the isolated TEST cycle while restoring the normal production identity: `%LOCALAPPDATA%\PlunderPEARL`, `PEARL.exe`, normal single-instance/autostart/log names, the production Pathfinder WebView2 profile and the stable updater channel. The TEST badge, stable-to-TEST bootstrap and test-only config sanitization paths are removed. Automatic update checks return to the production default.

No authenticated ESI scope was added, removed or changed; the total remains 14.

## PEARL 1.1.0 highlights

PEARL 1.1.0 promotes the recent map/Preview work into the next release line and fixes the last two issues reported during the 1.0.12 test round. The map region selector is now a genuinely fixed-width control calculated from the longest region name and the embedded toolbar reserves that width even after MainWindow reparents it, preventing names such as Tenerifis from being crushed.

Historical 1.1.0 behavior moved the foreground hand-off directly into the native `WM_HOTKEY` message thread. **This activation model is superseded by the 1.1.6 input-neutral safety gate above.** The historical 1.1.0 primary path used `SetForegroundWindow`, while thumbnail/failure handling could still reach an older focus transaction. In 1.1.6 that fallback is removed completely: every managed-client switch goes through the neutral-input barrier and no focus-forcing transaction is permitted.

The tactical map icons, active-client map focus, mouse-only thumbnails, Locations importer, Teamwork bulk controls, environmental overlays and all connected help/layer/persistence behavior from the 1.0.10-1.0.12 test rounds remain preserved. No authenticated ESI scope changed.

## PEARL 1.0.9 tolerant copied-Locations parsing

PEARL 1.0.9 makes the copied EVE Locations importer share the market parser's tolerant escalation notation rules instead of maintaining a narrow exact-format list. Labels such as `10/10 22h`, `10-10 22h`, `10.10 22h`, `10 10 22h`, `1010 22h` and the bookmark shorthand `10 22h` are accepted, while known escalation/faction aliases remain valid fallbacks. Duplicate detection is ping-specific rather than system-specific, so multiple legitimate escalations in the same solar system remain separate. Bookmark Expiry continues to be ignored for escalation timing. Teamwork bulk controls from 1.0.8 remain unchanged.

## PEARL 1.0.7 Intel persistence and first-run map layout

PEARL 1.0.7 fixes Intel/Danger monitored-channel persistence, removes the manual Intel save button in favor of automatic persistence, and gives the map workspace healthy first-open proportions only when no user layout has been saved. Existing user splitter sizes remain authoritative. Preview hotkey/hotswap stability work from 1.0.6 is preserved.

## PEARL 1.0.0 Industrialist highlights

- **Industrial Works** now treats manufacturing and reaction selections as physical production locations and category warehouses instead of abstract bonus-only profiles.
- Physical station profiles persist by ESI location, retain manually configured rigs/taxes, detect known Upwell structure types when possible and keep official role bonuses separately from optional manual overrides.
- Structure rig presets include Tech I and Tech II values, security multipliers are applied once, and reprocessing uses structure, rig, security, skills and implant modifiers.
- Personal Blueprint and Industry Job ESI data can feed real ME/TE, BPC runs and production already in progress. Existing characters must reconnect once for the two new scopes.
- A Logistics view explains which owned, incoming or planned materials must move between configured production locations and includes total hauling volume.
- Cost planning separates economic material value from cash still required and estimates industry installation fees from EIV, system cost index, structure cost reduction, facility tax and SCC surcharge.
- Industrial configuration dialogs are modeless so Preview thumbnails remain usable while station/rig/ME/TE settings are open. The focus transaction used by this historical 1.0.0 release is superseded by the 1.1.6 Preview input-neutral safety contract; `AttachThreadInput` fallback behavior must not be restored.
- Unchanged automatic ESI location polls no longer rewrite config or rebuild Preview/map/character UI every ten seconds.

PEARL 1.1.10 uses the established production profile:

```text
%LOCALAPPDATA%\PlunderPEARL
```

The former `%LOCALAPPDATA%\PlunderPEARL-Test` experiment is not imported automatically, so an experimental profile cannot overwrite an existing production configuration.

## Main workspaces

1. **Escalation Planner**
   - market channel monitoring;
   - detected offers and purchase recognition;
   - active escalation timers, values, expenses and profit;
   - purchase rules, regions, factions and buyer characters.

2. **Intel & Danger**
   - separate intel channels and alert rules;
   - Trigger, Clear/CLR, Ignore and Always Trigger lists;
   - combined Danger Zone for every selected ESI character;
   - independent sound volume and Danger Zone character selection.

3. **Map & Routes**
   - universe and 68 regional maps;
   - ESI characters, escalations, intel, Danger Zone and jump range;
   - persistent automatic escalation plan;
   - current jump route and independent gate routes per character;
   - connected-region expansion and off-map route continuation arrows;
   - right-click ESI destination menu for one character or all characters;
   - manual, imported and ESI-assisted Ansiblex network.

4. **Preview Multibox**
   - native Windows DWM previews;
   - per-client crops, layouts, hotkeys, snap and always-on-top modes;
   - continuous live previews even when a cropped area is visually static.

5. **Industrial Works**
   - dedicated industrial workspace beside Pathfinder;
   - separate **Mining** and **Production** sub-tabs;
   - Production can recursively expand manufacturing and reaction recipes from a selected final item down to non-blueprint base inputs;
   - per-blueprint Material Efficiency (ME), required runs, output per run and unavoidable surplus are shown in the production table;
   - the item browser follows EVE market-group paths and also provides a compact buildable-item search;
   - industry reference data is downloaded on first use into a local SQLite cache instead of being bundled into every PEARL executable.


## PEARL 0.9.8 highlights

- Makes the Mining planner deterministic: Border/A0 ores (Ducinium, Eifyrium, Mordunium, Ytirium) and Spodumain are reference-only and are never selected automatically.
- Corrects grouped Resource Processing skill families and uses ESI Reprocessing, Reprocessing Efficiency, family ore/moon/ice skills and the manual reprocessing implant in raw-resource estimates.
- Adds Gas as a Mining resource. Compressed gas stock is discounted using the selected refinery type plus ESI Gas Decompression Efficiency.
- Widens the space selector, doubles Production and Mining table heights and shows the actually selected ore grade in the main Mining table.
- Changes industrial copy output to tab-separated Item/Quantity rows suitable for Excel and EVE Multi-Buy; construction rows retain extra Excel-friendly columns after the first two fields.
- Automatic ESI/asset refreshes now recalculate silently without showing/hiding progress widgets. Visible progress is reserved for user-triggered calculations and station/space changes.
- Keeps Prismaticite/Unrefined mechanics excluded from normal mining planning and preserves persistent per-location station profiles/favorites.
- No authenticated ESI scope was added, removed or changed in 0.9.8.

## PEARL 0.9.5 highlights

- Makes the Production chain inventory-aware: owned or manually acquired intermediates subtract from the quantity that still needs to be built and prune their lower material branches.
- Adds reusable station profiles with structure presets, manual rigs, manual implant bonuses and reprocessing fields.
- Allows Manufacturing and Reactions to use different station profiles while keeping one default profile at the top.
- Adds blueprint Time Efficiency (TE) and effective job-time calculations using the selected character's Industry, Advanced Industry and Reactions skills.
- Widens manufacturing character/location controls, adds favorite inventory locations and improves acquired/satisfied row feedback.
- Adds `esi-skills.read_skills.v1`; reconnect the manufacturing character once to grant the new permission.

## PEARL 0.9.3 highlights

- Reorganizes **Industrial Works > Production** into **Resource collection** and **Construction** views.
- Resource collection acts as a from-zero shopping list and shows only terminal/base inputs, grouped by asteroid minerals, moon materials, ice, gas, PI, exploration/salvage and other base resources.
- Construction separates Manufacturing and Reactions while preserving required quantity, runs, output per run, produced amount, surplus and editable manufacturing ME.
- Adds a global **Copy base items for the production line** action that copies only the true starting ingredients, excluding every intermediate that will be produced later.
- Adds copy actions for each whole view and for every individual resource/production category.
- Keeps recursive Manufacturing/Reaction expansion, shared-demand aggregation, fixed-run rounding and the compact SDE SQLite cache from 0.9.1/0.9.2.
- PI remains a base input and is not recursively decomposed.
- No authenticated ESI scopes were added, removed or changed.

## PEARL 0.9.0 highlights

- Adds optional **Regional gates** to jump-drive/conduit routing. Cross-region stargates can be used as shortcuts without consuming the separate ordinary-gate allowance.
- Keeps the Regional gates option independent between A→B routes and suggested escalation routes and disabled by default.
- Marks Jove Observatory systems with a compact symbol inside the system node and ice systems with a small ice/snowflake symbol beside the node.
- Adds the main **Industrial Works** tab beside Pathfinder with empty **Mining** and **Production** pages, ready for the next industrial-development steps.
- Keeps the stable 0.8.10 A→B/escalation-origin split, manual cyno-only sending and Preview foreground changes.
- No authenticated ESI scopes were added, removed or changed.

## PEARL 0.8.8 highlights

- Fixes the Preview client-switch regression affecting thumbnail clicks, direct/shared hotkeys and hotswap cycling.
- Restores the known-good Windows foreground activation path used by PEARL 0.8.4.
- Removes the broader 0.8.5 target-thread attachment/root-normalization activation experiment that could report success without actually switching EVE clients on affected Windows systems.
- Keeps the 0.8.7 immediate thumbnail click path and all 0.8.6 Teamwork/EVE Mail/Market Monitoring fixes.
- No authenticated ESI scopes were added, removed or changed.

### 0.8.6 features retained

- Fixes automatic Teamwork EVE Mail colors by using only the exact color values from EVE's in-game palette. The default tax, reimbursement and total colors are red, green and yellow using EVE AARRGGBB values.
- The first amount on each receipt line is now the **actual ISK transfer**, so reimbursements are added to the receiver and deductions are removed from the debtor before the number is shown.
- Reimbursement is no longer counted as 10/10 profit. Actual profit is calculated from that pilot's real loot-sale credit minus the archived investment share, independently of who fronted the purchase.
- Removes the old personal default receipt footer/subject. Generic defaults follow the active PEARL language, while user-entered custom text is preserved.
- Shows `MyCorp,MyAlliance,MyFriends` as the extra-recipient formatting example for character/corporation/alliance resolution.
- Adds guided Market Monitoring setup: clicking Start with no channel opens the channel settings; after selection and close, PEARL moves to **Regions & Filters** and starts automatically as soon as a valid market target is selected.
- Preserves all 0.8.5 Teamwork history, Preview, map and settlement behavior not explicitly corrected above. No authenticated PEARL ESI scope changed.

## PEARL 0.8.4 highlights

- Fixes a jump-range safety bug in Pharolux cyno support. PEARL no longer adds the old `+0.05 LY` allowance when deciding whether a beacon is in bridge range.
- Reproduces the reported EVE client case directly: `0VK-43 → T6GY-Y` is about `8.013 LY`, so an `8.0 LY` Black Ops rejects that Pharolux instead of suggesting an impossible bridge.
- Keeps the existing EVE-coordinate distance conversion; the distance itself was already correct. The bug was only the positive range tolerance.
- Jump/bridge distances in route details are shown to three decimals where practical, making boundary cases easier to compare with the EVE client.
- Preserves the Preview sharing work from 0.8.3 and all prior Teamwork/route/Pathfinder behavior.
- No authenticated PEARL ESI scope changed.

## PEARL 0.8.3 highlights

- Preview direct hotkeys are now truly **shared**: the same key can be assigned to any number of characters. Pressing it cycles only through currently open clients using that hotkey and follows the configured hotswap order.
- Offline Preview profiles no longer clutter the operational Sources/Hotswap tables by default. Their hotkeys, crops, positions and settings remain persisted and are restored automatically when the character returns; a compact **Show saved offline profiles** toggle exposes them when editing is needed.
- Offline-only hotkeys are excluded from the active global keyboard hook, so a saved shortcut cannot consume a key while all of its assigned clients are closed.
- Saved crop sets are reusable across any character group. Exact character matches keep personalized crops, while positional slots let the same multi-client crop set be transferred to a completely different group.
- Saved layouts now carry reusable positional slots as well. Positions, sizes, crops and visual layout settings can be applied to another currently online group without copying source character names or deleting the original offline profiles.
- Preview profile schema advances to v3 without replaying the old visual migration, preserving existing sizes, opacity, borders and aspect settings during upgrade.
- Translation catalog remains aligned across all eight supported languages; no authenticated PEARL ESI scope changed.

## PEARL 0.8.2 highlights

- Finishing translation and source-path audit across the complete application. The eight supported locales now have an identical **1,209-key** catalog with placeholder parity verified for every entry.
- Completes older/dynamic UI translations that previously inherited English, including Preview crop presets, Intel filters/states, map labels, navigation hints and Teamwork history/payment copy.
- Moves remaining directly visible text out of Python widgets and into i18n, and polishes awkward wording such as the Pathfinder loader. EVE proper names and deliberate in-game jargon such as Intel/Clear remain language-neutral where appropriate.
- Adds a static i18n audit that checks the complete catalog, direct UI literals (including f-strings), placeholder compatibility and Portuguese leakage.
- Removes **24 unused functions/methods and one unused class** after a conservative call-path audit. Qt event overrides, HTTP callbacks, tested public helpers and older compatibility aliases are retained explicitly rather than removed by guesswork.
- Adds a repeatable source-path audit that rejects new unclassified zero-reference definitions.
- Preserves 0.8.1 Teamwork pooled settlement/gate-cost behavior and the 0.8.0/0.7.9 integration and route-integrity contracts.
- No authenticated PEARL ESI scope changed.

## PEARL 0.8.1 highlights

- Teamwork's real-sale history is now one **pooled unpaid credit ledger**. Each archived run keeps its original per-member estimated loot/investment/profit snapshot, but the final net loot sale is distributed once from the combined credit of every unpaid run.
- The upper history table explains where each player's credit came from run by run; the lower payout table sums the full outstanding balance by member and shows the percentage, actual payout and actual profit for the single pooled sale.
- Individual history-row selection can no longer accidentally split the real sale into separate run batches. **Settle all unpaid credits** settles the complete outstanding pool together.
- Shortest-route suggestions now retain an escalation that is already in the conduit/cyno starting system as the first logical stop even though it requires zero travel. Sequential ESI delivery still begins with the next real travel leg.
- When two gate/cyno-support alternatives take the same number of travel steps, ordinary gates win over Ansiblex or wormhole shortcuts. Pharolux bridging is used only when it strictly reduces cyno travel steps.
- Preserves the 0.8.0 integration/UI pass and the 0.7.9 canonical route-step integrity model.
- No authenticated PEARL ESI scope changed.

## PEARL 0.8.0 highlights

- Near-final integration pass connecting Active Escalations, Teamwork FC, route planning and the live map around the same escalation source IDs. Teamwork can add new escalations, reuse unsynced Active entries, update investment/loot/profit and complete the Active entry before the run is archived.
- Teamwork escalation rows now expose right-click ESI destination actions and Quick Jump. Quick routes use the saved A→B jump profile; an attached map can switch into view automatically while a detached map is left in place.
- Cyno route text now inserts an unnumbered red **OPEN CYNO** callout at every system that is an actual jump destination for the primary ship.
- Route animation roles are intentionally different: conduit routes are thinner and much faster, gate/Ansiblex conduit travel flashes cyan as a risk warning, cyno support is thicker/slower, and ordinary routes use medium pastel styling.
- Sequential multi-escalation delivery can advance automatically. When the selected conduit and cyno characters are both confirmed at the current point, PEARL waits six seconds, revalidates the state and sends the next leg to both. Duplicate location polls cannot flood the route sender, and **Show full route** remains a visual-only option.
- The ADM layer understands the current sovereignty `solar_systems → claim → alliance → development` response. ADM and Military/Industrial/Strategic values are always available in system hover and become visible next to system names while the ADM filter is active.
- Neutral/hostile/red intel map markers are red. Manual **Refresh** forces live map data, wormholes and Pharolux, and queues a forced Pharolux pass if a prior refresh is still active.
- Pathfinder keeps the lightweight WebView2 host and persistent browser-owned login session. The long login/privacy banner is now a compact `?` help button and the startup message is simplified. PEARL still does not read or store Pathfinder passwords, cookies or auth tokens.
- Startup splash is image/credit only and remains visible for a minimum of three seconds.
- Preserves the 0.7.9 end-to-end route integrity fixes, 0.7.8 ownership-limited Pharolux policy and the detached-map restoration fix.
- No authenticated PEARL ESI scope changed.

## PEARL 0.7.4 highlights

- Replaces the 0.7.3 `wryview` backend after the Windows probe repeatedly terminated with native access violation `0xC0000005`. The browser host now uses stable `qtwebview2==0.5.0` with `pythonnet==3.1.0` and the Microsoft Edge WebView2 Runtime already provided by Windows.
- Keeps Qt WebEngine/Chromium excluded, so Pathfinder does not reintroduce the roughly 150 MB browser payload observed in 0.7.0.
- Pins the official source/build/test runtime to **Python 3.13 x64**. The BAT files intentionally use `py -3.13` to remove Python 3.14 from the native WebView2 test matrix after the 0.7.3 failure.
- Pathfinder remains lazy and isolated. Opening the Pathfinder tab launches a disposable `about:blank` WebView2 probe first; a native failure cannot terminate the main PEARL process. The probe logs only safe stage markers and the native return code.
- Pathfinder authentication remains browser-owned. WebView2 receives a dedicated profile path under `%LOCALAPPDATA%\PEARL-Pathfinder-WebView2\PathfinderProfile`; PEARL does not create, enumerate, read, copy, back up or export that profile.
- PEARL never uses cookie/password APIs and never stores Pathfinder/EVE passwords, cookies, access tokens or OAuth codes in its config. Before browser navigation enters Qt state, query strings, URL fragments and user-info are removed.
- PEARL's JavaScript bridge still runs only on HTTPS `/map` pages of the configured Pathfinder origin and reads only map topology, active Pathfinder character ID and current location. Login/SSO pages are not inspected.
- SSO/new-window navigation is handled inside the same WebView2 control/profile so the browser can preserve the authenticated Pathfinder session between PEARL launches.
- Adds a PyInstaller audit requiring the Python.NET/WebView2 assemblies and loader while still rejecting any `wryview`, Qt WebEngine or Chromium payload.
- Fixes a separate diagnostic regression where automatic Ansiblex failure handling could raise `NameError: LOGGER is not defined`.
- Preserves all 0.7.2 route persistence, wormhole routing, highsec restrictions, Teamwork placement, shared Thera/Turnur volume and Lite Mode behavior. No authenticated PEARL ESI scope changed.

## PEARL 0.7.0 highlights

- Adds a dedicated **Pathfinder** tab immediately after Teamwork FC.
- Embeds the hosted Pathfinder web application directly in PEARL through Qt WebEngine, keeping Pathfinder login, maps, signatures, synchronization and routing intact instead of reimplementing the service.
- Reads Pathfinder's already-loaded map state inside the embedded page and normalizes wormhole connections locally. PEARL does not request or store the Pathfinder SSO token.
- Adds cyan Pathfinder wormhole rings to PEARL's regional map, with destination/map tooltips and compact `WH → destination` labels. Regions with known Pathfinder endpoints are also marked in Universe view.
- Caches the last normalized Pathfinder topology so existing markers can be restored before the web page is opened again.
- Reads the active Pathfinder character/location from the embedded page. When the selected PEARL navigation character matches and is in W-space, an already-detached PEARL map can automatically switch to a Pathfinder browser surface; it returns to the native map outside W-space.
- Loads the hosted Pathfinder page lazily when the Pathfinder tab is first opened, avoiding Chromium network/runtime work during ordinary PEARL sessions that never use the integration.
- Keeps the Pathfinder runtime optional: if Qt WebEngine cannot be imported, PEARL itself still opens and explains how to repair dependencies.
- Extends build diagnostics to import-check Qt WebEngine and adds a static Qt-symbol audit designed to catch missing imports such as the historical QSplitter/QSizePolicy startup failures before a Windows build is tested.
- Adds no new authenticated PEARL ESI scopes. Pathfinder authentication remains inside Pathfinder.

## PEARL 0.6.7 highlights

- Keeps the first-launch splash visible for at least two seconds while tray reactivation remains immediate.
- Separates the Universe view from the region selector with a compact `🌌` button.
- Adds blinking/pulsing Thera and Turnur hazard rings to both regional and Universe views.
- Moves sovereignty out of the one-at-a-time white metric bar and into the normal map Layers panel, using known blue-alliance standings to distinguish friendly sovereignty.
- Repairs ADM retrieval using the current public sovereignty routes and the authoritative vulnerability occupancy value when available. ADM values are shown below systems and have independent font/X/Y calibration controls.
- Moves favorite/saved locations into a dedicated `Favoritas ⭐` dialog beside the live-metric scale control, removing the unnecessary visible live-data status text.
- Adds an optional A > B gate-route shortcut through currently known Thera/Turnur connections. Wormhole routes stay manual at the crossing because ESI cannot represent a wormhole as a waypoint.
- The existing map Refresh action now remains the single manual refresh for ESI locations, structures, live metrics and Thera/Turnur data.
- No new authenticated ESI scopes are required by 0.6.7.

## PEARL 0.6.5 highlights

- Python 3.14 or newer is now the recommended build runtime. The build scripts use the newest registered Python 3 instead of forcing Python 3.13.
- PySide6 now requires 6.10.1 or newer because 6.10.1 is the first Qt for Python release with official Python 3.14 support. PyInstaller requires 6.15 or newer, the first release with Python 3.14 support.
- A PEARL executable built with Python older than 3.14 shows a build-runtime recommendation with a **Don't show again** option. Dismissing it is saved per recommendation level.
- The warning explicitly explains that ordinary users of the official `PEARL.exe` do not need Python installed; PyInstaller embeds the build interpreter in the executable.
- Build diagnostics verify the active Python, PySide6, PyInstaller and requests versions before packaging. Python versions newer than 3.14 are not rejected, allowing future runtimes once the dependency stack supports them.
- zKill Battle Reports are now system-local and bounded to one compact battle episode instead of absorbing simultaneous kills from unrelated systems across the selected region.
- Battle matchup labels use blue standings, so multiple allied alliances are grouped on the same side rather than shown as `Alliance A × Alliance B` just because both have losses.
- The Battle Report window now uses larger readable tables, explicit Allies/Hostiles panels, system/time context, affiliation summaries and a dedicated ISK column.
- Main and nested tab bars received larger readable tabs, stronger selected/hover contrast, scroll buttons and full-label tooltips for narrower windows.
- Keeps the 0.6.4 concurrency redesign, serialized structure ESI access and background-task diagnostics unchanged.

## PEARL 0.6.4 highlights

- Replaces transient Qt worker threads used by ESI, routing, killfeed, mail, updater and Teamwork jobs with a Python-thread background task hub. Worker threads never own or manipulate Qt objects; completed results are applied by the GUI thread.
- Serializes Ansiblex and Pharolux structure discovery and adds an ESI-level structure request lock, including Pharolux lookups initiated from route calculation.
- Keeps the chatlog monitor as the only MainWindow QThread because it intentionally owns a long-lived QTimer; its lifecycle was reviewed separately.
- Official Windows builds now require Python 3.13 explicitly, preventing accidental releases built with a different default Python runtime.
- Persistent crash logs now record Python, PySide6 and Qt versions in addition to native/Qt failure details.
- Keeps all 0.6.3 fixes, including native Windows WAV playback, persistent crash diagnostics, detached-map updates, Preview stability and Teamwork history.

## PEARL 0.6.3 highlights

- Fixes a second native crash family captured by the persistent crash logger, with repeated `Fatal Python error: Aborted` events while background Qt workers were active.
- Corrects QObject/QThread lifetime handling across PEARL so worker QObjects schedule their destruction from the thread that owns them, before the QThread event loop stops.
- Applies the worker-lifetime fix to Pharolux, Ansiblex, navigation, location, killfeed, contacts, mail sync, update checks, universe updates and Teamwork fleet imports.
- Serializes ESI access-token refresh/cache mutation so simultaneous background structure scans do not refresh/rotate the same character token concurrently.
- Extends shutdown handling to wait for Ansiblex, killfeed and blue-contact workers as well.
- Preserves the 0.6.2 native Windows audio backend, crash diagnostics, A → B layout fix, detached-map behavior and Teamwork improvements.

## PEARL 0.6.2 highlights

- Replaces the QtMultimedia/FFmpeg alert backend with Windows-native WAV playback after crash diagnostics captured a fatal abort during Qt multimedia startup. Custom alert files are now WAV-only.
- Keeps per-alert volume control by creating small cached PCM WAV copies when a volume below 100% is selected.
- Removes the forced QtMultimedia bundle from the PyInstaller build, reducing packaged dependencies and avoiding the multimedia backend that caused the native crash.
- Keeps the persistent `pearl-crash.log` diagnostics and includes its recent tail in exported UI-measurement JSON files.
- Fixes the unlabeled detached-map option: **Zoom to the active client's region** now always receives its localized text.
- Removes the duplicate legacy `pea.ico` and unused `pea.png`; the canonical icon remains `resources/pearl.ico`.
- Audits all translation tables for missing static keys and formatting placeholders. The recent route/map/audio strings are aligned across all eight configured languages; newer strings that do not yet have a dedicated translation still use the existing English fallback.
- Stabilizes the **A → B route planner** during the 10-second ESI location refresh. The fuel summary is updated in place instead of being hidden/recreated, eliminating the recurring layout jump.
- Reduces heavy map work while another PEARL tab is active. A **detached and visible map remains fully live** even while Timers, Teamwork FC or another tab is selected.
- Native Preview/Windows callbacks are queued through Qt instead of doing DWM/window work directly inside WinEvent callbacks, and TOPMOST is only changed when its state actually changes.
- Teamwork FC gives the member-name column more room, removes the redundant pending-loot column and fixes pending minimum-loot projection to divide each escalation's minimum drop among its actual participants.
- Adds safe **Import history** and **Clear history** actions plus independent monthly Teamwork JSON archives under `%LOCALAPPDATA%\PlunderPEARL\teamwork_monthly`.

## PEARL 0.6.0 highlights

- New **GitHub update checker** tied to the official public repository. It recognizes only stable `vX.Y.Z` Releases, ignores drafts/pre-releases/old mixed tag formats, and never downloads or executes files automatically.
- Settings now show the installed/latest version, allow manual checks and let users disable automatic checks.
- The distributed executable name is now fixed as **`PEARL.exe`**. PEARL 0.6.0+ also remembers the newest local executable so future older portable copies can hand off to a newer one.
- Route clearing now invalidates every cached A→B result and deferred ESI continuation, preventing an old route/fuel estimate from flashing back after it was deleted or replaced.
- **Teamwork FC** can close a run into a separate persistent ledger under `%LOCALAPPDATA%\PlunderPEARL`, with atomic writes and automatic rolling backups.
- Several closed runs can remain pending until their combined loot is sold; entering the real net sale value redistributes the exact ISK proportionally to each person's accumulated recorded loot share.
- Paid batches remain in history for audit instead of being erased, while the pending-sale pool resets to only unpaid runs.
- Teamwork history can be exported as Excel-compatible CSV or exact JSON backup.

## PEARL 0.5.7 highlights

- New **Teamwork FC** tab for group 10/10 accounting by real person rather than EVE character.
- Saved manual member list with character/alt aliases and optional current-fleet import through ESI.
- Per-escalation buyer and participant tracking, so members who leave early only share the escalations they actually ran.
- Automatic settlement showing who owes ISK to each buyer, each member's loot share and minimum projected run result.
- Configurable minimum loot floor, defaulting to 220 M ISK per pending 10/10.

## PEARL 0.5.5 highlights

### Sequential escalation routes and clearer map animation

Suggested multi-escalation routes show only the current leg by default. After the configured conduit pilot reaches that escalation, PEARL prepares and sends the next leg to the primary and cyno characters. **Show full route on map** remains a visual option and does not change sequential ESI delivery. JUMP, cyno gate/Ansiblex travel and Pharolux BRIDGE segments use separate colors and animation speeds; duplicate Pharolux branches are no longer rendered.

### Faster active-escalation workflow

The active list supports multi-row removal and right-click destination delivery to the active pilot, a selected pilot or every connected character. Completing an escalation from the list or map asks for its profit, stores the value and removes the completed marker from the map. Manual entry accepts multiple system/timer pairs in one line, including three-character system prefixes with a chooser when a prefix is ambiguous.

### Safer defaults and smoother background refresh

Ansiblex, hybrid gate legs and Pharolux routing start disabled, then preserve the user's later choices. Accessible Pharolux markers are restricted to the selected region and its configured external depth. Location, preview and map updates are coalesced through a short UI buffer; periodic safety refreshes use slower coarse timers while the detached map keeps its animations running.

### Compatibility

PEARL 0.5.5 keeps `%LOCALAPPDATA%\PlunderPEARL` and remains compatible with existing ESI characters, escalations, timers, routes, sounds, Ansiblex records, Pharolux cache, map settings and Preview Tool profiles. Optional route helpers are reset once to the new disabled defaults and then persist normally.

## PEARL 0.5.4 highlights

### Cleaner EVE waypoint delivery for the cyno

The detailed purple cyno logistics route remains visible on the map, including gates, Ansiblex and Pharolux tails. When waypoints are sent to EVE, however, the cyno character now receives the same jump-waypoint list as the selected jump ship. This avoids filling the client route with every intermediate logistics system and leaves only the systems where the cyno must actually be opened.

### Pharolux access filtering

The **Show accessible Pharolux** layer is now scoped to the character selected for the active route. It no longer merges discoveries from every connected character into one visible list, so beacons that the selected cyno character cannot access are not presented as usable map options.

### Route outline and editable active timers

Animated route dashes now have a synchronized dark outline, improving separation when several routes overlap or travel back and forth along the same systems. In the active escalation table, double-clicking the remaining-time cell opens a confirmation and allows the timer to be replaced with a new remaining duration such as `19hrs`. The manually edited timer is preserved and is not recalculated from the original offer timestamp.

## PEARL 0.5.3 highlights

### Route-state isolation

The animated line that could return after **Clear routes** was not generated by the 60 FPS animation timer. It came from a cached ESI gate-route payload being admitted again on the next map redraw. Clearing now puts the map route layer in an explicit `cleared` state, suppresses those cached routes and removes every animated route item. The animation timer may continue servicing Intel, market and Pharolux markers without recreating a route.

### Correct cyno and bridge logistics

A cyno ship never follows a normal jump-drive activation by itself. For each jump waypoint it must either travel ahead by gates/Ansiblex, or be at the same origin as a bridge-capable ship and be sent to an already discovered Pharolux within bridge range. From that Pharolux it follows the shortest configured gate/Ansiblex tail to the real cyno waypoint, lights the cyno and only then receives the Black Ops or conduit group.

Each jump leg may use its own Pharolux bridge; there is no global bridge-count limit. Candidates are ranked using the complete cyno itinerary, including staging to the bridge origin, the bridge itself and the remaining tail. The bundled Tenerifis map validates `0VK-43 → T6GY-Y → 8-4KME → 3Q1T-O` as one bridge plus two gates when the T6GY-Y Pharolux is available.

### Ship capabilities

Black Ops hulls can bridge and conduit. Carriers can conduit but cannot bridge. Titans can bridge but cannot conduit. Other capital hulls do not gain bridge or conduit behavior automatically. Bridge and conduit range follows the selected hull's jump range and every bridge target must be a discovered Pharolux/cyno destination.

### Pharolux waypoint distance

A → B and multi-escalation settings now have independent **Distance from Pharolux to cyno waypoints** controls below the maximum-gates setting. Values from 0 to 20 allow the planner to consider a Pharolux near the waypoint, including one whose short tail uses an Ansiblex.

### Compatibility

PEARL 0.5.5 keeps `%LOCALAPPDATA%\PlunderPEARL` and remains compatible with existing ESI characters, escalations, timers, routes, sounds, Ansiblex records, Pharolux cache, map settings and Preview Tool profiles.

## PEARL 0.5.0–0.5.1 highlights

### Stable map context menu

Opening the map context menu now freezes panning, zoom, detached-window movement and resizing. After an option is selected or the menu is cancelled, the view remains protected for one second so a click passing through a fully transparent area cannot leave Qt's hand-drag mode stuck. The right-click menu also includes **Remove jump distances** to clear every accumulated jump-range simulation directly from the selected system.

### Compact A → B selector

The A → B form uses compact, language-aware labels for **Origin**, **Destination** and **Mode**. The label column is measured from the active translation and capped, reserving more horizontal space for the selected ESI character and long character names.

### Floating activity timer

The Timers workspace can open a transparent floating stopwatch containing only the timer plus **Start/Pause** and **Stop** controls. It reuses the detached map's move and resize anchors, stores its geometry, supports background opacity from fully transparent to opaque, and can optionally remain above other windows. The former Cancel action is now labelled **Stop** because it resets the current stopwatch.

### Faster startup and cached structures

Ansiblex and Pharolux data are loaded from the local cache as soon as the interface opens. Their ESI refresh now runs in dedicated background workers every two hours, so structure discovery no longer occupies the route-planning worker or delays the route calculation buttons. Active-character regions are prioritized during Ansiblex refresh.

### Intel and market sound throttling

Intel uses one global minimum interval of 15 seconds between alert sounds. Market monitoring uses a separate 5-second interval. Messages received during either pause are not queued for a later sound, although they can still be recorded in the normal feeds and history. The regional +60 trigger now follows the active ESI character's current region by default and can be switched to a manually selected region.

### Combined route delivery and optional Pharolux routes

A → B and multi-escalation planning use one send button for the selected jump ship and its cyno logistics route. The cyno does not accompany a normal jump-drive leg: it travels ahead by gates/Ansiblex to each jump destination and lights the cyno before the jump ship moves. A bridge segment is added only when an accessible Pharolux provides a valid shortcut for a bridge-capable Black Ops or Titan. The combined action sends both independent waypoint lists, while pure gate routes keep a single route.

**Use Pharolux routes** is disabled on first use. Enabling it displays a safety warning before route suggestions are used. The separate **Show Pharolux** layer displays cached accessible beacons with cyan rings and draws usable alternatives as animated cyan branches from the jump origin through the beacon and onward to the original waypoint within the configured gate/Ansiblex limit.

### Clearer routes and battle reports

Selected route lines render above gate-risk overlays and use animated moving dashes toward the destination. Mini battle reports now open as two side-by-side panels, Blues and Reds, with standings-based backgrounds plus loss count and ISK lost for each side. Individual killmail and related-battle actions remain available.

### Compatibility

PEARL 0.5.1 keeps `%LOCALAPPDATA%\PlunderPEARL` and remains compatible with existing ESI characters, escalations, timers, routes, sounds, Ansiblex records, Pharolux cache, map settings and Preview Tool profiles.

## PEARL 0.4.6 highlights

### Recovered detached-map workflow

The Map & Routes workspace now uses one compact top row: the Intel/zKill toggle sits on the left, detach/relocate and its settings gear stay in the center, and the route-panel toggle sits on the right. The three live columns consume the remaining tab area directly. Relocate restores a safe map size, reveals the drag/resize handles and opens a standalone settings window above the overlay, even when the detached map is always on top. Closing PEARL safely returns the single live map view before the detached host is destroyed.

### Compact market and escalation workflow

**Chats monitored** keeps only the monitoring state visible; chatlog folder, channels and help open from its gear. **Market monitoring** uses a compact offer summary table. **Active Escalations** keeps only the location field visible for manual additions, with type, value, duration and default price in a settings dialog. Import, export and EVE Mail transfer now live beside the active records. One ESI character sends and reads the package; an optional character name sends it to another player, while a blank target sends it to the selected character itself.

### Hotswap order and Timer layout

Preview Tool adds a manual numeric hotswap order that scales to large account lists and drives Next/Previous regardless of the chosen hotkeys. The external-window action now has an explicit caption. Timers place the stopwatch in a dedicated right-hand column beside activity, escalation and system fields so the digits remain visible on short windows.

### Stargate-first route and jump planners

Both route planners now open in **Stargates** mode. Point-to-point routing and escalation optimization keep independent travel mode, ship, cyno character, JDC, Jump Fuel Conservation, conduit and hybrid-gate limits. Advanced jump and fuel fields open in separate resizable gear windows, leaving the main sidebar focused on Origin, Destination and route actions.

The jump-ship selector now covers Black Ops, carriers, command carriers, dreadnoughts, force auxiliaries, supercarriers, titans, jump freighters and Rorqual. Each hull uses its fixed isotope family and base consumption from the current SDE or the bundled fallback catalogue; JDC and Jump Fuel Conservation remain user settings. Isotope prices are shared by isotope across every compatible hull, start at 850 ISK on a new installation and preserve any value the user saves.

### Cleaner Ansiblex and monitoring feeds

Ansiblex links are stored as one bidirectional connection per endpoint. A manual correction replaces a conflicting automatic link, duplicate lines are removed, and the map context menu can remove both ends or disable a connection for 24 hours. Selected-system controls duplicated by the context menu remain hidden.

Intel shows only system and message, retains the last hour, prefixes the message with time and author, displays approximately three wrapped lines, auto-scrolls to the newest event and exposes complete details in tooltips on both the feed and map. Trigger events are red. Regional losses use brighter neutral text and blue foreground/background for identified blue losses. Standings refresh follows the selected ESI reference character and the normal login now requests every scope used by PEARL.

### Responsive diagnostics

The navigation sidebar no longer uses a horizontal page scrollbar. Inputs, selectors, labels and action buttons yield to the available splitter width, while lower groups scroll into view only when opened. ESI and Settings open as independent resizable windows. Export measurements now includes recent application log lines, active Qt timers and UI heartbeat stall samples to help trace intermittent pauses.


## PEARL 0.4.3 highlights

### Compact feeds and responsive route controls

The Map & Routes workspace keeps the three-column layout introduced in 0.4.2, but the left feeds now spend almost all of their space on useful data. Regional losses show only time, system, ship and affiliation/classification. Intel shows time, referenced systems and message. Region, standings, channel and filter controls open from small gear buttons beside the feed titles.

Point A → Point B controls now yield to the available sidebar width instead of forcing a horizontal page scrollbar. Route mode and ship selection sit directly below the destination. The A → B route and the automatic escalation planner each keep independent Ansiblex and ordinary-gate limits, so changing one planner no longer changes the other.

### Regional-loss anti-flood reports

Recent individual losses remain clickable. When at least eleven victims from one affiliation appear within a short cluster, the feed condenses the cluster into one mini battle-report row. Opening it shows the grouped losses, individual zKillboard links and a related-battle link, preventing large fights from flooding the compact feed.

The reference character for blue standings defaults to the first available ESI character when no explicit choice has been saved. Unknown affiliations remain neutral.

### Cleaner application chrome and detached-map transparency

ESI and Settings are stacked at the far right of the main tab bar without becoming tabs. Export measurements sits beside the language selector. Donation and version now share the status-bar row with application messages.

Expanding a lower collapsible group automatically scrolls it into view without moving the page back when the group is closed. The obsolete calibration summary line was removed. Detached-map opacity now changes only the map background; systems, labels, routes, markers and lines stay fully opaque.

## PEARL 0.4.2 highlights

### Compact three-column map workspace

The **Map & Routes** tab now follows a compact monitoring layout inspired by SMT without copying its interface. Regional zKill losses sit above Intel history in a narrow left column, the interactive map owns the center, and PEARL's Point A → Point B, escalation optimization, map layers, Ansiblex, favorites and Jump Planner controls remain in a scrollable panel on the right.

Both side columns can be hidden from the main window, every splitter can collapse fully to zero, and the map no longer sits inside an outer page scroll area or enforces a large attached minimum size. The main window minimum is now 640 × 420, while every dense non-map page keeps its thin scrollbar fallback. Standings and manual-blue settings in the zKill feed are collapsed by default so the feed remains compact.

## PEARL 0.4.1 highlights

### Scrollable calibration build

Every dense workspace now has a thin horizontal and vertical scroll fallback. Map & Routes and Timers use a larger natural content canvas, so reducing the main window no longer crushes the route sidebar, Intel log, regional-loss feed or Timer history. The application remains freely resizable and the scrollbars are only 6 pixels thick.

Temporary display-only examples fill empty text fields, Intel history, regional losses, completed escalations and Timer history. These rows are marked as **Testes de tela**, are never written to the PEARL configuration and disappear automatically when real data exists. The temporary behavior is controlled by `ui_demo_placeholders` in the configuration defaults so it can be removed cleanly after visual calibration.

## PEARL 0.4.0 highlights

### Simplified routes and escalation planning

The visible route workflow is now an independent **Point A → Point B** panel. Manual origin is the first-run default; system fields provide up to five prefix suggestions and Enter accepts the first match. Point A can also use a connected ESI character location, while Point B accepts a typed system, favorite, map-selected destination or a quick active-escalation choice. A gate-only/common-ship mode hides cyno and jump-drive controls. The legacy single-escalation selector remains hidden only for old-settings compatibility and no longer replaces quick routes.

The multi-escalation planner remains independent, restores numbered gold waypoint stars, supports an optional escalation that must be visited last, and keeps its own clear action. Stargate routing enables Ansiblex by default. Jump-hybrid routing is a separate opt-in setting, disabled on first run with an ordinary-gate allowance of zero and an optional silent warning when enabled.

### Map workspace and detached map

Map layers, expansion, selected-system tools and route layers share the compact scrollable sidebar with Jump Planner, favorites and the Ansiblex network. Only the frequent A → B route, escalation planner and clear-routes action stay immediately available.

The map view can be detached into a frameless translucent window. A main-window switch reveals a distinct drag anchor and resize grip only while they are needed. Opacity and always-on-top controls remain inside PEARL; the detached window contains only the interactive map, refits itself without scrollbars, and keeps destinations, selection, routes and context actions working. Ansiblex links that leave the selected region are omitted from the drawing but remain available in system hover information.

### Intel log and regional losses

The Intel chat history now lives with the map and records time, channel, system, author, text and Trigger/Clear/Ignore/Always Trigger classification. Channel/type filters are independent from the retained bounded history, and **Clear display** removes only the currently shown rows. Hovering a neutral or CLR message highlights every referenced system with a gray halo; hovering a map system highlights every matching Intel row. These links continue to work when the same map view is detached.

A silent regional player-loss feed refreshes every ten minutes, supports a selected or current region, ignores non-player victims, retains a bounded per-region cache and deduplicates up to 1,000 seen killmail IDs. Positive personal, corporation and alliance contacts from one authorized reference character can color losses blue, with manual corporation/alliance ID lists as fallback. Unknown affiliations remain neutral, and the ship name opens the corresponding zKillboard killmail.

### Timers and cleaner application controls

The interface now uses persistent draggable splitters for the Map/Routes workspace and Timers. A temporary **Export measurements** button beside ESI and Settings writes a complete JSON snapshot of the current UI geometry, fonts, tab sizes, splitter positions, DPI and screen information for future layout calibration. System-name suggestions no longer overwrite text while the user is typing.

A new **Timers** workspace records activity duration, optional escalation/system/notes and a compact history with last, best, average and total counts. ESI character management and application settings are compact side-by-side controls above the main workspaces. The donation control and version remain unobtrusive, the old permanent performance label was removed, and real UI stalls now produce a temporary diagnostic toast.

### Preview foreground rule

The `EVE or PEARL active` preview mode now hides preview windows whenever an unrelated application is in the foreground, including when PEARL is minimized. Returning to any EVE client or PEARL shows them again without pausing DWM previews or inspecting static pixels.

## PEARL 0.3.1 highlights

### Clearer map alerts

Danger Zone coverage is now a subtle yellow outline. A valid Intel danger report creates a large filled red circle that shrinks during its first minute, remains compact until five minutes and then disappears. Clear/CLR messages replace the red marker with the same lifecycle in filled yellow.

New market offers create a blinking gold marker with the number of available escalations for twenty seconds, followed by a compact marker for five minutes. The marker is removed when another player buys the offer; a locally acquired escalation remains visible through the persistent My Escalations layer.

### Safer route cleanup

Quick routes, current jump/individual gate routes and the suggested multi-escalation plan each have a nearby clear button. Clearing visual route state never records, removes or duplicates fuel expenses.

### Automatic Ansiblex display

Cached, imported and ESI-discovered Ansiblex pairs are loaded as active green map connections immediately. PEARL also performs one bounded startup refresh when an already-authorized ESI character has the optional structure scopes. Incorrect links can still be disabled, corrected or removed manually.

## PEARL 0.3.0 highlights

### Official PEARL identity

PEARL is no longer an experimental map branch. Versioning, build scripts, user agent, documentation and executable identity now use the official PEARL 0.3.0 name.

### Compact map interface

The map sidebar uses narrow collapsible sections so the controls do not invade the map when the splitter is resized. The confirmed visual calibration values are now the defaults, while the **Adjustments > Visual Calibration** panel remains available.

### Independent route layers

- Gold dashed line: automatic escalation plan.
- Cyan line: current/last jump-drive route.
- Separate light-colored gate route for each ESI character, with individual visibility checks.
- Neon-green curved line: active Ansiblex.
- Red curved line: disabled Ansiblex.
- Yellow dashed line: unknown Ansiblex state.
- Arrow and label at the map edge when a route continues outside the visible region.

Selecting an escalation no longer replaces the displayed route layers. **Clear Routes** clears temporary/displayed routes without deleting the saved Ansiblex network.

### Ansiblex and hybrid route planning

Ansiblex connections can be:

- created by selecting two systems on the map;
- pasted/imported from SMT, alliance exports or `SYSTEM -> SYSTEM` pairs;
- discovered semi-automatically through authenticated ESI structure search when names expose both endpoints;
- enabled, disabled or removed manually.

Disabled links remain visible in red and are excluded from every route calculation. ESI discovery is a manual bounded action, not a polling loop.

The jump planner can combine:

- jump-drive legs;
- active Ansiblex connections;
- a configurable total number of ordinary stargates, default `0`.

Ansiblex crossings do not consume the ordinary-gate allowance. The limit applies to the complete multi-escalation plan, not separately to each leg.

### Jump ship classes

The range selector includes the SMT maximum ranges at Jump Drive Calibration V:

- Supercarrier / Titan: 6.0 LY;
- Carrier / Dreadnought / FAX: 7.0 LY;
- Command Carrier: 7.5 LY;
- Black Ops: 8.0 LY;
- Jump Freighter / Rorqual: 10.0 LY.

The **Jump Planner** name is used throughout the interface. Selecting a jump class automatically applies its base range and Jump Drive Calibration scaling. Selecting a Black Ops hull also applies its isotope and consumption model, while fuel price and skills remain editable. Exact hull-specific fuel accounting for non-Black-Ops capitals is deliberately not fabricated in this source; those profiles currently remain range-planning modes until their dogma data is loaded from a current SDE/ESI source.

### Ansiblex-aware cyno routes

Gate routes sent or displayed for each ESI character now include active Ansiblex as one travel step when available to that character. This makes the PEARL visualization closer to the route selected by the EVE client instead of showing a long ordinary-gate detour.

## Performance design

- Chatlogs are tailed incrementally by byte offset.
- Channel discovery uses bounded cached header reads.
- DWM previews remain live continuously.
- Native Windows events request preview refreshes; full window enumeration is only a slow safety fallback.
- Map updates are state-aware and visible-only.
- UI stalls and slow operations are recorded under the `pearl.performance` logger.

## Run from source

PEARL 0.8.8 uses **Python 3.13 x64** as the exact official source/build/test runtime. Run `install_requirements.bat` first; the BAT files intentionally call `py -3.13` and stop if that interpreter is unavailable. This pin is retained for the native WebView2 integration in 0.8.5.

```text
install_requirements.bat
run.bat
```

## Build executable

The official `PEARL.exe` is self-contained: people who download the executable do **not** need Python installed. Python is required only when running or compiling the source.

```text
build_exe.bat
```

## Attribution

The bundled regional layouts and fallback universe data are derived from SMT 1.49 under the MIT License. See `THIRD_PARTY_NOTICES.md` and `data/SMT_LICENSE.txt`.

Real DWM rendering, Windows event hooks, global hotkeys, ESI browser authorization, notifications and multi-monitor behavior require direct validation on Windows.

## Preview 1.1.7 — native low-latency switching

Preview switching no longer uses the 1.1.6 60 ms settle gate or a Qt polling timer. Hotkey detection, hotkey-to-window routing, physical-input arbitration and the verified `SetForegroundWindow` hand-off run outside the PEARL event loop. If input is already neutral the request can switch immediately; if a real key/button is held, the worker waits only for its physical release and proceeds on the first neutral sample. Rapid pending requests use latest-wins semantics instead of building a delayed switch queue. Qt/DWM widgets remain on the GUI thread as required by Qt; their visual bookkeeping is asynchronous and cannot hold up the native foreground transaction.

