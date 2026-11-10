# PEARL 1.1.10 — Preview visual continuity & low-latency Intel pipeline

- Preserves the 1.1.9 instant/global Preview foreground-switch runtime unchanged.
- Keeps DWM destination host windows natively opaque and applies profile opacity through DWM thumbnail properties, preventing the thumbnail image from disappearing while the separate name overlay remains visible when PEARL is minimized/inactive.
- Stops `showEvent` from force-rebuilding healthy DWM thumbnail registrations.
- Fixes the startup race that could show **Select at least one valid chat channel** even when an enabled channel was already saved; monitoring now waits for asynchronous chatlog discovery to complete.
- Reduces normal chat monitoring cadence to ~100 ms (500 ms Lite) and replaces the old long new-session discovery delay with a 0.5 s filename watch plus targeted header retries.
- Routes Intel and market messages independently in the worker. Eligible Intel sound now fires before history/map persistence work.
- Debounces Intel runtime JSON persistence by 250 ms and coalesces map refreshes by 16 ms to reduce GUI-thread work during message bursts.
- Existing Intel matching/rules/cooldown semantics are preserved.
- No authenticated ESI scope changes; total remains 14.

# PEARL 1.1.9 — Immediate global Preview switching & optional DWM recovery

- Plain Preview switching hotkeys (for example NumPad1/2/3/4) no longer wait for their own physical key-up before the foreground hand-off; the Preview-owned main key is ignored by the safety gate for that request.
- Ctrl/Alt/Shift/Win and unrelated keyboard/mouse input remain real blockers, preserving the input-boundary protection introduced in 1.1.6.
- The native switch path remains independent from the Qt event loop and continues to use one conservative `SetForegroundWindow` call with no focus-forcing or synthetic keyboard input.
- A successful `SetForegroundWindow` is no longer misclassified as failure solely because Windows transiently reports `GetForegroundWindow()==0` during the hand-off.
- Direct/shared/cycle Preview hotkeys are global by default and are migrated to global behavior once, so switching works from browsers and other unrelated desktop applications as long as a managed EVE client exists. The context-only restriction remains available as an option.
- DWM recovery is now the explicit opt-in home for periodic foreground polling, full client scans and the thumbnail watchdog. With recovery off, normal switching is event-driven plus the lightweight new-client watcher.
- Added a persistent Preview refresh selector: Off/native DWM, 5, 12, 24, 30 or 60; default 24. This controls PEARL's visible DWM relationship refresh cadence, while actual source rendering FPS still depends on EVE/Windows/GPU behavior.
- Minimized clients remain valid hotkey targets and are restored asynchronously before foreground activation. Native DWM may still show a minimized source as black/frozen when the source application stops rendering.
- No authenticated ESI scope changes; total remains 14.

# PEARL 1.1.8 — Stable Preview continuity & Industrialist mining stock

- Promotes the proven 1.1.7 native low-latency/input-safe Preview switching architecture into the stable line without changing its foreground transaction.
- Filters transient Win32 `foreground=0` samples from Preview visibility/active-state decisions so fast EVE hand-offs do not briefly hide all thumbnails.
- Retries isolated DWM thumbnail-update failures before rebuilding the native thumbnail registration, reducing one-frame disappear/reappear glitches.
- Adds an independent EVE-client watcher so newly opened clients are discovered even while the PEARL main window is minimized or hidden.
- Industrial Works now preserves the selected item and resumes the original Calculate request automatically after an SDE download/rebuild; no second click is required.
- Mining adds persistent multi-location stock selectors for asteroid ore, moon ore, ice and gas. Locations already holding matching raw resources are sorted first and highlighted.
- Raw/compressed/grade ore, moon ore and ice variants are credited within their shared mining family. Compressed gas continues to apply real decompression efficiency/loss.
- No authenticated ESI scope changes; total remains 14.

# PEARL 1.1.7 — Preview native switching runtime

- Removed the 1.1.6 60 ms neutral-input settle window and the Qt 10 ms activation poller.
- Added `PreviewSwitchRuntime`, a dedicated daemon worker for physical-input arbitration and foreground hand-off.
- Switching hotkeys now resolve from a native immutable routing snapshot and submit directly to the switch runtime without waiting for the PEARL/Qt event loop.
- Physical-input safety remains: a switch waits only while a real key/button is physically held, then proceeds on the first neutral sample (~1 ms polling), with no artificial cooldown.
- Rapid pending switches are latest-wins while input is held, preventing delayed 1→2→3→4 backlogs.
- Thumbnail activation moved from mouse press to mouse release so the foreground is never changed while the click is physically held and no settle delay is required.
- UI bookkeeping (active border/map/topmost refresh) occurs after the native foreground transaction and cannot delay the transaction itself.
- No synthetic keyboard input, `AttachThreadInput`, `SetFocus`, `SetActiveWindow` or `BringWindowToTop` is used.
- No authenticated ESI scope changes.

# PEARL 1.1.6

- Treats Preview client switching as a P0 input-safety boundary: no EVE foreground hand-off occurs while any keyboard key or mouse button is physically down.
- Hotkeys and thumbnail clicks now queue a switch request; `PreviewManager` requires 60 ms of continuous neutral input before attempting the foreground change.
- Cancels a pending switch after 3 seconds instead of allowing a delayed surprise activation if the user keeps interacting.
- Removes foreground switching from inside `WM_HOTKEY`; the hotkey thread now reports intent only and never changes the active EVE client itself.
- Removes `AttachThreadInput`, `SetFocus`, `SetActiveWindow` and the old force-focus transaction from managed-client activation. No unsafe fallback is attempted if `SetForegroundWindow` is refused.
- Prevents thumbnail `mousePressEvent` from moving focus while the click is still physically held: activation waits for mouse release through the same neutral-input gate.
- Removes the CropSelectionDialog direct activation bypass; managed EVE foreground changes are centralized in `PreviewManager`.
- Makes the low-level fallback consume the complete down/repeat/up lifecycle of any Preview-owned fallback hotkey, preventing orphan repeats or key-up events from leaking into EVE.
- Adds source regressions forbidding synthetic keyboard input and the reintroduction of focus-forcing APIs in the Preview activation path.
- Preserves direct/shared hotkeys, hotswap/cycle, offline profiles, crops/layouts and active-border/map-follow bookkeeping after confirmed activation.
- No authenticated ESI scope added, removed or changed; total remains 14.

# PEARL 1.1.5

- Promotes the completed 1.1.x refactor branch back to the normal PEARL production runtime.
- Restores `%LOCALAPPDATA%\PlunderPEARL` as the authoritative profile and deliberately does not import the obsolete `PlunderPEARL-Test` profile automatically.
- Restores `PEARL.exe`, normal single-instance/lock names, production autostart entry, `pearl.log`/`pearl-crash.log`, and the normal `PEARL-Pathfinder-WebView2` browser profile.
- Removes the TEST badge, test-only profile bootstrap, stable-config sanitization and duplicate experimental runtime paths.
- Restores automatic update checks as the normal production default while preserving existing saved settings.
- Keeps the 1.1.4 Windows item-view contrast and detached-map opacity persistence fixes, 1.1.3 copied-Locations improvements, shared wheel-safe UI controls, config backup/recovery and background chatlog discovery.
- Keeps the stable `vX.Y.Z` updater channel and centralized version-aware User-Agent identity.
- No authenticated ESI scope added, removed or changed; total remains 14.

# PEARL-TESTE 1.1.4

- Fixes unreadable alternating/selected rows on Windows 10/`windowsvista` by defining Base, AlternateBase, normal text, selected text/background and disabled text explicitly for QList/QTree/QTable views.
- Applies the PEARL stylesheet at QApplication scope as well as MainWindow scope so top-level dialogs and native item-view popups use the same palette on Windows 10 and 11.
- Makes detached-map opacity a fully persisted local UI preference: slider changes save immediately, normal close/minimize saves it again, and startup restores the exact 0–100 value without truthiness fallback.
- Keeps the explicit detached-map Reset action as the only path that intentionally restores opacity to the default.
- Keeps all PEARL-TESTE 1.1.3 copied-Locations parsing/clipboard behavior and the widened map Region toolbar.
- Stable PEARL 1.1.0 remains untouched and preserved as the backup/stable baseline.
- No authenticated ESI scope added, removed or changed; total remains 14.

# PEARL-TESTE 1.1.1

- Experimental isolated refactor based on stable PEARL 1.1.0.
- Compact shared HUD/design system and centralized wheel-safe widgets.
- TEST-only persistence, single-instance, logs, autostart and Pathfinder profile.
- Config backup/recovery and redundant-write suppression.
- Async combined chat-log discovery to reduce GUI-thread I/O.
- Centralized runtime/network identity and extracted market/localization/navigation helpers.
- Stable PEARL 1.1.0 data remains untouched after first-run copy.

# PEARL 1.1.0

- Fixes the map region selector still collapsing after its toolbar was reparented into MainWindow; the selector now has a fixed width derived from the longest region name and the toolbar reserves enough minimum width to keep it readable.
- Historical 1.1.0 behavior moved Preview switching into the native `WM_HOTKEY` message turn. **Superseded by the 1.1.6 input-neutral activation gate.**
- Historical 1.1.0 behavior removed Qt from that path; 1.1.6 intentionally defers activation until all physical input is neutral.
- The old 1.1.0 fallback focus transaction is no longer permitted as of 1.1.6; managed-client activation uses no `AttachThreadInput`, `SetFocus`, `SetActiveWindow`, `BringWindowToTop` or synthetic key recovery.
- Updates the active Preview border and active-client map signal immediately from the post-switch notification and from native foreground events, while heavier Preview work stays coalesced.
- Preserves shared/hotswap hotkeys, cycle ordering, mouse-only thumbnails and all 1.0.10-1.0.12 map/icon behavior.
- No authenticated ESI scope added, removed or changed; total remains 14.

# PEARL 1.0.12 TEST

- Widens the map region selector dynamically so full region names remain readable instead of being truncated to short prefixes.
- Treats Incursion, Metaliminal Storm and Thera/Turnur emblems as one tactical-icon layout category and automatically distributes multiple symbols that share the same system or universe-region node.
- Adds persistent global tactical-icon Size, Offset X/Y and Spacing controls to Map adjustments; the fixed `?` help and adjustment group both document the shared controls.
- Makes active-client map follow center the exact solar system at a deterministic close zoom when force zoom is enabled.
- Rebuilds Preview client activation as one immediate Win32 input transaction: input queues are attached before foreground/active/focus transfer, the target thread's existing focus child is preserved when possible, GUI-thread focus is verified, and queues are detached immediately.
- Stops recycling `RegisterHotKey` during EVE-to-EVE switches while the foreground remains inside the same allowed PEARL/EVE context.
- Updates active Preview borders and the map-follow signal immediately after verified native activation instead of waiting for the foreground safety timer.
- Makes Preview thumbnails strictly mouse-only/non-focusable: left click switches client, right drag moves and middle drag resizes; Ctrl/Alt/Shift no longer affect or get sampled by thumbnail activation.
- Keeps synchronous `BringWindowToTop` and artificial activation sleeps absent.
- Keeps PEARL 1.0.9 as the stable baseline for this Windows test round.
- No authenticated ESI scope added, removed or changed; total remains 14.

# PEARL 1.0.11 TEST

- Replaces the Incursion cloud marker with the hostile skull emblem selected for the tactical map.
- Replaces plain Metaliminal Storm clouds with the lightning-cloud emblem while preserving storm-type colors; Strong/Core is shown with a solid ring and Weak/Periphery with a dashed/faded ring.
- Adds the warning emblem to Thera/Turnur wormhole markers without removing the existing black/yellow and black/red ring language; the emblem itself is tinted yellow for Thera and red for Turnur.
- Uses the same emblem language in regional and universe maps and therefore also in the detached map scene.
- Extends the fixed map `?` help legend with Incursion, Storm and Thera/Turnur meanings and keeps the help control out of the detached map.
- Keeps Incursion/Storm layer toggles, hover details, public-data cache behavior and 1.0.10 offer/Locations behavior unchanged.
- Adds packaged `resources/map_icons` assets; PyInstaller already collects the complete resources tree.
- Keeps PEARL 1.0.9 as the stable baseline for this test round.
- No authenticated ESI scope added, removed or changed; total remains 14.

# Changelog

## PEARL 1.0.9

- Makes copied Locations type detection reuse the same tolerant escalation-notation rules as the market offer parser instead of an exact-format list.
- Recognizes `10/10`, `10-10`, `10.10`, `10 10`, `1010` and equivalent 7/10–9/10 notations in bookmark Labels.
- Adds context-safe shorthand support for labels such as `10 22h` without making a bare `10` a global market trigger.
- Known 10/10 faction/escalation aliases remain valid fallbacks, including Chinese Angel Naval Shipyard labels.
- Location duplicate identity is now ping-specific (system + creation timestamp + creator + normalized label), never system-only, so multiple legitimate escalations in the same system are preserved.
- Adds the reported nine-row Locations sample as a regression fixture and requires both W4E-IT entries to survive independently.
- Bookmark `Expiry` remains ignored for escalation timing.
- No ESI scope changes; authenticated scope count remains 14.

## PEARL 1.0.8

