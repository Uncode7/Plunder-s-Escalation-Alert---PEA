from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

from .app_paths import config_path, legacy_config_path
from .esi_settings import DEFAULT_ESI_CLIENT_ID, DEFAULT_REDIRECT_URI
from .fuel import DEFAULT_ISOTOPE_PRICES
from .teamwork_receipts import EVE_MAIL_COLORS, safe_eve_color

DEFAULT_FACTION_FILTERS: dict[str, dict[str, Any]] = {
    "angel": {
        "enabled": True,
        "aliases": [
            "angel", "acns", "angel cartel naval shipyard",
            "angel 10/10", "angel 10-10", "angel 1010",
        ],
    },
    "blood_raiders": {
        "enabled": True,
        "aliases": [
            "blood raider", "blood raiders", "bloodraider", "brns",
            "blood raider naval shipyard", "blood 10/10", "blood 10-10",
        ],
    },
    "guristas": {
        "enabled": True,
        "aliases": [
            "guristas", "gurista", "the maze", "maze",
            "guristas 10/10", "guristas 10-10",
        ],
    },
    "sansha": {
        "enabled": True,
        "aliases": [
            "sansha", "sanshas", "centus assembly",
            "centus assembly t.p. co.", "sansha 10/10", "sansha 10-10",
        ],
    },
    "serpentis": {
        "enabled": True,
        "aliases": [
            "serpentis", "serp", "serpentis fleet shipyard",
            "serpentis 10/10", "serpentis 10-10",
        ],
    },
}

