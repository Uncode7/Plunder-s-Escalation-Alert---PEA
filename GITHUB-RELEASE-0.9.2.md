## PEARL 0.9.2

Small Industrial Works compatibility fix.

- Fixed HTTP 404 errors when Production downloads its SDE cache for the first time.
- Updated the downloader to Fuzzwork's current `/dump/latest/csv/` layout.
- Added automatic fallbacks for the older compressed CSV layouts.
- Production can now read plain CSV, gzip CSV and bzip2 CSV sources before building the same compact local SQLite cache.
- No authenticated ESI scopes were added, removed or changed.
