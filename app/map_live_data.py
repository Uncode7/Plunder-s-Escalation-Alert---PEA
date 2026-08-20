from __future__ import annotations

import logging
import math
import time
from dataclasses import dataclass
from datetime import datetime, timezone
<<<<<<< HEAD
from html.parser import HTMLParser
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
from typing import Iterable

import requests

ESI_BASE_URL = "https://esi.evetech.net"
EVE_SCOUT_BASE_URL = "https://api.eve-scout.com"
<<<<<<< HEAD
EVE_SCOUT_STORM_TRACK_URL = "https://evescoutrescue.com/home/stormtrack.php"
ESI_COMPATIBILITY_DATE = "2026-08-08"
USER_AGENT = "PEARL/1.1.0 (map live-data overlays)"
=======
ESI_COMPATIBILITY_DATE = "2026-08-08"
USER_AGENT = "PEARL/1.0.6 (map live-data overlays)"
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
LOGGER = logging.getLogger(__name__)

# Selectable white-circle overlays. Sovereignty remains in the snapshot as a
# dedicated map layer rather than competing with the one-at-a-time metric.
METRIC_KEYS = (
    "npc_kills",
    "ship_jumps",
    "ship_kills",
    "pod_kills",
    "adm",
    "skyhooks",
)

<<<<<<< HEAD
# Current Metaliminal Storm effects.  Values are stored structurally so the
# map can translate the effect names while keeping CCP's strong/weak numbers
# intact.  The center + 1 jump are strong; 2-3 jumps are weak.
METALIMINAL_STORM_EFFECTS: dict[str, tuple[tuple[str, str, str], ...]] = {
    "Gamma": (
        ("explosive_resists", "-25%", "-10%"),
        ("shield_hp", "+25%", "+10%"),
        ("remote_rep_amount", "-90%", "-50%"),
        ("capacitor_capacity", "+25%", "+10%"),
        ("signature_radius", "-25%", "-10%"),
        ("extra_rogue_drone_sites", "yes", ""),
    ),
    "Electric": (
        ("em_resists", "-25%", "-10%"),
        ("capacitor_recharge_time", "-25%", "-10%"),
        ("virus_coherence", "+25", "+10"),
        ("scan_probe_strength", "+50%", "+20%"),
        ("cloaking_disabled", "yes", "yes"),
        ("extra_relic_sites", "yes", ""),
    ),
    "Plasma": (
        ("thermal_resists", "-25%", "-10%"),
        ("armor_hp", "+25%", "+10%"),
        ("weapon_damage", "+50%", "+20%"),
        ("turret_drone_tracking", "-50%", "-20%"),
        ("missile_fighter_explosion_radius", "+50%", "+20%"),
        ("extra_triglavian_sites", "yes", ""),
    ),
    "Exotic": (
        ("kinetic_resists", "-25%", "-10%"),
        ("scan_resolution", "+25%", "+10%"),
        ("mining_laser_cycle_time", "-25%", "-10%"),
        ("warp_speed", "+100%", "+40%"),
        ("local_repair_cycle_time", "-25%", "-10%"),
        ("extra_ore_anomalies", "yes", ""),
    ),
}

=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

def _int(value: object, default: int = 0) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return default


def _float(value: object, default: float = 0.0) -> float:
    try:
        number = float(value or 0.0)
        return number if math.isfinite(number) else default
    except (TypeError, ValueError):
        return default


def _parse_datetime(value: object) -> float | None:
    text = str(value or "").strip()
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.timestamp()
    except (TypeError, ValueError):
        return None


def _first(mapping: dict[str, object], *keys: str) -> object | None:
    for key in keys:
        if key in mapping and mapping.get(key) not in (None, ""):
            return mapping.get(key)
    return None


def _system_id(mapping: dict[str, object]) -> int:
    direct = _first(
        mapping,
        "system_id",
        "solar_system_id",
        "solarSystemID",
        "solarSystemId",
        "solar_system",
    )
    if isinstance(direct, dict):
        direct = _first(direct, "id", "system_id", "solar_system_id")
    value = _int(direct)
    if value > 0:
        return value
    for key in ("system", "solar_system", "location"):
        nested = mapping.get(key)
        if isinstance(nested, dict):
            value = _int(_first(nested, "id", "system_id", "solar_system_id"))
            if value > 0:
                return value
    return 0


