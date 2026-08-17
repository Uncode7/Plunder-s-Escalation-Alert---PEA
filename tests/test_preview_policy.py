from app.preview_policy import (
    foreground_context_allowed,
    hotkey_foreground_context_allowed,
    inactive_eve_windows,
    previous_managed_window,
)


def test_preview_policy_allows_current_eve_client() -> None:
    assert foreground_context_allowed(100, 50, {100, 101})


def test_preview_policy_allows_pearl_foreground() -> None:
    assert foreground_context_allowed(50, 50, {100, 101})


def test_preview_policy_rejects_browser_even_when_eve_is_open() -> None:
    assert not foreground_context_allowed(900, 50, {100, 101})


def test_preview_policy_rejects_minimized_pearl_root() -> None:
    assert not foreground_context_allowed(
        50, 50, {100, 101}, foreground_minimized=True
    )


def test_preview_policy_rejects_missing_foreground() -> None:
    assert not foreground_context_allowed(0, 50, {100})


def test_preview_policy_rejects_common_external_foregrounds() -> None:
    for external_pid in (700, 701, 702):  # browser, Discord, OBS-like processes
        assert not foreground_context_allowed(external_pid, 50, {100, 101})


def test_external_window_is_not_learned_as_last_managed_window() -> None:
    assert previous_managed_window(900, 100, {100, 101, 102}) == 0
    assert previous_managed_window(101, 100, {100, 101, 102}) == 101
    assert previous_managed_window(100, 100, {100, 101, 102}) == 0


def test_inactive_minimization_targets_only_eve_handles() -> None:
    assert inactive_eve_windows(100, (100, 101, 102), enabled=True) == (101, 102)
    assert inactive_eve_windows(100, (100, 101, 102), enabled=False) == ()


def test_hotkey_context_prefers_managed_eve_root_over_pid_mismatch() -> None:
    # Regression: after clicking directly inside an EVE client, the foreground
    # PID classification may differ, but the managed root HWND remains stable.
    assert hotkey_foreground_context_allowed(1001, 9999, 50, {1001, 1002}, {200, 201})


def test_hotkey_context_still_rejects_unmanaged_external_window() -> None:
    assert not hotkey_foreground_context_allowed(9001, 900, 50, {1001}, {200})


def test_hotkey_context_allows_pearl_and_pid_fallback() -> None:
    assert hotkey_foreground_context_allowed(5001, 50, 50, {1001}, {200})
    assert hotkey_foreground_context_allowed(7777, 200, 50, {1001}, {200})


def test_hotkey_context_rejects_minimized_managed_root() -> None:
    assert not hotkey_foreground_context_allowed(1001, 200, 50, {1001}, {200}, foreground_minimized=True)