- Added a separate EVE Locations clipboard importer so the existing manual escalation entry flow remains untouched.
- The importer reads escalation type and remaining hours from the bookmark Label, supports Chinese Angel Cartel Naval Shipyard labels such as `13H天使海军造船厂` / `开15H天使海军造船厂`, and imports Solar System, Region, ping Date and Creator.
- Bookmark `Expiry` is intentionally ignored because it belongs to the bookmark/ping, not the escalation timer. Escalation expiration is calculated only from the remaining time encoded in the Label and the ping creation timestamp.
- Exact duplicate location imports are skipped by system + ping timestamp + creator.
- Teamwork FC can now apply one participant set to all current-run escalations, with **Only unfinished escalations** enabled by default so completed/failed historical participation is preserved.
- Added **Remove selected** and **Remove all** controls for Teamwork run escalations without deleting their Active Escalations source records.
- Finishing and archiving a Teamwork run now removes the linked completed entries from Active Escalations after the ledger archive succeeds.
- No ESI scope changes; authenticated scope count remains 14.

## PEARL 1.0.7

- Fixed Intel/Danger monitored channels being cleared during startup before the Intel channel list finished populating.
- Intel rules, sound and related settings now persist automatically; removed the redundant manual Save Intel Settings button.
- First-open map workspace now uses balanced default proportions only when no user splitter layout exists: roughly 15% Intel/ZKill, 60% map and 25% route/panel controls, with the Intel/ZKill vertical split kept even.
- Generic startup saves can no longer promote temporary hidden-tab splitter geometry into a user preference.
- Existing saved splitter sizes remain authoritative after restart.
- No ESI scope changes; authenticated scope count remains 14.

## PEARL 1.0.6

- Corrige a falha real mostrada no log da 1.0.5: as hotkeys eram capturadas e o alvo correto era escolhido, porém `SetForegroundWindow` era recusado e o foreground permanecia no cliente anterior.
- Usa `RegisterHotKey`/`WM_HOTKEY` como entrega principal das hotkeys, mantendo `WH_KEYBOARD_LL` apenas como fallback quando o Windows recusar registrar uma combinação.
- Restaura `SetFocus` após `SetForegroundWindow` e, no fallback, conecta temporariamente a thread do PEARL tanto ao foreground quanto à thread do cliente alvo; ambos são desconectados imediatamente.
- `BringWindowToTop` continua proibido e ausente do caminho de ativação por ter causado os congelamentos de vários segundos encontrados na 1.0.3.
- Separa telemetria de hotswap/shared hotkey (`hotkey:shared`) e ciclo global (`hotkey:cycle`) e preserva a ordem configurada entre clientes que compartilham o mesmo atalho.
- Nenhum scope ESI foi alterado; continuam 14 scopes autenticados.

## PEARL 1.0.5

- Corrige regressão da 1.0.4 em que hotkeys funcionavam com uma miniatura/PEARL em foreground, mas deixavam de responder depois de clicar diretamente dentro do cliente EVE.
- O hook dedicado continua isolado da thread Qt, porém o contexto de hotkey passa a confiar primeiro no HWND raiz dos clientes EVE atualmente gerenciados pelo Preview; PID fica apenas como fallback.
- Mantém removidos `BringWindowToTop`, `SetFocus` e qualquer espera síncrona longa da ativação de clientes.
- Adiciona testes de regressão para foreground EVE por HWND, PEARL, fallback por PID, janela externa e janela minimizada.
- Nenhum scope ESI foi alterado; continuam 14 scopes autenticados.

## PEARL 1.0.4

- Corrige o congelamento grave do Preview observado nos logs: `BringWindowToTop` chegou a bloquear a thread de UI por 15,26 s durante troca por hotkey. A chamada síncrona e `SetFocus` foram removidos do caminho de ativação.
- O fallback de foreground mantém `AttachThreadInput` somente durante uma única chamada `SetForegroundWindow` e desconecta imediatamente.
- Move o hook global `WH_KEYBOARD_LL` para uma thread Win32 dedicada, isolando hotkeys do event loop Qt e impedindo que stalls da interface atrasem o processamento global do teclado.
- O refresh periódico de localização deixa de reconstruir Teamwork, Industry, Buyer, Intel, Killfeed e todos os combos ESI; agora atualiza apenas os rótulos dependentes da localização.
- Limita o lote de callbacks concluídos na thread GUI e registra callbacks/etapas lentas para diagnóstico futuro.
- Reduz polling de foreground do Preview de 120 ms para 500 ms, animações do mapa para ~30 FPS e captura ao vivo do editor de crop para 4 FPS; remove `DwmFlush` dessa captura.
- Mantém os mesmos 14 scopes ESI. Nenhum scope foi adicionado, removido ou alterado.

## PEARL 1.0.3

- Corrige a coluna **Estoque** do Industrial Works para mostrar a quantidade total realmente disponível no snapshot ESI, em vez de limitar o valor ao quanto o plano atual precisa consumir.
- Mantém **Falta** e a poda da cadeia baseadas apenas na parcela de estoque efetivamente utilizada pelo plano.
- Marcação manual como adquirido deixa de fabricar um falso número de estoque; ela satisfaz o planejamento sem alterar a quantidade ESI exibida.
- O botão/status de assets agora informa que o endpoint de assets do personagem pode ser cacheado pela CCP por até 1 hora; atualizar repetidamente ou dock/undock não força dados mais novos antes do cache expirar.
- Adiciona regressões cobrindo os casos 64 em estoque / 20 necessários e mudança de 5000 → 3000 mantendo necessidade de 2561.
- Nenhum scope ESI foi adicionado, removido ou alterado. Continuam 14 scopes autenticados.

## PEARL 1.0.2

- Fixes startup `ImportError` caused by `DEFAULT_REDIRECT_URI` being removed from the `app.esi` compatibility export surface during the 1.0.1 unused-import cleanup.
- Adds direct import-contract regression coverage for `app.esi` and `app.main_window`.
- Re-audits every 1.0.1 removed import for cross-module re-export use.
- No authenticated ESI scope changed.

## PEARL 1.0.1

- Audited the full source/resource/config surface conservatively and removed only verified redundant generated top-level artifacts and unused imports.
- Startup splash now prefers a transparent radar/ship PNG instead of rendering the opaque black-square ICO.
- Remaining main-window combo boxes now ignore mouse-wheel selection changes.
- Industrial Works automatic recalculation is silent; visible calculation progress is explicitly user-triggered and shares an existing row to prevent layout jumps.
- Added external-window isolation policy coverage for Preview switching and inactive-client minimization.
- ESI scope set remains unchanged at 14.

## PEARL 1.0.0

- Introduces the **Industrialist** workflow: physical production locations are persistent station profiles and category warehouses, with location-aware stock and a dedicated Logistics transfer plan.
- Adds personal Blueprint and Industry Job ESI integration for real blueprint ME/TE/BPC runs and production already in progress. Authenticated scope total increases from 12 to 14.
- Adds Tech II structure rig presets and corrects engineering/reaction/reprocessing rig bases and security multipliers; official structure role bonuses can be overridden manually and restored.
- Adds economic material value, cash-to-finish and industry installation-fee estimates using Jita inputs, CCP adjusted prices, current system cost index, structure cost reduction, facility tax and SCC surcharge.
- Makes Industrial Works configuration dialogs modeless so Preview remains interactive while editing station, rig, ME/TE or ore-variant settings.
- Removes the old Ctrl+thumbnail minimize action, adds a direct Windows foreground fast path with the proven AttachThreadInput sequence as fallback and adds step-level activation diagnostics.
- Avoids periodic UI churn when automatic ESI location polling returns unchanged locations.

## 0.9.9

- Restored refined minerals, moon materials and ice products to Production resource collection so Mining is driven by the same remaining base-material deficits.
- Moved the full-chain copy action beside the base-input copy and kept Excel/EVE Multi-Buy compatible output.
- Added background Jita 4-4 base-cost, missing-input and sale estimates using batched market aggregates.

# PEARL 0.9.9

- Industrial Works dropdowns are wheel-safe.
- Clarified storage vs production/manufacturing location labels.
- Added per-category acquired-item clearing.
- Expanded/reflowed the Mining Region/Space selector.

# 0.9.8

- Made Mining source selection deterministic and excluded Border/A0 ores and Spodumain from automatic plans.
- Corrected Resource Processing skill-family mappings and added gas decompression support.
- Added Gas to the Mining workspace, including compressed-gas stock conversion through refinery + ESI skill efficiency.
- Doubled Production/Mining table heights, widened the space selector and display the selected ore grade directly.
- Changed industrial clipboard output to Excel/Multi-Buy-friendly tab-separated rows.
- Made background ESI asset refresh silent so progress bars no longer cause layout jumps.

## PEARL 0.9.7

- Fixed Industrial Works Mining source selection so only real asteroid ore, moon ore and ice families are considered; modules/charges and Prismaticite/Unrefined mechanics are excluded.
- Added High-sec/Low-sec/Null-sec/Wormhole/Pochven source filtering, red incompatibility warnings and a Where to obtain fallback view.
- Main Mining lists now use base ore families; double-click opens non-compressed grade/variant selection with required-quantity comparison.
- Moved heavy Production/Mining calculations to background workers with progress and coalescing; target item/quantity changes apply only when Calculate chain is pressed.
- Added a dedicated favorite-location shortcut and persistent per-structure industrial profiles with structure-type detection where ESI provides it.
- No authenticated ESI scope changed.

## PEARL 0.9.6

- Reorganized Industrial Works production tables and merged ME/TE editing.
- Added preconfigured station/rig profiles with editable bonuses.
- Added Mining targets from the active production chain using reprocessing skills, station/rig/implant bonuses and existing raw inventory.
- Industrial Works refreshes assets/locations/skills once when entered.

## PEARL 0.9.5

- Industrial Works Production is now inventory-aware: owned/acquired intermediate items prune their lower material branches, including partial stock.
- Added reusable manual station profiles with structure presets, rigs, implants and future reprocessing fields.
- Manufacturing and Reaction groups can use different station profiles.
- Added effective production-time calculations with blueprint TE and ESI Industry / Advanced Industry / Reactions skills.
- Expanded manufacturing-character/inventory-location controls and added favorite inventory locations.
- Added clearer acquired/satisfied row feedback.
- Added `esi-skills.read_skills.v1`; existing characters must reconnect once to load industrial skill levels.

## PEARL 0.9.4

- Reorganiza **Industrial Works > Produção** para dar prioridade às listas: o seletor de item/quantidade/ME/SDE agora abre em uma janela separada pelo botão compacto **Selecionar item**.
- Aumenta a altura mínima das tabelas para aproximadamente oito linhas visíveis por categoria e compacta a largura do produto; **Usado por** mostra o conteúdo completo no hover.
- Remove os textos explicativos redundantes da área principal de Produção.
- Adiciona marcação manual **adquirido** para cada item das listas.
- Adiciona seleção de personagem de fabricação e local de estoque, com leitura opcional dos ativos pessoais via ESI e colunas **Estoque** / **Falta**.
- Itens dentro de containers/ships são atribuídos ao local ESI raiz antes de somar o estoque.
- Adiciona o scope autenticado `esi-assets.read_assets.v1`; personagens existentes precisam de uma reconexão ESI para usar a comparação de estoque.

## PEARL 0.9.3

- Reorganiza **Industrial Works > Produção** em duas visões: **Coleta de recursos** e **Construção**.
- Coleta de recursos mostra somente as matérias-primas finais da cadeia, agrupadas por asteroides/minerais, lua, gelo, gás, PI, exploração/salvage e outros recursos base.
- Construção separa Manufacturing e Reactions e mantém quantidade necessária, runs, saída por run, produzido, sobra e ME.
- Adiciona **Copiar itens base da linha de produção**, copiando apenas os ingredientes iniciais necessários para produzir o item do zero, sem intermediários.
- Adiciona cópia da janela inteira e de cada categoria individual em Coleta e Construção.
- Mantém PI como recurso base sem decompor a cadeia de PI.
- Nenhum scope ESI alterado.

## PEARL 0.9.2

- Corrige HTTP 404 ao baixar os dados industriais após mudança do layout do dump do Fuzzwork.
- Usa o novo caminho `dump/latest/csv/*.csv`.
- Mantém fallback automático para os formatos antigos `.csv.bz2`, `.csv.gz` e `.csv`.
- O parser industrial agora aceita CSV puro, gzip e bzip2 sem alterar o cache SQLite final.
- Nenhum scope ESI alterado.

## PEARL 0.9.1

- Added the first functional **Industrial Works > Production** planner.
- Added compact buildable-item browsing by EVE market-group hierarchy plus text search.
- Added recursive manufacturing/reaction expansion down to non-blueprint inputs, leaving PI and resource inputs as base materials in this first version.
- Added exact fixed-batch planning: required amount, minimum runs, output per run, produced quantity and surplus are tracked for every intermediate.
- Added Material Efficiency support with a configurable default BPO ME and editable per-product manufacturing ME overrides. Tech II products default to invented-BPC ME 2 until changed; reactions use ME 0.
- Shared intermediate requirements are aggregated before selecting downstream runs, avoiding independent over-rounding of the same reaction/component used by multiple parents.
- Added first-use selective SDE download and a local SQLite industry cache instead of bundling the full EVE catalog into the executable.
- Mining remains a reserved empty Industrial Works page for the next iteration.
- No authenticated ESI scope was added, removed or changed.