def _owner_id(mapping: dict[str, object]) -> int:
    value = _int(_first(mapping, "alliance_id", "corporation_id", "owner_id", "faction_id"))
    if value:
        return value
    for key in ("owner", "occupancy", "alliance", "corporation", "faction"):
        nested = mapping.get(key)
        if isinstance(nested, dict):
            value = _int(_first(nested, "id", "alliance_id", "corporation_id", "faction_id"))
            if value:
                return value
    return 0


def _extract_adm(mapping: dict[str, object]) -> tuple[float, dict[str, float]]:
    details: dict[str, float] = {}
    aliases = {
        "military": ("military_index", "military_level", "military", "militaryIndex"),
        "industry": ("industry_index", "industrial_index", "industrial_level", "industry_level", "industry", "industrial", "industryIndex"),
        "strategic": ("strategic_index", "strategic_level", "strategic", "strategicIndex"),
    }
    containers = [mapping]
    for key in ("adm", "activity_defense_multiplier", "development", "development_indices", "indices", "indexes", "occupancy"):
        nested = mapping.get(key)
        if isinstance(nested, dict):
            containers.append(nested)
    for label, keys in aliases.items():
        for container in containers:
            raw = _first(container, *keys)
            if raw is not None:
                details[label] = _float(raw)
                break
    for container in containers:
        raw = _first(
            container,
            "adm",
            "activity_defense_multiplier",
            "activityDefenseMultiplier",
            "defense_multiplier",
            "defence_multiplier",
            "vulnerability_occupancy_level",
            "vulnerabilityOccupancyLevel",
        )
        if not isinstance(raw, dict) and raw is not None:
            adm = _float(raw)
            if adm > 0:
                return adm, details
    # Do not invent an ADM formula when the API shape changes. The component
    # indexes are still useful in the tooltip and the metric remains hidden
    # until a real aggregate value is available.
    return 0.0, details


def normalize_system_kills(payload: object, system_name_by_id: dict[int, str]) -> dict[str, dict[str, object]]:
    result: dict[str, dict[str, object]] = {}
    if not isinstance(payload, list):
        return result
    for raw in payload:
        if not isinstance(raw, dict):
            continue
        name = system_name_by_id.get(_system_id(raw), "").upper()
        if not name:
            continue
        result[name] = {
            "npc_kills": max(0, _int(raw.get("npc_kills"))),
            "pod_kills": max(0, _int(raw.get("pod_kills"))),
            "ship_kills": max(0, _int(raw.get("ship_kills"))),
        }
    return result


def normalize_system_jumps(payload: object, system_name_by_id: dict[int, str]) -> dict[str, int]:
    result: dict[str, int] = {}
    if not isinstance(payload, list):
        return result
    for raw in payload:
        if not isinstance(raw, dict):
            continue
        name = system_name_by_id.get(_system_id(raw), "").upper()
        if name:
            result[name] = max(0, _int(_first(raw, "ship_jumps", "jumps")))
    return result


def normalize_sovereignty(payload: object, system_name_by_id: dict[int, str]) -> tuple[dict[str, dict[str, object]], set[int]]:
    result: dict[str, dict[str, object]] = {}
    owner_ids: set[int] = set()
    values = (
        payload.get("solar_systems", payload.get("systems", []))
        if isinstance(payload, dict) else payload
    )
    if not isinstance(values, list):
        return result, owner_ids
    for raw in values:
        if not isinstance(raw, dict):
            continue
        name = system_name_by_id.get(_system_id(raw), "").upper()
        if not name:
            continue
        claim = raw.get("claim")
        alliance_claim = (
            claim.get("alliance")
            if isinstance(claim, dict) and isinstance(claim.get("alliance"), dict)
            else None
        )
        detail_source = alliance_claim if isinstance(alliance_claim, dict) else raw
        owner = _owner_id(detail_source)
        if owner:
            owner_ids.add(owner)
        adm, indexes = _extract_adm(detail_source)
        result[name] = {
            "owner_id": owner,
            "adm": max(0.0, adm),
            "indexes": indexes,
        }
    return result, owner_ids