DEFAULT_CONFIG: dict[str, Any] = {
    "language": "",
    "selected_channel": "",  # legacy v0.1 compatibility
    "sound_path": "",  # legacy v0.1 compatibility
    "channel_profiles": {},
    "selected_regions": [],
    "extra_systems": [],
    "ignored_systems": [],
    "required_keywords": ["10/10", "10-10", "10.10", "10 10", "1010"],
    "faction_filters": deepcopy(DEFAULT_FACTION_FILTERS),
    "selected_faction": "angel",
    "allow_unknown_faction": True,
    "buyer_characters": [],
    "exact_system_match": True,
    "keyword_mode": "any",
    "monitor_on_start": False,
    "minimize_to_tray": True,
    "start_with_windows": False,
    "check_updates_automatically": True,
    "build_python_warning_dismissed_recommendation": "",
    "update_last_check_at": 0.0,
    "update_latest_version": "",
    "update_latest_release_url": "",
    "update_latest_release_name": "",
    "update_latest_highlights": [],
    "update_dismissed_version": "",
    "chatlogs_path": "",
    "show_private_channels": False,
    "show_special_regions": False,
    "default_purchase_price_millions": 150.0,
    "manual_escalation_type": "10-10",
    "manual_escalation_value": "150mi",
    "manual_escalation_duration": "19hrs",
    "navigation_favorite_systems": [],
    "navigation_pending_fuel_expenses": [],
    "navigation_recorded_fuel_event_ids": [],
    "navigation_covered_fuel_segments": [],
    "additional_expenses_millions": 0.0,
    "additional_expense_events": [],
    "preview_settings": {},
    "preview_profiles": {},
    "preview_layouts": {},
    "preview_crop_favorites": {},
    "preview_custom_windows": [],
    "preview_profile_schema_version": 0,
    "preview_keep_pea_on_top": True,
    "map_settings": {},
    "map_live_metric": "",
    "map_live_metric_scale": 100,
    "map_live_metric_updated_at": 0.0,
    "wormhole_connections_cache": [],
    "wormhole_connections_updated_at": 0.0,
    "pathfinder_url": "https://pathfinder.eve-linknet.com",
    "pathfinder_integration_enabled": True,
    "pathfinder_auto_detached_map": True,
    "route_use_pathfinder_wormholes": False,
    "pathfinder_connections_cache": [],
    "pathfinder_snapshot_updated_at": 0.0,
    "industry_default_me": 10,
    "industry_me_overrides": {},
    "industry_target_quantity": 1,
    "industry_selected_market_group_id": 0,
    "industry_selected_product_type_id": 0,
    "industry_manufacturing_character_id": 0,
    "industry_inventory_location_id": 0,
    "industry_mining_storage_locations_asteroid": [],
    "industry_mining_storage_locations_moon": [],
    "industry_mining_storage_locations_ice": [],
    "industry_mining_storage_locations_gas": [],
    "industry_acquired_items": {},
    "wormhole_seen_keys": [],
    "wormhole_alert_enabled": True,
    "wormhole_alert_sound_preset": "siren",
    "wormhole_alert_custom_path": "",
    "wormhole_alert_volume": 100,  # legacy; Thera/Turnur now follows intel_alert_volume
    "map_follow_active_force_zoom": True,
    "show_full_escalation_route": False,
    "quick_route_auto_show_map": True,
    "prioritize_expiring_escalations": False,
    "map_intel_events": [],
    "intel_channel_patterns": ["int", "intel"],
    "intel_selected_channels": [],
    "intel_channels_initialized": False,
    "intel_triggers": [],
    "intel_clear_markers": ["clear", "clr"],
    "intel_ignore_markers": ["status"],
    "intel_always_triggers": [],
    "intel_danger_character_ids": [],
    "intel_characters_initialized": False,
    "intel_danger_jumps": 4,
    "intel_sound_preset": "siren",
    "intel_custom_sound_path": "",
    "market_default_sound_preset": "coin_insert",
    "market_coin_default_migrated": False,
    "market_alert_volume": 100,
    "intel_alert_volume": 100,
    "intel_alert_cooldown_seconds": 15,
    "market_alert_cooldown_seconds": 5,
    "intel_history": [],
    "intel_history_channel_filter": "",
    "intel_history_type_filter": "all",
    "my_escalations": [],
    "teamwork_members": [],
    "teamwork_escalations": [],
    "teamwork_minimum_loot_millions": 220.0,
    "teamwork_default_payer_member_id": "",
    "teamwork_receipt_auto_send": False,
    "teamwork_receipt_sender_character_id": 0,
    "teamwork_receipt_include_paid_members": True,
    "teamwork_receipt_extra_recipients": "",
    # Empty subject/footer means "use the localized built-in default". This
    # lets the automatic receipt follow the active PEARL language while still
    # allowing a user to type a custom override.
    "teamwork_receipt_subject": "",
    "teamwork_receipt_intro": "",
    "teamwork_receipt_footer": "",
    "teamwork_receipt_color_tax": EVE_MAIL_COLORS["red"],
    "teamwork_receipt_color_net": EVE_MAIL_COLORS["green"],
    "teamwork_receipt_color_total": EVE_MAIL_COLORS["yellow"],
    "escalation_alarm_enabled": True,
    "escalation_alarm_warning_minutes": 60,
    "escalation_alarm_urgent_minutes": 30,
    "escalation_alarm_warning_muted": False,
    "escalation_alarm_urgent_muted": False,
    "escalation_alarm_warning_sound": "quick_adventure",
    "escalation_alarm_urgent_sound": "twenty_minutes",
    "escalation_alarm_warning_custom_path": "",
    "escalation_alarm_urgent_custom_path": "",
    "escalation_alarm_notified": {},
    "fleet_spike_trigger_enabled": True,
    "fleet_spike_minimum": 60,
    "fleet_spike_sound": "stay_calm",
    "fleet_spike_custom_sound_path": "",
    "fleet_spike_cooldown_seconds": 300,
    "fleet_spike_region_mode": "current",
    "fleet_spike_manual_region": "",
    "esi_client_id": DEFAULT_ESI_CLIENT_ID,
    "esi_redirect_uri": DEFAULT_REDIRECT_URI,
    "esi_characters": [],
    "mail_sync_sender_character_id": None,
    "mail_sync_receiver_character_id": None,
    "mail_sync_target_character": "",
    "navigation_destination_character_id": None,
    "navigation_origin": "manual",
    "navigation_manual_system": "",
    "navigation_jdc_level": 5,
    "navigation_jump_profile": "gates",
    "navigation_jump_ship": "Redeemer",
    "navigation_black_ops_ship": "Redeemer",  # legacy migration key
    "navigation_jump_fuel_conservation_level": 5,
    "navigation_jump_freighters_level": 5,
    "navigation_conduit_passengers": 0,
    "navigation_use_conduit": False,
    "navigation_fuel_consumption_overrides": {},
    "escalation_jump_profile": "gates",
    "escalation_jump_ship": "Redeemer",
    "escalation_jdc_level": 5,
    "escalation_jump_fuel_conservation_level": 5,
    "escalation_use_conduit": False,
    "escalation_origin_character_id": None,
    "escalation_destination_character_id": None,
    # Independent route planning options.  The legacy navigation_* keys are
    # still read as migration fallbacks, but each planner now stores its own
    # Ansiblex and normal-gate budget.
    # Every optional travel helper starts disabled. The user may enable
    # Ansiblex, hybrid gate legs or Pharolux independently and the choice is
    # persisted for the next launch.
    "route_gate_use_ansiblex": False,
    "route_persist_on_close": False,
    "lite_mode": False,
    "escalation_gate_use_ansiblex": False,
    "route_jump_hybrid_use_ansiblex": False,
    "route_jump_hybrid_use_regional_gates": False,
    "route_jump_hybrid_max_normal_gates": 0,
    "route_use_pharolux": False,
    "escalation_jump_hybrid_use_ansiblex": False,
    "escalation_jump_hybrid_use_regional_gates": False,
    "escalation_jump_hybrid_max_normal_gates": 0,
    "escalation_use_pharolux": False,
    # Legacy aliases retained for migration and older portable exports.
    "route_navigation_use_ansiblex": False,
    "route_navigation_max_normal_gates": 0,
    "escalation_navigation_use_ansiblex": False,
    "escalation_navigation_max_normal_gates": 0,
    "navigation_isotope_prices": {
        str(type_id): price for type_id, price in DEFAULT_ISOTOPE_PRICES.items()
    },
    "detached_map_background_opacity": 82,
    "detached_map_always_on_top": False,
    "detached_map_handles_visible": True,
    "detached_map_geometry": "",
    "detached_timer_background_opacity": 0,
    "detached_timer_always_on_top": False,
    "detached_timer_handles_visible": True,
    "detached_timer_geometry": "",
    "hybrid_route_warning_enabled": True,
    "route_mode_tip_enabled": True,
    "route_mode_tip_seen": False,
    "pharolux_cache": {},
    "pharolux_global_cache": {"updated_at": 0.0, "structures": []},
    "pharolux_allowed_alliance_names": ["Brave Collective"],
    "pharolux_alliance_policy_v078": False,
    "ansiblex_cache_updated_at": 0.0,
    "structure_cache_refresh_seconds": 7200,
    # Maximum gate/Ansiblex distance from a Pharolux to each cyno waypoint.
    # Separate values let A→B and escalation planning be tuned independently.
    "route_pharolux_waypoint_distance": 2,
    "escalation_pharolux_waypoint_distance": 2,
    "pharolux_nearby_gate_limit": 2,  # legacy migration alias
    "killfeed_region": "",
    "killfeed_cache": {},
    "killfeed_seen_ids": {},
    "killfeed_reference_character_id": None,
    "killfeed_blue_character_ids": [],
    "killfeed_blue_corporation_ids": [],
    "killfeed_blue_alliance_ids": [],
    "killfeed_manual_blue_corporation_ids": [],
    "killfeed_manual_blue_alliance_ids": [],
    "killfeed_positive_standing_threshold": 0.01,
    "activity_timer_history": [],
    "activity_timer_filter": "all",
    "rule_summary_expanded": False,
    "esi_panel_expanded": False,
    "ui_splitter_sizes": {},
    "ui_responsive_scale": 1.0,
    "ui_measurement_summary": {},
    "ui_measurements_last_path": "",
    # Temporary visual-demo mode used while calibrating every tab and scrollbar.
    "ui_demo_placeholders": False,
    "activity_timer_splitter_sizes": [],
    "window_geometry": "",
}