## PEARL 0.9.0

- Added optional **Regional gates** to jump-drive/conduit routing. Stargates that cross a region boundary can be used as long-range shortcuts without consuming the ordinary hybrid-gate budget.
- Kept A→B and suggested-escalation Regional gates settings independent and disabled by default.
- Added compact map markers for Jove Observatory systems (Unidentified Wormhole-capable locations) and ice systems.
- Added the new main **Industrial Works** workspace beside Pathfinder with empty **Mining** and **Production** sub-tabs ready for incremental industrial tooling.
- Bundled the static `JoveSystems.csv` and `iceSystems.csv` marker datasets from SMT under the existing MIT attribution.
- Preserved 0.8.10 route-origin separation, manual cyno-only sending and Preview foreground cleanup.
- No authenticated ESI scope was added, removed or changed.

## PEARL 0.8.10

- Separated A→B and suggested escalation route origin characters so changing one planner cannot alter the other.
- Manual-origin A→B jump routes can now send only the registered cyno route when the traveling ship is not registered in PEARL.
- Coalesced Preview foreground events and skipped redundant native topmost/name-overlay operations while preserving the known-good 0.8.8 activation path.
- Added Preview timing diagnostics for unusually slow foreground activation/state refreshes.
- No authenticated ESI scope was added, removed or changed.

## PEARL 0.8.9

## 0.8.9
- Stabilized suggested escalation routes across waypoint/fuel synchronization.
- Added Jump Freighters skill level to A→B Jump Freighter fuel estimates.
- Finalizing Teamwork runs now completes all listed escalations before archive.
- CLR intel circles now fade/shrink in white.
- Fixed Teamwork receipt extra-recipient text being reset during refresh.
- Added compact GitHub Release highlights and per-version update-popup dismissal.


- Fixed suggested escalation routes being wiped after Teamwork/accounting synchronization.
- Treats `purchased`, `active` and `in_progress` as the same open routing state, so fuel updates cannot invalidate a route just because Teamwork normalized a status label.
- When the real set of active escalation stops changes, PEARL now recalculates the suggested route from the current location instead of blanking the route immediately.
- Keeps the existing suggested route visible while an automatic replacement is calculated, and clears it only when fewer than two active escalations remain or no valid replacement exists.
- Added regression coverage for the fuel-sync `purchased -> active` transition and route-preservation behavior.
- No authenticated ESI scope was added, removed or changed.

## PEARL 0.8.8

- Fixed the Preview window-switch regression affecting thumbnail clicks, direct/shared hotkeys and hotswap cycling.
- Restored the known-good 0.8.4 Windows foreground activation path shared by all Preview switching methods.
- Removed the 0.8.5 target-thread/root-normalization activation hardening and retry path that remained active in 0.8.7.
- Preserved all 0.8.7 click behavior and 0.8.6 Teamwork/EVE Mail/Market Monitoring changes.
- No authenticated ESI scope was added, removed or changed.

## PEARL 0.8.7

- Fixed a Windows Preview regression where clicking a thumbnail could fail to switch to the selected EVE client.
- Restored client activation to the actual mouse input event instead of deferring it through `QTimer.singleShot(0, ...)`.
- Preserved the newer foreground hardening added in 0.8.5: root HWND normalization, `AttachThreadInput`, foreground verification, activation logs and one bounded retry.
- No authenticated ESI scope was added, removed or changed.

## PEARL 0.8.6

- Fixed EVE Mail receipt colors to use the exact in-game palette values.
- Final receipt amount now shows the actual transferred ISK including reimbursement adjustments.
- Reimbursement no longer counts as 10/10 profit; profit is based on loot credit minus investment share.
- Removed personal default receipt footer/subject and made generic defaults follow the selected language.
- Added `MyCorp,MyAlliance,MyFriends` as the extra-recipient formatting placeholder.
- Added guided Market Monitoring setup: channel selection -> Regions & Filters -> automatic start after a valid target is selected.
- No ESI scope changes.

## PEARL 0.8.5

- Groups Teamwork history by run in an expandable tree, keeping each run compact while preserving per-member credit/investment/profit details underneath. The global pooled unpaid-credit settlement remains the default.
- Adds optional settlement of selected runs, deletion of selected historical runs, and safe settlement invalidation when a settled source run is removed.
- Carries Teamwork reimbursement transfers into final loot settlement: amounts a member owes are deducted from that member's payout and amounts owed to a member are added to the payout, while the final distributed total still closes exactly against the entered net sale.
- Adds optional automatic EVE Mail receipts after settlement, with configurable sender, paid-member recipients, extra character/corporation/alliance recipients, subject, intro, footer and a restricted EVE-safe color palette. Receipt failure never rolls back an already saved settlement.
- Adds Teamwork controls to import later-bought Active Escalations, remove selected/all saved members, and remove selected/all participants from a run without deleting the saved member. Non-participants are hidden from run settlement/history summaries.
- Hardens Preview mouse activation by leaving the `WM_MOUSEACTIVATE/MA_NOACTIVATE` transaction before requesting foreground activation, attaching input threads when needed, performing one bounded retry, and logging activation diagnostics for future rare failures.
- Makes Focus Active Client center/zoom the active solar system instead of fitting the whole region, labels first-hop cross-region boundary nodes with the destination region name, and lets Favorites focus locations or send routes to all/individual characters.
- Prevents Pharolux overlay markers from masking system hover details, moves Intel alert text to a separated footer in system tooltips, keeps sovereignty disabled by default, simplifies map context-menu route wording, and removes the redundant Select Escalation Here action.
- Preserves the strict 0.8.4 jump-range boundary fix and all existing Pathfinder/privacy/updater behavior.
- No authenticated ESI scope changed.

## PEARL 0.8.4

- Removes the unsafe +0.05 LY Pharolux bridge-range tolerance. Jump/bridge eligibility now uses the configured ship range with only a microscopic floating-point epsilon.
- Adds a regression test for the real `0VK-43 → T6GY-Y` case: PEARL calculates about 8.013 LY and correctly rejects the T6GY-Y Pharolux for an 8.0 LY Black Ops.
- Displays jump/bridge leg distances to three decimals in route details for easier comparison with EVE's client readout.
- Preserves 0.8.3 Preview sharing/offline-profile behavior and all previous routing, Teamwork and Pathfinder integrations.
- No authenticated ESI scope changed.

## PEARL 0.8.3

- Preview direct/shared hotkeys can now be reused across any number of characters and rotate only through open clients sharing the key in hotswap order.
- Offline profile hotkeys remain saved but are removed from the active hook while their clients are closed.
- Sources and Hotswap tables show online clients by default; saved offline profiles remain persistent and can be revealed with an explicit toggle when editing is needed.
- Crop favorites now store reusable templates/slots so both single and multi-source crop sets can be transferred to other character groups.
- Layouts now store reusable positional slots and apply to the current online group without copying source identity/display names.
- Preview schema v3 preserves prior profile visual settings during migration.
- Added pure, Qt-independent sharing helpers and regression coverage for shared hotkeys, offline persistence, reusable crops/layouts and migration behavior.
- No authenticated ESI scope changed.

## PEARL 0.8.2

- Completes a full eight-language UI catalog audit across pt-BR, English, Spanish, French, German, Italian, Russian and Simplified Chinese. Every catalog now carries the same 1,209 keys and the audit validates formatting placeholders in every language.
- Replaces the remaining silent English fallbacks in legacy and dynamically reached labels, including Preview crop presets, Intel state/filter labels, map kill labels, route hints, Teamwork history labels and other older UI paths.
- Moves remaining user-visible hard-coded Portuguese/English strings into the translation catalog, including detached-map/timer chrome, demo/calibration content, Preview headers/placeholders and startup copy.
- Polishes awkward interface copy, including the Pathfinder loading message, and removes Portuguese leakage found in French route/ship wording.
- Adds `tools/audit_i18n.py`, which audits the entire catalog rather than only known call sites, checks placeholder parity, detects Portuguese leakage and flags user-visible prose that bypasses i18n, including f-string UI literals.
- Audits runtime source paths and removes 24 high-confidence unused function/method definitions plus one unused class while retaining documented Qt callbacks, HTTP overrides, public/tested helpers and compatibility aliases.
- Adds `tools/audit_source_paths.py` so new zero-reference runtime definitions must be classified instead of silently accumulating.
- Preserves the 0.8.1 pooled Teamwork settlement and route-cost logic, the 0.8.0 integration pass, Pathfinder privacy boundary and all existing updater behavior.
- No authenticated PEARL ESI scope changed.

## PEARL 0.8.1

- Reworks Teamwork real-sale accounting into one pooled unpaid credit ledger: every archived unpaid run contributes its original per-player loot credit, while the actual net sale is distributed once across the combined balance of all unpaid runs.
- Keeps immutable per-run/per-player credit rows in the upper Teamwork history while the lower settlement table aggregates the total credit, percentage, actual payout and actual profit owed to each member across the complete unpaid pool.
- Prevents selecting individual historical runs from splitting a real-sale settlement into separate batches; settling the sale closes every run represented by the current unpaid pool in one accounting event.
- Fixes shortest-route presentation when an escalation is already in the system where the conduit/cyno route starts. The zero-travel escalation remains the first stop for route accounting/display while ESI correctly sends only the next travelled leg.
- Changes equal-step gate routing to prefer free ordinary gates over Ansiblex/wormhole shortcuts. Multi-stop gate routes inherit the same lower-shortcut-cost tiebreak.
- Changes Pharolux cyno support so a bridge is selected only when it strictly reduces the number of cyno travel steps; an equal-length all-gate route wins to avoid unnecessary fuel/bridge use and jump-timer impact.
- Preserves the 0.8.0 Teamwork/map integration, ADM display, Pathfinder WebView2 integration, sequential route delivery and 0.7.9 route-integrity contract.
- No authenticated PEARL ESI scope changed.

## PEARL 0.8.0

- Presents the startup splash as image + credit only and keeps it visible for at least three seconds so the main-window construction does not flash through startup.
- Compacts the Pathfinder privacy/login explanation into a `?` button, updates the loading copy, and preserves the browser-owned WebView2 session so users normally authenticate once.
- Makes Teamwork and Active Escalations bidirectional for creation, investment/loot/profit and completion state; adding an already-open Active escalation from Teamwork retroactively links it instead of duplicating it.
- Adds Teamwork right-click destination actions and Quick Jump using the configured A→B jump profile, with an option to switch to the attached map automatically while leaving a detached map untouched.
- Adds unnumbered red `OPEN CYNO <system>` callouts to the cyno logistics route exactly at primary jump destinations.
- Gives conduit, cyno and normal routes distinct visual roles: fast/thin conduit paths, intense cyan gate/Ansiblex risk flashes, slow/thick cyno support, and medium pastel normal routes. Conduit lines render above cyno lines.
- Forces neutral/hostile/red intel markers to red instead of the previous pale/white appearance.
- Updates the ADM reader for the current `/sovereignty/systems/` schema (`solar_systems → claim → alliance → development`), shows Military/Industry/Strategic values in hover, and prints them next to system names while the ADM filter is selected.
- Makes explicit map refresh force ADM/live data, wormholes and Pharolux; a manual Pharolux refresh is queued if a previous Pharolux worker is still running instead of being dropped.
- Adds six-second, de-duplicated automatic sequential route delivery: after both conduit and cyno pilots are confirmed at the current escalation point, the next leg is sent to both without changing the full-route visual mode.
- Preserves 0.7.9 route-integrity normalization, 0.7.8 Pharolux ownership policy and lightweight packaged WebView2 Pathfinder integration.
- No authenticated PEARL ESI scope changed.

## PEARL 0.7.9

- Audits and repairs route-planner consistency across calculated steps, route panels, map animation, persisted payloads and ESI waypoint delivery.
- Fixes the A→B Black Ops route panel being covered by the cyno logistics route widget.
- Fixes cyno ESI delivery dropping the first actual jump/cyno waypoint, including single-jump routes.
- Makes continuous primary `steps` the canonical route chain; redundant Black Ops route lists are normalized before display/map/send.
- Keeps cyno logistics `cyno_steps` and `cyno_route` independent from the Black Ops route.

## PEARL 0.7.8

- Confirms the lightweight WebView2 Pathfinder surface can open inside the packaged PEARL executable and fixes the build gate that falsely rejected a working executable because PyInstaller TOCs did not expose the expanded `lib/` paths. The frozen executable runtime probe remains the authoritative release check.
- Narrows Pharolux route candidates to structures owned by the active character's own alliance/corporation or explicitly trusted alliances, with **Brave Collective** trusted by default. Positive standing alone no longer makes a Pharolux eligible.
- Uses only public ESI affiliation/corporation/name-resolution endpoints for the new Pharolux ownership filter, so no authenticated ESI scope is added. Old broad Pharolux caches are invalidated once on upgrade.
- Teamwork synchronization is now explicitly append/update for the current run: existing buyer and participant selections are preserved, new open escalations are added, and unrelated historical completed/failed escalations are not pulled into the live run.
- Completing/failing an escalation in Teamwork excludes its linked source escalation from suggested map routes and invalidates any stale recommended escalation plan immediately.
- Preserves the 0.7.7 detached-map reattachment fix.

