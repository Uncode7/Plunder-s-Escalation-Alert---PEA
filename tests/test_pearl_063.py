from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")

def test_version_063_is_superseded_by_current_064():
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

def test_transient_function_workers_are_removed_instead_of_deleted_cross_thread():
    workers = source("app/workers.py")
    main = source("app/main_window.py")
    teamwork = source("app/teamwork_widget.py")
    assert "class FunctionWorker" not in workers
    assert "FunctionWorker" not in main
    assert "FunctionWorker" not in teamwork

def test_no_worker_deleted_only_after_thread_finished():
    text = source("app/main_window.py") + source("app/teamwork_widget.py")
    bad = [line for line in text.splitlines() if "_thread.finished.connect" in line and "worker.deleteLater" in line]
    assert bad == []

def test_shutdown_covers_transient_background_tasks():
    text = source("app/main_window.py")
    start = text.index("def stop_navigation_task")
    block = text[start:start + 1800]
    for name in ("ansiblex", "killfeed", "blue_contacts", "pharolux", "navigation", "location"):
        assert f'"{name}"' in block

def test_esi_access_token_refresh_is_serialized():
    esi = source("app/esi.py")
    assert "self._access_lock = threading.RLock()" in esi
    assert "with self._access_lock:" in esi
