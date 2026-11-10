from __future__ import annotations

import re
from dataclasses import dataclass
from collections import Counter, defaultdict
from typing import Iterable, Sequence

MANUAL_REGION = "__manual__"
TOKEN_RE = re.compile(r"[A-Z0-9-]{3,}")
PRICE_RE = re.compile(r"(?<!\w)(\d+(?:[.,]\d+)?)\s*(m|mi|mil|kk|b|bil)\b", re.IGNORECASE)
TIME_RE = re.compile(
    r"(?<!\w)(\d+(?:[.,]\d+)?)\s*(hours|hour|hrs|hr|horas|hora|h)\+?",
    re.IGNORECASE,
)
TIME_VALUE_PATTERN = r"\d+(?:[.,]\d+)?\s*(?:hours|hour|hrs|hr|horas|hora|h)\+?"
HTML_BREAK_RE = re.compile(r"(?:<br\s*/?>|&lt;br\s*/?&gt;)", re.IGNORECASE)
EVE_URL_TAG_RE = re.compile(r"</?url(?:=[^>]*)?>", re.IGNORECASE)
FUSED_DURATION_SYSTEM_RE = re.compile(
    r"(?P<duration>\d+(?:[.,]\d+)?\s*"
    r"(?:hours?|hrs?|horas?|h(?!r))\+?)"
    r"(?=[A-Z0-9][A-Z0-9-]{2,})",
    re.IGNORECASE,
)
FUSED_EACH_SYSTEM_RE = re.compile(
    r"(?<![A-Z0-9])(?P<separator>each)(?=[A-Z0-9][A-Z0-9-]{2,})",
    re.IGNORECASE,
)

ESCALATION_NOTATION_CORE_PATTERN = (
    r"(?:"
    r"(?P<separated>10|9|8|7)\s*(?:[/.-]|\s)\s*10"
    r"|(?P<compact>1010|910|810|710)"
    r")"
)
ESCALATION_NOTATION_RE = re.compile(
    rf"(?<!\d){ESCALATION_NOTATION_CORE_PATTERN}(?!\d)",
    re.IGNORECASE,
)


def canonical_escalation_type(text: str) -> str:
    """Return PEARL's canonical ``N-10`` type for common market notations.

    The market monitor has historically accepted notations such as ``10/10``,
    ``10-10``, ``10.10``, ``10 10`` and ``1010``.  Keep that tolerance in one
    reusable helper so clipboard/location importers do not grow a second, more
    brittle list of exact spellings.
    """
    match = ESCALATION_NOTATION_RE.search(str(text or ""))
    if not match:
        return ""
    separated = match.group("separated")
    if separated:
        return f"{int(separated)}-10"
    compact = match.group("compact") or ""
    if compact == "1010":
        return "10-10"
    if compact in {"910", "810", "710"}:
        return f"{compact[0]}-10"
    return ""


def normalize_offer_text(text: str) -> str:
    """Preserve offer rows even when chat line breaks arrive as HTML or disappear."""
    normalized = HTML_BREAK_RE.sub("\n", text)
    normalized = EVE_URL_TAG_RE.sub("", normalized)
    normalized = FUSED_EACH_SYSTEM_RE.sub(r"\g<separator>\n", normalized)
    return FUSED_DURATION_SYSTEM_RE.sub(r"\g<duration>\n", normalized)


@dataclass(frozen=True)
class SystemMatch:
    system: str
    region: str
    accepted: bool
    remaining_time: str = ""


@dataclass(frozen=True)
class MatchResult:
    matched: bool
    system: str = ""
    region: str = ""
    keyword: str = ""
    reason: str = ""
    systems: tuple[SystemMatch, ...] = ()
    price: str = ""
    remaining_time: str = ""
    faction: str = ""
    # ``matched`` means at least one system belongs to the user's monitored
    # market area and may trigger sound/notifications. ``detected`` means the
    # message is still a valid escalation offer even when every listed system
    # is outside that area; PEARL can then render it on the map/history without
    # producing an unwanted audio alert.
    detected: bool = False