## PEARL 0.7.7

- Fixes the frozen one-file Pathfinder backend by placing qtwebview2 0.5's managed WebView2 assemblies and x64 WebView2Loader under the root `lib/` path that its `sys._MEIPASS` resolver actually uses.
- The post-build audit now validates exact frozen paths instead of merely finding DLL names somewhere in PyInstaller TOCs, and rejects the duplicate `qtwebview2/lib` payload to preserve the small executable.
- The frozen WebView probe writes privacy-safe stage diagnostics to the build console even though `PEARL.exe` is windowed.
- Fixes the live map disappearing after the first detach/reattach cycle by explicitly removing it from `DetachedMapWindow`'s stacked layout, reparenting it to the original splitter and forcing the graphics viewport visible before fitting the map.

## PEARL 0.7.6

- Corrected the false-negative readiness path exposed by the 0.7.5 Windows test, where the disposable WebView2 host appeared but PEARL later declared the component unavailable.
- Replaced readiness based on qtwebview2's internal `initialization_done` signal with a real local HTML render verified through the public `domContentLoaded` bridge signal.
- Removed forced `lazyload=False` from both the probe and the real Pathfinder/companion WebView2 surfaces, matching qtwebview2's documented widget lifecycle.
- Kept the disposable native host required by WebView2 but moved it off-screen to eliminate the small black probe window shown during testing.
- Preserved COM STA initialization, Python 3.13 x64, install/build WebView2 gating, the persistent browser-owned Pathfinder profile and all authentication privacy boundaries.
- Preserved all route, Lite Mode, Teamwork, highsec and wormhole behavior from 0.7.2-0.7.5. No authenticated PEARL ESI scope changed.

## PEARL 0.7.4

- Removed the 0.7.3 `wryview` Pathfinder backend after the Windows diagnostic confirmed repeated native `0xC0000005` access violations in the isolated probe.
- Switched Pathfinder to stable `qtwebview2==0.5.0` + `pythonnet==3.1.0`, using the Windows Microsoft Edge WebView2 Runtime without Qt WebEngine/Chromium.
- Pinned install/run/build BAT files to Python 3.13 x64 (`py -3.13`) while the native browser integration is stabilized.
- Hardened the browser privacy boundary: the WebView2 profile is browser-owned, PEARL does not read/write cookie or password APIs, and navigation state strips user-info, query strings and fragments before entering Qt state.
- Kept EVE SSO/new-window navigation inside the same WebView2 profile while allowing PEARL's map bridge only on the configured Pathfinder HTTPS `/map` origin.
- Improved the disposable browser probe with privacy-safe stage diagnostics and hex Windows return codes.
- Added a PyInstaller audit requiring WebView2/Python.NET assemblies and rejecting stale `wryview`, Qt WebEngine or Chromium payloads.
- Fixed the `LOGGER` NameError found by diagnostics in the automatic Ansiblex failure callback.
- Preserved all 0.7.2 route persistence, Pathfinder-route, highsec, Teamwork, wormhole-volume and Lite Mode behavior. No authenticated PEARL ESI scope changed.

## PEARL 0.7.3

- Replaced the failing PySide6.QtWebView experiment with the lightweight `qtwebview2` + `wryview` Windows WebView2 backend. Qt WebEngine/Chromium remains excluded from the executable.
- Pathfinder WebView2 remains fully lazy and is probed in a disposable child process only when the Pathfinder tab is opened, so a native web backend failure cannot prevent PEARL startup.
- Added an immediate **Retry web component** path with no multi-hour failure cache.
- Added a dedicated persistent WebView2 user-data profile under Windows LocalAppData. The browser runtime owns Pathfinder cookies/site state so the Pathfinder session can survive PEARL restarts without PEARL storing credentials in its configuration.
- Established an authentication privacy boundary: PEARL does not call cookie APIs, does not save/read Pathfinder/EVE passwords or authentication tokens, does not serialize the browser URL, and does not run its integration JavaScript on EVE SSO/login/callback pages.
- The Pathfinder JavaScript bridge is allowed only on HTTPS pages on the configured Pathfinder origin whose path is `/map` or `/map/...`, and returns only map topology, active character ID and current location.
- SSO/new-window navigation is redirected into the same embedded WebView2 session/profile instead of creating a PEARL-managed authentication store.
- Preserved the 0.7.2 route persistence, Lite Mode, Teamwork placement, Pathfinder routing and highsec safety rules.
- Pinned `qtwebview2==0.6.0rc10` and `wryview==0.4.0`, with build-environment checks and PyInstaller hidden imports.
- No authenticated PEARL ESI scopes changed.

## PEARL 0.7.2

- Restored safe startup after the 0.7.1 native Qt WebView experiment could terminate immediately after the splash: the first QWebView construction is now isolated in a child-process probe, failed probes are cached temporarily, the native backend is no longer forced through an undocumented environment variable, and the real Pathfinder surface is created lazily only after the main PEARL window exists.
- Kept the lightweight WebView2 packaging path and the build-time audit that rejects bundled Qt WebEngine/Chromium payloads.
- Calculated route visuals are now transient by default on startup; route inputs/settings remain saved. Added the opt-in **keep routes on close** control beside the clear-route action.
- Added optional A > B routing through wormhole edges read from the integrated Pathfinder map, independently from the existing Thera/Turnur shortcut option.
- Reorganized long A > B options into separate rows and added full-text hover tooltips to long route/settings controls.
- Moved Teamwork FC into Escalation Planner beside Active Escalations; Regions & Filters is now the rightmost planner tab.
- Thera/Turnur alerts now share the Intel & Danger master volume instead of keeping a separate volume slider.
- Reorganized global settings into separate readable rows while keeping update checking/current/latest version controls together on the final row.
- Added persistent Lite Mode: disables route/map attention animations, slows ESI/map/wormhole/Pathfinder/Preview/chatlog-management polling, and restarts PEARL when Lite Mode is turned back off so visual components are restored cleanly.
- Added highsec route constraints: carriers, dreads, FAX, supers/titans and Rorqual are blocked from highsec destinations; Black Ops and Jump Freighters may jump out of highsec to a valid low/null cyno and use gate-only tails when entering highsec. Cyno waypoint export contains only actual jump destinations, never the highsec gate tail.
- Added dedicated 0.7.2 regressions for startup isolation, route persistence, Pathfinder graph edges, Lite Mode, Teamwork placement, shared wormhole volume and highsec routing.
- No authenticated PEARL ESI scopes changed.

## PEARL 0.7.0

- Added an embedded Pathfinder workspace after Teamwork FC using Qt WebEngine.
- Added an in-page Pathfinder bridge that reads live map topology, active Pathfinder character and current location without copying Pathfinder authentication tokens into PEARL.
- Added persistent normalized Pathfinder wormhole cache and cyan wormhole/destination overlays to regional and Universe maps.
- Added automatic detached-map switching to a shared-session Pathfinder view while the matching active character is in wormhole space.
- Kept the feature isolated when Qt WebEngine is unavailable and added an external-browser fallback.
- Added explicit QtWebEngine build imports and environment checks.
- Added a source-level Qt symbol/import audit to catch missing Qt imports before startup/build testing.
- Added dedicated 0.7.0 regression tests for Pathfinder parsing, W-space detection, tab placement, map integration, detached switching and build dependencies.
- No authenticated PEARL ESI scopes changed.

## PEARL 0.6.7

- Kept the first-launch splash visible for a minimum of two seconds without affecting tray reactivation.
- Added a separate Universe icon and Thera/Turnur hazard indicators to the Universe view.
- Added blink/pulse animation to Thera and Turnur markers.
- Moved sovereignty into the standard map Layers panel and tied friendly-owner highlighting to known blue alliance standings.
- Reworked ADM acquisition/fallback and added per-system ADM labels with calibration controls.
- Moved favorites into a dedicated dialog opened from the live-map control bar.
- Removed the visible live-data status label while preserving refresh state internally.
- Added optional A > B routing through currently known Thera/Turnur exits, with ESI route sending disabled when a wormhole crossing is required.
- No authenticated ESI scopes changed.

## PEARL 0.6.6

- Added a single-select live-data overlay bar below the main map with icon-only controls and hover tooltips.
- Added proportional white map circles for public ESI NPC kills, ship jumps, ship kills, pod kills, sovereignty, ADM and raidable Skyhooks.
- Added a persistent 25-250% overlay scale slider; switching metrics preserves the user's scale, and selecting no metric removes every live-data white circle.
- Uses official public ESI instead of scraping Dotlan where equivalent source data is available. Ship jumps are used transparently as the public traffic metric because public ESI does not expose exact unique pilots in space per system.
- Added sovereignty-system parsing with separate Military, Industry and Strategic index details and a safe fallback to legacy sovereignty ownership when the newer route is temporarily unavailable.
- Added raidable Skyhook windows with current/upcoming status and remaining-time tooltips.
- Added public EVE-Scout Thera/Turnur discovery with cached five-minute refresh and schema-tolerant normalization.
- Added animated Thera black/yellow and Turnur red/black hazard rings to the map; hovering the system or ring shows hub, status, signature and remaining lifetime.
- Added deduplicated Intel-feed alerts for new Thera/Turnur connections only when the connection is in a region containing a configured ESI character location, including inactive configured characters.
- Added independent Thera/Turnur alert enable, preset/custom WAV, test button and volume settings; the default preset is siren.
- Changed hostile Intel map markers to red with an orange edge while keeping CLR yellow.
- Added an immediate lightweight PEARL startup splash with the requested English AI credit and a direct link to Slazanger's SMT GitHub repository; minimized startup skips the splash.
- Kept live overlay controls outside the detachable graphics view so the detached-map design remains unchanged.
- Preserved the 0.6.5 Python 3.14+ build guidance, Battle Report fixes and the 0.6.4 background-task stability architecture.

## PEARL 0.6.5

- Changed the recommended Windows build runtime from Python 3.13 to Python 3.14+.
- Build/install scripts now use the newest registered Python 3 (`py -3`) instead of hard-coding one minor version.
- Added a build-environment checker that verifies Python, PySide6, PyInstaller and requests before packaging.
- Raised PySide6 to `>=6.10.1,<7`, the first Qt for Python release with official Python 3.14 support.
- Raised PyInstaller to `>=6.15`, the first PyInstaller release with Python 3.14 support.
- Added a startup warning when a copy of PEARL was built/run with Python older than 3.14, including a persistent **Don't show again** action.
- Clarified in the warning and README that users of the prebuilt `PEARL.exe` do not need Python installed because the interpreter is bundled into the executable.
- Kept Python versions newer than 3.14 eligible for source builds instead of rejecting them by version number; dependency compatibility is checked at install/build time.
- Reworked zKill battle compaction so a Battle Report is local to one solar system instead of merging simultaneous losses from the whole region.
- Capped each compact battle episode to its configured time window from the first loss, preventing a long chain of unrelated kills from extending one report indefinitely.
- Battle Report matchup labels now use configured blue standings: allied groups such as BRAVE and Goonswarm are shown on the same side instead of being rendered as opponents simply because both lost ships.
- Enlarged and clarified the Battle Report UI with Allies/Hostiles panels, system/time heading, affiliation summaries, ISK column, larger rows and a resizable side splitter.
- Improved main/planner tab readability with stronger contrast, larger minimum tab widths, scrolling instead of text compression and full-label tooltips.
- Preserved the 0.6.4 background-thread and ESI-serialization stability changes.

## PEARL 0.6.4

- Reworked short background jobs after the 0.6.3 crash logger captured another native `Fatal Python error: Aborted` while two ESI structure requests were active.
- Removed the transient `QThread + QObject FunctionWorker` pattern from navigation, location refresh, Pharolux, Ansiblex, killfeed, blue contacts, EVE Mail, update checks, universe download and Teamwork fleet import.
- Added a standard-library `BackgroundTaskHub`: jobs run in daemon Python threads, never own Qt objects, and all UI callbacks are delivered by one GUI-thread QTimer.
- Serialized Ansiblex and Pharolux discovery through one `esi_structures` task group so the two expensive structure scans cannot run at the same time.
- Added a second structure lock inside `EsiClient`, covering structure search/info calls even when route planning performs a Pharolux lookup outside the normal background cache refresh.
- Removed `QThread.currentThread()` from EVE Mail background work so Python worker threads are never unnecessarily adopted as Qt threads.
- Migrated the universe downloader off transient QThread workers; the chatlog monitor is now the only QThread created by MainWindow because it intentionally owns a long-lived QTimer.
- Reviewed the remaining chat monitor lifecycle: its timer is created/stopped/deleted in the worker thread and shutdown is invoked through `QueuedConnection`.
- Pinned the official Windows build scripts to Python 3.13 instead of using whichever Python version the `py` launcher selects by default.
- Crash diagnostics now record Python, PySide6 and Qt versions at every process start to make future native-crash comparisons reproducible.
- Preserved every routing, map, Teamwork, Preview, audio and updater behavior from 0.6.3.

