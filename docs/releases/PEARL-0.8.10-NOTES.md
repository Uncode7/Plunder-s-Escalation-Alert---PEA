# PEARL 0.8.10 — independent route origins and Preview foreground cleanup

PEARL 0.8.10 keeps the stable 0.8.9 routing/Teamwork behavior and fixes two route-control conflicts while reducing redundant native work around Preview client switching.

## Independent A→B and suggested-route origins
A→B routing and suggested escalation routing now store separate ESI origin characters. Existing installs migrate the previously shared A→B ESI origin into the new suggested-route origin once, after which changing either planner no longer changes the other.

## Manual A→B cyno-only sending
When an A→B jump route uses a manually entered origin, PEARL no longer requires the traveling ship to be a registered ESI character. If a registered cyno character is selected, the send action targets only that cyno route. Gate routes still require a registered primary character because there is no cyno route to send.

## Preview / hotkeys
The known-good Windows foreground activation path restored in 0.8.8 is unchanged. Foreground notifications are now coalesced into one Qt-side state refresh, and unchanged topmost/name-overlay states no longer trigger repeated native SetWindowPos/raise operations across every thumbnail. Slow client activation and slow foreground-state refreshes are logged for diagnosis if the rare stall still occurs.

The redundant native work was confirmed in the source. Whether it is the complete cause of the rare multi-second Windows stall still requires real Windows testing.

No authenticated ESI scope changed in 0.8.10.
