from __future__ import annotations

from dataclasses import dataclass


INTEL_SHRINK_SECONDS = 60.0
INTEL_TTL_SECONDS = 300.0
MARKET_HIGHLIGHT_SECONDS = 20.0
MARKET_LINGER_SECONDS = 300.0
MARKET_TTL_SECONDS = MARKET_HIGHLIGHT_SECONDS + MARKET_LINGER_SECONDS


@dataclass(frozen=True)
class AnimatedMarkerState:
    visible: bool
    radius_factor: float
    opacity: float
    pulse: float = 1.0
    phase: str = "hidden"


def clamp_age(age_seconds: float) -> float:
    return max(0.0, float(age_seconds))


def intel_marker_state(age_seconds: float) -> AnimatedMarkerState:
    """Animation for red danger alerts and yellow clear markers.

    The marker starts at 3x the former map radius (factor 9 relative to the
    system dot), shrinks smoothly for one minute, remains compact, and expires
    after five minutes.
    """
    age = clamp_age(age_seconds)
    if age >= INTEL_TTL_SECONDS:
        return AnimatedMarkerState(False, 0.0, 0.0)
    large = 9.0
    compact = 2.45
    if age < INTEL_SHRINK_SECONDS:
        progress = age / INTEL_SHRINK_SECONDS
        # Smooth deceleration avoids a mechanical-looking linear collapse.
        eased = 1.0 - (1.0 - progress) ** 2
        radius = large + (compact - large) * eased
        opacity = 0.78 + 0.18 * (1.0 - progress)
        return AnimatedMarkerState(True, radius, opacity, 1.0, "shrinking")
    remaining = (INTEL_TTL_SECONDS - age) / (INTEL_TTL_SECONDS - INTEL_SHRINK_SECONDS)
    opacity = 0.38 + 0.32 * max(0.0, min(1.0, remaining))
    return AnimatedMarkerState(True, compact, opacity, 1.0, "compact")


def market_marker_state(age_seconds: float, pulse_phase: float = 0.0) -> AnimatedMarkerState:
    """Animation for newly detected escalation offers.

    Offers are large and blinking for 20 seconds, then stay as a compact gold
    marker for five additional minutes.
    """
    age = clamp_age(age_seconds)
    if age >= MARKET_TTL_SECONDS:
        return AnimatedMarkerState(False, 0.0, 0.0)
    if age < MARKET_HIGHLIGHT_SECONDS:
        # pulse_phase is expected in [0, 1]. Keep the marker readable at every
        # point in the blink instead of making it disappear completely.
        phase = max(0.0, min(1.0, float(pulse_phase)))
        pulse = 0.82 + 0.28 * phase
        opacity = 0.58 + 0.38 * phase
        return AnimatedMarkerState(True, 4.6, opacity, pulse, "highlight")
    remaining = (MARKET_TTL_SECONDS - age) / MARKET_LINGER_SECONDS
    opacity = 0.42 + 0.28 * max(0.0, min(1.0, remaining))
    return AnimatedMarkerState(True, 1.75, opacity, 1.0, "compact")
