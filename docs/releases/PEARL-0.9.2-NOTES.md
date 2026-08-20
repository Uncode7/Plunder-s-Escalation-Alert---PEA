# PEARL 0.9.2 — Industrial Works SDE download compatibility

PEARL 0.9.2 fixes the first-use Industrial Works > Production download after Fuzzwork changed the layout of its latest SDE conversion directory.

The downloader now uses the current `https://www.fuzzwork.co.uk/dump/latest/csv/<table>.csv` layout and can read plain CSV, gzip CSV or bzip2 CSV files. Legacy Fuzzwork locations remain automatic fallbacks so a future directory-layout switch is less likely to break Production again.

No authenticated ESI scope was added, removed or changed.
