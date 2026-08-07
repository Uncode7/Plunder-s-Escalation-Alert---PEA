# PEARL 0.6.0 - GitHub update manager and stable portable release flow

PEARL 0.6.0 is based directly on 0.5.9. The Teamwork FC run ledger, real loot-sale settlement, automatic backups, CSV/JSON export and route-state fixes from 0.5.9 are preserved.

## GitHub update checks

PEARL now checks the official public repository in a background worker:

```text
https://github.com/Uncode7/Plunder-s-Escalation-Alert---PEA
```

The updater deliberately accepts only stable Release tags matching exactly:

```text
vMAJOR.MINOR.PATCH
```

Examples: `v0.6.0`, `v0.6.1`, `v0.7.0`, `v1.0.0`.

Historical mixed tags such as `PEARL_0.5.3` and `PEA_v0.5.3` are ignored. Drafts and pre-releases are also ignored. This lets the project start a clean release convention at 0.6.0 without deleting old GitHub history.

## Safe update behavior

PEARL does not download, replace or execute internet files automatically.

When a newer stable Release exists, PEARL shows **New version available** with the installed and available version. The download button opens that exact official GitHub Release in the user's browser.

Automatic checks:

- run in a separate Qt worker thread;
- use a three-hour persisted cache to avoid repeated GitHub requests after frequent restarts;
- run again every six hours while PEARL remains open;
- can be disabled in Settings;
- can always be forced with **Check now / Verificar agora**.

Settings also show the currently installed version and the last stable version found on GitHub.

## Fixed executable name

The PyInstaller target is now always:

```text
PEARL.exe
```

The application version remains internal (`0.6.0`, `0.6.1`, etc.). Releases should not rename the executable with the version number.

## Newest local executable handoff

Frozen Windows builds from 0.6.0 onward remember the newest PEARL executable that has been launched in:

```text
%LOCALAPPDATA%\PlunderPEARL\update_state.json
```

If a future older 0.6.0+ portable copy is opened and PEARL already knows a newer local `.exe`, the old process starts the newer executable and exits before creating the Qt application.

Versions older than 0.6.0 cannot be retroactively given this behavior because they do not contain the update manager. Using the fixed `PEARL.exe` name and replacing the previous executable is the preferred workflow going forward.

## GitHub release convention

Stable release:

```text
Tag:     v0.6.0
Title:   PEARL 0.6.0
Asset:   PEARL.exe
Target:  main
```

The source includes `GITHUB_RELEASE_GUIDE.md` with the complete publish workflow.
