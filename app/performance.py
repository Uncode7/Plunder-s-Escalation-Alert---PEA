from __future__ import annotations

import logging

PERFORMANCE_LOGGER = logging.getLogger("pearl.performance")



def log_ui_stall(delay_ms: float, expected_ms: float) -> None:
    PERFORMANCE_LOGGER.warning(
        "UI heartbeat delayed by %.1f ms (expected %.1f ms)",
        delay_ms,
        expected_ms,
    )
