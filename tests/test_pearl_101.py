from pathlib import Path

from app.esi_settings import ESI_SCOPES

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_101_version_identity_and_esi_contract() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert len(ESI_SCOPES) == 14
    scopes_doc = source("PEARL-ESI-SCOPES.md")
    assert "Base verificada:** PEARL 1.1.0" in scopes_doc
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert len(ESI_SCOPES) == 14
    scopes_doc = source("PEARL-ESI-SCOPES.md")
    assert "Base verificada:** PEARL 1.0.6" in scopes_doc
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert "Nenhum scope autenticado foi adicionado, removido ou alterado" in scopes_doc
    assert "esi-industry.read_character_jobs.v1" in scopes_doc


def test_101_splash_prefers_transparent_png() -> None:
    splash = source("app/splash.py")
    assert 'resource_path("resources", "pearl_splash.png")' in splash
    assert "QPixmap" in splash
    assert (ROOT / "resources" / "pearl_splash.png").is_file()


def test_101_main_window_has_no_raw_combobox_instances() -> None:
    main = source("app/main_window.py")
    assert "class ClickOnlyComboBox(QComboBox)" in main
    assert "QComboBox()" not in main
    assert "def wheelEvent" in main


def test_101_industry_progress_is_user_visible_only_and_non_jumping() -> None:
    industry = source("app/industry_widget.py")
    assert "timeout.connect(lambda: self.calculate_plan(show_progress=False))" in industry
    assert "clicked.connect(lambda: self.calculate_plan(show_progress=True))" in industry
    assert "def calculate_plan(self, _checked: bool = False, *, show_progress: bool = False)" in industry
    assert "self.calculation_progress.setFixedWidth(180)" in industry
    assert "top_grid.addWidget(self.calculation_progress, 1, 3, 1, 1)" in industry
    assert "top_grid.addWidget(self.calculation_progress, 2," not in industry


def test_101_preview_uses_external_window_isolation_helpers() -> None:
    preview = source("app/preview_tool.py")
    assert "previous_managed_window(current, hwnd, managed_hwnds)" in preview
    assert "inactive_eve_windows(" in preview
