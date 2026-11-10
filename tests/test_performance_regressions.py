from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_map_uses_public_preview_character_api() -> None:
    source = (ROOT / "app" / "main_window.py").read_text(encoding="utf-8")
    assert "self.preview_tool.active_eve_character()" in source
    assert "self.preview_tool.clients" not in source


def test_live_monitor_uses_incremental_tail_not_full_log_parse() -> None:
    source = (ROOT / "app" / "workers.py").read_text(encoding="utf-8")
    assert "read_chat_log_tail" in source
    assert "parse_chat_log(" not in source
    assert "DIRECTORY_CHECK_SECONDS = 0.5" in source
    assert "new_names = names - self._known_log_files" in source
    assert "discover_channels(self.chatlogs_dir, max_files=120)" in source


def test_preview_full_window_scan_is_only_slow_fallback() -> None:
    source = (ROOT / "app" / "preview_tool.py").read_text(encoding="utf-8")
    assert "WindowsEventBridge" in source
    assert "self.scan_timer.setInterval(90_000 if self._lite_mode else 30_000)" in source
    assert "static crop is inactive" in source


def test_qsplitter_is_imported_for_new_layout() -> None:
    source = (ROOT / "app" / "main_window.py").read_text(encoding="utf-8")
    imports = source.split("from .alerts", 1)[0]
    assert "QSplitter" in imports
