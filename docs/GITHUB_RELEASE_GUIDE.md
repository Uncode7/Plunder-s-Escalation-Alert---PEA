# PEARL GitHub release workflow (0.6.0+)

From PEARL 0.6.0 onward, use one stable release format only.

## Stable release

- Git tag: `v0.6.0`, `v0.6.2`, `v0.7.0`, ...
- Release title: `PEARL 0.6.0`, `PEARL 0.6.2`, ...
- Executable asset: **`PEARL.exe`**
- Target branch: `main`
- Do not mark the stable release as a pre-release.

PEARL recognizes only stable tags matching exactly `vMAJOR.MINOR.PATCH`. Old tags such as
`PEARL_0.5.3`, `PEA_v0.5.3` or other historical formats are intentionally ignored by the updater.

## Test / beta release

Use a pre-release on GitHub. It is intentionally ignored by the normal PEARL updater.
A beta tag may use a descriptive suffix such as `v0.6.3-beta.1` because the stable updater only
accepts the exact stable `vX.Y.Z` format.

## Recommended publish steps

1. Replace/update the files in the local GitHub repository clone, keeping the `.git` folder.
2. Commit to `main` with a message such as `PEARL 0.6.0`.
3. Push `main` to GitHub.
4. On GitHub, create a new Release targeting `main`.
5. Create the tag `v0.6.0`.
6. Set the title to `PEARL 0.6.0`.
7. Attach `PEARL.exe` (and optionally `PEARL.exe.sha256`).
8. Publish as a normal release.

Repository:
`https://github.com/Uncode7/Plunder-s-Escalation-Alert---PEA`

Releases:
`https://github.com/Uncode7/Plunder-s-Escalation-Alert---PEA/releases`

## How the PEARL updater behaves

- Checks the public GitHub Releases API in a background worker.
- Requires no GitHub login/token because the repository is public.
- Ignores drafts, pre-releases and malformed historical tags.
- Never downloads or executes an update automatically.
- Shows a "New version available" message and opens the official GitHub Release when requested.
- Caches checks for three hours to avoid unnecessary GitHub requests.
- Future PEARL 0.6.0+ executables remember the newest local PEARL executable. If an older
  0.6.0+ copy is opened later, it can hand off to the newer local executable.
- PEARL versions older than 0.6.0 cannot be retroactively redirected because they do not contain
  this update manager. Using the fixed `PEARL.exe` filename and replacing the old file avoids that
  problem going forward.

## Compact in-app update highlights

PEARL 0.8.9+ can show a short, release-specific summary inside the update popup. To customize it, add this section to the GitHub Release body:

```markdown
### Update highlights
- First user-visible change
- Second user-visible change
- Third user-visible change
```

Only bullet points under that heading are shown in the compact in-app notice. The rest of the Release body remains available only on GitHub. Keep this section short and focused on changes users should know before updating.
