# PEARL 0.9.0 Windows test checklist

## Regional gates / route defaults
- Confirm Ansiblex, ordinary hybrid gates, Regional gates and Pharolux start disabled in both A→B and suggested escalation jump planners on a fresh configuration.
- Calculate an A→B jump route with **Regional gates** disabled and record the route.
- Enable **Regional gates** and repeat a long cross-region route that has a useful regional stargate shortcut.
- Set ordinary gates to `0` and confirm a regional gate can still be used when the Regional gates option is enabled.
- Confirm an ordinary same-region gate is not treated as a free regional gate.
- Repeat with suggested escalation routing and confirm its Regional gates checkbox is independent from A→B.

## First-route travel-mode reminder
- With the reminder enabled and unseen, calculate the first normal A→B or suggested route.
- Confirm the popup says that route modes can shorten the trip beside **Travel Mode / Modo de Viagem**.
- Confirm **Não mostrar mais / Don't show again** disables the reminder.
- Open both route settings dialogs and confirm the reminder option sits directly below the existing silent hybrid-route warning in each one.
- Re-enable the reminder in settings and confirm it is eligible to appear once again.

## Map markers / overlay legend
- Confirm Jove Observatory systems use the inner `⌬` marker.
- Confirm ice systems still use the `❄` marker unchanged.
- Confirm a small `?` appears over the upper-right corner of the map without changing map/splitter dimensions.
- Hover the `?` and confirm the legend explains Jove, ice, dashed route lines, Ansiblex, Thera, Turnur and Pathfinder markings.
- Detach the map and confirm the same `?` remains in the upper-right corner of the detached live map and does not interfere with resize/drag behavior.

## Industrial Works
- Confirm **Industrial Works** appears immediately after Pathfinder.
- Open it and confirm the **Mining** and **Production** sub-tabs remain intentionally empty.

## Regression smoke test
- Recheck A→B and suggested-route independent origin characters from 0.8.10.
- Recheck manual A→B cyno-only sending.
- Switch EVE clients by thumbnail, hotkey and hotswap for several minutes.
- Open/close Pathfinder, detach/reattach map and then Industrial Works.
