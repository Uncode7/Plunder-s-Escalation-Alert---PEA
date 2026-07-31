# Changelog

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

## 0.4.1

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