## PEARL 0.6.3

- Fixed a second native crash family unrelated to audio. Crash diagnostics showed repeated `Fatal Python error: Aborted` while background ESI structure workers were alive.
- Corrected QObject/QThread cleanup so worker QObjects schedule `deleteLater()` from their owning worker thread before the QThread event loop exits.
- Removed unsafe `thread.finished -> worker.deleteLater` cleanup connections across navigation, location, Pharolux, Ansiblex, killfeed, contacts, mail sync, app updater, universe updater and Teamwork fleet import.
- Serialized ESI access-token refresh/cache mutation to prevent concurrent structure workers from rotating the same character token at the same time.
- Expanded normal shutdown coverage to Ansiblex, killfeed and blue-contact workers.
- Kept the persistent crash logger and all 0.6.2 audio/UI/Teamwork/routing fixes.

## PEARL 0.6.2

- Remove o backend `PySide6.QtMultimedia`/FFmpeg dos alertas após o crash logger capturar um `Fatal Python error: Aborted` exatamente na inicialização multimídia.
- Reimplementa a reprodução de alertas WAV com a API nativa `winsound.PlaySound` no Windows; sons personalizados passam a aceitar somente `.wav`.
- Preserva o controle de volume criando cópias PCM WAV ajustadas em cache quando necessário, sem dependências multimídia de terceiros.
- Remove a coleta forçada de `PySide6.QtMultimedia` do `PEARL.spec`, reduzindo componentes desnecessários no executável.
- Corrige a opção sem texto nas configurações do mapa destacado: o checkbox de zoom na região do cliente ativo agora recebe sua tradução corretamente.
- Remove `resources/pea.ico` duplicado e `resources/pea.png` sem referências; `resources/pearl.ico` permanece como ícone canônico.
- Audita as oito tabelas de idioma, corrige a chave ausente `ansiblex_refresh_running` e elimina inconsistências de placeholders de formatação.

- Estabiliza callbacks nativos do Preview/Windows: eventos WinEvent agora entregam o trabalho pela fila do Qt e eventos estruturais ignoram janelas do próprio PEARL para evitar ciclos reentrantes de DWM/SetWindowPos.
- Evita reaplicar TOPMOST/NOTOPMOST no HWND principal a cada troca de aba; a chamada nativa só ocorre quando o estado realmente muda.
- Adiciona `pearl-crash.log` persistente com `faulthandler`, exceções Python/threads, mensagens Qt e breadcrumbs de troca de aba/render; o conteúdo passa a ser incluído em novos JSONs de medidas.
- Corrige o pulinho visual recorrente no planejador A>B: o refresh ESI periódico não esconde mais o resumo de combustível antes de reapresentar a mesma rota.
- Reduz redraws pesados do mapa quando ele está oculto, evitando reconstruções completas durante o uso de Timers/Teamwork e durante trocas rápidas de aba.
- Mantém o mapa destacado como superfície ativa: se a janela destacada estiver visível, localização ESI e redraws continuam normalmente mesmo com outra aba principal selecionada.
- A abertura da aba Mapa passa a usar atualização por assinatura (`force=False`) para não empilhar renders desnecessários.
- Aumenta a largura da coluna de nomes no resumo de acertos da Teamwork e remove a coluna redundante de loot mínimo pendente.
- Corrige a projeção mínima da Teamwork para dividir o loot mínimo de cada escalation pendente entre os participantes daquela escalation.
- Adiciona importação segura do histórico Teamwork a partir de JSON escolhido pelo usuário, com merge por IDs para evitar duplicações.
- Adiciona limpeza do histórico de trabalho com confirmação e backup automático antes do reset.
- Adiciona arquivos mensais independentes em `teamwork_monthly`, preservados mesmo ao limpar o histórico atual.

## PEARL 0.6.0

- Added a background GitHub Release update checker for the official public repository.
- Stable update discovery accepts only exact `vX.Y.Z` tags and ignores drafts, pre-releases and historical mixed tag names.
- Added a non-blocking "new version available" dialog that opens the official GitHub Release; PEARL never downloads or executes internet updates automatically.
- Added update controls to Settings: automatic checks, installed/latest version display and manual check button.
- Added a three-hour update-check cache and six-hour long-running refresh timer.
- Standardized the distributed executable name to `PEARL.exe`.
- Added local newest-executable handoff for future PEARL 0.6.0+ portable copies.
- Preserved the complete Teamwork FC run ledger, real loot-sale settlement, backups and route-state fixes from 0.5.9.

## PEARL 0.5.9

- Corrige o retorno/flicker de rotas antigas no planejador A>B e nas sugestões: limpar uma rota agora remove também o cache A>B e cancela continuações pendentes após refresh ESI.
- Ao iniciar um novo cálculo A>B ou uma nova sugestão, a rota e o resumo de combustível antigos são retirados imediatamente enquanto o novo worker calcula o resultado.
- Adiciona histórico persistente de runs da Teamwork FC em arquivo separado `teamwork_ledger.json`, com escrita atômica e backups automáticos em `teamwork_backups`.
- `Finalizar run` arquiva participantes, escalations, compradores, investimento, loot registrado, lucro estimado e acerto de ressarcimentos, preservando membros/alts para a próxima run.
- A janela de histórico permite acumular várias runs até a venda do loot, inserir o valor líquido real da venda e dividir o ISK proporcionalmente ao loot registrado de cada pessoa.
- O fechamento da venda calcula também o lucro real de cada membro após sua parcela de investimento, marca as runs como pagas sem apagar o histórico e remove apenas o lote já liquidado da fila pendente.
- Permite exportar o histórico completo como CSV compatível com Excel ou JSON para backup/auditoria.

## PEARL 0.5.8

- Reorganiza a aba **Teamwork FC** para priorizar histórico, resumo e pagamentos: cadastro de membros e configurações da run passam para a janela **Configurar membros**.
- Substitui os quatro cards altos por indicadores compactos em uma única linha e usa splitters redimensionáveis nas áreas principais.
- Garante barras de rolagem nas tabelas de escalations, resumo, pagamentos e membros.
- Impede que combos de status, comprador e personagem da Teamwork mudem ao girar a roda do mouse.
- Faz compensação bilateral dos reembolsos: dívidas opostas entre duas pessoas são liquidadas pela diferença, evitando transferências desnecessárias.
- Ordena a lista final de pagamentos alfabeticamente por quem paga e adiciona **Copiar pagamentos para Discord**, agrupando destinatários e total por pagador.
- Compacta a barra de status do planejador de rotas para no máximo 10 caracteres mais reticências, mantendo o texto completo em tooltip com largura controlada.
- Troca o tooltip longo do botão `?` da rota sequencial por uma janela de ajuda legível aberta ao clicar.
- Atualiza versão interna e User-Agent para 0.5.8 e adiciona testes de regressão para a nova liquidação e interface.

## PEARL 0.5.7

- Adiciona a nova aba **Teamwork FC** ao lado do Preview Tool para contabilizar runs em grupo por pessoa, nunca por quantidade de personagens/alts.
- Permite cadastrar, editar, salvar e remover membros manualmente, incluindo aliases de personagens para agrupar alts sob o mesmo jogador.
- Adiciona importação opcional da fleet atual via ESI usando `esi-fleets.read_fleet.v1`; apenas um personagem próprio conectado ao PEARL precisa autorizar a leitura.
- Sincroniza as 10/10 da lista de escalations para um histórico Teamwork separado, preservando comprador, participantes, investimento, loot e estado por escalation.
- Divide o investimento de cada 10/10 igualmente somente entre as pessoas que participaram dela e agrega no fim exatamente quem deve pagar para qual comprador.
- Permite membros entrarem ou saírem da run sem alterar retroativamente as escalations anteriores.
- Adiciona resumo por membro com valor a pagar, investimento a receber, parte do loot, custo total de participação e resultado mínimo projetado.
- Usa 220 M ISK como loot mínimo padrão por 10/10 pendente, com valor configurável para outras facções.
- Projeta o custo mínimo e o loot mínimo das 10/10 ainda pendentes usando apenas os membros atualmente marcados como ativos.

## PEARL 0.5.6

- Renomeia o botão do mapa de “Atualizar camadas” para “Atualizar” e faz dele uma atualização manual completa de ESI, Pharolux, Ansiblex e camadas.
- Preserva a última localização conhecida de cada personagem ao refazer a autorização ESI, evitando o mapa ficar temporariamente sem posição.
- Mantém Pharolux persistidos localmente visíveis desde a abertura do mapa, mesmo enquanto o ESI atualiza em segundo plano.
- Adiciona ao cache global de Pharolux os IDs dos personagens que realmente possuem acesso, mantendo o filtro de permissões mesmo no fallback de cache.
- Reduz a atualização de localização ESI para 10 segundos e mantém a injeção visual agrupada pelo buffer de 220 ms.
- Mantém dados estruturais como Pharolux e Ansiblex em cache de baixa frequência, separados do fluxo de localização em tempo quase real.

## PEARL 0.5.5

- Corrige o crash de inicialização causado pelo mapa consultar os seletores de nave antes de eles serem criados.
- Adiciona menus de contexto para enviar destinos a personagens, concluir escalations com lucro e apagar seleções.
- Permite adicionar várias escalations manuais numa única linha, com timers individuais e resolução de abreviações de sistemas.
- Separa visualmente JUMP, deslocamento do cyno e BRIDGE Pharolux, destacando BRIDGE em laranja com animação própria.
- Mostra os waypoints em linhas mais legíveis e destaca as escalations com estrelas douradas.
- Mantém Ansiblex, Pharolux e trechos híbridos desmarcados por padrão, preservando alterações posteriores do usuário.
- Limita a camada de Pharolux à região e à extensão realmente visíveis no mapa.
- Adiciona prioridade opcional para escalations abaixo de duas horas.
- Adiciona rota sequencial por padrão, mostrando e enviando somente o trecho atual até a conduit chegar à próxima escalation.
- Mantém a opção de exibir a rota completa no mapa com uma explicação no botão de ajuda.
- Adiciona reset do investimento e do consumo de combustível.
- Reduz atualizações periódicas pesadas, usa timers grosseiros para tarefas de fundo e mantém animações ativas no mapa destacado.

## PEARL 0.5.4

- Envia ao personagem de cyno a mesma lista de waypoints da nave de jump, mantendo a rota logística detalhada apenas no mapa.
- Evita que o EVE receba todos os gates e Ansiblex do deslocamento do cyno como waypoints separados.
- Filtra a camada de todos os Pharolux pelo personagem selecionado para a rota, respeitando o acesso individual às estruturas.
- Adiciona contorno escuro sincronizado aos tracejados animados para melhorar a leitura de rotas sobrepostas.
- Permite modificar o tempo restante de uma escalation ativa com clique duplo na célula do timer.
- Preserva timers modificados manualmente sem recalculá-los pelo horário original da oferta.
- Atualiza versão interna, User-Agent, documentação e testes para 0.5.4.

## PEARL 0.5.3

- Corrige a rota animada fantasma que reaparecia após limpar o mapa: rotas de gate armazenadas pelo ESI ficam suprimidas até o usuário criar ou enviar uma nova rota.
- Separa o timer de animação do estado da rota; o timer pode continuar ativo para outros marcadores sem inventar ou restaurar segmentos apagados.
- Corrige a logística do cyno: ele viaja por gates/Ansiblex ou é enviado por bridge a um Pharolux acessível; ele nunca acompanha sozinho um jump comum.
- Permite uma bridge de Pharolux em cada perna de jump, sem limite global artificial, desde que o atalho realmente reduza o deslocamento do cyno.
- Adiciona configurações independentes de distância do Pharolux aos waypoints do cyno para A → B e para rotas entre escalations, com valores de 0 a 20 passos.
- Modela capacidades por casco: Black Ops usa bridge e conduit, carriers usam conduit, titãs usam bridge e demais capitais não recebem essas capacidades automaticamente.
- Valida o caso 0VK-43 → T6GY-Y → 8-4KME → 3Q1T-O como uma bridge seguida de dois gates.

## PEARL 0.5.2

- Move os alarmes de expiração para a janela de configurações da adição manual de escalations.
- Mantém `int` e `intel` como filtros padrão em uma instalação nova e salva automaticamente qualquer alteração feita pelo usuário.
- Invalida workers antigos e remove imediatamente todos os itens animados ao limpar rotas, evitando linhas fantasmas reaparecendo no mapa.
- Aumenta a animação das rotas para um timer preciso de 16 ms, próximo de 60 FPS quando a interface está livre.
- Adiciona a camada “Mostrar todos os Pharolux encontrados”, com círculos preenchidos em rosa para os beacons já descobertos pelo ESI.
- Mescla resultados parciais no cache por personagem e no cache global, carrega ambos no início e mantém atualização normal a cada duas horas.
- Evita loops de busca quando uma consulta não encontra estruturas e permite nova tentativa após cinco minutos.
- Usa um levantamento ESI compacto na primeira rota sem cache e salva o resultado antes de exibir a rota calculada.
- Corrige o seletor de Pharolux para considerar staging do cyno, custo da bridge, gates e Ansiblex até o waypoint real.
- Ao escolher um Pharolux, envia ao personagem de cyno o beacon e também o trecho restante por gate/Ansiblex.
- Aplica a mesma lógica de Pharolux às rotas A → B e às rotas sugeridas entre escalations.

