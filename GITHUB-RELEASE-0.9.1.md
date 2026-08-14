# PEARL 0.9.1

PEARL 0.9.1 starts the functional Industrial Works cycle with the first recursive Production planner.

### Update highlights
- Industrial Works Production can now calculate complete manufacturing/reaction chains.
- Blueprint ME, minimum required runs and unavoidable surplus are included in the calculation.
- Buildable items can be selected by EVE market categories or compact search.
- Industry SDE data is cached locally instead of being bundled into the PEARL executable.

### Industrial Works — Production
- Select a buildable final item, set the target quantity and calculate its dependency chain.
- Manufacturing and reaction intermediates are expanded recursively until a non-blueprint input is reached.
- PI intentionally remains as PI in this first version. Minerals, moon materials, gas, ice and exploration/salvage inputs are displayed as base requirements.
- Shared intermediates are aggregated before calculating their runs, preventing duplicated batch rounding when the same reaction/component feeds multiple parents.
- The table shows required quantity, minimum runs, output per run, produced quantity, surplus and Material Efficiency.
- Manufacturing ME can be edited per product and is remembered locally. A default BPO ME is also configurable.
- Tech II products start at the standard invented-BPC ME 2 until the user overrides that row. Reactions remain at ME 0.

### Data/cache
- On first use, Production downloads only the static SDE tables it needs and builds a local SQLite cache under PEARL user data.
- The full EVE item database is not bundled in each PEARL release, keeping the executable/source package small.
- **Update SDE data** can rebuild the cache when the EVE static data changes.
- After the cache exists, Production reads from the local database; an internet connection is only required to create or refresh that cache.

The **Mining** page remains intentionally empty for the next Industrial Works iteration.

No authenticated ESI scopes were added, removed or changed.