class ConfigStore:
    def __init__(self, path: Path | None = None) -> None:
        self._uses_default_path = path is None
        self.path = path or config_path()
        self.data: dict[str, Any] = deepcopy(DEFAULT_CONFIG)
        self._last_saved_payload = ""
        self.load()

    def load(self) -> None:
        recovered_from_backup = False
        try:
            source_path = self.path
            # Normal PEARL reads its production profile directly. Only a missing
            # production config may fall back to the legacy PEA profile once.
            if self._uses_default_path and not source_path.exists() and legacy_config_path().exists():
                source_path = legacy_config_path()
            if source_path.exists():
                loaded = json.loads(source_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self.data.update(loaded)
                    if source_path != self.path:
                        self.path.parent.mkdir(parents=True, exist_ok=True)
                        self.save()
        except (OSError, json.JSONDecodeError):
            backup_path = self.path.with_suffix(".bak")
            try:
                loaded = json.loads(backup_path.read_text(encoding="utf-8"))
                self.data = deepcopy(DEFAULT_CONFIG)
                if isinstance(loaded, dict):
                    self.data.update(loaded)
                    recovered_from_backup = True
            except (OSError, json.JSONDecodeError):
                self.data = deepcopy(DEFAULT_CONFIG)
        self._migrate_legacy_channel()
        self._migrate_default_keywords()
        self._migrate_faction_filters()
        self._migrate_esi_settings()
        self._migrate_navigation_settings()
        self._migrate_pharolux_access_policy()
        self._migrate_intel_channel_patterns()
        self._migrate_sound_defaults()
        self._migrate_teamwork_receipt_settings()
        if recovered_from_backup:
            # Repair the primary file immediately. Otherwise every restart
            # would repeatedly parse the same corrupt JSON until some unrelated
            # setting happened to be changed.
            try:
                self.save()
            except OSError:
                # Recovery data remains in memory and the valid .bak is kept.
                pass

    def _migrate_legacy_channel(self) -> None:
        profiles = self.data.get("channel_profiles")
        if not isinstance(profiles, dict):
            profiles = {}

        legacy_channel = str(self.data.get("selected_channel", "") or "").strip()
        legacy_sound = str(self.data.get("sound_path", "") or "").strip()
        if legacy_channel and legacy_channel not in profiles:
            profiles[legacy_channel] = {
                "enabled": True,
                "sound_preset": "custom" if legacy_sound else "default",
                "custom_sound_path": legacy_sound,
            }
        self.data["channel_profiles"] = profiles

    def _migrate_default_keywords(self) -> None:
        keywords = self.data.get("required_keywords")
        legacy_defaults = (
            ["10/10"],
            ["10/10", "10-10"],
            ["10/10", "10-10", "10.10", "10 10"],
        )
        if not isinstance(keywords, list) or keywords in legacy_defaults:
            keywords = ["10/10", "10-10", "10.10", "10 10", "1010"]
        self.data["required_keywords"] = keywords

    def _migrate_faction_filters(self) -> None:
        loaded = self.data.get("faction_filters")
        if not isinstance(loaded, dict):
            loaded = {}
        migrated = deepcopy(DEFAULT_FACTION_FILTERS)
        for code, default_profile in migrated.items():
            profile = loaded.get(code)
            if not isinstance(profile, dict):
                continue
            profile["enabled"] = bool(profile.get("enabled", default_profile["enabled"]))
            aliases = profile.get("aliases")
            if isinstance(aliases, list):
                profile["aliases"] = [
                    str(alias).strip() for alias in aliases if str(alias).strip()
                ]
            else:
                profile["aliases"] = list(default_profile["aliases"])
            migrated[code] = profile
        self.data["faction_filters"] = migrated
        selected_faction = str(self.data.get("selected_faction", "angel") or "angel")
        if selected_faction not in migrated:
            selected_faction = "angel"
        self.data["selected_faction"] = selected_faction
        self.data["allow_unknown_faction"] = bool(
            self.data.get("allow_unknown_faction", True)
        )

    def _migrate_esi_settings(self) -> None:
        """Use the PEA registration automatically, including older configs."""
        self.data["esi_client_id"] = DEFAULT_ESI_CLIENT_ID
        self.data["esi_redirect_uri"] = DEFAULT_REDIRECT_URI


    def _migrate_pharolux_access_policy(self) -> None:
        """Invalidate old standing-wide Pharolux caches once for 0.7.8.

        Earlier builds treated any structure returned by ESI's accessible
        structure search as a usable Pharolux.  In practice positive standing
        alone does not grant beacon use.  0.7.8 limits the cache to the active
        character's own alliance plus explicitly trusted alliance names
        (BRAVE by default), so stale broader caches must not survive upgrade.
        """
        raw_names = self.data.get("pharolux_allowed_alliance_names", ["Brave Collective"])
        if not isinstance(raw_names, list):
            raw_names = ["Brave Collective"]
        names = [str(value).strip() for value in raw_names if str(value).strip()]
        if "Brave Collective" not in names:
            names.insert(0, "Brave Collective")
        self.data["pharolux_allowed_alliance_names"] = list(dict.fromkeys(names))
        if not bool(self.data.get("pharolux_alliance_policy_v078", False)):
            self.data["pharolux_cache"] = {}
            self.data["pharolux_global_cache"] = {"updated_at": 0.0, "structures": []}
            self.data["pharolux_alliance_policy_v078"] = True

    def _migrate_intel_channel_patterns(self) -> None:
        """Keep PEARL's first-run Intel filters without overwriting user edits."""
        raw = self.data.get("intel_channel_patterns", ["int", "intel"])
        if not isinstance(raw, list):
            self.data["intel_channel_patterns"] = ["int", "intel"]
            return
        # An empty list is intentional and means "show every channel". Only
        # sanitize invalid entries; never restore defaults over a saved choice.
        self.data["intel_channel_patterns"] = [
            str(value).strip() for value in raw if str(value).strip()
        ]

    def _migrate_sound_defaults(self) -> None:
        """Use Coin Insert for untouched market-channel sound profiles."""
        if bool(self.data.get("market_coin_default_migrated", False)):
            return
        profiles = self.data.get("channel_profiles", {})
        if isinstance(profiles, dict):
            for value in profiles.values():
                if not isinstance(value, dict):
                    continue
                preset = str(value.get("sound_preset", "default") or "default")
                custom = str(value.get("custom_sound_path", "") or "").strip()
                if preset == "default" and not custom:
                    value["sound_preset"] = "coin_insert"
        self.data["market_default_sound_preset"] = "coin_insert"
        self.data["market_coin_default_migrated"] = True

    def _migrate_teamwork_receipt_settings(self) -> None:
        """Normalize 0.8.5 receipt defaults to the EVE Mail-safe 0.8.6 contract."""
        legacy_footer = "Não responda este e-mail automático, dúvidas DM no Discord do Plunder."
        if str(self.data.get("teamwork_receipt_footer", "") or "").strip() == legacy_footer:
            self.data["teamwork_receipt_footer"] = ""
        if str(self.data.get("teamwork_receipt_subject", "") or "").strip() == "Recibo Leeroy 10-10":
            self.data["teamwork_receipt_subject"] = ""
        for key, fallback in (
            ("teamwork_receipt_color_tax", EVE_MAIL_COLORS["red"]),
            ("teamwork_receipt_color_net", EVE_MAIL_COLORS["green"]),
            ("teamwork_receipt_color_total", EVE_MAIL_COLORS["yellow"]),
        ):
            self.data[key] = safe_eve_color(self.data.get(key, fallback), fallback)

    def _migrate_navigation_settings(self) -> None:
        try:
            legacy_passengers = int(
                self.data.get("navigation_conduit_passengers", 0) or 0
            )
        except (TypeError, ValueError):
            legacy_passengers = 0
        if (
            not bool(self.data.get("navigation_use_conduit", False))
            and legacy_passengers > 0
        ):
            self.data["navigation_use_conduit"] = True
        loaded_prices = self.data.get("navigation_isotope_prices", {})
        if not isinstance(loaded_prices, dict):
            loaded_prices = {}
        prices: dict[str, float] = {}
        for type_id, default in DEFAULT_ISOTOPE_PRICES.items():
            try:
                value = float(loaded_prices.get(str(type_id), default))
            except (TypeError, ValueError):
                value = default
            prices[str(type_id)] = value if value >= 0 else default
        self.data["navigation_isotope_prices"] = prices
        # 0.4.5 separates ordinary gate routing from jump-hybrid routing. Old
        # versions shared one checkbox, which made enabling Ansiblex for a
        # stargate route unexpectedly enable hybrid jump shortcuts as well.
        self.data.setdefault("route_gate_use_ansiblex", False)
        self.data.setdefault("route_persist_on_close", False)
        self.data.setdefault("route_use_pathfinder_wormholes", False)
        self.data.setdefault("lite_mode", False)
        self.data.setdefault("escalation_gate_use_ansiblex", False)
        self.data.setdefault("route_jump_hybrid_use_ansiblex", False)
        self.data.setdefault("route_jump_hybrid_use_regional_gates", False)
        self.data.setdefault("route_jump_hybrid_max_normal_gates", 0)
        self.data.setdefault("escalation_jump_hybrid_use_ansiblex", False)
        self.data.setdefault("escalation_jump_hybrid_use_regional_gates", False)
        self.data.setdefault("escalation_jump_hybrid_max_normal_gates", 0)
        self.data.setdefault("hybrid_route_warning_enabled", True)
        self.data.setdefault("route_mode_tip_enabled", True)
        self.data.setdefault("route_mode_tip_seen", False)
        self.data.setdefault("route_use_pharolux", False)
        self.data.setdefault("escalation_use_pharolux", False)
        # 0.8.10 gives suggested escalation routes their own origin pilot.
        # Existing installs inherit the A -> B ESI origin exactly once so the
        # two planners immediately become independent after migration.
        if self.data.get("escalation_origin_character_id") in (None, ""):
            legacy_origin = str(self.data.get("navigation_origin", "") or "")
            if legacy_origin.startswith("character:"):
                try:
                    self.data["escalation_origin_character_id"] = int(
                        legacy_origin.split(":", 1)[1]
                    )
                except (TypeError, ValueError):
                    pass
        # 0.5.5 starts every optional travel helper disabled. Apply this once
        # to existing portable configs, then preserve all later user choices.
        if not bool(self.data.get("travel_helpers_default_off_v055", False)):
            for key in (
                "route_gate_use_ansiblex",
                "escalation_gate_use_ansiblex",
                "route_navigation_use_ansiblex",
                "escalation_navigation_use_ansiblex",
                "route_jump_hybrid_use_ansiblex",
                "escalation_jump_hybrid_use_ansiblex",
                "route_use_pharolux",
                "escalation_use_pharolux",
            ):
                self.data[key] = False
            self.data["travel_helpers_default_off_v055"] = True
        self.data.setdefault("ansiblex_cache_updated_at", 0.0)
        self.data.setdefault("structure_cache_refresh_seconds", 7200)
        self.data.setdefault("intel_alert_cooldown_seconds", 15)
        self.data.setdefault("market_alert_cooldown_seconds", 5)
        self.data.setdefault("fleet_spike_region_mode", "current")
        self.data.setdefault("fleet_spike_manual_region", "")
        self.data.setdefault("detached_map_geometry", "")
        self.data.setdefault("detached_map_background_opacity", 82)
        self.data.setdefault("detached_timer_background_opacity", 0)
        self.data.setdefault("detached_timer_always_on_top", False)
        self.data.setdefault("detached_timer_handles_visible", True)
        self.data.setdefault("detached_timer_geometry", "")
        # Calibration placeholders were temporary and are removed from 0.4.7 onward.
        self.data["ui_demo_placeholders"] = False
        self.data.setdefault("map_feeds_visible", True)
        self.data.setdefault("map_panels_visible", True)
        self.data.setdefault("map_follow_active_client", False)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.path.with_suffix(".tmp")
        backup_path = self.path.with_suffix(".bak")
        payload = json.dumps(self.data, ensure_ascii=False, indent=2)
        if payload == self._last_saved_payload and self.path.exists():
            return
        temp_path.write_text(payload, encoding="utf-8")
        if self.path.is_file():
            try:
                current = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(current, dict):
                    backup_temp = backup_path.with_suffix(".bak.tmp")
                    backup_temp.write_text(
                        json.dumps(current, ensure_ascii=False, indent=2),
                        encoding="utf-8",
                    )
                    backup_temp.replace(backup_path)
            except (OSError, json.JSONDecodeError):
                pass
        temp_path.replace(self.path)
        if not backup_path.exists():
            backup_path.write_text(payload, encoding="utf-8")
        self._last_saved_payload = payload

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    def set(self, key: str, value: Any, save: bool = True) -> None:
        self.data[key] = value
        if save:
            self.save()