## PEARL 0.5.1

- Corrected cyno logistics: a cyno ship no longer follows ordinary jump-drive legs as a fabricated bridge step.
- The cyno now travels independently by gates/Ansiblex to every jump destination before the jump ship or conduit group moves.
- Pharolux bridge segments are created only when Pharolux routing is enabled, an accessible beacon is valid for that leg, and the selected hull can bridge the cyno.
- Incomplete cyno routes are visibly marked and cannot be sent through the combined route button.
- Updated map legend, route labels and hover text to explain the corrected flow.

# Changelog

## PEARL 0.5.0

- Bloqueia movimentação, zoom e redimensionamento do mapa enquanto o menu de contexto está aberto e por um segundo após o cancelamento, evitando o arraste preso em janelas transparentes.
- Adiciona “Remover distâncias de jump” ao menu do botão direito do mapa.
- Compacta Origem, Destino e Modo na rota A → B e reserva mais largura para o personagem selecionado.
- Adiciona timer destacado transparente com iniciar/pausar, parar, âncora, redimensionamento, opacidade e opção de ficar sempre por cima.

## PEARL 0.4.14

### Hotfix 3

- Adicionou uma barra larga “MOVER MAPA” e usa o loop nativo do Windows para movimentar e redimensionar a janela destacada com estabilidade.
- Corrigiu a descoberta de Pharolux para confirmar o type ID 35840, priorizar sistemas/regiões ativos e refazer buscas quando o cache anterior estiver vazio.
- Passou a desenhar as alternativas de Pharolux como ramificações ciano animadas, com o percurso até o waypoint e explicação completa no hover.
- Corrigiu a lógica do cyno: em toda perna de jump, a Black Ops/Titan envia primeiro a nave de cyno pela bridge ao mesmo waypoint; gates e Ansiblex são percorridos juntos.
- O botão combinado agora exige e envia a rota do cyno em qualquer rota de jump, mesmo sem Ansiblex ou Pharolux.
- “Remover Todas” nas escalations ativas também limpa combustível gasto, pendente, eventos registrados e segmentos já contabilizados.

- Separou a atualização de estruturas ESI do worker de navegação, evitando que a descoberta de Ansiblex bloqueie os botões de cálculo e envio de rotas.
- Passou a carregar imediatamente Ansiblex e Pharolux do cache local e atualizar as estruturas em segundo plano a cada duas horas.
- Alterou o alerta regional de +60 pilotos para usar por padrão a região atual do personagem ativo, com opção de escolher uma região manual.
- Adicionou cooldown global mínimo de 15 segundos aos sons do Intel e 5 segundos aos alertas do monitor de mercado, sem enfileirar mensagens recebidas durante a pausa.
- Unificou o envio das rotas da nave principal e do cyno em um único botão; em rotas de jump, o cyno acompanha os mesmos waypoints por bridge.
- Adicionou a opção desligada por padrão “Usar Rotas de Pharolux”, com aviso de segurança ao ativar.
- Criou a camada “Mostrar Pharolux”, com beacons ativos em ciano, destaque mais forte para opções utilizáveis pela rota e informação no hover dos sistemas.
- Elevou as rotas selecionadas acima das linhas de risco e adicionou tracejado animado se movendo em direção ao destino.
- Refez o resumo de battlereport em duas colunas, Blues e Reds, com fundos distintos, perdas e ISK perdido por lado.
- Corrigiu os textos dos botões de rota para mostrar o tipo de nave selecionado em vez de permanecer sempre como Black Ops.
- Atualizou versão interna, documentação e testes para 0.4.14.

## PEARL 0.4.13

- Separou a trajetória principal da Black Ops da rota independente de reposicionamento do personagem de cyno.
- Adicionou botões e resultados distintos para enviar a rota da Black Ops e a rota do cyno, tanto no A → B quanto no planejador de escalations.
- Permitiu que o cyno use gates e Ansiblex independentemente das opções híbridas da Black Ops.
- Refez as sugestões de Pharolux por trecho de jump: a Black Ops precisa alcançar o beacon e o beacon precisa ficar próximo do waypoint planejado.
- Manteve o destaque verde/amarelo animado e ampliou o tooltip com origem da bridge, distância em LY e deslocamento restante do cyno.
- Adicionou ao menu de contexto do mapa simulações de alcance para todos os perfis de jump disponíveis.
- Adicionou a camada Acumular simulações de jump e um botão manual para limpar os alcances exibidos.
- Atualizou versão interna, identidades de rede, traduções, documentação e testes para 0.4.13.

## PEARL 0.4.12

- Restaurou os botões Calcular rota, Definir destino e Limpar rota do planejador A → B em um layout de duas linhas.
- Adicionou alarmes configuráveis para escalations ativas ao entrar nas janelas padrão de 60 e 30 minutos.
- Incluiu os presets Quick Adventure, 20 Minutes Adventure, Coin Insert e Stay Calm.
- Manteve Sirene como alerta hostil de Intel/Danger e definiu Coin Insert como padrão de nova oferta de escalation.
- Adicionou um trigger avançado para mensagens novas de contagem de frota em Tenerifis, com mínimo configurável e cooldown de cinco minutos.
- Corrigiu a atualização da lista de escalations disponível nos Timers.
- Organizou a ordem dos idiomas e esclareceu o botão Abrir janela externa do Preview Tool.
- Adicionou estado visual e animação ao botão Focar no cliente ativo sem acoplar essa função às rotas.
- Atualizou a versão interna e as identidades de rede para 0.4.12.

## PEARL 0.4.11

- Quebrou Calcular rota, Definir destino e Limpar rota em duas linhas para preservar os textos em painéis estreitos.
- Adicionou cache de Pharolux acessíveis por personagem de cyno e destaca beacons próximos dos waypoints do cyno com círculos verde/amarelo animados.
- Expande o mapa para incluir os sistemas dos Pharolux sugeridos e mostra beacon, waypoint e distância no hover.
- Impôs distância visual mínima entre grupos de regiões externas trazidos pelas Danger Zones sem alterar o desenho interno de cada região.
- Adicionou um atalho global editável ao lado de Mostrar/Ocultar previews.
- Adicionou o preset Fart e substituiu o áudio do preset Sirene pelo som de sirene de polícia fornecido.
- Manteve Sirene como padrão para Intel/Danger e preservou a compatibilidade com configurações existentes.
- Atualizou versão interna e identidades de rede para 0.4.11.

## PEARL 0.4.9

- Corrigido o movimento, redimensionamento e realocação do mapa destacado no Windows sem resetar opacidade ou always-on-top.
- Foco no cliente EVE ativo separado da origem das rotas.
- Estado e reconexão ESI visíveis; autorização parcial não bloqueia mais o login.
- Standings usam afiliação pública do personagem de referência como fallback blue.
- Alterações em múltiplos previews aplicam somente a propriedade editada.
- Captura de atalhos com indicação visual e edição por duplo clique na tabela.
- Recuperação DWM desativada por padrão e explicada.
- Aviso de rota híbrida aparece somente após a rota realmente usar gates/Ansiblex.
- Áudio Intel aceita WAV/MP3 e o botão de escolha permanece disponível.
- Filtro Intel usa prefixos de nomes, evitando seleções por substring.
- Balões de travamento aparecem somente acima de 3 segundos; descoberta de chatlogs foi reduzida.

## PEARL 0.4.8

- Corrigido o erro de inicialização `NameError: QSizePolicy is not defined` na construção da barra superior do mapa.
- Adicionado teste de regressão para garantir que `QSizePolicy` permaneça importado no módulo do mapa.
- Atualizadas a versão interna e as identidades de rede para 0.4.8.

## PEARL 0.4.7

- Rebuilt detached-map movement and resizing around native Windows system move/resize operations with manual fallbacks, while preserving opacity, topmost state, handles and saved geometry during relocate/close cycles.
- Added post-restore splitter repair so Intel/zKill and route panels never reopen as nearly invisible slivers unless the user intentionally closes them.
- Moved the complete map toolbar into the compact top row, reduced the system search width and added optional dynamic region tracking for the active EVE client.
- Reduced regional losses to System/time, Ship and Alliance; blue losses use a blue row and every non-blue loss uses a clearly red row without textual classification.
- Disabled all temporary screen-test rows and placeholders, including migration of older configs that still enabled them.
- Made explicitly calculated point-to-point or planner routes own the displayed map layer until another explicit route replaces or clears them.
- Moved Timer controls below the right-side clock and prevented the history filter from changing when the page is scrolled with the mouse wheel.
- Removed the dedicated Chats monitored tab and placed the monitoring switch, gear and help in Market Monitoring.
- Expanded Active Escalations to at least five visible rows and moved transfer/import/export settings behind the manual-add gear while keeping Save/Load EVE Mail actions on the main row.
- Reduced forced full chatlog discovery from every two minutes to every ten minutes and relaxed the preview foreground polling interval based on the exported UI-stall diagnostics.
- Bumped application, ESI and regional-killfeed identities to 0.4.7.

## PEARL 0.4.6

- Rebuilt the Map & Routes top row so Intel/zKill, detached-map controls and route panels sit above the live workspace instead of consuming splitter height.
- Made detached-map relocation a recovery action that restores a safe size, reveals handles and opens an independent settings window above an always-on-top overlay.
- Added safe detached-window shutdown so closing PEARL cannot re-enter the attach handler while Qt is destroying the live map.
- Compactified the Intel feed filter dialog.
- Moved manual escalation type, value, duration and default price into a gear dialog while keeping only the location field visible.
- Kept bulk escalation actions below and outside the active list and reduced the list's rigid minimum height.
- Renamed the monitoring workspaces to Chats monitored, Market monitoring and Regions and filters.
- Reduced detected offers to a compact four-column market view.
- Moved import, export and EVE Mail transfer into Active Escalations, using one ESI character for sending/reading and an optional external recipient name.
- Consolidated chatlog source and monitored-channel controls in a resizable gear window beside the monitoring switch.
- Added manual Preview Tool hotswap ordering for hundreds of clients and clarified the Add external window action.
- Moved the Timer stopwatch into a dedicated right-hand column beside activity details.
- Bumped application, ESI and regional-killfeed identities to 0.4.7.

## PEARL 0.4.5

- Made Stargate Ansiblex routing enabled by default while keeping both jump-hybrid planners disabled on first run.
- Added independent hybrid settings and silent enable warnings for point-to-point and escalation jump planning.
- Replaced editable per-hull fuel consumption with fixed hull/SDE data and persistent JDC/JFC modifiers.
- Shared saved fuel prices by isotope across every compatible hull and set new-install isotope defaults to 850 ISK.
- Removed duplicate pending-fuel action buttons and moved the temporary-route expense action below its summary.
- Added animated gold 10/10 offer markers with Acquire and Unavailable context actions.
- Changed the detached map into an independent top-level window, saved all detached settings and added reset-to-default.
- Added active-character-first direct route sending from the map context menu.
- Compactified Intel/zKill panels, made Intel rows dynamically wrap up to three lines, added complete tooltips, restored scroll-to-newest and changed CLR to light blue.
- Replaced semicolon channel patterns with an auto-saved one-pattern-per-line editor defaulting to `int` and `intel`.
- Removed the top map summary strip, placed feed/panel toggles on opposite sides and moved detached-map controls into a gear dialog.
- Added application logs, active timers and UI-stall samples to measurement exports.
- Bumped application, ESI and zKillboard identities to 0.4.5.


## PEARL 0.4.4

- Made Stargates the default mode for both point-to-point and escalation route planning.
- Moved ship, cyno, skills, hybrid limits and fuel values into separate resizable settings windows for each planner.
- Added complete jump-hull selectors for Black Ops, carriers, dreadnoughts, FAX, supercarriers, titans, jump freighters and Rorqual, with exact values loaded from the current SDE and manual fallback consumption.
- Generalized fuel calculation and ESI-detected fuel expense accounting beyond Black Ops.
- Requested all nine ESI scopes used by location, waypoints, mail, standings and Ansiblex discovery during normal authorization.
- Fixed standings refresh so a reauthorized or newly selected reference character is actually used.
- Brightened neutral regional losses and added a blue row treatment for identified blue victims.
- Limited Intel rendering to the last hour, reduced it to system/message columns, added time and author to the message, enabled three-line wrapping and restored automatic scroll-to-bottom.
- Added complete Intel tooltips to both feed rows and map systems and kept trigger rows red.
- Enforced one bidirectional Ansiblex pair per endpoint, removed duplicate visual links and added context actions to remove or disable links for 24 hours.
- Hid the selected-system group because its actions already exist in the map context menu.
- Disabled horizontal scrolling in the route sidebar and made route controls yield to the splitter width.
- Opened ESI and global Settings in independent resizable windows.
- Expanded Export measurements with application logs, active timers and UI-stall samples.
- Increased the map refresh interval and avoided rebuilding unchanged character controls to reduce periodic UI pauses.
- Bumped application, ESI and zKillboard identities to 0.4.4.

## PEARL 0.4.3

