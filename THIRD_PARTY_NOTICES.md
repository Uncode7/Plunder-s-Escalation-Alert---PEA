# Third-party notices

## SMT 1.49 map data

PEARL's test map bundles a compact conversion of `Systems.dat` and `MapLayout.dat` from SMT 1.49.

Copyright (c) 2023 Slazanger

Licensed under the MIT License. The complete license text is included at `data/SMT_LICENSE.txt`.

Only static system metadata and visual layout coordinates are reused. PEARL 0.9.0 also bundles SMT's static `JoveSystems.csv` and `iceSystems.csv` lists to mark Jove Observatory/Unidentified-Wormhole-capable and ice systems on the map. The WPF user interface and runtime services are not embedded in PEARL.

## Pathfinder

PEARL 0.7.8 can display and integrate with the hosted Pathfinder web application at `https://pathfinder.eve-linknet.com`.

Pathfinder source reviewed for interoperability: Goryn Clade Pathfinder v2.2.4, derived from the Exodus 4D Pathfinder project. The reviewed source archive is MIT licensed. PEARL does not bundle Pathfinder's PHP/JavaScript application, database, web server or source tree; the embedded view loads the hosted service directly.



## qtwebview2 0.5.0

PEARL uses `qtwebview2` as the lightweight Qt host for the operating-system WebView2 control on Windows. Version 0.5.0 is the Python.NET-based backend used by PEARL 0.7.8.

Copyright (c) Xiaosu. Licensed under the Mozilla Public License 2.0. The dependency is installed from PyPI and is not modified in the PEARL source tree.

Project/license information: https://pypi.org/project/qtwebview2/

## pythonnet 3.1.0

`qtwebview2` 0.5.0 uses Python.NET to load the Microsoft WebView2 .NET assemblies and host the native Windows control. PEARL does not use Python.NET for ESI credentials or browser-session storage.

Python.NET is installed as a third-party dependency and is not modified in the PEARL source tree.

Project/license information: https://pypi.org/project/pythonnet/

The Microsoft Edge WebView2 Runtime is supplied/maintained by Microsoft/Windows. PEARL does not bundle a Chromium browser runtime.

## Fuzzwork SDE conversions (runtime industry data source)

Industrial Works > Production can download selected CSV/BZip2 table conversions from `https://www.fuzzwork.co.uk/dump/latest/csv/` at runtime. PEARL uses these conversions for EVE type names, market-group hierarchy and manufacturing/reaction recipe data, then builds its own local SQLite cache.

The downloaded SDE tables are user-data cache files and are not bundled inside the PEARL executable or source release. PEARL does not embed Fuzzwork application code.

Industrial Works can also query Fuzzwork's public market aggregates API for a lightweight Jita 4-4 cost/sale estimate. The response is used only as transient market data and is not bundled with PEARL.
