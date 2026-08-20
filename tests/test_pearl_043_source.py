from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identity_are_current() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_intel_and_regional_losses_are_compact_configurable_feeds() -> None:
    main = source("app/main_window.py")
    assert 'self.intel_history_settings_button = QToolButton()' in main
    assert 'self.intel_history_config_dialog = QDialog(self)' in main
    assert 'self.intel_history_table = QTableWidget(0, 2)' in main
    assert 'self.killfeed_settings_button = QToolButton()' in main
    assert 'self.killfeed_settings_dialog = QDialog(self)' in main
    assert 'self.killfeed_table = QTableWidget(0, 3)' in main


def test_killfeed_antiflood_battle_reports_exist() -> None:
    killfeed = source("app/killfeed.py")
    main = source("app/main_window.py")
    assert "class MiniBattleReport" in killfeed
    assert "def compact_recent_losses" in killfeed
    assert "battle_threshold: int = 11" in killfeed
    assert "def show_mini_battle_report" in main
    assert "report.related_url" in main


def test_ab_and_escalation_planners_store_independent_hybrid_settings() -> None:
    config = source("app/config.py")
    main = source("app/main_window.py")
    for key in (
        "route_navigation_use_ansiblex",
        "route_navigation_max_normal_gates",
        "escalation_navigation_use_ansiblex",
        "escalation_navigation_max_normal_gates",
    ):
        assert f'"{key}"' in config
        assert f'"{key}"' in main


def test_main_chrome_uses_tab_corner_and_status_bar_without_extra_rows() -> None:
    main = source("app/main_window.py")
    assert "self.tabs.setCornerWidget" in main
    assert "self.statusBar().addPermanentWidget(self.donate_button)" in main
    assert "self.statusBar().addPermanentWidget(self.version_label)" in main
    assert "title_row.addWidget(self.layout_export_button)" in main


def test_navigation_controls_yield_to_panel_width() -> None:
    main = source("app/main_window.py")
    assert "def _apply_flexible_widget_sizes" in main
    assert "widget.setMinimumWidth(0)" in main
    assert "AdjustToMinimumContentsLengthWithIcon" in main
    assert "ScrollBarAlwaysOff" in main


def test_detached_map_opacity_only_paints_background() -> None:
    widget = source("app/map_tool/widget.py")
    detached = source("app/detached_map.py")
    assert "def drawBackground" in widget
    assert "painter.fillRect(rect, self._background_color)" in widget
    assert "Graphics items are drawn" in widget
    assert "WA_TranslucentBackground" in detached
    assert 'QWidget { background: transparent; }' in detached


def test_calibration_summary_is_hidden() -> None:
    widget = source("app/map_tool/widget.py")
    assert "self.calibration_metrics_label.hide()" in widget