def normalize_sovereignty_structures(
    payload: object,
    system_name_by_id: dict[int, str],
) -> dict[str, float]:
    """Return the aggregate ADM exposed by sovereignty structure records.

    CCP's sovereignty structure response exposes vulnerability_occupancy_level,
    which is the authoritative aggregate value used by the vulnerability
    window. Multiple sovereignty structures can exist in one system, so keep
    the highest valid value seen for that system.
    """
    result: dict[str, float] = {}
    values = payload.get("structures", []) if isinstance(payload, dict) else payload
    if not isinstance(values, list):
        return result
    for raw in values:
        if not isinstance(raw, dict):
            continue
        name = system_name_by_id.get(_system_id(raw), "").upper()
        if not name:
            continue
        value = _float(_first(
            raw,
            "vulnerability_occupancy_level",
            "vulnerabilityOccupancyLevel",
            "activity_defense_multiplier",
            "adm",
        ))
        if value > 0:
            result[name] = max(result.get(name, 0.0), min(6.0, value))
    return result


def _adm_from_index_levels(indexes: dict[str, float]) -> float:
    """Best-effort fallback for the detailed sovereignty index response.

    Prefer the aggregate value from /sovereignty/structures/. This calculation
    is used only when that route is unavailable and the detailed response
    contains recognizable 0..5 index levels. Contributions use the published
    ADM level table and interpolate fractional index levels.
    """
    military_table = (0.0, 0.6, 1.2, 1.7, 2.1, 2.5)
    strategic_table = (0.0, 0.4, 0.6, 0.8, 0.9, 1.0)

    def contribution(raw: float, table: tuple[float, ...]) -> float:
        value = max(0.0, min(5.0, float(raw)))
        lower = int(math.floor(value))
        upper = min(5, lower + 1)
        fraction = value - lower
        return table[lower] + (table[upper] - table[lower]) * fraction

    recognized = {key: _float(indexes.get(key)) for key in ("military", "industry", "strategic")}
    if not recognized or any(value < 0 or value > 5.0 for value in recognized.values()):
        return 0.0
    if not any(value > 0 for value in recognized.values()):
        return 1.0 if recognized else 0.0
    adm = (
        1.0
        + contribution(recognized["military"], military_table)
        + contribution(recognized["industry"], military_table)
        + contribution(recognized["strategic"], strategic_table)
    )
    return max(1.0, min(6.0, adm))


def normalize_skyhooks(payload: object, system_name_by_id: dict[int, str], now: float | None = None) -> dict[str, list[dict[str, object]]]:
    result: dict[str, list[dict[str, object]]] = {}
    values = payload.get("skyhooks", payload.get("items", [])) if isinstance(payload, dict) else payload
    if not isinstance(values, list):
        return result
    current = time.time() if now is None else float(now)
    for raw in values:
        if not isinstance(raw, dict):
            continue
        name = system_name_by_id.get(_system_id(raw), "").upper()
        if not name:
            continue
        start = _parse_datetime(_first(raw, "start", "start_time", "vulnerable_at", "raidable_at"))
        end = _parse_datetime(_first(raw, "end", "end_time", "vulnerable_until", "raidable_until"))
        status = "raidable" if start is not None and start <= current and (end is None or current < end) else "upcoming"
        result.setdefault(name, []).append({
            "structure_id": _int(_first(raw, "structure_id", "skyhook_id", "id")),
            "start": start,
            "end": end,
            "status": status,
        })
    return result


def _walk_values(value: object) -> Iterable[object]:
    if isinstance(value, dict):
        for child in value.values():
            yield child
            yield from _walk_values(child)
    elif isinstance(value, list):
        for child in value:
            yield child
            yield from _walk_values(child)


def _record_texts(record: dict[str, object]) -> list[str]:
    texts: list[str] = []
    for value in _walk_values(record):
        if isinstance(value, str) and value.strip():
            texts.append(value.strip())
    return texts


def _record_system_names(record: dict[str, object], known_systems: set[str]) -> list[str]:
    found: list[str] = []
    for text in _record_texts(record):
        upper = text.upper()
        if upper in known_systems and upper not in found:
            found.append(upper)
    return found


