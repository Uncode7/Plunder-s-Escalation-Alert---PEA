from pathlib import Path

from app.map_live_data import normalize_sovereignty


ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_is_080_everywhere_that_identifies_current_build() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/map_live_data.py")
    assert "PEARL 1.1.0" in source("build_exe.bat")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/map_live_data.py")
    assert "PEARL 1.0.6" in source("build_exe.bat")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_splash_is_translucent_but_content_is_full_opacity_for_three_seconds() -> None:
    splash = source("app/splash.py")
    main = source("main.py")
    assert "WA_TranslucentBackground" in splash
    assert "setWindowOpacity(1.0)" in splash
    assert "background:transparent" in splash
    assert "remaining_ms = max(0, 3000 - elapsed_ms)" in main


def test_pathfinder_notice_is_compact_and_loading_copy_is_updated() -> None:
    widget = source("app/pathfinder_widget.py")
    translations = source("app/translations.py")
    assert 'self.info_button.setText("?")' in widget
    assert "controls.addWidget(self.info_button)" in widget
    assert "def show_login_notice" in widget
    assert "Bem vindo ao integrador do Pathfinder ao Pearl - Carregando..." in translations


def test_current_sovereignty_systems_schema_exposes_adm_and_indexes() -> None:
    payload = {
        "solar_systems": [
            {
                "solar_system_id": 30000001,
                "claim": {
                    "alliance": {
                        "alliance_id": 99000001,
                        "corporation_id": 98000001,
                        "development": {
                            "activity_defense_multiplier": 4.2,
                            "industrial_level": 3.4,
                            "military_level": 4.0,
                            "strategic_level": 3.8,
                        },
                    }
                },
            }
        ]
    }
    result, owners = normalize_sovereignty(payload, {30000001: "UALX-3"})
    assert owners == {99000001}
    row = result["UALX-3"]
    assert row["adm"] == 4.2
    assert row["indexes"] == {
        "military": 4.0,
        "industry": 3.4,
        "strategic": 3.8,
    }


def test_adm_is_always_in_hover_and_visible_near_names_when_filter_selected() -> None:
    widget = source("app/map_tool/widget.py")
    assert "adm_entry = self._adm_data.get(name)" in widget
    assert "tooltip.append(self._adm_tooltip(name, adm_entry))" in widget
    assert 'if self._live_metric_key == "adm" and isinstance(metric_entry, dict):' in widget
    assert 'f"ADM {adm_value:.1f} · "' in widget
    assert "indexes.get('military')" in widget
    assert "indexes.get('industry')" in widget
    assert "indexes.get('strategic')" in widget


def test_hostile_and_neutral_intel_markers_are_red() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'if state in {"neutral", "hostile", "red", "trigger", "always"}:' in widget
    assert 'color = QColor("#e5383b")' in widget


def test_teamwork_is_bidirectionally_connected_to_active_escalations_and_map() -> None:
    main = source("app/main_window.py")
    teamwork = source("app/teamwork_widget.py")
    assert "createEscalationRequested = Signal(str)" in teamwork
    assert "escalationChanged = Signal(object)" in teamwork
    assert "destinationRequested = Signal(str, object)" in teamwork
    assert "quickRouteRequested = Signal(str)" in teamwork
    assert "def _create_teamwork_escalation" in main
    assert "def _on_teamwork_escalation_changed" in main
    assert 'entry["reported_profit_millions"] = loot - investment' in main
    assert 'entry["status"] = source_status' in main
    assert "self.teamwork_tool.sync_from_my_escalations" in main
    assert "self.map_tool.sync_dynamic_state(force=True)" in main


def test_quick_route_map_switch_respects_detached_map_and_setting() -> None:
    main = source("app/main_window.py")
    config = source("app/config.py")
    assert '"quick_route_auto_show_map": True' in config
    block = main.split("def _maybe_show_map_for_quick_route", 1)[1].split(
        "def _teamwork_quick_route", 1
    )[0]
    assert 'self.config.get("quick_route_auto_show_map", True)' in block
    assert 'getattr(self, "_map_attached", True)' in block
    assert "self.tabs.setCurrentIndex(self.map_tool_tab_index)" in block


def test_cyno_display_inserts_unnumbered_open_cyno_warning() -> None:
    main = source("app/main_window.py")
    assert "open_cyno_targets" in main
    assert 'self.tr("route_open_cyno", system=target)' in main
    assert "audit_route_payload(result).cyno_light_waypoints" in main
    # OPEN CYNO is appended after the numbered row, so it cannot increment index.
    html_block = main.split("def _format_hybrid_steps_html", 1)[1].split(
        "def _format_cyno_route_html", 1
    )[0]
    assert "for index, step in enumerate(steps, start=1):" in html_block
    assert "if target in open_cyno:" in html_block


def test_route_animation_profiles_separate_conduit_cyno_and_normal_routes() -> None:
    widget = source("app/map_tool/widget.py")
    assert 'role == "conduit"' in widget
    assert 'QColor("#22e6ff")' in widget
    assert "pulse_min = 0.25" in widget
    assert 'role == "cyno"' in widget
    assert "effective_width = max(width_multiplier, 3.35)" in widget
    assert 'route_role="cyno"' in widget
    assert 'z_value=1.20 if escalation_role == "conduit" else 0.55' in widget
    assert 'z_value=1.28 if current_role == "conduit" else 0.78' in widget


def test_sequential_route_waits_six_seconds_and_requires_both_route_pilots() -> None:
    main = source("app/main_window.py")
    assert "def _sequential_route_characters_at_target" in main
    assert "cyno_system == target" in main
    assert "QTimer.singleShot(\n            6_000," in main
    assert "_sequential_route_pending_signature" in main
    block = main.split("def _maybe_advance_sequential_route", 1)[1].split(
        "def _map_route_payload", 1
    )[0]
    assert "_show_full_escalation_route()" not in block
    assert "self.send_combined_recommended_routes()" in main


def test_manual_refresh_forces_pharolux_and_queues_if_worker_is_busy() -> None:
    main = source("app/main_window.py")
    assert "self.refresh_cached_pharolux_background(force=True)" in main
    assert "_pharolux_force_refresh_pending" in main
