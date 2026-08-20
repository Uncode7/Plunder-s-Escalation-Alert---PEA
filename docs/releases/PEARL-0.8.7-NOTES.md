# PEARL 0.8.7 — Preview thumbnail click activation fix

PEARL 0.8.7 is an incremental regression fix on top of 0.8.6.

The Preview thumbnail click path is restored to synchronous activation inside the actual mouse input event. The deferred 0.8.5/0.8.6 path could cause Windows to reject `SetForegroundWindow`, making a thumbnail click appear to do nothing even while hotkeys continued to switch clients.

The newer activation safeguards are retained: root-window normalization, foreground verification, `AttachThreadInput` for the relevant Windows input queues, activation logging and one bounded retry when Windows rejects the first request.

No authenticated ESI scope was added, removed or changed.