def normalize_eve_scout_connections(
    payload: object,
    known_systems: Iterable[str],
    *,
    assumed_hub: str = "",
) -> list[dict[str, object]]:
    """Normalize EVE-Scout public route/signature shapes without hardcoding one schema.

    EVE-Scout has changed public API representations over time. This parser uses
    names rather than positional fields and intentionally accepts either route
    or signature records. It still refuses to manufacture a K-space endpoint:
    at least one real PEARL universe system name must be present in the record.
    """
    known = {str(name).strip().upper() for name in known_systems if str(name).strip()}
    hub_hint = str(assumed_hub or "").strip().title()
    values: list[object]
    if isinstance(payload, list):
        values = payload
    elif isinstance(payload, dict):
        for key in ("signatures", "routes", "wormholes", "data", "items", "results"):
            candidate = payload.get(key)
            if isinstance(candidate, list):
                values = candidate
                break
        else:
            values = [payload]
    else:
        return []

    connections: list[dict[str, object]] = []
    seen: set[tuple[str, str, str]] = set()
    for raw in values:
        if not isinstance(raw, dict):
            continue
        texts = _record_texts(raw)
        joined = " ".join(texts).casefold()
        hub = "Thera" if "thera" in joined else "Turnur" if "turnur" in joined else hub_hint
        if hub not in {"Thera", "Turnur"}:
            continue
        systems = [name for name in _record_system_names(raw, known) if name != hub.upper()]
        if not systems:
            continue
        signature = str(_first(raw, "signature_id", "signature", "sig", "id") or "").strip()
        expires = _parse_datetime(_first(raw, "expires_at", "expiry", "expires", "expiry_time", "end"))
        status = str(_first(raw, "status", "life", "lifetime", "wormhole_status") or "active").strip()
        for system in systems:
            key = (hub, system, signature)
            if key in seen:
                continue
            seen.add(key)
            connections.append({
                "hub": hub,
                "system": system,
                "signature": signature,
                "expires": expires,
                "status": status or "active",
                "key": f"{hub.casefold()}:{system}:{signature or int(expires or 0)}",
            })
    return connections


<<<<<<< HEAD
def normalize_incursions(
    payload: object,
    system_name_by_id: dict[int, str],
) -> list[dict[str, object]]:
    """Normalize the public ESI /incursions response into map-ready names."""
    if not isinstance(payload, list):
        return []
    rows: list[dict[str, object]] = []
    for raw in payload:
        if not isinstance(raw, dict):
            continue
        raw_systems = raw.get("infested_solar_systems", [])
        system_ids = [
            _int(value) for value in raw_systems
            if _int(value) > 0
        ] if isinstance(raw_systems, list) else []
        systems = [
            system_name_by_id[value].upper()
            for value in system_ids
            if value in system_name_by_id
        ]
        staging_id = _int(raw.get("staging_solar_system_id"))
        staging = system_name_by_id.get(staging_id, "").upper()
        if not systems and not staging:
            continue
        rows.append({
            "constellation_id": _int(raw.get("constellation_id")),
            "faction_id": _int(raw.get("faction_id")),
            "has_boss": bool(raw.get("has_boss", False)),
            "systems": systems,
            "system_ids": system_ids,
            "influence": max(0.0, min(1.0, _float(raw.get("influence")))),
            "staging_system": staging,
            "staging_system_id": staging_id,
            "state": str(raw.get("state", "") or "").strip(),
            "type": str(raw.get("type", "Incursion") or "Incursion").strip(),
        })
    return rows


