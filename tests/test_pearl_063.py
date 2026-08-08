from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")

def test_version_063():
    assert '__version__ = "0.6.3"' in source("app/__init__.py")

def test_function_workers_delete_from_own_thread():
    workers = source("app/workers.py")
    assert workers.count("self.deleteLater()") >= 2

def test_no_worker_deleted_only_after_thread_finished():
    text = source("app/main_window.py") + source("app/teamwork_widget.py")
    bad = [line for line in text.splitlines() if "_thread.finished.connect" in line and "worker.deleteLater" in line]
    assert bad == []

def test_shutdown_covers_structure_and_feed_threads():
    text = source("app/main_window.py")
    start = text.index("def stop_navigation_task")
    block = text[start:start + 1800]
    for name in ("ansiblex_thread", "killfeed_thread", "blue_contacts_thread", "pharolux_thread"):
        assert name in block

def test_esi_access_token_refresh_is_serialized():
    esi = source("app/esi.py")
    assert "self._access_lock = threading.RLock()" in esi
    assert "with self._access_lock:" in esi
