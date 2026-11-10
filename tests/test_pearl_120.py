from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_120_preview_dwm_host_does_not_use_qt_window_opacity() -> None:
    assert '__version__ = "1.1.10"' in source("app/__init__.py")
    assert "**Base verificada:** PEARL 1.1.10" in source("PEARL-ESI-SCOPES.md")
    preview = source("app/preview_tool.py")
    apply_profile = preview.split("def apply_profile", 1)[1].split("def showEvent", 1)[0]
    assert "self.setWindowOpacity(1.0)" in apply_profile
    assert "self.setWindowOpacity(self._effective_opacity())" not in apply_profile
    assert "self._effective_opacity(), self.isVisible()" in preview
    show_event = preview.split("def showEvent", 1)[1].split("def hideEvent", 1)[0]
    assert "ensure_thumbnail(force=False)" in show_event
    assert "ensure_thumbnail(force=True)" not in show_event


def test_120_chat_monitor_is_low_latency_and_routes_intel_independently() -> None:
    workers = source("app/workers.py")
    main = source("app/main_window.py")
    assert "DIRECTORY_CHECK_SECONDS = 0.5" in workers
    assert "interval_ms: int = 100" in workers
    assert "intel_message_found = Signal(str, object)" in workers
    assert "market_message_found = Signal(str, object)" in workers
    assert "self.intel_message_found.emit(channel, message)" in workers
    assert "self.market_message_found.emit(channel, message)" in workers
    assert "interval_ms=500 if self._lite_mode else 100" in main
    assert "worker.intel_message_found.connect(self.process_intel_message)" in main
    assert "worker.market_message_found.connect(self.process_market_message)" in main


def test_120_new_eve_session_file_gets_fast_retry_window() -> None:
    workers = source("app/workers.py")
    assert "self._known_log_files" in workers
    assert "self._pending_log_files" in workers
    assert "self._adopt_new_session_files" in workers
    assert "now - first_seen >= 5.0" in workers
    assert "discover_channels(self.chatlogs_dir, max_files=120)" in workers


def test_120_startup_saved_channel_waits_for_async_discovery_without_false_warning() -> None:
    main = source("app/main_window.py")
    selected = main.split("def selected_channels", 1)[1].split("def _intel_channel_matches_pattern", 1)[0]
    assert 'self.config.get("channel_profiles", {})' in selected
    start = main.split("def start_monitoring", 1)[1].split("def request_monitor_stop", 1)[0]
    assert 'self.background_tasks.is_active("chatlog_discovery")' in start
    assert "self._start_monitor_after_chat_discovery = True" in start
    refresh = main.split("def refresh_channels", 1)[1].split("def populate_channel_table", 1)[0]
    assert "self._chatlog_discovery_ready = False" in refresh
    assert "if self._start_monitor_after_chat_discovery:" in refresh


def test_120_intel_sound_precedes_history_and_map_persistence() -> None:
    main = source("app/main_window.py")
    block = main.split("def process_intel_message", 1)[1].split("def map_set_manual_origin", 1)[0]
    play = block.index("self.sound_manager.play")
    history = block.index("self._append_intel_history_row")
    map_event = block.index("self._record_intel_map_events")
    assert play < history < map_event
    assert 'self.config.set("intel_history", history[-250:], save=False)' in main
    assert 'self.config.set("map_intel_events", events[-200:], save=False)' in main
    assert "self._intel_runtime_persist_timer.setInterval(250)" in main
    assert "self._intel_map_refresh_timer.setInterval(16)" in main