class _HtmlTableRows(HTMLParser):
    """Tiny dependency-free table reader for the EVE-Scout Rescue tracker."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[list[str]] = []
        self._row: list[str] | None = None
        self._cell: list[str] | None = None

    def handle_starttag(self, tag: str, attrs) -> None:  # type: ignore[no-untyped-def]
        del attrs
        if tag.casefold() == "tr":
            self._row = []
        elif tag.casefold() in {"td", "th"} and self._row is not None:
            self._cell = []

    def handle_data(self, data: str) -> None:
        if self._cell is not None:
            self._cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        normalized = tag.casefold()
        if normalized in {"td", "th"} and self._row is not None and self._cell is not None:
            self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif normalized == "tr" and self._row is not None:
            if self._row:
                self.rows.append(self._row)
            self._row = None
            self._cell = None


def normalize_storm_track_html(text: str) -> list[dict[str, object]]:
    """Parse the community EVE-Scout Rescue Storm Track HTML table.

    The public tracker has no official JSON API, so PEARL deliberately depends
    only on semantic columns and tolerates unrelated tables/markup changes.
    """
    parser = _HtmlTableRows()
    try:
        parser.feed(str(text or ""))
    except Exception:  # noqa: BLE001
        return []
    result: list[dict[str, object]] = []
    allowed = {"electric": "Electric", "gamma": "Gamma", "exotic": "Exotic", "plasma": "Plasma"}
    for values in parser.rows:
        if len(values) < 7:
            continue
        region, system, name, storm_type, last_report, hours, reporter = values[:7]
        canonical_type = allowed.get(storm_type.strip().casefold(), "")
        normalized_system = system.strip().upper()
        if not canonical_type or not normalized_system or normalized_system.casefold() == "system":
            continue
        try:
            hours_value = max(0, int(float(hours.strip())))
        except (TypeError, ValueError):
            hours_value = 0
        result.append({
            "region": region.strip(),
            "system": normalized_system,
            "name": name.strip(),
            "type": canonical_type,
            "last_report": last_report.strip(),
            "hours_in_system": hours_value,
            "reported_by": reporter.strip(),
        })
    return result


=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
@dataclass
class LiveMapSnapshot:
    metrics: dict[str, dict[str, dict[str, object]]]
    fetched_at: float
<<<<<<< HEAD
    # None means the optional upstream could not be refreshed; callers should
    # retain their last good cache. An empty list means a successful refresh
    # confirmed there are currently no matching environmental events.
    incursions: list[dict[str, object]] | None = None
    storms: list[dict[str, object]] | None = None
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


class LiveMapDataClient:
    """Public ESI and EVE-Scout reader used by PEARL's map overlays."""

    def __init__(self, user_agent: str = USER_AGENT) -> None:
        self.headers = {
            "User-Agent": user_agent,
            "X-Compatibility-Date": ESI_COMPATIBILITY_DATE,
        }

    def _get_esi(self, path: str) -> object:
        response = requests.get(
            f"{ESI_BASE_URL}{path}",
            params={"datasource": "tranquility"},
            headers=self.headers,
            timeout=(12, 30),
        )
        response.raise_for_status()
        return response.json()

    def _resolve_names(self, ids: Iterable[int]) -> dict[int, str]:
        values = sorted({int(value) for value in ids if int(value) > 0})
        if not values:
            return {}
        names: dict[int, str] = {}
        for offset in range(0, len(values), 1000):
            response = requests.post(
                f"{ESI_BASE_URL}/universe/names/",
                params={"datasource": "tranquility"},
                headers=self.headers,
                json=values[offset : offset + 1000],
                timeout=(12, 30),
            )
            response.raise_for_status()
            payload = response.json()
            if isinstance(payload, list):
                for item in payload:
                    if isinstance(item, dict):
                        identifier = _int(item.get("id"))
                        name = str(item.get("name", "") or "").strip()
                        if identifier and name:
                            names[identifier] = name
        return names

    def fetch_metrics(self, system_name_by_id: dict[int, str]) -> LiveMapSnapshot:
        # Every public layer is optional. A temporary failure in one source must
        # not hide the other layers or turn a background refresh into a user-
        # visible error. This also keeps the map useful during ESI maintenance.
        kills_payload: object = []
        jumps_payload: object = []
        try:
            kills_payload = self._get_esi("/universe/system_kills/")
        except requests.RequestException:
            LOGGER.exception("Unable to refresh system kill statistics")
        try:
            jumps_payload = self._get_esi("/universe/system_jumps/")
        except requests.RequestException:
            LOGGER.exception("Unable to refresh system jump statistics")
        kills = normalize_system_kills(kills_payload, system_name_by_id)
        jumps = normalize_system_jumps(jumps_payload, system_name_by_id)

        # Sovereignty is intentionally assembled from all public routes instead
        # of treating one route as an exclusive fallback. /systems provides the
        # detailed indexes, /map is a robust owner fallback, and /structures
        # exposes vulnerability_occupancy_level (the aggregate ADM).
        detailed_payload: object = []
        map_payload: object = []
        structures_payload: object = []
        try:
            detailed_payload = self._get_esi("/sovereignty/systems/")
        except requests.RequestException:
            LOGGER.warning("Detailed sovereignty systems endpoint unavailable", exc_info=True)
        sovereignty, owner_ids = normalize_sovereignty(detailed_payload, system_name_by_id)
        # The 2026 Sovereignty Systems route supersedes the old map/structures
        # routes. Only query those legacy endpoints when the modern response is
        # unavailable/empty, avoiding repeated 404 noise on current compatibility dates.
        if not sovereignty:
            try:
                map_payload = self._get_esi("/sovereignty/map/")
            except requests.RequestException:
                LOGGER.warning("Legacy sovereignty map endpoint unavailable", exc_info=True)
            try:
                structures_payload = self._get_esi("/sovereignty/structures/")
            except requests.RequestException:
                LOGGER.warning("Legacy sovereignty structures endpoint unavailable", exc_info=True)

        map_sovereignty, map_owner_ids = normalize_sovereignty(map_payload, system_name_by_id)
        owner_ids.update(map_owner_ids)
        for system, fallback in map_sovereignty.items():
            current = sovereignty.setdefault(system, {"owner_id": 0, "adm": 0.0, "indexes": {}})
            if _int(current.get("owner_id")) <= 0:
                current["owner_id"] = _int(fallback.get("owner_id"))

        structure_adm = normalize_sovereignty_structures(structures_payload, system_name_by_id)
        for system, adm_value in structure_adm.items():
            current = sovereignty.setdefault(system, {"owner_id": 0, "adm": 0.0, "indexes": {}})
            current["adm"] = adm_value

        for entry in sovereignty.values():
            if _float(entry.get("adm")) <= 0 and isinstance(entry.get("indexes"), dict):
                fallback_adm = _adm_from_index_levels(dict(entry.get("indexes", {})))
                if fallback_adm > 0:
                    entry["adm"] = fallback_adm

        try:
            owner_names = self._resolve_names(owner_ids)
        except requests.RequestException:
            owner_names = {}
        for entry in sovereignty.values():
            owner_id = _int(entry.get("owner_id"))
            entry["owner_name"] = owner_names.get(owner_id, str(owner_id) if owner_id else "")

        skyhook_payload: object = []
        try:
            skyhook_payload = self._get_esi("/skyhooks/raidable/")
        except requests.RequestException:
            LOGGER.exception("Unable to refresh raidable Skyhooks overlay")
        skyhooks = normalize_skyhooks(skyhook_payload, system_name_by_id)

        metrics: dict[str, dict[str, dict[str, object]]] = {key: {} for key in (*METRIC_KEYS, "sovereignty")}
        names = set(kills) | set(jumps) | set(sovereignty) | set(skyhooks)
        for name in names:
            kill_row = kills.get(name, {})
            for key in ("npc_kills", "ship_kills", "pod_kills"):
                value = max(0, _int(kill_row.get(key)))
                if value > 0:
                    metrics[key][name] = {"value": float(value), "count": value}
            jump_count = max(0, _int(jumps.get(name, 0)))
            if jump_count > 0:
                metrics["ship_jumps"][name] = {"value": float(jump_count), "count": jump_count}
            sov = sovereignty.get(name)
            if sov:
                if _int(sov.get("owner_id")) > 0:
                    metrics["sovereignty"][name] = {
                        "value": 1.0,
                        "owner_id": _int(sov.get("owner_id")),
                        "owner_name": str(sov.get("owner_name", "") or ""),
                    }
                adm = _float(sov.get("adm"))
                if adm > 0:
                    metrics["adm"][name] = {
                        "value": adm,
                        "adm": adm,
                        "indexes": dict(sov.get("indexes", {})) if isinstance(sov.get("indexes"), dict) else {},
                        "owner_name": str(sov.get("owner_name", "") or ""),
                        "owner_id": _int(sov.get("owner_id")),
                    }
            hooks = skyhooks.get(name, [])
            if hooks:
                metrics["skyhooks"][name] = {
                    "value": float(len(hooks)),
                    "count": len(hooks),
                    "skyhooks": hooks,
                }
