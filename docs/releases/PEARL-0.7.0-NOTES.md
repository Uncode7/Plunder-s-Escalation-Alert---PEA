# PEARL 0.7.0 release candidate notes

PEARL 0.7.0 is the Pathfinder integration release based on the verified 0.6.7 source tree.

## Integration model

- Hosted Pathfinder runs inside a PEARL Qt WebEngine tab.
- No local Apache/PHP/MySQL/Node Pathfinder stack is bundled.
- PEARL reads the already-loaded Pathfinder browser map state via JavaScript and stores only normalized wormhole topology.
- Pathfinder SSO/session data stays in the WebEngine browser profile.
- The native PEARL map shows Pathfinder wormhole endpoints and destinations where the endpoint is present in PEARL's K-space map data.
- When Pathfinder reports the matching active character inside W-space, the detached PEARL map can switch to a second Pathfinder view sharing the browser profile.

## Release status

Automated/source validation passes in the packaging environment. A real Windows PySide6/QtWebEngine smoke test and PyInstaller size/runtime test are still required before public release.
