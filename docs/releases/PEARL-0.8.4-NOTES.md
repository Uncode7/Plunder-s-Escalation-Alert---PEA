# PEARL 0.8.4 — strict jump-range boundary fix

PEARL 0.8.4 fixes a route-safety edge case in Pharolux cyno support. The EVE client reports `0VK-43 → T6GY-Y` at approximately **8.013 LY**. PEARL's coordinate calculation already reproduces that value, but an old `+0.05 LY` Pharolux tolerance let an 8.0 LY Black Ops treat the beacon as reachable.

The tolerance has been removed. A Pharolux/bridge destination must now be inside the ship's real configured range; only a microscopic floating-point epsilon is retained for numeric comparison. Route leg distances are also shown to three decimals where practical so boundary cases can be compared directly with the game client.

No authenticated ESI scope was added, removed or changed.
