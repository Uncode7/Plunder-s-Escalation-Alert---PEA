from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import re

from .config import DEFAULT_FACTION_FILTERS
from .matcher import canonical_escalation_type


_KNOWN_1010_LABEL_ALIASES = tuple(
    sorted(
        {
            "天使海军造船厂",
            "angel naval shipyard",
            *(
                str(alias).strip().casefold()
                for profile in DEFAULT_FACTION_FILTERS.values()
                for alias in profile.get("aliases", [])
                if str(alias).strip()
            ),
        },
        key=len,
        reverse=True,
    )
)


@dataclass(frozen=True)
class LocationEscalationRow:
    label: str
    escalation_type: str
    remaining_time: str
    system: str
    constellation: str
    region: str
    ping_timestamp: datetime
    creator: str


@dataclass(frozen=True)
class LocationImportIssue:
    line_number: int
    line: str
    reason: str


def location_row_identity(row: LocationEscalationRow) -> tuple[str, str, str, str]:
    """Stable identity for one copied bookmark/ping, never just its system."""
    return (
        row.system.strip().upper(),
        row.ping_timestamp.isoformat(),
        row.creator.strip().casefold(),
        re.sub(r"\s+", " ", row.label.strip()).casefold(),
    )


def _split_location_line(line: str) -> list[str]:
    """Split the EVE Locations clipboard row without destroying spaces in labels/names."""
    raw = line.rstrip("\r\n")
    if "\t" in raw:
        return [value.strip() for value in raw.split("\t")]
    # Fallback for text that has already lost its tabs, such as pasted chat text.
    return [value.strip() for value in re.split(r"\s{2,}", raw.strip()) if value.strip()]


def _looks_like_header(values: list[str]) -> bool:
    normalized = {value.casefold().replace(" ", "") for value in values}
    return bool({"label", "solarsystem", "region", "date", "creator"} & normalized) and (
        "label" in normalized or "creator" in normalized
    )


def _parse_timestamp(text: str) -> datetime | None:
    value = str(text or "").strip()
    for pattern in (
        "%Y.%m.%d %H:%M:%S",
        "%Y.%m.%d %H:%M",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y/%m/%d %H:%M:%S",
        "%Y/%m/%d %H:%M",
    ):
        try:
            return datetime.strptime(value, pattern)
        except ValueError:
            continue
    return None


def parse_location_label(label: str) -> tuple[str, str] | None:
    """Return (escalation type, remaining time) encoded in a bookmark label.

    Type recognition deliberately reuses the tolerant market notation parser
    rather than maintaining an exact list for copied Locations.  Labels may use
    ``10/10``, ``10-10``, ``10.10``, ``10 10``, ``1010`` and equivalent lower
    escalation levels.  A copied bookmark also commonly abbreviates a 10/10 as
    ``10 22h``; that shorthand is accepted only in this label context.
    """
    raw = str(label or "").strip()
    if not raw:
        return None
    lowered = raw.casefold()

    hours_match = re.search(r"(?<!\d)(\d+(?:[.,]\d+)?)\s*[hH](?![A-Za-z])", raw)
    if not hours_match:
        # Chinese labels often have the H immediately followed by Han characters.
        hours_match = re.search(r"(?<!\d)(\d+(?:[.,]\d+)?)\s*[hH]", raw)
    if not hours_match:
        return None

    escalation_type = canonical_escalation_type(raw)
    if not escalation_type and any(alias in lowered for alias in _KNOWN_1010_LABEL_ALIASES):
        escalation_type = "10-10"
    if not escalation_type:
        # Context-only shorthand used in EVE bookmark labels, e.g. ``10 22h``.
        # Anchor it to the duration token so unrelated numbers in a label do not
        # become escalation triggers.
        prefix = raw[: hours_match.start()]
        shorthand = re.search(r"(?<!\d)(10|9|8|7)\s*$", prefix)
        if shorthand:
            escalation_type = f"{int(shorthand.group(1))}-10"
    if not escalation_type:
        return None

    hours_text = hours_match.group(1).replace(",", ".")
    if hours_text.endswith(".0"):
        hours_text = hours_text[:-2]
    return escalation_type, f"{hours_text}H"


def location_clipboard_preview_rows(text: str) -> list[tuple[str, str, str, str, str, str, str, str, str]]:
    """Return EVE Locations clipboard columns normalized for a read-only preview table.

    This intentionally does not decide whether a row is a valid escalation.  The
    preview should faithfully show every pasted Location row, while
    :func:`parse_locations_clipboard` remains the authoritative importer.
    """
    rows: list[tuple[str, str, str, str, str, str, str, str, str]] = []
    for raw_line in str(text or "").splitlines():
        line = raw_line.strip("\r\n")
        if not line.strip():
            continue
        values = _split_location_line(line)
        if _looks_like_header(values):
            continue
        if len(values) >= 9:
            label, bookmark_type, jumps, system, constellation, region, date_text, expiry = values[:8]
            creator = "\t".join(values[8:]).strip() if "\t" in line else values[-1]
        elif len(values) == 8:
            label, bookmark_type, jumps, system, constellation, region, date_text, creator = values
            expiry = ""
        else:
            padded = [*values, *([""] * (9 - len(values)))]
            label, bookmark_type, jumps, system, constellation, region, date_text, expiry, creator = padded[:9]
        rows.append((
            str(label).strip(),
            str(bookmark_type).strip(),
            str(jumps).strip(),
            str(system).strip(),
            str(constellation).strip(),
            str(region).strip(),
            str(date_text).strip(),
            str(expiry).strip(),
            str(creator).strip(),
        ))
    return rows


def parse_locations_clipboard(text: str) -> tuple[list[LocationEscalationRow], list[LocationImportIssue]]:
    rows: list[LocationEscalationRow] = []
    issues: list[LocationImportIssue] = []
    for line_number, raw_line in enumerate(str(text or "").splitlines(), start=1):
        line = raw_line.strip("\r\n")
        if not line.strip():
            continue
        values = _split_location_line(line)
        if _looks_like_header(values):
            continue
        if len(values) < 8:
            issues.append(LocationImportIssue(line_number, line, "columns"))
            continue

        # EVE Locations copy order:
        # Label, Type, Jumps To, Solar System, Constellation, Region, Date, Expiry, Creator.
        # Expiry belongs to the bookmark itself and must never affect escalation timing.
        if len(values) >= 9:
            label, _bookmark_type, _jumps, system, constellation, region, date_text = values[:7]
            creator = "\t".join(values[8:]).strip() if "\t" in line else values[-1]
        else:
            # Some clients/copies omit the empty Expiry column completely.
            label, _bookmark_type, _jumps, system, constellation, region, date_text, creator = values[:8]

        label_result = parse_location_label(label)
        if label_result is None:
            issues.append(LocationImportIssue(line_number, line, "label"))
            continue
        timestamp = _parse_timestamp(date_text)
        if timestamp is None:
            issues.append(LocationImportIssue(line_number, line, "date"))
            continue
        normalized_system = str(system or "").strip().upper()
        if not normalized_system:
            issues.append(LocationImportIssue(line_number, line, "system"))
            continue
        escalation_type, remaining_time = label_result
        rows.append(
            LocationEscalationRow(
                label=str(label).strip(),
                escalation_type=escalation_type,
                remaining_time=remaining_time,
                system=normalized_system,
                constellation=str(constellation or "").strip(),
                region=str(region or "").strip(),
                ping_timestamp=timestamp,
                creator=str(creator or "").strip(),
            )
        )
    return rows, issues
