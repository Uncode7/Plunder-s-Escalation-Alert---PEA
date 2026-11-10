from pathlib import Path
import threading
import time

from app.preview_switch_runtime import PreviewSwitchRuntime
from app.translations import LANGUAGE_OPTIONS, TRANSLATIONS

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_119_plain_preview_hotkey_key_does_not_block_foreground_handoff() -> None:
    # NumPad2 remains physically down, but this key is owned by Preview and may
    # be ignored for an unmodified hotkey request. The switch should not wait
    # for key-up anymore.
    done = threading.Event()
    calls: list[tuple[int, float]] = []
    runtime = PreviewSwitchRuntime(
        active_inputs=lambda: (0x62,),
        is_window=lambda _h: True,
        foreground_window=lambda: 1,
        activate_window=lambda h, _r, _d: calls.append((h, time.perf_counter())) or True,
        on_result=lambda _r: done.set(),
        restore_on_activate=lambda: True,
        poll_seconds=0.001,
    )
    try:
        started = time.perf_counter()
        runtime.request(2, "hotkey:plain", ignored_vks=(0x62,))
        assert done.wait(0.1)
        assert calls and calls[0][0] == 2
        assert calls[0][1] - started < 0.05
    finally:
        runtime.stop()


def test_119_modifier_still_blocks_even_when_main_hotkey_key_is_owned() -> None:
    held = threading.Event(); held.set()
    done = threading.Event(); calls=[]
    runtime = PreviewSwitchRuntime(
        active_inputs=lambda: (0x11, 0x62) if held.is_set() else (0x62,),
        is_window=lambda _h: True,
        foreground_window=lambda: 1,
        activate_window=lambda h, _r, _d: calls.append(h) or True,
        on_result=lambda _r: done.set(),
        restore_on_activate=lambda: True,
        poll_seconds=0.001,
    )
    try:
        runtime.request(2, "hotkey:ctrl", ignored_vks=(0x62,))
        time.sleep(0.02)
        assert calls == []
        held.clear()
        assert done.wait(0.1)
        assert calls == [2]
    finally:
        runtime.stop()


def test_119_mouse_button_still_blocks_if_click_started_before_handoff() -> None:
    held = threading.Event(); held.set()
    done = threading.Event(); calls=[]
    runtime = PreviewSwitchRuntime(
        active_inputs=lambda: (0x01, 0x62) if held.is_set() else (0x62,),
        is_window=lambda _h: True,
        foreground_window=lambda: 1,
        activate_window=lambda h, _r, _d: calls.append(h) or True,
        on_result=lambda _r: done.set(),
        restore_on_activate=lambda: True,
        poll_seconds=0.001,
    )
    try:
        runtime.request(2, "hotkey:plain", ignored_vks=(0x62,))
        time.sleep(0.02)
        assert calls == []
        held.clear()
        assert done.wait(0.1)
        assert calls == [2]
    finally:
        runtime.stop()


def test_119_hotkeys_are_global_by_default_and_existing_profiles_migrate() -> None:
    preview = source("app/preview_tool.py")
    assert '"hotkeys_only_when_eve_active": False' in preview
    assert 'preview_global_hotkeys_v119_applied' in preview
    assert 'values["hotkeys_only_when_eve_active"] = False' in preview
    dispatch = preview.split("def _dispatch_hotkey_native", 1)[1].split("def _direct_hotkey_candidates", 1)[0]
    assert "GlobalKeyboardHook._native_hotkey" in dispatch
    assert "ignored_vks=owned_main_vks" in dispatch
    assert "MOD_NOREPEAT" in dispatch


def test_119_periodic_foreground_scans_are_dwm_recovery_only() -> None:
    preview = source("app/preview_tool.py")
    configure = preview.split("def _configure_recovery_timers", 1)[1].split("def _configure_frame_refresh_timer", 1)[0]
    assert "self.scan_timer" in configure
    assert "self.focus_timer" in configure
    assert "self.watchdog_timer" in configure
    assert 'watchdog_enabled' in configure
    assert "timer.stop()" in configure
    confirm = preview.split("def _confirm_foreground_change", 1)[1].split("def activate_client", 1)[0]
    assert 'watchdog_enabled' in confirm


def test_119_preview_refresh_selector_is_fixed_persistent_and_defaults_24() -> None:
    preview = source("app/preview_tool.py")
    assert '"preview_refresh_fps": 24' in preview
    assert "PREVIEW_REFRESH_FPS_OPTIONS = (0, 5, 12, 24, 30, 60)" in preview
    assert '"preview_refresh_fps": int(self.preview_refresh_fps.currentData() or 0)' in preview
    assert "self.manager._configure_frame_refresh_timer()" in preview
    for fps in (5, 12, 24, 30, 60):
        assert f"{fps}" in preview


def test_119_translation_overlay_keeps_all_eight_catalogs_equal() -> None:
    keys = set(TRANSLATIONS["en"])
    assert len(keys) == 1590
    for language, _label in LANGUAGE_OPTIONS:
        assert set(TRANSLATIONS[language]) == keys
    for key in (
        "preview_refresh_fps",
        "preview_fps_off",
        "preview_refresh_fps_detail",
        "preview_watchdog_detail",
    ):
        assert key in keys


def test_119_transient_zero_after_successful_setforeground_is_not_false_failure() -> None:
    preview = source("app/preview_tool.py")
    native = preview.split("def activate_window(", 1)[1].split("def minimize_window", 1)[0]
    assert "if foreground_after == 0:" in native
    assert "return accepted" in native
    assert "SetForegroundWindow(target)" in native
