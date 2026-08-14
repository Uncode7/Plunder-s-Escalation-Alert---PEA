from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable

TRANSFER_FORMAT = "PEA escalation transfer"
TRANSFER_VERSION = 1

PORTABLE_SETTING_KEYS = (
    "selected_regions",
    "extra_systems",
    "ignored_systems",
    "required_keywords",
    "faction_filters",
    "selected_faction",
    "allow_unknown_faction",
    "buyer_characters",
    "exact_system_match",
    "keyword_mode",
    "show_special_regions",
    "default_purchase_price_millions",
    "mail_sync_sender_character_id",
    "mail_sync_receiver_character_id",
    "navigation_origin",
    "navigation_manual_system",
    "navigation_jump_profile",
    "navigation_jdc_level",
    "navigation_jump_ship",
    "navigation_black_ops_ship",
    "navigation_jump_fuel_conservation_level",
    "navigation_jump_freighters_level",
    "navigation_conduit_passengers",
    "navigation_use_conduit",
    "route_gate_use_ansiblex",
    "route_jump_hybrid_use_ansiblex",
    "route_jump_hybrid_max_normal_gates",
    "route_navigation_use_ansiblex",
    "route_navigation_max_normal_gates",
    "navigation_isotope_prices",
    "navigation_fuel_consumption_overrides",
    "escalation_jump_profile",
    "escalation_jump_ship",
    "escalation_jdc_level",
    "escalation_jump_fuel_conservation_level",
    "escalation_use_conduit",
    "escalation_origin_character_id",
    "escalation_destination_character_id",
    "escalation_gate_use_ansiblex",
    "escalation_jump_hybrid_use_ansiblex",
    "escalation_jump_hybrid_max_normal_gates",
    "escalation_navigation_use_ansiblex",
    "escalation_navigation_max_normal_gates",
)


def _parse_datetime(value: object) -> datetime | None:
    text = str(value or "").strip()
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None


def _local_naive(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value
    return value.astimezone().replace(tzinfo=None)


def _remaining_seconds(entry: dict[str, object], now_local: datetime) -> int | None:
    if str(entry.get("status", "purchased")) == "completed":
        frozen = entry.get("timer_frozen_seconds")
        if frozen is not None:
            try:
                return max(0, int(frozen))
            except (TypeError, ValueError):
                return None
    expiration = _parse_datetime(entry.get("expires_at"))
    if expiration is None:
        return None
    local_expiration = _local_naive(expiration)
    return int((local_expiration - now_local).total_seconds())


def build_transfer_payload(
    entries: Iterable[dict[str, object]],
    settings: dict[str, object],
    app_version: str,
    now_utc: datetime | None = None,
    now_local: datetime | None = None,
) -> dict[str, object]:
    exported_utc = now_utc or datetime.now(timezone.utc)
    local_time = now_local or datetime.now()
    exported_entries: list[dict[str, object]] = []
    for raw_entry in entries:
        entry = deepcopy(raw_entry)
        entry["_transfer_remaining_seconds"] = _remaining_seconds(entry, local_time)
        exported_entries.append(entry)
    portable_settings = {
        key: deepcopy(settings[key])
        for key in PORTABLE_SETTING_KEYS
        if key in settings
    }
    return {
        "format": TRANSFER_FORMAT,
        "transfer_version": TRANSFER_VERSION,
        "app_version": app_version,
        "exported_at_utc": exported_utc.astimezone(timezone.utc).isoformat(),
        "escalations": exported_entries,
        "portable_settings": portable_settings,
    }


def import_transfer_payload(
    payload: object,
    existing_entries: Iterable[dict[str, object]],
    now_utc: datetime | None = None,
    now_local: datetime | None = None,
) -> tuple[list[dict[str, object]], dict[str, object], dict[str, int]]:
    if not isinstance(payload, dict) or payload.get("format") != TRANSFER_FORMAT:
        raise ValueError("The selected file is not a valid PEA transfer file.")
    raw_entries = payload.get("escalations")
    if not isinstance(raw_entries, list):
        raise ValueError("The PEA transfer file does not contain an escalation list.")

    imported_utc = now_utc or datetime.now(timezone.utc)
    local_time = now_local or datetime.now()
    exported_at = _parse_datetime(payload.get("exported_at_utc"))
    export_time_valid = exported_at is not None
    if exported_at is not None:
        if exported_at.tzinfo is None:
            exported_at = exported_at.replace(tzinfo=timezone.utc)
        elapsed = max(
            0,
            int(
                (
                    imported_utc
                    - exported_at.astimezone(timezone.utc)
                ).total_seconds()
            ),
        )
    else:
        elapsed = 0

    merged: dict[str, dict[str, object]] = {}
    order: list[str] = []
    for raw_entry in existing_entries:
        if not isinstance(raw_entry, dict):
            continue
        entry = deepcopy(raw_entry)
        entry_id = str(entry.get("id", "")).strip()
        if not entry_id:
            continue
        merged[entry_id] = entry
        order.append(entry_id)

    stats = {"imported": 0, "expired": 0, "undefined": 0, "replaced": 0}
    for index, raw_entry in enumerate(raw_entries):
        if not isinstance(raw_entry, dict):
            continue
        entry = deepcopy(raw_entry)
        entry_id = str(entry.get("id", "")).strip() or f"imported-{index}-{int(imported_utc.timestamp())}"
        entry["id"] = entry_id
        remaining_value = entry.pop("_transfer_remaining_seconds", None)
        remaining: int | None
        try:
            remaining = int(remaining_value) if remaining_value is not None else None
        except (TypeError, ValueError):
            remaining = None

        if str(entry.get("status", "purchased")) == "completed":
            if remaining is not None:
                entry["timer_frozen_seconds"] = max(0, remaining)
        elif remaining is None or not export_time_valid:
            entry["expires_at"] = ""
            entry["duration_hours"] = None
            entry["timer_basis"] = ""
            entry["remaining_seconds_at_acquisition"] = None
            stats["undefined"] += 1
        else:
            adjusted = remaining - elapsed
            if adjusted <= 0:
                entry["expires_at"] = (local_time - timedelta(seconds=1)).isoformat(timespec="seconds")
                entry["remaining_seconds_at_acquisition"] = 0
                stats["expired"] += 1
            else:
                entry["expires_at"] = (local_time + timedelta(seconds=adjusted)).isoformat(timespec="seconds")
                entry["remaining_seconds_at_acquisition"] = adjusted
            entry["timer_basis"] = "transfer_remaining_time"

        entry["transfer_exported_at_utc"] = str(payload.get("exported_at_utc", "") or "")
        entry["transfer_imported_at"] = local_time.isoformat(timespec="seconds")
        if entry_id in merged:
            stats["replaced"] += 1
        else:
            order.append(entry_id)
        merged[entry_id] = entry
        stats["imported"] += 1

    raw_settings = payload.get("portable_settings", {})
    if not isinstance(raw_settings, dict):
        raw_settings = {}
    portable_settings = {
        key: deepcopy(value)
        for key, value in raw_settings.items()
        if key in PORTABLE_SETTING_KEYS
    }
    return [merged[entry_id] for entry_id in order], portable_settings, stats
