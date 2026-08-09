# PEARL 0.6.4

## Stability focus

PEARL 0.6.4 addresses the remaining rare native abort seen in 0.6.3 while changing route/cyno settings. The captured crash had simultaneous ESI structure requests active and was followed by Qt timer/thread-affinity warnings.

Short blocking jobs no longer create temporary QThread/QObject worker pairs. They run in daemon Python threads and return plain results through a queue drained only by the GUI thread. This applies to navigation, location ESI, Ansiblex, Pharolux, killfeed, blue contacts, EVE Mail, GitHub update checks, universe download and Teamwork fleet import.

Ansiblex and Pharolux scans share one serialized task lane. EsiClient also serializes structure search/info HTTP requests so a route calculation cannot accidentally overlap a background structure scan.

The chatlog monitor remains a QThread worker because it intentionally owns a persistent QTimer. Its timer lifecycle and queued shutdown path were audited and retained.

## Build reproducibility

Official Windows build/install scripts now explicitly use Python 3.13. The previous script used the default `py` runtime, which allowed one 0.6.3 build to be produced with Python 3.14.6 while earlier builds used Python 3.13.x.

Crash logs now record the Python, PySide6 and Qt versions on startup.
