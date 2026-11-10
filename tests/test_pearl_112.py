from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")

def test_112_visual_contract_returns_to_110_shell() -> None:
    main = source("app/main_window.py")
    theme = source("app/ui_theme.py")
    assert "root.setContentsMargins(10, 7, 10, 7)" in main
    assert "root.setSpacing(6)" in main
    assert "self.tabs.setElideMode(Qt.TextElideMode.ElideNone)" in main
    assert "self.tabs.tabBar().setMinimumHeight(36)" in main
    assert "QPushButton { background: #22342a; border: 1px solid #3e684f; border-radius: 5px; padding: 7px 12px; }" in theme
    assert "QTabBar#mainTabBar::tab { background: #19271f; color: #c8d5ce; border: 1px solid #2b4738; min-width: 138px;" in theme
    assert "self._apply_dense_hud_policies()" not in main

def test_112_feature_layout_dimensions_match_110_visual_contract() -> None:
    industry = source("app/industry_widget.py")
    mining = source("app/industry_mining_widget.py")
    teamwork = source("app/teamwork_widget.py")
    timers = source("app/timers.py")
    assert "self.manufacturing_character_combo.setMinimumWidth(520)" in industry
    assert "self.inventory_location_combo.setMinimumWidth(360)" in industry
    assert "self.space_combo.setMinimumWidth(330)" in mining
    assert "source_root.setContentsMargins(6, 6, 6, 6)" in mining
    assert "root.setContentsMargins(12, 10, 12, 10)" in teamwork
    assert "self.setMinimumSize(720, 620)" in timers

def test_112_map_region_width_survives_global_flexible_pass() -> None:
    main = source("app/main_window.py")
    widget = source("app/map_tool/widget.py")
    assert 'map_region_combo = getattr(map_tool, "region_combo", None)' in main
    assert "widget is self.language_combo or widget is map_region_combo" in main
    assert 'map_search_edit = getattr(map_tool, "search_edit", None)' in main
    assert "if widget is map_search_edit:" in main
    assert "region_combo_width = max(440, min(560, longest_region + 120))" in widget
    assert "self.region_combo.setMinimumContentsLength(28)" in widget
    assert "self.search_edit.setFixedWidth(190)" in widget
    # Spacer after region pushes search / map actions into the free area toward ?.
    region_pos = widget.index("toolbar.addWidget(self.region_combo)")
    stretch_pos = widget.index("toolbar.addStretch(1)", region_pos)
    search_pos = widget.index("toolbar.addWidget(self.search_edit)", stretch_pos)
    help_pos = widget.index("toolbar.addWidget(self.map_help_button)", search_pos)
    assert region_pos < stretch_pos < search_pos < help_pos

def test_112_version_identity() -> None:
    init = source("app/__init__.py")
    profile = source("app/runtime_profile.py")
    assert '__version__ = "1.1.10"' in init
    assert 'PRODUCT_NAME = "PEARL"' in profile
