# PEARL 1.0.11 TEST — Connected Tactical Map Symbols

### Update highlights
- Replaces Incursion clouds with a hostile skull emblem across regional and universe maps.
- Uses a lightning-cloud emblem for Metaliminal Storms while preserving type colors and Strong/Core vs Weak/Periphery ring semantics.
- Adds a color-matched warning emblem to Thera and Turnur wormhole markers without removing their existing rings.
- Updates the fixed map `?` legend so the new symbols, storm strength and wormhole colors are documented where users actually read map meanings.
- Keeps the same symbols in the detached map scene while the `?` control remains fixed in the main PEARL toolbar.
- No new ESI scopes are required.

PEARL 1.0.11 is a test build focused on making the tactical map's visual language coherent across every connected surface. The 1.0.9 release remains the stable baseline while this round is validated on Windows.

The Incursion and Metaliminal Storm data sources, cached fallback behavior, layer toggles and detailed hover information introduced in the 1.0.10 test round remain unchanged. The change is intentionally visual/integrative rather than a second data path.

### ESI

No authenticated ESI scope was added, removed or changed. PEARL continues to request the same 14 scopes.
