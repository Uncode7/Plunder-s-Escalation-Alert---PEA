from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identity_are_048() -> None:
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")


def test_map_widget_imports_every_qt_class_used_by_toolbar() -> None:
    widget = source("app/map_tool/widget.py")
    assert "    QSizePolicy," in widget
    assert "self.toolbar_widget.setSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Fixed)" in widget
