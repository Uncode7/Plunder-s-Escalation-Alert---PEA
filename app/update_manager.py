from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Mapping, Sequence

from .app_paths import update_state_path
from .runtime_profile import user_agent

GITHUB_OWNER = "Uncode7"
GITHUB_REPOSITORY = "Plunder-s-Escalation-Alert---PEA"
GITHUB_REPOSITORY_URL = (
    f"https://github.com/{GITHUB_OWNER}/{GITHUB_REPOSITORY}"
)
GITHUB_RELEASES_URL = f"{GITHUB_REPOSITORY_URL}/releases"
GITHUB_RELEASES_API_URL = (
    f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPOSITORY}/releases"
)
UPDATE_USER_AGENT = user_agent("updater")
SEMVER_TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")


@dataclass(frozen=True)
class ReleaseInfo:
    version: str
    tag: str
    url: str
    name: str = ""
    highlights: tuple[str, ...] = ()

    @property
    def version_tuple(self) -> tuple[int, int, int]:
        return parse_version(self.version)




def extract_release_highlights(body: object, max_items: int = 6) -> tuple[str, ...]:
    """Extract the short updater summary from a GitHub Release body.

    Release authors can customize the in-app notice by adding a Markdown
    heading named ``Update highlights`` (or ``Highlights`` / ``What's new``)
    followed by bullet points. The full release body is never shown in the
    popup, keeping hotfix notices compact.
    """
    text = str(body or "").replace("\r\n", "\n")
    if not text.strip():
        return ()
    lines = text.split("\n")
    start = -1
    for index, raw in enumerate(lines):
        heading = raw.strip().lstrip("#").strip().casefold().replace("’", "'").rstrip(":")
        if heading in {"update highlights", "highlights", "what's new", "whats new"}:
            start = index + 1
            break
    if start < 0:
        return ()
    items: list[str] = []
    for raw in lines[start:]:
        stripped = raw.strip()
        if stripped.startswith("#"):
            break
        match = re.match(r"^(?:[-*+]\s+|\d+[.)]\s+)(.+)$", stripped)
        if not match:
            continue
        value = match.group(1).strip()
        value = re.sub(r"[`*_]+", "", value).strip()
        if value:
            items.append(value[:220])
        if len(items) >= max(1, int(max_items)):
            break
    return tuple(items)


def parse_version(value: str) -> tuple[int, int, int]:
    """Parse a PEARL stable semantic version.

    Installed versions use ``X.Y.Z`` while GitHub release tags use ``vX.Y.Z``.
    Deliberately reject the repository's older mixed tag formats so they can
    never confuse the updater introduced in PEARL 0.6.0.
    """
    text = str(value or "").strip()
    if not text:
        raise ValueError("empty version")
    if text.startswith("v"):
        text = text[1:]
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", text)
    if not match:
        raise ValueError(f"invalid PEARL version: {value!r}")
    return tuple(int(part) for part in match.groups())  # type: ignore[return-value]


def parse_release_tag(tag: str) -> tuple[int, int, int] | None:
    match = SEMVER_TAG_RE.fullmatch(str(tag or "").strip())
    if not match:
        return None
    return tuple(int(part) for part in match.groups())  # type: ignore[return-value]


def is_newer_version(candidate: str, current: str) -> bool:
    try:
        return parse_version(candidate) > parse_version(current)
    except ValueError:
        return False


def select_latest_stable_release(
    releases: Iterable[Mapping[str, object]],
) -> ReleaseInfo | None:
    """Return the highest valid stable ``vX.Y.Z`` release from GitHub data."""
    candidates: list[tuple[tuple[int, int, int], ReleaseInfo]] = []
    for release in releases:
        if bool(release.get("draft", False)) or bool(release.get("prerelease", False)):
            continue
        tag = str(release.get("tag_name", "") or "").strip()
        version_tuple = parse_release_tag(tag)
        if version_tuple is None:
            continue
        url = str(release.get("html_url", "") or "").strip()
        if not url.startswith("https://github.com/"):
            continue
        version = ".".join(str(part) for part in version_tuple)
        candidates.append((
            version_tuple,
            ReleaseInfo(
                version=version,
                tag=tag,
                url=url,
                name=str(release.get("name", "") or "").strip(),
                highlights=extract_release_highlights(release.get("body", "")),
            ),
        ))
    if not candidates:
        return None
    return max(candidates, key=lambda item: item[0])[1]


