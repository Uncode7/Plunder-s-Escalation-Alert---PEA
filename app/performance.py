from __future__ import annotations

import logging
import time
from contextlib import contextmanager
from collections.abc import Iterator

PERFORMANCE_LOGGER = logging.getLogger("pearl.performance")


@contextmanager
def measure_operation(name: str, threshold_ms: float = 150.0) -> Iterator[None]:
    started = time.perf_counter()
    try:
        yield
    finally:
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        if elapsed_ms >= threshold_ms:
            PERFORMANCE_LOGGER.warning("%s took %.1f ms", name, elapsed_ms)


def log_ui_stall(delay_ms: float, expected_ms: float) -> None:
    PERFORMANCE_LOGGER.warning(
        "UI heartbeat delayed by %.1f ms (expected %.1f ms)",
        delay_ms,
        expected_ms,
    )
