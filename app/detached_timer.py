from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import QRect, Qt, QTimer, Signal
from PySide6.QtGui import QCloseEvent, QMoveEvent, QResizeEvent, QShowEvent
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from .detached_map import DragAnchor, ResizeAnchor
from .preview_tool import IS_WINDOWS, WindowsApi

if TYPE_CHECKING:
    from .timers import ActivityTimerWidget


class DetachedTimerWindow(QWidget):
    """Transparent stopwatch overlay backed by the timer tab's live state."""

    closing = Signal()
    geometryChanged = Signal()

    def __init__(self, source: ActivityTimerWidget) -> None:
        super().__init__(None)
        self.source = source
        self._always_on_top = False
        self._handles_visible = True
        self._background_opacity = 0
        self._applying_flags = False

        self.setWindowTitle(self.source.text("timers_overlay_window_title"))
        self.setObjectName("detachedTimerWindow")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setStyleSheet(
            "QWidget#detachedTimerWindow { background: transparent; }"
        )
        self.setAutoFillBackground(False)
        self.setMinimumSize(240, 92)
        self.resize(340, 126)
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(4, 36, 4, 4)
        self.root_layout.setSpacing(5)

        self.content = QWidget(self)
        self.content.setObjectName("timerOverlayPanel")
        content_layout = QVBoxLayout(self.content)
        content_layout.setContentsMargins(8, 5, 8, 7)
        content_layout.setSpacing(5)

        self.clock_label = QLabel("00:00", self.content)
        font = self.clock_label.font()
        font.setPointSize(23)
        font.setBold(True)
        self.clock_label.setFont(font)
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.clock_label.setStyleSheet(
            "background: transparent; color: white; font-weight: 800;"
        )
        content_layout.addWidget(self.clock_label)

        actions = QHBoxLayout()
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setSpacing(6)
        self.toggle_button = QPushButton(self.content)
        self.toggle_button.setObjectName("primaryButton")
        self.stop_button = QPushButton(self.content)
        self.stop_button.setObjectName("dangerButton")
        self.toggle_button.clicked.connect(self._toggle_running)
        self.stop_button.clicked.connect(self.source.cancel)
        actions.addWidget(self.toggle_button, 1)
        actions.addWidget(self.stop_button, 1)
        content_layout.addLayout(actions)
        self.root_layout.addWidget(self.content, 1)

        self.anchor = DragAnchor(self)
        self.anchor.label.setText(self.source.text("timers_overlay_move"))
        self.anchor.setToolTip(self.source.text("timers_overlay_move_tooltip"))
        self.resize_anchor = ResizeAnchor(self)
        self.resize_anchor.setToolTip(self.source.text("timers_overlay_resize_tooltip"))

        self.refresh_timer = QTimer(self)
        self.refresh_timer.setInterval(100)
        self.refresh_timer.timeout.connect(self.refresh_from_source)
        self.refresh_timer.start()

        self.set_background_opacity(0)
        self.set_handles_visible(True)
        self._apply_flags()
        self.refresh_from_source()

    def _apply_flags(self) -> None:
        if IS_WINDOWS:
            try:
                WindowsApi.set_topmost(int(self.winId()), self._always_on_top)
            except (RuntimeError, TypeError, ValueError):
                pass
            return
        geometry = self.geometry()
        visible = self.isVisible()
        self._applying_flags = True
        try:
            self.setWindowFlag(
                Qt.WindowType.WindowStaysOnTopHint, self._always_on_top
            )
            self.setGeometry(geometry)
            if visible:
                self.show()
        finally:
            self._applying_flags = False

    def set_always_on_top(self, enabled: bool) -> None:
        enabled = bool(enabled)
        if enabled == self._always_on_top:
            return
        self._always_on_top = enabled
        if self.isVisible():
            self._apply_flags()

    def set_background_opacity(self, value: int) -> None:
        self._background_opacity = max(0, min(100, int(value)))
        alpha = round(self._background_opacity * 2.55)
        border_alpha = 0 if alpha == 0 else min(220, alpha + 55)
        self.content.setStyleSheet(
            "QWidget#timerOverlayPanel {"
            f"background: rgba(7, 16, 12, {alpha});"
            f"border: 1px solid rgba(75, 125, 96, {border_alpha});"
            "border-radius: 8px;"
            "}"
            "QLabel { background: transparent; border: 0; }"
            "QPushButton { min-height: 28px; }"
        )

    def set_handles_visible(self, enabled: bool) -> None:
        self._handles_visible = bool(enabled)
        self.anchor.setVisible(self._handles_visible)
        self.resize_anchor.setVisible(self._handles_visible)
        self.anchor.setEnabled(self._handles_visible)
        self.resize_anchor.setEnabled(self._handles_visible)
        self.root_layout.setContentsMargins(4, 36 if self._handles_visible else 4, 4, 4)
        if self._handles_visible:
            self.anchor.raise_()
            self.resize_anchor.raise_()
            self._position_handles()

    def _position_handles(self) -> None:
        available_width = max(160, self.width() - 24)
        anchor_width = max(160, min(300, available_width))
        self.anchor.resize(anchor_width, self.anchor.height())
        self.anchor.move(max(4, (self.width() - anchor_width) // 2), 3)
        self.resize_anchor.move(
            max(0, self.width() - self.resize_anchor.width() - 3),
            max(0, self.height() - self.resize_anchor.height() - 3),
        )

    def relocate(
        self, available: QRect, *, preserve_size: bool = True, show: bool = True
    ) -> None:
        width = self.width() if preserve_size else min(340, available.width())
        height = self.height() if preserve_size else min(126, available.height())
        width = max(self.minimumWidth(), min(width, available.width()))
        height = max(self.minimumHeight(), min(height, available.height()))
        x = available.center().x() - width // 2
        y = available.center().y() - height // 2
        self.setGeometry(x, y, width, height)
        if show:
            self.show()

    def _toggle_running(self) -> None:
        if self.source._running:
            self.source.pause()
        else:
            self.source.start_or_resume()
        self.refresh_from_source()

    def refresh_from_source(self) -> None:
        self.setWindowTitle(self.source.text("timers_overlay_window_title"))
        self.anchor.label.setText(self.source.text("timers_overlay_move"))
        self.anchor.setToolTip(self.source.text("timers_overlay_move_tooltip"))
        self.resize_anchor.setToolTip(self.source.text("timers_overlay_resize_tooltip"))
        self.clock_label.setText(self.source.clock_label.text())
        if self.source._running:
            self.toggle_button.setText(self.source.text("timers_pause"))
        elif self.source.elapsed() > 0:
            self.toggle_button.setText(self.source.text("timers_resume"))
        else:
            self.toggle_button.setText(self.source.text("timers_start"))
        self.stop_button.setText(self.source.text("timers_stop"))

    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        self._apply_flags()
        self.refresh_from_source()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._position_handles()
        if not self._applying_flags:
            self.geometryChanged.emit()

    def moveEvent(self, event: QMoveEvent) -> None:
        super().moveEvent(event)
        if not self._applying_flags:
            self.geometryChanged.emit()

    def closeEvent(self, event: QCloseEvent) -> None:
        if bool(self.property("pearlShuttingDown")):
            event.accept()
            return
        self.hide()
        self.closing.emit()
        event.ignore()
