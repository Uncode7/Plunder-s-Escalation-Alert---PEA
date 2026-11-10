from __future__ import annotations

import locale
import re
from PySide6.QtCore import QLocale

def detect_language() -> str:
    try:
        system_name = QLocale.system().name() or locale.getdefaultlocale()[0] or "en"
    except Exception:  # noqa: BLE001
        system_name = "en"
    normalized = system_name.replace("_", "-").casefold()
    if normalized.startswith("pt"):
        return "pt-BR"
    if normalized.startswith("zh"):
        return "zh-CN"
    for code in ("es", "de", "ru", "fr", "it"):
        if normalized.startswith(code):
            return code
    return "en"

def is_primary_region(region: str) -> bool:
    compact = region.strip()
    return not bool(
        re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)+", compact)
        or re.fullmatch(r"[A-Z]-R\d{5}", compact)
        or re.fullmatch(r"ADR\d+", compact)
    )
