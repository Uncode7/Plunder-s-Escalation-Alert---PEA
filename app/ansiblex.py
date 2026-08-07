from __future__ import annotations

import re
import time
import uuid
from dataclasses import dataclass
from typing import Iterable, Mapping

ANSIBLEX_TYPE_ID = 35841
PHAROLUX_TYPE_ID = 35840


@dataclass(frozen=True)
class AnsiblexLink:
    id: str
    from_system: str
    to_system: str
    name: str = ""
    enabled: bool = True
    reason: str = ""
    source: str = "manual"
    structure_ids: tuple[int, ...] = ()
    character_ids: tuple[int, ...] = ()
    state: str = "active"
    disabled_until: float = 0.0

    def other_end(self, system: str) -> str:
        normalized = system.strip().upper()
        if normalized == self.from_system:
            return self.to_system
        if normalized == self.to_system:
            return self.from_system
        return ""

    def available_for(self, character_id: int | None = None) -> bool:
        if not self.enabled or self.state == "disabled":
            return False
        if self.disabled_until > time.time():
            return False
        if not self.character_ids or character_id is None:
            return True
        return int(character_id) in self.character_ids

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "from_system": self.from_system,
            "to_system": self.to_system,
            "name": self.name,
            "enabled": self.enabled,
            "reason": self.reason,
            "source": self.source,
            "structure_ids": list(self.structure_ids),
            "character_ids": list(self.character_ids),
            "state": self.state,
            "disabled_until": self.disabled_until,
        }


def _int_tuple(values: object) -> tuple[int, ...]:
    if not isinstance(values, (list, tuple, set)):
        return ()
    result: list[int] = []
    for value in values:
        try:
            number = int(value)
        except (TypeError, ValueError):
            continue
        if number > 0 and number not in result:
            result.append(number)
    return tuple(result)


def normalize_ansiblex_link(value: Mapping[str, object] | AnsiblexLink) -> AnsiblexLink | None:
    if isinstance(value, AnsiblexLink):
        return value
    start = str(value.get("from_system", value.get("from", "")) or "").strip().upper()
    end = str(value.get("to_system", value.get("to", "")) or "").strip().upper()
    if not start or not end or start == end:
        return None
    enabled = bool(value.get("enabled", not bool(value.get("disabled", False))))
    raw_state = str(value.get("state", "active" if enabled else "disabled") or "").casefold()
    state = raw_state if raw_state in {"active", "disabled", "unknown"} else "unknown"
    if not enabled:
        state = "disabled"
    identifier = str(value.get("id", "") or "").strip() or f"ansiblex:{uuid.uuid4().hex}"
    return AnsiblexLink(
        id=identifier,
        from_system=start,
        to_system=end,
        name=str(value.get("name", "") or "").strip(),
        enabled=enabled,
        reason=str(value.get("reason", "") or "").strip(),
        source=str(value.get("source", "manual") or "manual").strip(),
        structure_ids=_int_tuple(value.get("structure_ids", ())),
        character_ids=_int_tuple(value.get("character_ids", ())),
        state=state,
        disabled_until=float(value.get("disabled_until", 0.0) or 0.0),
    )


def load_ansiblex_links(values: object) -> list[AnsiblexLink]:
    if not isinstance(values, list):
        return []
    result: list[AnsiblexLink] = []
    seen: set[tuple[str, str]] = set()
    for value in values:
        if not isinstance(value, Mapping):
            continue
        link = normalize_ansiblex_link(value)
        if link is None:
            continue
        key = tuple(sorted((link.from_system, link.to_system)))
        if key in seen:
            continue
        seen.add(key)
        result.append(link)
    return result


def serialize_ansiblex_links(values: Iterable[AnsiblexLink]) -> list[dict[str, object]]:
    return [value.to_dict() for value in values]


