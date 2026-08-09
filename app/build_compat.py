from __future__ import annotations

import sys
from dataclasses import dataclass


RECOMMENDED_PYTHON = (3, 13)
RECOMMENDATION_ID = "3.13-webview2"


@dataclass(frozen=True)
class PythonRuntimeInfo:
    major: int
    minor: int
    micro: int
    frozen: bool

    @property
    def version_text(self) -> str:
        return f"{self.major}.{self.minor}.{self.micro}"

    @property
    def meets_recommendation(self) -> bool:
        return (self.major, self.minor) == RECOMMENDED_PYTHON


def current_python_runtime() -> PythonRuntimeInfo:
    version = sys.version_info
    return PythonRuntimeInfo(
        major=int(version.major),
        minor=int(version.minor),
        micro=int(version.micro),
        frozen=bool(getattr(sys, "frozen", False)),
    )


def should_warn_about_python_runtime(
    runtime: PythonRuntimeInfo,
    dismissed_recommendation: object,
) -> bool:
    return (
        not runtime.meets_recommendation
        and str(dismissed_recommendation or "").strip() != RECOMMENDATION_ID
    )
