# PEARL 0.6.3

Stability release focused on native Qt worker-thread lifetime.

## Fixed
- Repeated random `Fatal Python error: Aborted` crashes while PEARL was idle or background ESI structure discovery was active.
- Worker QObject cleanup now happens from the owning worker thread before QThread shutdown.
- ESI token refresh is serialized across concurrent background workers.
- Shutdown now also waits for Ansiblex, killfeed and blue-contact workers.

## Preserved
- Native Windows WAV playback from 0.6.2.
- Persistent crash diagnostics.
- A>B/fuel layout stability.
- Detached map behavior.
- Teamwork history/import/monthly storage and settlement improvements.
