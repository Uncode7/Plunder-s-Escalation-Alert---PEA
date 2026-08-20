from __future__ import annotations

import threading
import time
from pathlib import Path

from app.background_tasks import BackgroundTaskHub

ROOT = Path(__file__).resolve().parents[1]

def source(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")

def drain_until(hub: BackgroundTaskHub, predicate, timeout: float = 2.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        hub.drain()
        if predicate():
            return
        time.sleep(0.005)
    hub.drain()
    assert predicate()

def test_version_and_network_identity_remain_current_after_064_stability_work() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

def test_short_background_jobs_no_longer_create_qthreads() -> None:
    main = source("app/main_window.py")
    teamwork = source("app/teamwork_widget.py")
    assert "FunctionWorker" not in main
    assert "FunctionWorker" not in teamwork
    # The only QThread created by MainWindow is the long-lived chat monitor.
    assert main.count("QThread(self)") == 1
    assert "QThread(" not in teamwork

def test_structure_esi_calls_have_a_second_serialization_guard() -> None:
    esi = source("app/esi.py")
    main = source("app/main_window.py")
    assert "self._structure_lock = threading.RLock()" in esi
    assert esi.count("with self._structure_lock:") >= 2
    assert 'group="esi_structures"' in main
    assert main.count('group="esi_structures"') >= 2

def test_official_build_keeps_environment_validation_after_064() -> None:
    build = source("build_exe.bat")
    assert "tools\\check_build_environment.py" in build
    assert "-m PyInstaller" in build

def test_crash_log_records_python_pyside_and_qt_versions() -> None:
    diagnostics = source("app/crash_diagnostics.py")
    assert "PYSIDE_VERSION" in diagnostics
    assert "qVersion()" in diagnostics

def test_grouped_jobs_are_serialized_and_callbacks_run_on_drain_thread() -> None:
    hub = BackgroundTaskHub()
    release_first = threading.Event()
    first_started = threading.Event()
    second_started = threading.Event()
    callback_threads: list[int] = []
    main_ident = threading.get_ident()

    def first() -> object:
        first_started.set()
        release_first.wait(1.0)
        return "first"

    def second() -> object:
        second_started.set()
        return "second"

    assert hub.start(
        "pharolux", first,
        on_success=lambda _value: callback_threads.append(threading.get_ident()),
        group="esi_structures",
        queue_if_group_busy=True,
    )
    assert first_started.wait(1.0)
    assert hub.start(
        "ansiblex", second,
        on_success=lambda _value: callback_threads.append(threading.get_ident()),
        group="esi_structures",
        queue_if_group_busy=True,
    )
    time.sleep(0.03)
    assert not second_started.is_set()
    release_first.set()
    drain_until(hub, lambda: second_started.is_set())
    drain_until(hub, lambda: not hub.is_active("ansiblex"))
    assert callback_threads and all(value == main_ident for value in callback_threads)

def test_cancelled_job_does_not_call_ui_callback() -> None:
    hub = BackgroundTaskHub()
    release = threading.Event()
    called: list[object] = []

    def work() -> object:
        release.wait(1.0)
        return 123

    assert hub.start("navigation", work, on_success=called.append)
    hub.cancel("navigation")
    release.set()
    drain_until(hub, lambda: not hub.is_active("navigation"))
    assert called == []
