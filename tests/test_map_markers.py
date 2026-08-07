from app.map_tool.markers import (
    INTEL_SHRINK_SECONDS,
    INTEL_TTL_SECONDS,
    MARKET_HIGHLIGHT_SECONDS,
    MARKET_TTL_SECONDS,
    intel_marker_state,
    market_marker_state,
)


def test_intel_marker_starts_three_times_former_radius_and_shrinks() -> None:
    initial = intel_marker_state(0)
    halfway = intel_marker_state(INTEL_SHRINK_SECONDS / 2)
    compact = intel_marker_state(INTEL_SHRINK_SECONDS)

    assert initial.visible is True
    assert initial.radius_factor == 9.0
    assert initial.phase == "shrinking"
    assert initial.radius_factor > halfway.radius_factor > compact.radius_factor
    assert compact.phase == "compact"
    assert compact.radius_factor == 2.45


def test_intel_marker_remains_until_five_minutes_then_expires() -> None:
    assert intel_marker_state(INTEL_TTL_SECONDS - 0.01).visible is True
    assert intel_marker_state(INTEL_TTL_SECONDS).visible is False


def test_market_offer_is_large_for_twenty_seconds_then_compact() -> None:
    highlighted = market_marker_state(0, 1.0)
    compact = market_marker_state(MARKET_HIGHLIGHT_SECONDS, 1.0)

    assert highlighted.visible is True
    assert highlighted.phase == "highlight"
    assert highlighted.radius_factor == 4.6
    assert compact.phase == "compact"
    assert compact.radius_factor == 1.75


def test_market_offer_expires_after_highlight_plus_five_minutes() -> None:
    assert market_marker_state(MARKET_TTL_SECONDS - 0.01).visible is True
    assert market_marker_state(MARKET_TTL_SECONDS).visible is False
