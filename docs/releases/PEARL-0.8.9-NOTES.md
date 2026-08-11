# PEARL 0.8.9 — route stability and workflow polish

PEARL 0.8.9 keeps the 0.8.8 Preview/window-switch fix and focuses on issues found during longer real sessions.

## Suggested routes
Suggested escalation routes are preserved across fuel/accounting synchronization. Open Teamwork status aliases are route-equivalent, and genuine stop-list changes trigger a replacement calculation instead of blanking the current route first.

## Jump Freighter fuel
A→B Jump Freighter routing now exposes a separate Jump Freighters skill level. Fuel estimates apply both Jump Fuel Conservation and the Jump Freighters hull-skill reduction. The extra selector is only visible for Ark, Rhea, Anshar and Nomad; Rorqual does not receive the hull-skill modifier.

## Teamwork FC
Finalizing a run marks all current Teamwork escalations completed before archiving. Linked My Escalations entries are synchronized at the same time. Periodic character refresh no longer reloads the EVE Mail receipt text fields, preventing the extra-recipient input from resetting while typing. Settled runs now expose each member's actual settlement payment in history, and a Copy receipt action reproduces the same net-payment receipt used for EVE Mail. New settlements persist a plain-text receipt snapshot so later config/language changes do not rewrite old accounting receipts.

## Intel
CLR circles are white while shrinking/fading, separating them from yellow escalation markers.

## Update notice
The updater reads compact bullets from a GitHub Release section titled `### Update highlights`. Those bullets are displayed in the update dialog, and users may dismiss the popup for that specific version.

No authenticated ESI scope changed in 0.8.9.