<<<<<<< HEAD
        incursions: list[dict[str, object]] | None = None
        try:
            incursions = normalize_incursions(
                self._get_esi("/incursions/"), system_name_by_id
            )
            lookup_ids = {
                _int(row.get("faction_id"))
                for row in incursions
                if _int(row.get("faction_id")) > 0
            } | {
                _int(row.get("constellation_id"))
                for row in incursions
                if _int(row.get("constellation_id")) > 0
            }
            incursion_names = self._resolve_names(lookup_ids) if lookup_ids else {}
            for row in incursions:
                faction_id = _int(row.get("faction_id"))
                constellation_id = _int(row.get("constellation_id"))
                row["faction_name"] = incursion_names.get(faction_id, str(faction_id) if faction_id else "")
                row["constellation_name"] = incursion_names.get(
                    constellation_id, str(constellation_id) if constellation_id else ""
                )
        except (requests.RequestException, ValueError):
            LOGGER.warning("Unable to refresh Incursion overlay", exc_info=True)

        storms: list[dict[str, object]] | None = None
        try:
            response = requests.get(
                EVE_SCOUT_STORM_TRACK_URL,
                headers={"User-Agent": self.headers["User-Agent"]},
                timeout=(12, 30),
            )
            response.raise_for_status()
            storms = normalize_storm_track_html(response.text)
        except requests.RequestException:
            LOGGER.warning("Unable to refresh Metaliminal Storm tracker", exc_info=True)

        return LiveMapSnapshot(
            metrics=metrics,
            fetched_at=time.time(),
            incursions=incursions,
            storms=storms,
        )