- Replaced full-width Intel and regional-loss controls with compact gear-button settings dialogs.
- Reduced the Intel feed to time, systems and message; reduced the regional-loss feed to time, system, ship and affiliation/classification.
- Defaulted the blue-standings reference to the first available ESI character when no saved selection exists.
- Added anti-flood mini battle reports when at least eleven losses from one affiliation occur within a short time cluster.
- Added a grouped-loss dialog with individual killmail links and a zKillboard related-battle link.
- Moved route mode and ship selection directly below Point B.
- Split Ansiblex and ordinary-gate settings into independent Point A → Point B and escalation-planner values.
- Made line edits, combo boxes, buttons and labels yield to the available panel width and disabled the navigation page horizontal scrollbar.
- Added automatic downward reveal when a lower collapsible group opens, without compensating upward when it closes.
- Moved ESI and Settings into the right corner of the main tab bar and moved Export measurements beside the language selector.
- Moved donation and version into the application status bar.
- Removed the obsolete visual-calibration summary line.
- Changed detached-map opacity to paint only the background with alpha while keeping graphics items fully opaque.
- Bumped application, ESI and zKillboard identities to 0.4.3.

## PEARL 0.4.2

- Rebuilt Map & Routes as a three-column workspace: compact zKill/Intel feeds on the left, interactive map in the center and PEARL route/escalation controls on the right.
- Stacked regional losses above Intel history instead of placing both under the map.
- Added independent top switches for the left feeds and right control panel.
- Made the feed, map and control sections fully collapsible through thin persistent splitters.
- Removed the outer map-page scroll area and all large attached-map minimum sizes.
- Reduced the main-window minimum to 640 × 420.
- Collapsed standings/manual-blue options in the regional feed by default.
- Kept Point A → Point B and automatic escalation optimization unchanged as PEARL-specific tools.

## PEARL 0.4.1

- Added thin 6-pixel horizontal and vertical scrollbars as fallback navigation for every dense tab.
- Wrapped Map & Routes and Timers in resizable scroll areas instead of compressing their internal panels.
- Increased the natural lower-map workspace so Intel and regional-loss tabs remain readable and can be reached by scrolling.
- Added non-persistent `Testes de tela` placeholders to empty line and text fields.
- Added display-only Intel messages, regional losses, completed escalation examples and Timer records when the corresponding real history is empty.
- Kept all simulated rows out of configuration, routing, ESI and zKillboard actions.
- Reduced the application hard minimum to 860 × 540 while preserving a larger scrollable calibration canvas.

## PEARL 0.4.0

### Responsive layout and measurement export

- Reduced the application-wide hard minimum and added inherited responsive font scaling for smaller workspaces.
- Rebuilt Timers around a persistent draggable vertical splitter, compact minimums and local clock/control scaling.
- Made the Map/Routes horizontal split and Map/Intel-loss vertical split visibly draggable, persistent and wide enough to avoid clipping the route sidebar.
- Restored a readable default height for Intel and regional-loss tabs while allowing the user to resize them manually.
- Added a temporary **Export measurements** control beside ESI and Settings. It exports a JSON snapshot of every widget, tab, splitter, table, layout, font, DPI, screen and open PEARL window.
- Persisted named splitter sizes for future launches and included them in measurement exports.
- Fixed the parentless `Origem manual` label that opened as a tiny independent Windows window.
- Changed system completion so typing never inserts a suggestion automatically; the popup remains optional and Enter accepts the first prefix result.

### Interface review corrections

- Rebalanced the Map & Routes splitters so the live map keeps the dominant share of the workspace and the Intel/loss feed stays compact.
- Restored ESI and Settings as two compact side-by-side controls above the workspace instead of stacked footer sections.
- Reduced the detached-map minimum size, separated the drag anchor from the resize grip, hid both handles by default and added a main-window visibility switch.
- Disabled detached-map scrollbars and refit the scene whenever the window is resized.
- Suppressed Ansiblex lines whose remote endpoint is outside the selected regional map while preserving endpoint information in system hover details.
- Restored the Visual Calibration controls with a narrow-sidebar-safe one-control-per-row layout.
- Removed Jump Planner controls from Intel & Danger and kept route mode, ship, JDC and fuel controls in the Map & Routes planner.
- Rebuilt Point A → Point B around a manual-first source selector, five-result prefix completion and a quick escalation-destination menu.
- Split Point A → Point B and multi-escalation optimization into independent visible groups.
- Added a gate-only/common-ship route mode that hides cyno and jump-drive controls.
- Disabled escalation optimization until at least two active escalations exist without deleting an already calculated plan when the count later drops.
- Added practical minimum dimensions to the Timers workspace and its current-activity/history areas.

- Replaced conflicting visible single-escalation and temporary-route selectors with one Point A → Point B route panel.
- Kept the automatic all-escalations planner independent and added an optional final escalation constraint.
- Restored numbered gold stars on escalation-plan waypoints.
- Made Ansiblex/hybrid suggestions opt-in by default with a zero ordinary-gate allowance.
- Consolidated map controls into one compact scrollable route sidebar.
- Added a detachable frameless translucent map window while keeping opacity and always-on-top controls inside PEARL.
- Moved the Intel chat history beside the map, added channel/type filters and classifications, and added persistent bidirectional hover highlighting between neutral/CLR messages and solar systems.
- Added a silent regional player-loss feed with ten-minute updates, current-region selection, bounded per-region cache, 1,000-ID deduplication, player-victim filtering, ESI/manual blue standings and zKillboard links.
- Added the Timers workspace with stopwatch, optional activity context, persistent history and summary statistics.
- Restored ESI character controls and global application settings as compact side-by-side top controls, leaving donation and version unobtrusive.
- Removed the permanent performance status label and retained stall reporting only as a temporary toast.
- Fixed the Preview Tool `EVE or PEARL active` mode so previews hide when an unrelated application owns the foreground.
- Expanded bounded Ansiblex discovery and preserved manually entered links during merges.

## PEARL 0.3.1

- Inverted the map semantics so Danger Zone coverage is a subtle yellow outline while active Intel danger reports are large filled red markers.
- Added a five-minute Intel marker lifecycle: smooth shrinking during the first minute, compact visibility until expiration, and equivalent filled-yellow Clear/CLR markers.
- Added animated gold market-offer markers with visible escalation counts, a strong twenty-second alert phase and a compact five-minute follow-up phase.
- Market markers now disappear when another player buys or invalidates the offer and become the existing persistent My Escalation marker when acquired locally.
- Added dedicated clear buttons for quick routes, current jump/character gate routes and the automatic escalation plan without modifying confirmed or pending fuel accounting.
- Automatically promotes cached/imported/ESI Ansiblex pairs from unknown to active, renders them as green links immediately, and keeps manual disable/correction controls.
- Added a bounded one-shot Ansiblex ESI refresh at startup when an already-authorized character has the optional structure scopes.
- Kept marker animation lightweight by updating existing graphics items with one shared timer instead of rebuilding the map scene.

## PEARL 0.3.0

- Promoted PEARL to the official continuation of PEA and removed the experimental Map Test identity.
- Rebuilt the map sidebar as compact collapsible sections with bounded width and internal scrolling.
- Made the confirmed map calibration values the official defaults while keeping the Visual Calibration panel.
- Split displayed routes into a persistent escalation plan, current jump route, per-character gate routes and saved Ansiblex links, each with compact visibility controls.
- Added route continuation arrows and labels when a jump leaves the visible regional layout.
- Prevented escalation selection from replacing or hiding the active route layers.
- Added right-click ESI destination selection for all characters or one named character.
- Added pointing cursors and larger invisible hit targets over map systems.
- Moved jump range and Danger Zone configuration into Intel & Danger.
- Added Clear Routes without deleting the saved Ansiblex network.
- Added SMT-compatible jump profiles for supers/titans, capitals, Command Carriers, Black Ops, Jump Freighters and Rorquals.
- Added manual, imported and ESI-assisted Ansiblex discovery and management.
- Added active, disabled and unknown Ansiblex states with green, red and yellow map rendering.
- Added hybrid jump planning with Ansiblex plus a configurable total ordinary-gate allowance, default zero.
- Added Ansiblex-aware gate routes per ESI character so cyno travel visualization follows accessible shortcuts.
- Added the required ESI structure-search and structure-information scopes as optional reauthorization.
- Added persistence for per-character displayed routes and regression tests for route layers, scopes, calibration and gate budgets.

## PEARL 0.2.0-map-test

- Fixed regional-map rendering after the map tried to read the nonexistent `PreviewToolWidget.clients` attribute.
- Added a public active-character API between Preview Tool and the map.
- Replaced full chatlog reparsing with incremental byte-offset tailing and bounded cached header reads.
- Reduced channel discovery to directory-change checks with a slow safety fallback instead of reopening hundreds of logs every few seconds.
- Added native Windows event hooks for window lifecycle/focus changes while keeping DWM thumbnail frames continuously live.
- Reduced full window enumeration to a 30-second safety fallback and retained the round-robin thumbnail watchdog.
- Added performance logging for slow chatlog scans, window enumeration, map renders and UI event-loop stalls.
- Reorganized the main interface into Escalation Planner, Intel & Danger, Map & Routes and Preview Multibox.
- Moved market monitoring, detected offers, active escalations and rules/regions into Escalation Planner subtabs.
- Moved the large monitoring control into the Market Monitoring page.
- Integrated the navigation workspace beside the interactive map and collapsed lower-frequency fuel, Black Ops and favorite settings.
- Added a map context strip for active character, current system, Danger Zone and route size.
- Added independent persistent volume controls for market pings and Intel & Danger pings.
- Added regression tests for incremental log tailing, public Preview Tool integration, WinEvent fallback behavior and complete MainWindow construction.

## PEARL 0.1.1-map-test

- Fixed regional-map failure handling and validated the bundled Tenerifis layout.
- Added a temporary live calibration bar for map dots, fonts, text offsets, gate width, marker scale and label zoom threshold.
- Increased initial universe and regional label visibility.
- Reorganized map-layer controls into a scrollable two-column panel.
- Moved Monitor, Regions, Filters and offer History under Market Monitoring subtabs.
- Added a separate Intel & Danger tab with independent channel selection, Trigger, Clear/CLR, Ignore and Always Trigger rules.
- Added combined Danger Zones for every selected ESI character and region highlighting on the universe map.
- Added connected-region depth and automatic regional expansion for danger-covered border systems.
- Reduced periodic UI work by making map refresh visible-only, state-aware and lower frequency.
- Added independent intel sound, notification, history and map markers.

## PEARL 0.1.0-map-test

- Created a separate PEARL application identity based on stable PEA 0.6.3.
- Added universe and regional interactive maps with zoom, pan, search and fit.
- Added layers for characters, escalations, routes, recent intel, Danger Zone and Black Ops jump range.
- Added map context actions integrated with Navigation and ESI destinations.
- Added compact SMT 1.49 layout/system data with MIT attribution and an offline universe fallback.
- Added one-time import of PEA settings into PEARL without modifying the original PEA folder.

## 0.6.3

- Corrige o modo global de topo para reconhecer o processo de qualquer cliente EVE e todas as janelas do PEA, inclusive quando a janela principal está na bandeja.
- A troca por clique passa a ocorrer no pressionamento do mouse e a atualização de foco foi reduzida para remover o atraso perceptível.
- O Preview Crop passa a capturar quadros novos com `PrintWindow`/`BitBlt`, evitando a imagem congelada da primeira abertura.
- Rotas temporárias A → B permanecem visíveis após o cálculo em vez de serem substituídas pela escalation selecionada.
- Adiciona o custo da rota temporária ao lado do próprio trajeto, com botão dedicado para somá-lo aos gastos totais.
- Saltos confirmados automaticamente pela ESI voltam a entrar diretamente nos gastos, consumindo estimativas pendentes ou reservas já registradas sem duplicar combustível.

## 0.6.2

- Corrigida a troca por clique nas miniaturas com `WM_MOUSEACTIVATE/MA_NOACTIVATE` e ativação no fim do clique.
- Watchdog refeito em verificação round-robin de baixo impacto.
- Preview Crop atualizado ao vivo e novos modos de escala para telas ultrawide.
- Overlay de nome e sistema reforçado acima da superfície DWM.
- Snap magnético independente da grade.
- Always on Top global inclui qualquer janela do PEA durante a configuração.
- Separados os botões de aplicar tamanho e opacidade globais.
- Rotas temporárias A → B separadas da lista de escalations e da recomendação automática.
- Favoritos passam a preencher o destino temporário.
- Envio de destino usa waypoints da rota de Black Ops quando disponíveis.
- Configuração de preço padrão compactada.
- Novos textos da Preview Tool e navegação integrados ao sistema de idiomas.

## 0.6.1