def fetch_latest_stable_release(timeout: float = 6.0) -> ReleaseInfo | None:
    """Read public GitHub releases without a token and select the latest stable tag."""
    request = urllib.request.Request(
        f"{GITHUB_RELEASES_API_URL}?per_page=30",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": UPDATE_USER_AGENT,
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=max(1.0, float(timeout))) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError, urllib.error.URLError, json.JSONDecodeError) as exc:
        raise RuntimeError(str(exc)) from exc
    if not isinstance(payload, list):
        raise RuntimeError("GitHub returned an unexpected releases payload")
    mappings = [item for item in payload if isinstance(item, dict)]
    return select_latest_stable_release(mappings)


def _read_local_state(path: Path | None = None) -> dict[str, object]:
    target = path or update_state_path()
    try:
        payload = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return payload if isinstance(payload, dict) else {}


def _write_local_state(payload: Mapping[str, object], path: Path | None = None) -> None:
    target = path or update_state_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(".tmp")
    temp.write_text(
        json.dumps(dict(payload), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    try:
        with temp.open("rb") as handle:
            os.fsync(handle.fileno())
    except OSError:
        pass
    temp.replace(target)


def preferred_local_executable(
    current_version: str,
    current_executable: Path,
    *,
    state: Mapping[str, object] | None = None,
) -> Path | None:
    """Return a known newer local PEARL executable, if it is still valid."""
    payload = dict(state) if state is not None else _read_local_state()
    stored_version = str(payload.get("latest_local_version", "") or "").strip()
    stored_path_text = str(payload.get("latest_local_executable", "") or "").strip()
    if not stored_version or not stored_path_text:
        return None
    try:
        newer = parse_version(stored_version) > parse_version(current_version)
    except ValueError:
        return None
    if not newer:
        return None
    stored_path = Path(stored_path_text).expanduser()
    try:
        if stored_path.resolve() == current_executable.resolve():
            return None
    except OSError:
        pass
    if not stored_path.is_file():
        return None
    if stored_path.suffix.casefold() != ".exe":
        return None
    return stored_path


def register_current_executable(
    version: str,
    executable: Path,
    *,
    state_path: Path | None = None,
) -> None:
    """Remember the newest PEARL executable that has successfully started."""
    try:
        current_tuple = parse_version(version)
    except ValueError:
        return
    existing = _read_local_state(state_path)
    existing_version = str(existing.get("latest_local_version", "") or "")
    try:
        existing_tuple = parse_version(existing_version)
    except ValueError:
        existing_tuple = (-1, -1, -1)
    existing_path = Path(str(existing.get("latest_local_executable", "") or ""))
    if existing_tuple > current_tuple and existing_path.is_file():
        return
    payload = dict(existing)
    payload.update({
        "latest_local_version": version,
        "latest_local_executable": str(executable.resolve()),
        "registered_at": time.time(),
    })
    _write_local_state(payload, state_path)


def redirect_to_newer_local_build(
    current_version: str,
    argv: Sequence[str] | None = None,
) -> bool:
    """On frozen Windows builds, hand off to a newer PEARL executable if known.

    Returns ``True`` when a newer executable was launched and the current
    process should exit before creating the Qt application.
    """
    if not getattr(sys, "frozen", False) or os.name != "nt":
        return False
    current_executable = Path(sys.executable)
    newer = preferred_local_executable(current_version, current_executable)
    if newer is not None:
        try:
            subprocess.Popen([str(newer), *(list(argv or []))], close_fds=True)
            return True
        except OSError:
            # If the remembered executable became unusable, keep the current
            # copy functional and replace the stale registry entry below.
            pass
    register_current_executable(current_version, current_executable)
    return False
