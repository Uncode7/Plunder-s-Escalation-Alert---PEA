# PEARL 0.9.3 — grouped Industrial Works production planning

PEARL 0.9.3 reorganizes Industrial Works > Production around the practical workflow of gathering everything from zero and then building the production chain.

The result area is split into Resource collection and Construction. Resource collection contains only terminal/base inputs and groups them by acquisition family: asteroid minerals, moon materials, ice, gas, Planetary Industry, exploration/salvage and uncategorized base resources. Construction contains only items that PEARL must produce through Manufacturing or Reactions and preserves required amount, runs, output per run, produced amount, surplus and manufacturing ME.

A global copy action exports only the base-resource shopping list, excluding intermediate components and reactions. Each resource/production category and each complete result view also has its own copy action.

The recursive SDE calculation, fixed-run rounding, shared-intermediate aggregation and PI-as-base behavior remain unchanged. No authenticated ESI scope was added, removed or changed.
