from __future__ import annotations

from . import __version__

PRODUCT_NAME = "PEARL"
PRODUCT_DISPLAY_NAME = "PEARL - Plunder's Escalation Alerts, Routes and Locals"
DATA_FOLDER = "PlunderPEARL"
SINGLE_INSTANCE_NAME = "PEARL-Plunders-Escalation-Alerts-Routes-Locals"
SINGLE_INSTANCE_LOCK_NAME = "pearl-single-instance.lock"
PATHFINDER_PROFILE_FOLDER = "PEARL-Pathfinder-WebView2"
EXECUTABLE_BASENAME = "PEARL"

def user_agent(component: str = "EVE Online utility") -> str:
    suffix = str(component or "EVE Online utility").strip()
    return f"{PRODUCT_NAME}/{__version__} ({suffix})"
