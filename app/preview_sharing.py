from __future__ import annotations

"""Pure helpers for reusable Preview hotkeys, crops and layouts.

This module deliberately has no Qt imports.  It keeps Preview sharing rules
unit-testable on Linux while the live DWM rendering remains Windows-only.
"""

from copy import deepcopy
from typing import Iterable, Mapping


CROP_KEYS = ("crop", "zoom", "preserve_aspect", "scale_mode")


def _copy_mapping(value: object) -> dict[str, object]:
    if not isinstance(value, Mapping):
        return {}
    return deepcopy(dict(value))


def shared_hotkey_targets(
    profiles: Mapping[str, Mapping[str, object]],
    online_keys: Iterable[str],
    hotkey: str,
) -> list[str]:
    """Return every online profile assigned to the same direct/shared hotkey.

    Duplicate direct hotkeys are intentional.  Offline profiles are ignored so
    a saved shortcut cannot swallow a key while none of its clients are open.
    """

    wanted = str(hotkey or "").strip().casefold()
    if not wanted:
        return []
    result: list[str] = []
    for key in online_keys:
        profile = profiles.get(str(key), {})
        if str(profile.get("hotkey", "") or "").strip().casefold() == wanted:
            result.append(str(key))
    return result


def build_crop_favorite(
    profiles: Mapping[str, Mapping[str, object]],
    keys: Iterable[str],
) -> dict[str, object]:
    """Build a crop set that is reusable by name *and* by slot.

    Exact character matches preserve personalized crops.  The ordered ``slots``
    let the same multi-character set be applied to a completely different group,
    while ``template`` makes a single crop universal for any selected preview.
    """

    saved: dict[str, dict[str, object]] = {}
    slots: list[dict[str, object]] = []
    for raw_key in keys:
        key = str(raw_key)
        profile = profiles.get(key, {})
        values: dict[str, object] = {}
        for field in CROP_KEYS:
            if field == "crop":
                values[field] = _copy_mapping(profile.get(field, {}))
            elif field == "zoom":
                values[field] = float(profile.get(field, 1.0) or 1.0)
            elif field == "preserve_aspect":
                values[field] = bool(profile.get(field, False))
            else:
                values[field] = str(profile.get(field, "stretch") or "stretch")
        saved[key] = deepcopy(values)
        slots.append(deepcopy(values))
    template = deepcopy(slots[0]) if slots else {}
    return {
        "schema": 2,
        "profiles": saved,
        "slots": slots,
        "template": template,
    }


def crop_values_for_targets(
    favorite: Mapping[str, object],
    targets: Iterable[str],
) -> dict[str, dict[str, object]]:
    """Resolve a saved crop set for any target group.

    Preference order per target: exact source match, corresponding saved slot,
    then the universal template.  Legacy one-source and multi-source favorites
    are supported even when ``slots``/``template`` do not exist yet.
    """

    target_keys = [str(key) for key in targets]
    profiles_raw = favorite.get("profiles", {})
    profiles = profiles_raw if isinstance(profiles_raw, Mapping) else {}
    slots_raw = favorite.get("slots", [])
    slots = [item for item in slots_raw if isinstance(item, Mapping)] if isinstance(slots_raw, list) else []
    if not slots:
        slots = [value for value in profiles.values() if isinstance(value, Mapping)]
    template_raw = favorite.get("template", {})
    template = template_raw if isinstance(template_raw, Mapping) else (slots[0] if slots else {})

    resolved: dict[str, dict[str, object]] = {}
    for index, key in enumerate(target_keys):
        exact = profiles.get(key)
        values: Mapping[str, object] | None = exact if isinstance(exact, Mapping) else None
        if values is None and index < len(slots):
            values = slots[index]
        if values is None and template:
            values = template
        if values is not None:
            resolved[key] = _copy_mapping(values)
    return resolved


def build_layout_template(
    profiles: Mapping[str, Mapping[str, object]],
    ordered_keys: Iterable[str],
    fields: Iterable[str],
    *,
    include_crops: bool,
    grid_enabled: bool,
    grid_size: int,
) -> dict[str, object]:
    """Save a named layout with exact profiles and reusable positional slots."""

    field_set = set(fields)
    if include_crops:
        field_set.add("crop")
    saved: dict[str, dict[str, object]] = {}
    slots: list[dict[str, object]] = []
    source_order: list[str] = []
    for raw_key in ordered_keys:
        key = str(raw_key)
        profile = profiles.get(key, {})
        values: dict[str, object] = {}
        for field in field_set:
            if field not in profile:
                continue
            values[field] = _copy_mapping(profile[field]) if field == "crop" else deepcopy(profile[field])
        saved[key] = deepcopy(values)
        slots.append(deepcopy(values))
        source_order.append(key)
    return {
        "schema": 2,
        "profiles": saved,
        "slots": slots,
        "source_order": source_order,
        "include_crops": bool(include_crops),
        "grid_enabled": bool(grid_enabled),
        "grid_size": int(grid_size),
    }


def layout_values_for_targets(
    layout: Mapping[str, object],
    target_keys: Iterable[str],
) -> dict[str, dict[str, object]]:
    """Map a layout onto the current online group without touching offline profiles."""

    targets = [str(key) for key in target_keys]
    profiles_raw = layout.get("profiles", {})
    profiles = profiles_raw if isinstance(profiles_raw, Mapping) else {}
    slots_raw = layout.get("slots", [])
    slots = [item for item in slots_raw if isinstance(item, Mapping)] if isinstance(slots_raw, list) else []
    if not slots:
        slots = [value for value in profiles.values() if isinstance(value, Mapping)]

    resolved: dict[str, dict[str, object]] = {}
    for index, key in enumerate(targets):
        exact = profiles.get(key)
        values: Mapping[str, object] | None = exact if isinstance(exact, Mapping) else None
        if values is None and index < len(slots):
            values = slots[index]
        if values is not None:
            resolved[key] = _copy_mapping(values)
    return resolved
