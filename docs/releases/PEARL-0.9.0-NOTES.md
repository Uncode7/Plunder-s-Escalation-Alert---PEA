# PEARL 0.9.0 — regional-gate routing and Industrial Works foundation

PEARL 0.9.0 builds on the stable 0.8.10 route/Preview base and starts the next industrial-development cycle without coupling unfinished industrial logic to the existing application.

## Regional gates
Jump-drive route modes now have an optional **Regional gates** selector. When enabled, a normal stargate whose two endpoints belong to different EVE regions may be used as a shortcut inside the hybrid jump route. These crossings are displayed and counted as real gate travel, but they do not consume the separately configured ordinary-gate allowance. The option is independent for A→B routes and suggested escalation routes and is disabled by default.

The normal route preference remains lexicographic: minimize jump-drive activations first, then gate crossings, Ansiblex use and jump distance. This lets exceptionally long cross-region stargates replace several jump-drive legs when they actually improve the route without turning every nearby same-region gate into a free shortcut.

## Static map markers
Regional maps now show a small observatory glyph inside systems listed by SMT as Jove Observatory systems, the locations associated with Unidentified Wormholes, and a small ice glyph beside systems listed by SMT as ice systems. Both markers behave as part of the solar-system node and inherit the normal system tooltip/click behavior.

The two bundled lists are `data/JoveSystems.csv` and `data/iceSystems.csv`. They are static local resources and add no network polling or authenticated ESI requirements. Attribution remains under the SMT MIT notice in `THIRD_PARTY_NOTICES.md` / `data/SMT_LICENSE.txt`.

## Industrial Works
A new top-level **Industrial Works** tab sits immediately after Pathfinder. For 0.9.0 it contains only two deliberately empty sub-tabs, **Mining** and **Production**. Mining-log analysis, production logic and map integrations will be added incrementally after this shell is validated on Windows.

No authenticated ESI scope was added, removed or changed in 0.9.0.
