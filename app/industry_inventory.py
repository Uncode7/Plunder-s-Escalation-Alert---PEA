from __future__ import annotations

from collections import defaultdict
from typing import Iterable


def _quantity(asset: dict[str, object]) -> int:
    try:
        value = int(asset.get("quantity", 0) or 0)
    except (TypeError, ValueError):
        value = 0
    if value > 0:
        return value
    return 1 if bool(asset.get("is_singleton", False)) else 0


def asset_root_location(
    asset: dict[str, object],
    assets_by_item_id: dict[int, dict[str, object]],
) -> tuple[int, str]:
    """Return the station/system/structure containing an asset.

    ESI reports items inside ships/containers with ``location_type=item``.
    Walking those parent item IDs lets Industrial Works count stock in the
    location selected by the user instead of treating every container as a
    separate inventory location.
    """
    current = asset
    visited: set[int] = set()
    for _depth in range(32):
        try:
            location_id = int(current.get("location_id", 0) or 0)
        except (TypeError, ValueError):
            location_id = 0
        location_type = str(current.get("location_type", "") or "").strip().casefold()
        if location_type != "item" or location_id <= 0:
            return location_id, location_type or "other"
        if location_id in visited:
            return location_id, "item"
        visited.add(location_id)
        parent = assets_by_item_id.get(location_id)
        if parent is None:
            return location_id, "item"
        current = parent
    return location_id, location_type or "item"


def build_location_quantities(
    assets: Iterable[dict[str, object]],
) -> tuple[dict[int, dict[int, int]], dict[int, str]]:
    """Aggregate character assets by their real top-level ESI location."""
    values = [dict(item) for item in assets if isinstance(item, dict)]
    by_item_id: dict[int, dict[str, object]] = {}
    for asset in values:
        try:
            item_id = int(asset.get("item_id", 0) or 0)
        except (TypeError, ValueError):
            continue
        if item_id > 0:
            by_item_id[item_id] = asset

    quantities: dict[int, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    location_types: dict[int, str] = {}
    for asset in values:
        try:
            type_id = int(asset.get("type_id", 0) or 0)
        except (TypeError, ValueError):
            continue
        amount = _quantity(asset)
        if type_id <= 0 or amount <= 0:
            continue
        location_id, location_type = asset_root_location(asset, by_item_id)
        if location_id <= 0:
            continue
        quantities[location_id][type_id] += amount
        location_types.setdefault(location_id, location_type)

    return (
        {location_id: dict(items) for location_id, items in quantities.items()},
        dict(location_types),
    )


def aggregate_all_locations(values: dict[int, dict[int, int]]) -> dict[int, int]:
    result: dict[int, int] = defaultdict(int)
    for items in values.values():
        for type_id, quantity in items.items():
            result[int(type_id)] += int(quantity)
    return dict(result)
