# PEARL 0.8.1 candidate notes

## Teamwork pooled real-sale settlement

- Archive several Teamwork runs with overlapping participants.
- Open the loot/credit history and confirm the upper table keeps one credit row for each member in each archived run.
- Enter one actual **net loot sale** value. The lower table must aggregate all unpaid runs into one row per member and distribute that single sale in proportion to each member's combined estimated loot credit.
- Historical row selection is informational only; it must not split the sale into separate batches.
- **Settle all unpaid credits** must settle every currently unpaid run under one settlement ID. Settled run/member credit rows remain visible for audit and do not enter the next unpaid pool.

## Route validation

- Create an active escalation in the same system where conduit and cyno already start, plus several remote escalations. A shortest-route recommendation must keep the current-system escalation as the first logical stop even though it adds zero travel steps.
- The step-by-step view should identify that current-system escalation before the first travelled leg. ESI should not send a redundant waypoint to the current system.
- Compare two equal-step cyno routes where one uses ordinary gates and the other uses Ansiblex. The all-gate route must win.
- Compare an equal-step normal route against a Pharolux bridge candidate. The normal route must win. A Pharolux may win only when it strictly reduces travel steps.

## Regression focus

- Recheck 0.8.0 Teamwork ↔ Active Escalations synchronization.
- Recheck sequential 6-second route advancement and **Show full route** visual mode.
- Recheck Black Ops/cyno panel integrity and ESI waypoints from 0.7.9.
- Recheck Pathfinder login persistence, ADM labels and Pharolux ownership filtering.

## ESI scopes

Authenticated PEARL ESI scopes remain unchanged at **10**. Teamwork pooling and route-cost tiebreaks are local accounting/planning changes and require no new OAuth permission.
