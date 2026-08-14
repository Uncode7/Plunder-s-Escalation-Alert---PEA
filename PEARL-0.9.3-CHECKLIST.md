# PEARL 0.9.3 Windows test checklist

- Open Industrial Works > Production with an existing 0.9.2 industry cache.
- Calculate a simple T1 ship and confirm Resource collection contains minerals while Construction contains the final Manufacturing job.
- Calculate a T2 ship and confirm moon/PI/base inputs appear in Resource collection while components and reactions appear only in Construction.
- Confirm shared reactions still aggregate demand before runs are rounded up.
- Edit ME on a Manufacturing row in Construction and confirm the chain recalculates.
- Test Copy base items for the production line and confirm no intermediate Manufacturing/Reaction item is included.
- Test Copy this production window on both views.
- Test Copy this category for at least one resource category and for Manufacturing/Reactions.
- Confirm empty categories stay hidden.
- Confirm the Mining page remains unchanged.
- Smoke-test Preview, routing, Teamwork, Pathfinder and the map.
