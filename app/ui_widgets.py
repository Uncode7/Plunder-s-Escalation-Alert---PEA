from __future__ import annotations

import html
from PySide6.QtWidgets import QComboBox, QDoubleSpinBox, QLabel, QSpinBox, QWidget

class NoWheelComboBox(QComboBox):
    """Ignore passive wheel input so scrolling a page never changes a choice."""
    def wheelEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        event.ignore()

ClickOnlyComboBox = NoWheelComboBox

class NoWheelSpinBox(QSpinBox):
    def wheelEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        event.ignore()

class NoWheelDoubleSpinBox(QDoubleSpinBox):
    def wheelEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        event.ignore()

class CompactStatusLabel(QLabel):
    """Stable one-line status label that never resizes its surrounding panel."""
    def __init__(self, max_chars: int = 10, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.max_chars = max(1, int(max_chars))
        self._full_status_text = ""
        self.setWordWrap(False)

    def setText(self, text: str) -> None:  # type: ignore[override]
        full = str(text or "")
        self._full_status_text = full
        compact = " ".join(full.split())
        shown = compact if len(compact) <= self.max_chars else compact[: self.max_chars].rstrip() + "..."
        super().setText(shown)
        if full:
            safe = html.escape(full).replace(chr(10), "<br>")
            self.setToolTip(f'<qt><div style="white-space:normal; width:360px;">{safe}</div></qt>')
        else:
            self.setToolTip("")

    def fullText(self) -> str:
        return self._full_status_text
