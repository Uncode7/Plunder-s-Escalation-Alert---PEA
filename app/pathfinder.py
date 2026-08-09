from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import urlsplit

DEFAULT_PATHFINDER_URL = "https://pathfinder.eve-linknet.com"
_WORMHOLE_NAME = re.compile(r"^J\d{6}$", re.IGNORECASE)
_SPECIAL_WORMHOLE_SYSTEMS = {
    "THERA",
    "BARBICAN",
    "CONFLUX",
    "REDOUBT",
    "SENTINEL",
    "VIDETTE",
}




def is_pathfinder_map_url(current_url: object, configured_url: object) -> bool:
    """Return True only for an HTTPS /map page on the configured Pathfinder origin.

    Login/SSO/callback pages deliberately return False so the PEARL integration
    bridge never inspects their DOM or query parameters.
    """
    current_text = str(current_url or "").strip()
    configured_text = str(configured_url or "").strip()
    try:
        current = urlsplit(current_text)
        configured = urlsplit(configured_text)
    except ValueError:
        return False
    if current.scheme.casefold() != "https":
        return False
    if not current.hostname or not configured.hostname:
        return False
    if current.hostname.casefold() != configured.hostname.casefold():
        return False
    if current.port != configured.port:
        return False
    path = current.path or "/"
    return path == "/map" or path.startswith("/map/")

def is_wormhole_system(name: object) -> bool:
    value = str(name or "").strip().upper()
    return bool(_WORMHOLE_NAME.fullmatch(value) or value in _SPECIAL_WORMHOLE_SYSTEMS)


def decode_browser_snapshot(value: object) -> dict[str, Any]:
    """Decode the compact JSON payload returned by the embedded Pathfinder page."""
    if isinstance(value, dict):
        return dict(value)
    if not isinstance(value, str) or not value.strip():
        return {}
    try:
        payload = json.loads(value)
    except (json.JSONDecodeError, TypeError, ValueError):
        return {}
    return dict(payload) if isinstance(payload, dict) else {}


def normalize_pathfinder_connections(snapshot: object) -> list[dict[str, object]]:
    """Return stable, serializable wormhole edges from Pathfinder's in-page cache.

    Pathfinder's browser keeps map data as ``[{config, data:{systems, connections}}]``.
    Connection ``source``/``target`` values reference the map-system row IDs, not CCP
    solar-system IDs, so system rows are resolved first and then normalized by name.
    """
    payload = decode_browser_snapshot(snapshot)
    raw_maps = payload.get("maps", [])
    if not isinstance(raw_maps, list):
        return []

    normalized: list[dict[str, object]] = []
    seen: set[tuple[object, ...]] = set()
    for raw_map in raw_maps:
        if not isinstance(raw_map, dict):
            continue
        config = raw_map.get("config", {})
        data = raw_map.get("data", {})
        if not isinstance(config, dict) or not isinstance(data, dict):
            continue
        map_id = int(config.get("id", 0) or 0)
        map_name = str(config.get("name", "") or "").strip()
        raw_systems = data.get("systems", [])
        raw_connections = data.get("connections", [])
        if not isinstance(raw_systems, list) or not isinstance(raw_connections, list):
            continue

        systems: dict[int, dict[str, object]] = {}
        for row in raw_systems:
            if not isinstance(row, dict):
                continue
            try:
                row_id = int(row.get("id", 0) or 0)
            except (TypeError, ValueError):
                continue
            name = str(row.get("name", "") or "").strip().upper()
            if not row_id or not name:
                continue
            region = row.get("region", {})
            region_name = str(region.get("name", "") or "").strip() if isinstance(region, dict) else ""
            systems[row_id] = {
                "id": row_id,
                "system_id": int(row.get("systemId", 0) or 0),
                "name": name,
                "region": region_name,
                "alias": str(row.get("alias", "") or "").strip(),
            }

        for connection in raw_connections:
            if not isinstance(connection, dict):
                continue
            scope = str(connection.get("scope", "") or "").strip().casefold()
            # Pathfinder also stores stargate/jumpbridge edges. Only WH edges belong
            # in PEARL's Pathfinder overlay.
            if scope and scope != "wh":
                continue
            try:
                source_id = int(connection.get("source", 0) or 0)
                target_id = int(connection.get("target", 0) or 0)
            except (TypeError, ValueError):
                continue
            source = systems.get(source_id)
            target = systems.get(target_id)
            if source is None or target is None:
                continue
            source_name = str(source["name"])
            target_name = str(target["name"])
            try:
                connection_id = int(connection.get("id", 0) or 0)
            except (TypeError, ValueError):
                connection_id = 0
            raw_types = connection.get("type", [])
            types = sorted({str(item) for item in raw_types if str(item)}) if isinstance(raw_types, list) else []
            key = (map_id, connection_id, source_name, target_name)
            if key in seen:
                continue
            seen.add(key)
            normalized.append({
                "map_id": map_id,
                "map_name": map_name,
                "connection_id": connection_id,
                "scope": "wh",
                "types": types,
                "updated": int(connection.get("updated", 0) or 0),
                "eol_updated": int(connection.get("eolUpdated", 0) or 0),
                "source": source_name,
                "source_system_id": int(source.get("system_id", 0) or 0),
                "source_region": str(source.get("region", "") or ""),
                "source_alias": str(source.get("alias", "") or ""),
                "target": target_name,
                "target_system_id": int(target.get("system_id", 0) or 0),
                "target_region": str(target.get("region", "") or ""),
                "target_alias": str(target.get("alias", "") or ""),
            })

    normalized.sort(key=lambda row: (
        str(row.get("map_name", "")).casefold(),
        str(row.get("source", "")),
        str(row.get("target", "")),
        int(row.get("connection_id", 0) or 0),
    ))
    return normalized


def endpoint_rows_for_system(
    system: str,
    connections: list[dict[str, object]] | None,
) -> list[dict[str, object]]:
    name = str(system or "").strip().upper()
    rows: list[dict[str, object]] = []
    if not name:
        return rows
    for connection in connections or []:
        if not isinstance(connection, dict):
            continue
        source = str(connection.get("source", "") or "").strip().upper()
        target = str(connection.get("target", "") or "").strip().upper()
        if name == source:
            destination = target
        elif name == target:
            destination = source
        else:
            continue
        row = dict(connection)
        row["system"] = name
        row["destination"] = destination
        rows.append(row)
    return rows
