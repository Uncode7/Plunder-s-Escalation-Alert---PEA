# PEARL 0.8.9 Windows test checklist

1. Open at least three active escalations and calculate a suggested route.
2. Send the sequential route, travel to the first waypoint and leave PEARL through several ESI/fuel refreshes. Confirm the suggested route remains visible.
3. Complete one linked Teamwork escalation while at least two others remain. Confirm the suggested route recalculates instead of going blank.
4. Select `Jump Freighter / Rorqual` in A→B, choose Ark/Rhea/Anshar/Nomad and confirm a separate `Jump Freighters skill` selector appears. Change its level and confirm fuel changes.
5. Select Rorqual and confirm the Jump Freighters skill selector disappears and does not affect fuel.
6. Trigger a CLR intel message and confirm its shrinking circle is white, visually distinct from escalation circles.
7. Create a Teamwork run with active escalations, finish it, then open history. Confirm every archived escalation is `completed` and linked My Escalations entries are completed/frozen too.
8. Open Teamwork configuration and type continuously in Extra recipients while normal ESI/Teamwork refreshes occur. Confirm the text is never reset.
9. Test an update notice using a Release body with a `### Update highlights` section. Confirm the bullets appear in the smaller details area and the per-version dismiss checkbox suppresses later automatic popups.
10. Settle one or more Teamwork runs, expand them in history and confirm each member shows the real settlement net payment with tax/reimbursement adjustment when applicable.
11. Select a settled run and press **Copy receipt**. Confirm the clipboard receipt matches the net payments used by the EVE Mail receipt. Change receipt settings afterward and confirm newly stored historical receipts do not change.
12. Recheck Preview thumbnail click, direct/shared hotkeys and hotswap from 0.8.8.