=======
        return LiveMapSnapshot(metrics=metrics, fetched_at=time.time())
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

    def fetch_wormholes(self, known_systems: Iterable[str]) -> list[dict[str, object]]:
        known = tuple(known_systems)
        all_connections: list[dict[str, object]] = []
        seen: set[str] = set()

        def add_payload(payload: object, hub: str) -> int:
            added = 0
            for item in normalize_eve_scout_connections(payload, known, assumed_hub=hub):
                key = str(item.get("key", "") or "")
                if key and key not in seen:
                    seen.add(key)
                    all_connections.append(item)
                    added += 1
            return added

        # EVE-Scout's public v2 API has evolved while retaining the same public
        # service. Query the documented signatures resource first and tolerate
        # alternate query parameter names. If a deployment rejects filtering,
        # try the unfiltered signatures/routes resource and let the schema-
        # tolerant normalizer identify the hub and K-space endpoint by name.
        for hub in ("Thera", "Turnur"):
            errors: list[BaseException] = []
            found = False
            attempts = (
                ("/v2/public/signatures", {"system_name": hub}),
                ("/v2/public/signatures", {"system": hub}),
                ("/v2/public/routes", {"system_name": hub}),
                ("/v2/public/routes", {"system": hub}),
            )
            for path, params in attempts:
                try:
                    response = requests.get(
                        f"{EVE_SCOUT_BASE_URL}{path}",
                        params=params,
                        headers={"User-Agent": self.headers["User-Agent"]},
                        timeout=(12, 30),
                    )
                    response.raise_for_status()
                    payload = response.json()
                    if add_payload(payload, hub) > 0:
                        found = True
                        break
                except (requests.RequestException, ValueError) as exc:
                    errors.append(exc)
            if found:
                continue

            # Last-resort unfiltered requests. Do this only after the hub-
            # filtered variants failed or returned no recognizable connection.
            for path in ("/v2/public/signatures", "/v2/public/routes"):
                try:
                    response = requests.get(
                        f"{EVE_SCOUT_BASE_URL}{path}",
                        headers={"User-Agent": self.headers["User-Agent"]},
                        timeout=(12, 30),
                    )
                    response.raise_for_status()
                    if add_payload(response.json(), "") > 0:
                        found = True
                        break
                except (requests.RequestException, ValueError) as exc:
                    errors.append(exc)
            if not found and errors:
                LOGGER.warning("EVE-Scout %s refresh failed: %s", hub, errors[-1])
        return all_connections
