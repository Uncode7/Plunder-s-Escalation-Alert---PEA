from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .map_tool.intel import extract_system_mentions


def normalize_terms(values: Iterable[object] | str) -> tuple[str, ...]:
    """Normalize user-entered intel markers while preserving readable terms."""
    if isinstance(values, str):
        raw_values = values.replace(";", "\n").replace(",", "\n").splitlines()
    else:
        raw_values = [str(value) for value in values]
    result: list[str] = []
    seen: set[str] = set()
    for raw in raw_values:
        term = str(raw).strip().casefold()
        if not term or term in seen:
            continue
        seen.add(term)
        result.append(term)
    return tuple(result)


def text_contains_term(text: str, terms: Iterable[str]) -> bool:
    normalized = text.casefold()
    return any(term and term in normalized for term in terms)


@dataclass(frozen=True)
class IntelDecision:
    systems: tuple[str, ...]
    ignored: bool = False
    clear: bool = False
    regular_trigger: bool = False
    always_trigger: bool = False
    in_danger: bool = False
    should_alert: bool = False


def evaluate_intel_message(
    text: str,
    known_systems: object,
    danger_systems: Iterable[str],
    triggers: Iterable[str] = (),
    clear_markers: Iterable[str] = ("clear", "clr"),
    ignore_markers: Iterable[str] = ("status",),
    always_markers: Iterable[str] = (),
) -> IntelDecision:
    """Classify one intel line independently from escalation-market rules.

    Empty regular-trigger lists intentionally mean "any non-clear intel line that
    names a known solar system". This mirrors the useful SMT default while still
    allowing users to narrow alerts with explicit terms.
    """
    normalized_triggers = normalize_terms(triggers)
    normalized_clear = normalize_terms(clear_markers)
    normalized_ignore = normalize_terms(ignore_markers)
    normalized_always = normalize_terms(always_markers)

    if text_contains_term(text, normalized_ignore):
        return IntelDecision((), ignored=True)

    systems = tuple(sorted(extract_system_mentions(text, known_systems)))
    is_clear = text_contains_term(text, normalized_clear)
    if is_clear:
        return IntelDecision(systems, clear=True)

    always = text_contains_term(text, normalized_always)
    regular = bool(systems) and (
        not normalized_triggers or text_contains_term(text, normalized_triggers)
    )
    danger_lookup = {str(system).strip().upper() for system in danger_systems}
    in_danger = any(system in danger_lookup for system in systems)
    should_alert = always or (regular and in_danger)
    return IntelDecision(
        systems=systems,
        regular_trigger=regular,
        always_trigger=always,
        in_danger=in_danger,
        should_alert=should_alert,
    )
