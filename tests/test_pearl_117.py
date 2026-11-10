from pathlib import Path
import threading
import time

from app.preview_switch_runtime import PreviewSwitchRuntime

ROOT = Path(__file__).resolve().parents[1]

def test_117_switch_is_immediate_when_input_is_neutral() -> None:
    done = threading.Event(); results=[]; calls=[]
    runtime = PreviewSwitchRuntime(active_inputs=lambda: (), is_window=lambda h: True, foreground_window=lambda: 10, activate_window=lambda h,r,d: calls.append(h) or True, on_result=lambda r:(results.append(r),done.set()), restore_on_activate=lambda: True, poll_seconds=0.001)
    try:
        started=time.perf_counter(); runtime.request(20,"test")
        assert done.wait(0.2)
        assert calls == [20]
        assert results[0].wait_ms < 50
        assert time.perf_counter()-started < 0.2
    finally:
        runtime.stop()

def test_117_switch_waits_only_until_physical_release_no_settle_window() -> None:
    held=threading.Event(); held.set(); done=threading.Event(); calls=[]
    runtime = PreviewSwitchRuntime(active_inputs=lambda: (0x11,) if held.is_set() else (), is_window=lambda h: True, foreground_window=lambda: 1, activate_window=lambda h,r,d: calls.append((h,time.perf_counter())) or True, on_result=lambda r:done.set(), restore_on_activate=lambda: True, poll_seconds=0.001)
    try:
        runtime.request(2,"ctrl")
        time.sleep(0.02); assert not calls
        released=time.perf_counter(); held.clear()
        assert done.wait(0.2)
        assert calls[0][0] == 2
        assert calls[0][1]-released < 0.03
    finally:
        runtime.stop()

def test_117_latest_request_wins_while_input_is_held() -> None:
    held=threading.Event(); held.set(); done=threading.Event(); calls=[]
    runtime = PreviewSwitchRuntime(active_inputs=lambda: (0x31,) if held.is_set() else (), is_window=lambda h: True, foreground_window=lambda: 1, activate_window=lambda h,r,d: calls.append(h) or True, on_result=lambda r:done.set(), restore_on_activate=lambda: True, poll_seconds=0.001)
    try:
        for hwnd in (10,20,30,40): runtime.request(hwnd,"rapid")
        time.sleep(0.01); held.clear()
        assert done.wait(0.2)
        assert calls == [40]
    finally:
        runtime.stop()

def test_117_hotkey_dispatch_has_native_non_qt_path() -> None:
    preview=(ROOT/'app/preview_tool.py').read_text(encoding='utf-8')
    assert "set_native_switch_handler(self._dispatch_hotkey_native)" in preview
    dispatch=preview.split("def _dispatch_hotkey_native",1)[1].split("def _direct_hotkey_candidates",1)[0]
    assert "self.switch_runtime.request" in dispatch
    assert "QTimer" not in dispatch