class AlertMatcher:
    def __init__(
        self,
        system_to_region: dict[str, str],
        selected_regions: Iterable[str],
        extra_systems: Iterable[str],
        ignored_systems: Iterable[str],
        required_keywords: Iterable[str],
        keyword_mode: str = "any",
        exact_system_match: bool = True,
        minimum_prefix_length: int = 3,
        faction_filters: dict[str, dict[str, object]] | None = None,
        allow_unknown_faction: bool = True,
        selected_faction: str = "",
    ) -> None:
        self.system_to_region = {
            name.upper(): region for name, region in system_to_region.items()
        }
        self.selected_regions = selected_region_set = {
            item.casefold() for item in selected_regions if item.strip()
        }
        extras = {item.strip().upper() for item in extra_systems if item.strip()}
        self.ignored = {item.strip().upper() for item in ignored_systems if item.strip()}

        targets = {
            system
            for system, region in self.system_to_region.items()
            if region.casefold() in selected_region_set
        }
        targets.update(extras)
        targets.difference_update(self.ignored)
        self.targets = targets
        self.keywords = [item.strip() for item in required_keywords if item.strip()]
        self.keyword_mode = keyword_mode if keyword_mode in {"any", "all"} else "any"
        self.exact_system_match = bool(exact_system_match)
        self.minimum_prefix_length = max(3, int(minimum_prefix_length))
        self.allow_unknown_faction = bool(allow_unknown_faction)
        self.selected_faction = str(selected_faction or "")
        self.faction_filters: dict[str, dict[str, object]] = {}
        self._faction_aliases: list[tuple[str, str]] = []
        if isinstance(faction_filters, dict):
            for code, raw_profile in faction_filters.items():
                if not isinstance(raw_profile, dict):
                    continue
                aliases = raw_profile.get("aliases", [])
                cleaned_aliases = [
                    str(alias).strip() for alias in aliases
                    if str(alias).strip()
                ] if isinstance(aliases, list) else []
                self.faction_filters[str(code)] = {
                    "enabled": bool(raw_profile.get("enabled", True)),
                    "aliases": cleaned_aliases,
                }
                self._faction_aliases.extend(
                    (alias, str(code)) for alias in cleaned_aliases
                )
        self._faction_aliases.sort(key=lambda pair: len(pair[0]), reverse=True)

        self._system_pattern: re.Pattern[str] | None = None
        self._prefix_map: dict[str, list[str]] = {}
        candidates = set(self.system_to_region)
        candidates.update(extras)
        candidates.update(self.ignored)
        if candidates:
            alternatives = "|".join(
                re.escape(name) for name in sorted(candidates, key=len, reverse=True)
            )
            self._system_pattern = re.compile(
                rf"(?<![A-Z0-9-])({alternatives})(?![A-Z0-9-])",
                re.IGNORECASE,
            )
            for target in candidates:
                for length in range(self.minimum_prefix_length, len(target) + 1):
                    prefix = target[:length]
                    self._prefix_map.setdefault(prefix, []).append(target)

    @staticmethod
    def _quantity_around_token(text: str, start: int, end: int) -> int:
        """Read compact offer counts such as ``2x WSK`` or ``WSK x2``."""
        before = text[max(0, start - 14):start]
        after = text[end:end + 14]
        patterns = (
            re.search(r"(?:^|[\s,;|])(\d{1,2})\s*[xX]\s*$", before),
            re.search(r"^\s*[xX]\s*(\d{1,2})(?!\d)", after),
            re.search(r"^\s*(\d{1,2})\s*[xX](?!\w)", after),
        )
        for match in patterns:
            if match:
                return max(1, min(20, int(match.group(1))))
        return 1

    @staticmethod
    def _offer_quantity(text: str) -> int:
        """Read counts attached to the escalation type, e.g. ``2 10-10``."""
        match = re.search(
            rf"(?<![\w.])(\d{{1,2}})\s*(?:[xX]\s*)?"
            rf"{ESCALATION_NOTATION_CORE_PATTERN}(?!\w)",
            text,
            re.IGNORECASE,
        )
        return max(1, min(20, int(match.group(1)))) if match else 1

    def _find_exact_systems(self, text: str) -> list[str]:
        if not self._system_pattern:
            return []
        found: list[str] = []
        matches = list(self._system_pattern.finditer(text))
        for match in matches:
            system = match.group(1).upper()
            found.extend([system] * self._quantity_around_token(text, match.start(), match.end()))
        if len(matches) == 1 and len(found) == 1:
            found *= self._offer_quantity(text)
        return found

    def _find_prefix_systems(self, text: str) -> tuple[list[str], str]:
        found: list[str] = []
        ambiguous_found = False
        resolved_token_count = 0
        for token_match in TOKEN_RE.finditer(text.upper()):
            token = token_match.group(0)
            resolved = ""
            if token in self.targets or token in self.system_to_region or token in self.ignored:
                resolved = token
            else:
                matches = self._prefix_map.get(token, [])
                unique_matches = sorted(set(matches))
                if len(unique_matches) == 1:
                    resolved = unique_matches[0]
                elif len(unique_matches) > 1:
                    ambiguous_found = True
            if resolved:
                resolved_token_count += 1
                found.extend(
                    [resolved]
                    * self._quantity_around_token(
                        text, token_match.start(), token_match.end()
                    )
                )
        if resolved_token_count == 1 and len(found) == 1:
            found *= self._offer_quantity(text)
        reason = "reason_prefix_ambiguous" if ambiguous_found and not found else ""
        return found, reason

    def _classify_systems(
        self,
        systems: Iterable[str],
        times_by_occurrence: Sequence[str] | None = None,
    ) -> tuple[SystemMatch, ...]:
        system_list = list(systems)
        times = list(times_by_occurrence or ())
        if len(times) < len(system_list):
            times.extend([""] * (len(system_list) - len(times)))
        return tuple(
            SystemMatch(
                system=system,
                region=self.system_to_region.get(system, MANUAL_REGION),
                accepted=system in self.targets and system not in self.ignored,
                remaining_time=times[index],
            )
            for index, system in enumerate(system_list)
        )

    def _times_after_systems(self, text: str, systems: Iterable[str]) -> list[str]:
        """Read one duration per occurrence, preserving repeated systems."""
        system_list = list(systems)
        wanted = set(system_list)
        found: dict[str, list[str]] = defaultdict(list)
        duration_pattern = re.compile(
            rf"[ \t]*\*?[ \t]*(?:[-:|]\s*)?({TIME_VALUE_PATTERN})",
            re.IGNORECASE,
        )
        for token_match in TOKEN_RE.finditer(text.upper()):
            token = token_match.group(0)
            resolved = token if token in wanted else ""
            if not resolved:
                unique_matches = sorted(set(self._prefix_map.get(token, [])))
                if len(unique_matches) == 1 and unique_matches[0] in wanted:
                    resolved = unique_matches[0]
            if not resolved:
                continue
            duration_match = duration_pattern.match(text, token_match.end())
            found[resolved].append(
                duration_match.group(1).strip() if duration_match else ""
            )

        counts = Counter(system_list)
        queues: dict[str, list[str]] = {}
        for system, count in counts.items():
            values = found.get(system, [])
            if len(values) == 1 and count > 1:
                values = values * count
            queues[system] = list(values)

        result: list[str] = []
        for system in system_list:
            values = queues.get(system, [])
            result.append(values.pop(0) if values else "")
        return result

    @staticmethod
    def _offer_details(text: str) -> tuple[str, str]:
        price_match = PRICE_RE.search(text)
        time_match = TIME_RE.search(text)
        return (
            price_match.group(0).strip() if price_match else "",
            time_match.group(0).strip() if time_match else "",
        )

    def _detect_faction(self, text: str) -> str:
        for alias, code in self._faction_aliases:
            if re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", text, re.IGNORECASE):
                return code
        return ""

    def evaluate(self, text: str) -> MatchResult:
        if not self.targets:
            return MatchResult(False, reason="reason_no_targets")

        normalized_text = normalize_offer_text(text)
        systems = self._find_exact_systems(normalized_text) if self.exact_system_match else []
        reason = ""
        if not systems:
            if self.exact_system_match:
                return MatchResult(False, reason="reason_no_system")
            systems, reason = self._find_prefix_systems(normalized_text)
            if not systems:
                return MatchResult(False, reason=reason or "reason_no_system")

        matched_keywords = [
            kw for kw in self.keywords if kw.casefold() in normalized_text.casefold()
        ]
        if self.keywords:
            keyword_ok = (
                len(matched_keywords) == len(self.keywords)
                if self.keyword_mode == "all"
                else bool(matched_keywords)
            )
            if not keyword_ok:
                return MatchResult(False, reason="reason_missing_keyword")

        faction = self._detect_faction(normalized_text)
        if faction:
            if self.selected_faction and faction != self.selected_faction:
                return MatchResult(
                    False,
                    reason="reason_faction_not_selected",
                    faction=faction,
                )
            profile = self.faction_filters.get(faction, {})
            if not bool(profile.get("enabled", True)):
                return MatchResult(
                    False,
                    reason="reason_faction_disabled",
                    faction=faction,
                )
        elif self.faction_filters and not self.allow_unknown_faction:
            return MatchResult(False, reason="reason_faction_unknown")

        times_by_system = self._times_after_systems(normalized_text, systems)
        classified = self._classify_systems(systems, times_by_system)
        price, remaining_time = self._offer_details(normalized_text)
        accepted = next((item for item in classified if item.accepted), None)
        if accepted is None:
            first = classified[0] if classified else None
            return MatchResult(
                False,
                system=first.system if first is not None else "",
                region=first.region if first is not None else "",
                keyword=matched_keywords[0] if matched_keywords else "",
                reason="reason_outside_monitoring",
                systems=classified,
                price=price,
                remaining_time=remaining_time,
                faction=faction,
                detected=bool(classified),
            )

        return MatchResult(
            True,
            system=accepted.system,
            region=accepted.region,
            keyword=matched_keywords[0] if matched_keywords else "",
            systems=classified,
            price=price,
            remaining_time=remaining_time,
            faction=faction,
            detected=True,
        )
