## PEARL 0.8.9

PEARL 0.8.9 focuses on route stability, Jump Freighter fuel accuracy and small workflow fixes found during real use.

### Update highlights
- Jump Freighter A→B routes now include the pilot's Jump Freighters skill level in fuel calculations.
- CLR intel circles now shrink/fade in white instead of yellow.
- Suggested escalation routes no longer disappear after waypoint/fuel synchronization or when one stop is completed.
- Finalizing a Teamwork FC run marks every escalation in that run as completed before archiving it.
- Teamwork EVE Mail extra-recipient input no longer resets while typing.
- Settled Teamwork runs now show their real net settlement payments in history and can copy the saved receipt.
- Update notices can now show compact release highlights and can be dismissed for that specific version.

### Routing
- Open Teamwork states (`purchased`, `active`, `in_progress`) are treated as equivalent for route membership.
- Fuel/accounting synchronization no longer invalidates an unchanged suggested route.
- Real changes to the active escalation list recalculate the suggested route from the current location while keeping the previous route visible until the replacement is ready.
- Jump Freighter A→B fuel now applies both Jump Fuel Conservation and the Jump Freighters hull skill. The Jump Freighters selector only appears when an actual Jump Freighter hull is selected, not for Rorqual.

### Teamwork FC
- Finishing a run completes every escalation in the current Teamwork list before the immutable history snapshot is created.
- Linked entries in My Escalations are completed at the same time so timers/status remain consistent.
- The extra EVE Mail recipient field is no longer overwritten by periodic ESI/UI refreshes while the user is typing.
- Run history now shows each member's settlement net payment, including tax/reimbursement adjustments.
- A **Copy receipt** action copies the same settlement values used by the EVE Mail receipt. New settlements store a plain-text receipt snapshot so historical receipts remain stable even if receipt settings change later.

### Intel / map
- CLR markers use a white shrinking/fading circle, making them visually distinct from yellow escalation overlays.

### Updater
- GitHub Release notes may include a `### Update highlights` section. Its bullet points are shown as a compact summary in the in-app update window.
- Users can select **Do not show this update again** to dismiss the popup for that version. Manual update checks can still show it again.

No authenticated ESI scopes were added, removed or changed.
