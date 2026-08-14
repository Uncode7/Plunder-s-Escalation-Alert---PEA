# PEARL 0.9.1 — first recursive Industrial Works production planner

PEARL 0.9.1 turns the Production page introduced in 0.9.0 into a usable material-chain planner while leaving Mining as the next incremental Industrial Works step.

## Production chain
The user selects a buildable item through EVE-style market-group paths or the compact search, chooses a target quantity and calculates the full manufacturing/reaction dependency chain. PEARL aggregates demand for shared intermediates before converting demand into fixed recipe runs, so the table can show both the minimum number of jobs/runs required and the unavoidable surplus produced by batch sizes.

The first version intentionally stops at inputs that do not have a manufacturing/reaction blueprint in the selected SDE activities. This leaves PI as PI and lists minerals, raw moon materials, gas, ice and exploration/salvage items as base requirements instead of attempting to model PI planets, reprocessing yield or mining yield yet.

## Blueprint ME
A default BPO Material Efficiency can be configured and each manufacturing row can be edited independently from 0 to 10. Tech II products start from ME 2 to match the normal invented BPC baseline until the user supplies the actual BPC value. Reaction formulas are treated as ME 0. Material rounding is performed after total job runs and never reduces an input below one unit per run.

## SDE cache
PEARL does not bundle the full EVE catalog. On first use, Production downloads the small set of required Fuzzwork-converted SDE tables, builds `%LOCALAPPDATA%\\PlunderPEARL\\industry_sde\\industry.sqlite` atomically and then reads the local cache. A manual Update SDE data button rebuilds it when needed. A failed refresh leaves an existing working cache intact.

No authenticated ESI scope was added, removed or changed in 0.9.1.
