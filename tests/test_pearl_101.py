from pathlib import Path

from app.esi_settings import ESI_SCOPES

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_101_version_identity_and_esi_contract() -> None:
    assert '__version__ = "1.1.10"' in source("app/__init__.py")
    assert len(ESI_SCOPES) == 14
    scopes_doc = source("PEARL-ESI-SCOPES.md")
    assert "Base verificada:** PEARL 1.1.10" in scopes_doc
    assert "Nenhum scope autenticado foi adicionado, removido ou alterado" in scopes_doc
    assert "esi-industry.read_character_jobs.v1" in scopes_doc


def test_101_splash_prefers_transparent_png() -> None:
    splash = source("app/splash.py")
    assert 'resource_path("resources", "pearl_splash.png")' in splash
    assert "QPixmap" in splash
    assert (ROOT / "resources" / "pearl_splash.png").is_file()


def test_101_main_window_has_no_raw_combobox_instances() -> None:
    main = source("app/main_window.py")
    assert "from .ui_widgets import ClickOnlyComboBox, CompactStatusLabel" in main
    assert "QComboBox()" not in main
    assert "def wheelEvent" in source("app/ui_widgets.py")


def test_101_industry_progress_is_user_visible_only_and_non_jumping() -> None:
    industry = source("app/industry_widget.py")
    assert "timeout.connect(lambda: self.calculate_plan(show_progress=False))" in industry
    assert "self.calculate_button.clicked.connect(self._calculate_requested)" in industry
    assert "def _calculate_requested(self, _checked: bool = False)" in industry
    assert "self._pending_sde_calculation = snapshot" in industry
    assert "QTimer.singleShot(0, lambda: self.calculate_plan" in industry
    assert "def calculate_plan(self, _checked: bool = False, *, show_progress: bool = False)" in industry
    assert "self.calculation_progress.setFixedWidth(180)" in industry
    assert "top_grid.addWidget(self.calculation_progress, 1, 3, 1, 1)" in industry
    assert "top_grid.addWidget(self.calculation_progress, 2," not in industry


def test_101_preview_uses_external_window_isolation_helpers() -> None:
    preview = source("app/preview_tool.py")
    assert "previous_managed_window(" in preview
    assert "result.foreground_before" in preview
    assert "result.hwnd" in preview
    assert "inactive_eve_windows(" in preview
