# PEARL 0.9.6 — Industrial Works mining and production UX

0.9.6 consolidates Industrial Works configuration into a detached setup window, reduces repeated information in production tables, combines blueprint ME/TE editing, and seeds reusable station/rig presets.

The Mining sub-tab is now functional. It consumes the current Production plan's remaining mineral, moon-material and ice requirements and converts them into raw ore/ice mining targets using SDE reprocessing outputs. The selected reprocessing profile supplies structure, rig, security and implant modifiers, while reprocessing and ore-processing skills come from the already-authorized ESI skills endpoint. Existing raw inventory is deducted before new mining is requested.

No authenticated ESI scope changed in this release.
