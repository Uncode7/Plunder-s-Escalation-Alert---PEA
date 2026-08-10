# PEARL 0.8.2 — translation and source-path finishing audit

PEARL 0.8.2 is a finishing/audit release. It does not change the authenticated ESI permission model or replace the route/Teamwork behavior introduced in 0.8.0–0.8.1.

## Translation audit

- All eight supported locales (`pt-BR`, `en`, `es`, `fr`, `de`, `it`, `ru`, `zh-CN`) contain exactly **1,209 translation keys**.
- Every translated value is checked against the English formatting placeholders, preventing runtime formatting failures such as a missing `{system}`, `{count}` or `{name}`.
- Legacy and dynamically reached labels that previously inherited English are now covered, including Preview crop presets, Intel filter/state labels, map kill labels, navigation hints and Teamwork history/payment text.
- Remaining directly visible widget strings were moved into the translation catalog. The scanner also understands f-string UI literals instead of checking only plain quoted strings.
- Portuguese leakage checks were added for every non-Portuguese locale. French ship/route wording found during the audit was corrected.
- Proper EVE names and deliberate in-game jargon are explicitly classified as language-neutral instead of being mistaken for accidental English fallback.

The repeatable audit is `python tools/audit_i18n.py`.

## Source-path audit

A conservative runtime source-path review removed **24 unused function/method definitions and one unused class**. The cleanup deliberately keeps framework and compatibility surfaces that can be invoked without an obvious static call site, including Qt event/paint callbacks, HTTP handler overrides, tested/public helper APIs and older PEARL compatibility aliases.

`python tools/audit_source_paths.py` inventories every zero-reference runtime definition and fails if a new one is not explicitly classified. This is intended to prevent dead paths from accumulating without risking removal of callback-based behavior.

## Preserved contracts

- 0.8.1 pooled Teamwork credit settlement and route-cost tie-breaking remain unchanged.
- 0.8.0 Teamwork ↔ Active Escalations ↔ map integration and sequential route delivery remain unchanged.
- 0.7.9 canonical route-step integrity remains unchanged.
- Pathfinder remains hosted in WebView2 with a browser-owned persistent profile; PEARL does not read/store Pathfinder passwords, cookies or auth tokens.
- The updater still recognizes stable GitHub Releases tagged exactly as `vX.Y.Z` and does not download/execute releases automatically.
- Authenticated PEARL ESI scopes remain exactly the existing 10 scopes.
