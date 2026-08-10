from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_alert_cooldowns_have_requested_minimums_and_do_not_queue() -> None:
    config = source("app/config.py")
    main = source("app/main_window.py")
    assert '"intel_alert_cooldown_seconds": 15' in config
    assert '"market_alert_cooldown_seconds": 5' in config
    assert 'max(15, int(self.config.get("intel_alert_cooldown_seconds", 15)' in main
    assert 'max(5, int(self.config.get("market_alert_cooldown_seconds", 5)' in main
    assert "Messages received during a cooldown are intentionally not queued" in main
    assert '_claim_alert_cooldown("intel")' in main
    assert '_claim_alert_cooldown("market")' in main


def test_fleet_spike_uses_current_or_manual_region_without_tenerifis_lock() -> None:
    main = source("app/main_window.py")
    config = source("app/config.py")
    assert '"fleet_spike_region_mode": "current"' in config
    assert '"fleet_spike_manual_region": ""' in config
    assert "def _fleet_spike_region" in main
    assert 'currentData() or "current"' in main
    assert 'region="Tenerifis"' not in main


def test_structure_cache_loads_immediately_and_refreshes_every_two_hours() -> None:
    main = source("app/main_window.py")
    config = source("app/config.py")
    assert '"structure_cache_refresh_seconds": 7200' in config
    assert "self.structure_refresh_timer.setInterval(7_200_000)" in main
    assert "QTimer.singleShot(1200, self.auto_discover_ansiblex_esi)" in main
    assert "def run_ansiblex_task" in main
    assert "def _cached_pharolux_map_rows" in main
    assert '"pharolux_beacons": self._cached_pharolux_map_rows()' in main


def test_pharolux_layer_warning_and_cyan_markers_exist() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    config = source("app/config.py")
    assert '"route_use_pharolux": False' in config
    assert '"escalation_use_pharolux": False' in config
    assert "self.route_use_pharolux_checkbox" in main
    assert "self.escalation_use_pharolux_checkbox" in main
    assert 'self.tr("pharolux_warning_body")' in main
    assert "self.show_pharolux = QCheckBox()" in widget
    assert 'QColor("#28d7ff")' in widget
    assert 'QColor("#8eeeff")' in widget
    assert '"map_pharolux_active_tooltip"' in widget


def test_route_lines_are_animated_and_render_above_risk_links() -> None:
    widget = source("app/map_tool/widget.py")
    assert "self._animated_route_items" in widget
    assert "setDashOffset(dash_offset)" in widget
    assert "setDashPattern([4.0, 3.0])" in widget
    assert 'z_value=1.28 if current_role == "conduit" else 0.78' in widget
    assert 'z_value=1.20 if escalation_role == "conduit" else 0.55' in widget


def test_battle_report_is_split_into_blue_and_red_panels() -> None:
    main = source("app/main_window.py")
    assert "blue_losses: list[RegionalLoss]" in main
    assert "red_losses: list[RegionalLoss]" in main
    assert 'self.tr("battle_blues")' in main
    assert 'self.tr("battle_reds")' in main
    assert '"#15334a"' in main
    assert '"#4a2026"' in main

def test_intel_tab_does_not_access_map_tool_before_it_is_created() -> None:
    main = source("app/main_window.py")
    build_intel_start = main.index("    def _build_intel_monitoring_tab")
    next_method = main.index("\n    def ", build_intel_start + 10)
    build_intel = main[build_intel_start:next_method]
    assert "self.map_tool." not in build_intel
    assert "sorted(self.universe.regions, key=str.casefold)" in build_intel

def test_fleet_spike_region_is_safe_before_map_tool_creation() -> None:
    main = source("app/main_window.py")
    start = main.index("    def _fleet_spike_region")
    end = main.index("\n    def ", start + 10)
    method = main[start:end]
    assert 'self.universe.system_to_region.get(system, "")' in method
    assert 'map_tool = getattr(self, "map_tool", None)' in method
    assert 'if map_tool is not None:' in method
    assert 'character = self._active_esi_character() if hasattr(self, "map_tool") else None' not in method
    assert 'region = self.map_tool.data.system_region(system)' not in method
    assert 'map_region = str(self.map_tool.region_combo.currentData() or "")' not in method

def test_fleet_spike_region_runtime_without_map_tool_attribute() -> None:
    main = source("app/main_window.py")
    start = main.index("    def _fleet_spike_region")
    end = main.index("\n    def ", start + 10)
    namespace: dict[str, object] = {}
    exec("class Probe:\n" + main[start:end], namespace)
    probe = namespace["Probe"]()

    class Combo:
        def __init__(self, value: str) -> None:
            self.value = value

        def currentData(self) -> str:
            return self.value

    class Config:
        def get(self, key: str, default: object = None) -> object:
            return default

    class Universe:
        system_to_region = {"GE-8JV": "Catch"}

    probe.fleet_spike_region_mode_combo = Combo("current")
    probe.config = Config()
    probe.universe = Universe()
    probe._selected_region_names = {"Tenerifis"}
    probe._active_esi_character = lambda: {"current_system_name": "GE-8JV"}

    assert not hasattr(probe, "map_tool")
    assert probe._fleet_spike_region() == "Catch"

    probe.fleet_spike_region_mode_combo = Combo("manual")
    probe.fleet_spike_manual_region_combo = Combo("Delve")
    assert probe._fleet_spike_region() == "Delve"

