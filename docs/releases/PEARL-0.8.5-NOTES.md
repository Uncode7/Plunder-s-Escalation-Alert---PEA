# PEARL 0.8.5 — Teamwork settlement and map/Preview polish

PEARL 0.8.5 keeps 0.8.4 as its routing base and focuses on the long-session feedback gathered from 0.8.2. Teamwork history is grouped by run, while the lower real-sale credit pool keeps the combined unpaid balance. Final payouts now automatically net the reimbursement transfers shown during the run, so participants can settle those purchase differences by receiving less or more at loot-sale time instead of making an extra payment first. Users may still settle the complete unpaid pool or explicitly settle selected runs.

Optional Teamwork EVE Mail receipts can be sent after a settlement. The sender character, paid-member recipients, extra character/corporation/alliance recipients, subject, intro, footer and a restricted EVE-safe color palette are configurable. The settlement is persisted before mail delivery is attempted, so a mail failure cannot reopen or corrupt accounting.

The Preview mouse-focus path is hardened for the rare Windows case where a thumbnail click and even a taskbar click could temporarily fail until a hotkey changed foreground state. Mouse activation is deferred outside the no-activate native mouse transaction, Windows input threads are joined when needed, one retry is allowed, and activation-specific logging is added.

Map polish includes active-client centering/zoom, destination-region labels at first-hop map boundaries, Favorites focus/route actions, complete system tooltips on Pharolux overlays, a separated Intel-alert tooltip footer, clearer route context-menu wording and removal of the redundant escalation-selection action. Sovereignty remains disabled by default.

The strict 0.8.4 jump-range comparison is preserved. No authenticated ESI scope was added, removed or changed.