def _merge_same_pair(current: AnsiblexLink, item: AnsiblexLink) -> AnsiblexLink:
    structure_ids = tuple(dict.fromkeys(current.structure_ids + item.structure_ids))
    if current.source == "manual" or not current.enabled or current.state == "disabled":
        merged_state = current.state
    elif item.state == "active" or current.state == "unknown":
        merged_state = item.state
    else:
        merged_state = current.state
    return AnsiblexLink(
        id=current.id,
        from_system=current.from_system,
        to_system=current.to_system,
        name=current.name or item.name,
        enabled=current.enabled,
        reason=current.reason,
        source=current.source if current.source == "manual" else item.source,
        structure_ids=structure_ids,
        character_ids=current.character_ids or item.character_ids,
        state=merged_state,
        disabled_until=max(current.disabled_until, item.disabled_until),
    )


def merge_ansiblex_links(
    existing: Iterable[AnsiblexLink],
    discovered: Iterable[AnsiblexLink],
) -> list[AnsiblexLink]:
    """Merge links while enforcing one bidirectional connection per endpoint.

    A pair such as A↔B is always stored once, regardless of direction or whether
    it was discovered by ESI and later added manually. A system cannot be owned
    by two different pairs. Manual corrections replace automatic conflicts;
    automatic discovery never replaces a manual selection.
    """

    result: list[AnsiblexLink] = []

    def add(item: AnsiblexLink) -> None:
        pair = tuple(sorted((item.from_system, item.to_system)))
        for index, current in enumerate(result):
            current_pair = tuple(sorted((current.from_system, current.to_system)))
            if current_pair == pair:
                result[index] = _merge_same_pair(current, item)
                return

        conflicts = [
            index for index, current in enumerate(result)
            if {item.from_system, item.to_system}
            & {current.from_system, current.to_system}
        ]
        if conflicts:
            if item.source != "manual":
                return
            if any(result[index].source == "manual" for index in conflicts):
                return
            for index in reversed(conflicts):
                result.pop(index)
        result.append(item)

    # Process automatic records before manual records so a saved manual
    # correction wins even if older data already contained a conflict.
    stored = list(existing)
    for item in (value for value in stored if value.source != "manual"):
        add(item)
    for item in (value for value in stored if value.source == "manual"):
        add(item)
    for item in discovered:
        add(item)
    return result


def links_for_system(links: Iterable[AnsiblexLink], system: str) -> list[AnsiblexLink]:
    normalized = str(system or "").strip().upper()
    return [
        link for link in links
        if normalized in {link.from_system, link.to_system}
    ]


def remove_links_for_system(
    links: Iterable[AnsiblexLink],
    system: str,
) -> list[AnsiblexLink]:
    normalized = str(system or "").strip().upper()
    return [
        link for link in links
        if normalized not in {link.from_system, link.to_system}
    ]


def temporarily_disable_links_for_system(
    links: Iterable[AnsiblexLink],
    system: str,
    *,
    duration_seconds: float = 24 * 60 * 60,
    now: float | None = None,
) -> list[AnsiblexLink]:
    normalized = str(system or "").strip().upper()
    disabled_until = float(now if now is not None else time.time()) + max(0.0, float(duration_seconds))
    result: list[AnsiblexLink] = []
    for link in links:
        if normalized not in {link.from_system, link.to_system}:
            result.append(link)
            continue
        result.append(AnsiblexLink(
            id=link.id,
            from_system=link.from_system,
            to_system=link.to_system,
            name=link.name,
            enabled=link.enabled,
            reason=link.reason,
            source=link.source,
            structure_ids=link.structure_ids,
            character_ids=link.character_ids,
            state=link.state,
            disabled_until=disabled_until,
        ))
    return result


def _system_pattern(known_systems: Iterable[str]) -> re.Pattern[str]:
    names = sorted(
        {str(name).strip().upper() for name in known_systems if str(name).strip()},
        key=len,
        reverse=True,
    )
    if not names:
        return re.compile(r"(?!x)x")
    return re.compile(r"(?<![A-Z0-9'-])(" + "|".join(re.escape(name) for name in names) + r")(?![A-Z0-9'-])", re.IGNORECASE)


