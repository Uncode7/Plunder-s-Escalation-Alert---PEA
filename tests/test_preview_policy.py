from app.preview_policy import foreground_context_allowed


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
