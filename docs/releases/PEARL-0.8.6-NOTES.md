# PEARL 0.8.6 — Teamwork mail fixes and guided market setup

PEARL 0.8.6 keeps 0.8.5 as its stable base and corrects the automatic Teamwork settlement receipt plus the first-run Market Monitoring flow.

Teamwork EVE Mail now uses only the exact color values exposed by EVE's in-game mail palette. The default tax, reimbursement and total colors are red (`#ffff0000`), green (`#ff00ff00`) and yellow (`#ffffff00`). Saved 0.8.5 web colors are migrated automatically. The receipt's first amount is the actual ISK transfer after reimbursement adjustments, while profit is calculated only from the member's 10/10 loot allocation minus that member's investment share. Reimbursement therefore changes the transfer but never the run profit.

The old personal default footer and subject are removed. Empty subject/footer fields use translated generic defaults, and the extra-recipient field shows `MyCorp,MyAlliance,MyFriends` as its formatting example.

When the user clicks Market Monitoring with no channel configured, PEARL opens the monitored-channel settings instead of silently remaining stopped. After a channel is selected and the settings window is closed, PEARL moves to Regions & Filters, points the user to region selection, and starts monitoring automatically as soon as a valid market target exists.

No authenticated ESI scope was added, removed or changed.