def systems_mentioned(text: str, known_systems: Iterable[str]) -> list[str]:
    pattern = _system_pattern(known_systems)
    return list(dict.fromkeys(match.group(1).upper() for match in pattern.finditer(text)))


_SMT_CHAT_RE = re.compile(
    r"<url=showinfo:35841//(?P<id>\d+)>(?P<from>.*?)\s*»\s*(?P<to>.*?)\s*-.*?</url>",
    re.IGNORECASE,
)
_SMT_EXPORT_RE = re.compile(
    r"^\s*(?P<id>\d+)\s+(?P<from>.*?)\s*-->\s*(?P<to>.*?)\s*$",
    re.MULTILINE,
)
_SIMPLE_PAIR_RE = re.compile(
    r"^\s*(?P<from>[A-Z0-9][A-Z0-9' -]{0,40}?)\s*(?:-->|->|»|↔|<->|\|)\s*(?P<to>[A-Z0-9][A-Z0-9' -]{0,40}?)\s*$",
    re.IGNORECASE | re.MULTILINE,
)


def parse_ansiblex_text(text: str, known_systems: Iterable[str]) -> list[AnsiblexLink]:
    known = {str(value).strip().upper() for value in known_systems if str(value).strip()}
    found: list[AnsiblexLink] = []
    consumed: set[tuple[str, str]] = set()

    def add(start: str, end: str, structure_id: int = 0, name: str = "") -> None:
        a = start.strip().upper()
        b = end.strip().upper()
        if a not in known or b not in known or a == b:
            return
        key = tuple(sorted((a, b)))
        if key in consumed:
            return
        consumed.add(key)
        found.append(
            AnsiblexLink(
                id=f"ansiblex:{uuid.uuid4().hex}",
                from_system=a,
                to_system=b,
                name=name or f"{a} ↔ {b}",
                source="import",
                structure_ids=(structure_id,) if structure_id > 0 else (),
            )
        )

    for regex in (_SMT_CHAT_RE, _SMT_EXPORT_RE):
        for match in regex.finditer(text):
            try:
                structure_id = int(match.group("id") or 0)
            except (TypeError, ValueError):
                structure_id = 0
            add(match.group("from"), match.group("to"), structure_id, match.group(0).strip())

    for match in _SIMPLE_PAIR_RE.finditer(text.upper()):
        add(match.group("from"), match.group("to"))

    # Alliance lists often include extra names or comments around the two systems.
    for line in text.splitlines():
        mentions = systems_mentioned(line, known)
        if len(mentions) == 2:
            add(mentions[0], mentions[1], name=line.strip())
    return found


def infer_ansiblex_from_structure(
    structure_name: str,
    origin_system: str,
    known_systems: Iterable[str],
    structure_id: int = 0,
) -> AnsiblexLink | None:
    origin = origin_system.strip().upper()
    mentions = systems_mentioned(structure_name, known_systems)
    destination = next((system for system in mentions if system != origin), "")
    if not origin or not destination:
        return None
    return AnsiblexLink(
        id=f"ansiblex:{uuid.uuid4().hex}",
        from_system=origin,
        to_system=destination,
        name=structure_name.strip() or f"{origin} ↔ {destination}",
        source="esi",
        structure_ids=(int(structure_id),) if int(structure_id or 0) > 0 else (),
        # A pair is only created after both endpoint systems were recognized.
        # Treat it as usable immediately; players can disable/correct bad names.
        state="active",
    )


def ansiblex_adjacency(
    links: Iterable[AnsiblexLink],
    character_id: int | None = None,
) -> dict[str, list[tuple[str, AnsiblexLink]]]:
    graph: dict[str, list[tuple[str, AnsiblexLink]]] = {}
    for link in links:
        if not link.available_for(character_id):
            continue
        graph.setdefault(link.from_system, []).append((link.to_system, link))
        graph.setdefault(link.to_system, []).append((link.from_system, link))
    return graph