- Prevents mouse-wheel scrolling from changing Preview Tool combo boxes, sliders and numeric controls.
- Adds a live final crop preview, draggable crop selection, resize handles, keyboard nudging and exact percentage controls. The result preview includes stretch/aspect behavior, border and name overlay.
- Adds named crop favorites for one character or personalized multi-character crop sets, including applying a full set back to matching profiles.
- Makes saved layouts optionally preserve a different crop for every preview.
- Fills the whole mini display by default and overlays the character name/current system over the live image using a dedicated child overlay.
- Adds optional per-preview borders, no border by default, and a global active-client border.
- Makes topmost mode, default size and opacity global while retaining optional per-preview overrides.
- Adds multi-row editing with Ctrl/Shift selection.
- Adds optional previews for any visible Windows application.
- Refreshes ESI locations every 15 seconds while Preview Tool is open.
- Adds a DWM/topmost watchdog that restores native visibility and periodically rebuilds the DWM thumbnail if necessary.
- Makes Tab and Shift+Tab capturable directly in the hotkey editor instead of being consumed as focus navigation.
- Adds an option to keep the PEA window topmost only while configuring previews.

## 0.6.0

- Adds the **Preview Tool - Multibox** tab with live Windows DWM previews, custom Preview Crop, zoom, opacity, position/size locks, grid snapping and four always-on-top modes.
- Adds direct/shared character hotkeys, configurable next/previous/last-client cycling, default Tab and Shift+Tab cycling, and saved offline character profiles.
- Adds favorite preview layouts that preserve positions, dimensions, crops and display behavior per character.
- Preserves repeated systems and quantity notation in a single market message, including `2 10-10`, `2x SYSTEM`, `SYSTEM x2` and individual timers for repeated copies.
- Keeps purchased or market-unavailable copies separate when the same seller lists another escalation in the same system, while replacing only unsold relisted copies.
- Adds navigation favorite systems with quick origin and destination actions.
- Separates estimated, pending and confirmed fuel expenses, deduplicates route/jump events and adds confirmed costs to total investment only once.
- Reworks manual escalation entry into separate type, value, remaining-time and multiple-location fields with persistent defaults.

## 0.5.3

- Added automatic retries for safe EVE Mail read requests when ESI times out or returns a temporary HTTP error.
- Increased the EVE Mail read timeout from 30 to 45 seconds.
- Added backoff that respects ESI Retry-After and error-limit reset headers.
- Reduced normal import traffic by checking the newest 50 mail headers first and loading older pages only when necessary.
- Kept EVE Mail sending non-retriable to prevent duplicate sync messages.
- Added a clearer translated error explaining that the sync mail remains stored after a temporary ESI failure.

## 0.5.2

- Adds EVE Mail cloud synchronization for escalations and portable settings between computers.
- Supports independent sending and receiving characters, including self-mail when both selectors use the same character.
- Compresses transfer payloads, splits large data across multiple mails and validates every part with a SHA-256 checksum.
- Loads the newest complete sync from the selected sender and merges it through the existing timer-aware transfer logic.
- Adds only the ESI read-mail and send-mail scopes; the application does not request permission to delete or organize mail.
- Keeps legacy ESI characters usable for navigation while clearly requesting a one-time reconnection before mail sync.
- Improves duplicate listener-name casing discovered from local chatlogs.

## 0.5.1

- Fixes selected-region persistence, including hidden special regions and startup before the universe map is fully available.
- Adds manual escalation entry in My Escalations using the existing multi-system, per-system-duration and `<br>`-safe offer parser.
- Records manually entered escalations in History with a dedicated Added manually state and without applying monitored-region filters.
- Loads buyer-character names from connected ESI characters and `Listener` fields found in local EVE chatlogs through a compact checklist.
- Adds portable escalation and settings export/import with elapsed transfer time deducted from every active timer.
- Restores the existing tray window instead of opening a second application instance.
- Rewrites and translates the History help text for all eight supported interface languages.
- Validates the application temporary root, expected prefix and marker file before recursively deleting temporary directories.
- Improves universe-updater thread cleanup and falls back to the existing map when an automatic refresh fails.

## 0.5.0

- Corrects Black Ops consumption to 700 isotopes per LY before JFC, giving a Panther with JFC IV 420 units per LY.
- Keeps conduit fuel at a flat 1,000 isotopes per activation, independent of distance and passenger count.
- Records fuel actually spent when the selected Black Ops follows a planned route and includes its ISK cost in investment and profit.
- Runs ESI location refreshes independently from route calculations to keep navigation controls responsive.
- Moves ESI character management into a collapsible top panel with per-character connected/disconnected status.
- Freezes remaining time when an escalation is completed.
- Expands the minimum window width and History headers so text and actions remain visible.
- Removes MOTD and WTB from alert keywords, keeps startup silent and expands the multiline extra-system examples.
- Revises and completes all eight available interface translations with shorter explanatory text.

## 0.4.5

- Recovers the first system when a removed paragraph break produces text such as `eachWB-AYY`.
- Explicitly supports individual durations written as `19h`, `19hr` or `19hrs`.
- Adds a buyer-character filter that automatically moves purchases made by the user's alts to In progress.
- Limits multi-offer purchase replies to the named systems; seller name plus `x` alone still selects the full offer.
- Marks older active offers from the same seller and channel as Outdated when a newer offer arrives.

## 0.4.4

- Preserves multi-line offer paragraphs represented by `<br>`, `<br/>`, HTML-escaped breaks or real line breaks.
- Separates a duration fused to the next system, such as `22hrwb-ayy`, before matching systems.
- Associates each individual duration with uniquely resolved abbreviated system names.

## 0.4.3

- Corrected Black Ops fuel consumption and changed conduit fuel to a flat 1,000 isotopes per jump.
- Added editable per-isotope prices with current Jita defaults.
- Detects a separate remaining time immediately after every system in multi-escalation offers.
- Added manual remaining-time entry when an offer does not provide a duration.
- Automates ESI character-location refreshes and periodic official SDE map updates.
- Consolidated ship, JDC, JFC, conduit and fuel-price controls and hides the manual origin unless selected.
- Added a shortest multi-escalation Black Ops route with highlighted 10/10 stops.
- Added bulk ESI waypoint delivery for every cyno stop in the recommended route.
- Refreshes History fuel estimates from the selected Black Ops character's current location.
- Compacted the monitor header, made the active rule collapsible and moved donations to the footer.
- Increased and wrapped My Escalations time and ISK column headers.

## 0.4.2

- Refreshes authorized character locations automatically while Navigation is open and before route calculation.
- Shows remaining escalation time, gate distance and light-year distance directly in the target selector.
- Added a separate Black Ops fuel section with ship, Jump Fuel Conservation and conduit passenger settings.
- Calculates jump-drive fuel, fixed fleet conduit fuel and estimated ISK using public ESI market prices.
- Stores fuel estimates with acquired escalations and displays them in History and My Escalations.
- Added vertical scrolling and minimum pixel heights to History, My Escalations and Navigation.
- Added full-message and offer tooltips, taller multi-offer rows and a more compact Actions column.
- Added manual Unavailable actions and automatic detection of replies such as `WSK x` or `Seller Name x`.
- Keeps unavailable offers acquirable for later agreements.

## 0.4.2

- Embedded the public PEA Client ID so users no longer configure developer credentials.
- Replaced the technical ESI setup fields with one Connect EVE character action.
- Kept the EVE password exclusively on the official EVE SSO page using PKCE.
- Made the localhost callback accept IPv4 and IPv6 where available.
- Prevented unrelated browser or security-tool requests from consuming the pending SSO callback.
- Added clearer browser-opening and login-progress states.
- Added vertical scrolling to Navigation and reorganized its fields to prevent crushed controls.

## 0.4.0

- Preserved the complete 0.3.12 executable and source snapshot under `stable/0.3.12`.
- Added a Navigation section inside My Escalations without crowding the management table.
- Added multi-character EVE SSO authentication using the desktop-safe Authorization Code with PKCE flow.
- Protected refresh tokens locally with Windows DPAPI instead of storing them as plain text.
- Added character location refresh through `esi-location.read_location.v1`.
- Added character-selectable in-game Set Destination through `esi-ui.write_waypoint.v1`.
- Expanded the official SDE database with system IDs, 3D coordinates, security status and stargate connections.
- Added gate-distance calculation for the selected cyno character.
- Added direct light-year distance from a selected Black Ops character or manual origin.
- Added a Black Ops route planner with configurable Jump Drive Calibration levels 1 through 5.
- Added per-leg light-year distances and route caching for every acquired escalation.

## 0.3.12

- Increased the minimum window width by 10%, from 1000 to 1100 pixels, so the right-side Actions column remains fully visible.

## 0.3.11

- Replaced automatic column hiding with stable fixed table layouts and horizontal scrolling when required.
- Kept every tab label at a fixed minimum width without text elision.
- Restored History acquisition actions to the far-right column.
- Restored My Escalations actions to the far-right column for consistency.
- Reduced the default window from 1200x900 to 1120x820 while preserving a safe 1000x680 minimum.
- Tightened outer margins slightly without compressing individual controls.

## 0.3.10

- Changed the faction dropdown from an editor-only selector into the active alert faction.
- Prevented a recognized non-selected faction from being treated as an unknown faction.
- Ignored EVE System channel MOTD welcome messages while preserving identical player offers.
- Added responsive History and My Escalations tables that keep action controls visible in narrow windows.
- Reduced the minimum window size and added scrolling tab controls for compact layouts.
- Added Complete all and Remove all actions to My Escalations.
- Added a discreet version label to the application footer.

## 0.3.9

- Based escalation countdowns on the seller's chat-message timestamp, accounting for the EVE UTC clock and local time.
- Migrated previously acquired escalation timers to the corrected offer-time basis.
- Added the system name directly to every History acquisition button and status label.
- Simplified the acquisition toast and clarified that PEA does not message the seller.
- Added configurable NPC-faction filters with built-in Angel, Blood Raiders, Guristas, Sansha and Serpentis aliases.
- Added custom aliases and an option to accept or reject offers whose faction is not recognized.

## 0.3.8

- Corrected the initial History action label from Acquired to Acquire.
- Removed modal dialogs from the acquisition action.
- Kept the user on the History tab after acquiring an escalation.
- Added a small non-blocking corner notification explaining that the action is local to PEA.
- Automatically used the detected price or the configured default without prompting.
- Restored and re-enabled the matching History button after removing an escalation.

## 0.3.7

- Added History action states: Acquired, In progress, Completed and Failed.
- Disabled the History action after acquisition to prevent duplicate records.
- Synchronized History button state with My Escalations status.
- Used detected offer prices automatically instead of asking every time.
- Added an independent countdown and approximate expiration time for each acquired escalation.
- Started countdowns at acquisition time, never at the chat-message timestamp.
- Split investment, loot and profit into separate color-coded cards.
- Added an animated gold profit card when profit reaches at least three times the investment.

## 0.3.6

- Renamed History actions from Buy to Move to My Escalations.
- Added an explicit notice that moving an offer does not buy anything in EVE or message the seller.
- Replaced unstable numeric spin boxes with plain monetary text fields.
- Added support for both comma and period decimal separators.
- Deferred saving paid/loot values until editing is finished, preventing fields from jumping while typing.

## 0.3.5

- Moved Advanced universe data options into a separate window so the Regions list no longer resizes or breaks.
- Added the My Escalations tab with persistent purchase records.
- Added one Buy action per accepted system in History, including multi-system offers.
- Added a configurable default purchase price of 150 million ISK.
- Added editable paid and loot values, purchase status and automatic per-entry profit.
- Added total invested, loot and profit summaries.

## 0.3.4

- Expanded the visible product name to `PEA-Plunder's Escalation Alert`.
- Added a persistent monitoring and active-rule panel above every tab.
- Added a strong start-monitoring call to action while monitoring is stopped.
- Moved public universe-data controls to the Regions tab.
- Hid special, wormhole and unavailable map regions by default.
- Hid private chats by default and added controls to reveal or clear their saved profiles.
- Renamed per-channel sound-test buttons to Play/Tocar and removed the redundant global sound-test button.
- Added `1010` to the standard required-keyword variants without changing custom keyword lists.
- Prevented the keyword-rule selector from changing with the mouse wheel.
- Added multi-system offer matching and a color-coded History summary with price and remaining time.

## 0.3.3

- Added a translated first-run prompt when public universe map data is missing.
- Added a 100-150 MB download estimate and a pulsing update button after declining.
- Prevented messages from before the active monitoring session from triggering alerts, including after relogs and log-file replacement.
- Added a persistent translated donation bar linking to Plunder Skol.
- Added subtle green and gold interface accents.

## 0.3.2

- Added vertical scrolling to Monitoring and Filters tabs.
- Prevented the channel table from overlapping Active rules and bottom controls.
- Prevented the required-words editor from covering the exact-system option.
- Improved layout behavior under Windows display scaling.

## 0.3.1

- Increased the monitored-channel list height to keep several channels visible.
- Fixed a QThread lifecycle race that could close the app when selecting or deselecting channels during monitoring.
- Added `10/10`, `10-10`, `10.10` and `10 10` as the default keyword variants, with migration for older default configurations.
- Repositioned and resized the universe update button inside the advanced data panel.

## 0.3.0

- Added simultaneous monitoring of multiple EVE chat channels.
- Added independent sound profiles per channel.
- Added classic, money and siren built-in sounds.
- Added per-channel custom WAV files.
- Added complete interface localization for EN, ES, ZH-CN, DE, RU, FR, IT and PT-BR.
- Added automatic migration from the v0.1 single-channel configuration.
- Increased the required-keywords editor height.
- Added the source channel to alert history.

## 0.1.0

- Initial functional project base.
