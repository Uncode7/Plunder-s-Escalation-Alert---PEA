from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, Qt, Signal
from PySide6.QtGui import QCloseEvent, QMouseEvent, QMoveEvent, QResizeEvent, QShowEvent
from PySide6.QtWidgets import QHBoxLayout, QLabel, QStackedLayout, QVBoxLayout, QWidget

from .preview_tool import IS_WINDOWS, WindowsApi


class DragAnchor(QWidget):
    """Wide, explicit drag bar for the frameless detached map.

    Qt's native ``startSystemMove`` is preferred because Windows keeps control
    of the drag even when the cursor moves quickly outside the translucent
    window. A manual fallback remains for platforms/window managers that do not
    support native system movement.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(30)
        self.resize(240, 30)
        self.setMinimumWidth(160)
        self.setCursor(Qt.CursorShape.SizeAllCursor)
        self.setToolTip("")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._offset = QPoint()
        self._dragging = False
        self.setStyleSheet(
            "DragAnchor { background: rgba(42, 50, 48, 232);"
            "border: 2px solid rgba(142, 238, 255, 235);"
            "border-radius: 8px; }"
            "QLabel { background: transparent; border: 0; color: #dffbff;"
            "font-weight: 700; padding: 0 8px; }"
        )
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 0, 8, 0)
        layout.setSpacing(4)
        self.label = QLabel("", self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        layout.addWidget(self.label, 1)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        window = self.window()
        if event.button() != Qt.MouseButton.LeftButton or window is None:
            super().mousePressEvent(event)
            return

        # On Windows, hand the drag to the non-client move loop. This keeps
        # control even when the cursor leaves the translucent frameless window.
        if IS_WINDOWS:
            try:
                if WindowsApi.begin_window_move(int(window.winId())):
                    self._dragging = False
                    event.accept()
                    return
            except (RuntimeError, TypeError, ValueError):
                pass

        # Qt's native system move is the cross-platform fallback.
        native = window.windowHandle()
        if native is not None:
            try:
                if bool(native.startSystemMove()):
                    self._dragging = False
                    event.accept()
                    return
            except (AttributeError, RuntimeError, TypeError):
                pass

        self._offset = event.globalPosition().toPoint() - window.frameGeometry().topLeft()
        self._dragging = True
        self.grabMouse()
        event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        window = self.window()
        if (
            self._dragging
            and event.buttons() & Qt.MouseButton.LeftButton
            and window is not None
        ):
            window.move(event.globalPosition().toPoint() - self._offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if QWidget.mouseGrabber() is self:
            self.releaseMouse()
        self._dragging = False
        event.accept()


class ResizeAnchor(QWidget):
    """Bottom-right resize handle with native and manual Windows fallbacks."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(20, 20)
        self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        self.setToolTip("")
        self._resizing = False
        self._start_global = QPoint()
        self._start_geometry = QRect()
        self.setStyleSheet(
            "background: rgba(190, 198, 194, 185);"
            "border: 1px solid rgba(235, 240, 237, 210);"
            "border-radius: 3px;"
        )

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() != Qt.MouseButton.LeftButton or self.window() is None:
            super().mousePressEvent(event)
            return
        if IS_WINDOWS:
            try:
                if WindowsApi.begin_window_resize(int(self.window().winId())):
                    self._resizing = False
                    event.accept()
                    return
            except (RuntimeError, TypeError, ValueError):
                pass
        # Manual resizing remains as the cross-platform fallback.
        self._start_global = event.globalPosition().toPoint()
        self._start_geometry = self.window().geometry()
        self._resizing = True
        self.grabMouse()
        event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if (
            self._resizing
            and event.buttons() & Qt.MouseButton.LeftButton
            and self.window() is not None
        ):
            delta = event.globalPosition().toPoint() - self._start_global
            minimum = self.window().minimumSize()
            width = max(minimum.width(), self._start_geometry.width() + delta.x())
            height = max(minimum.height(), self._start_geometry.height() + delta.y())
            self.window().resize(width, height)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if QWidget.mouseGrabber() is self:
            self.releaseMouse()
        self._resizing = False
        event.accept()


class DetachedMapWindow(QWidget):
    """Frameless host containing the single live PEARL map view."""

    closing = Signal()
    resized = Signal()
    geometryChanged = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        # No owner is intentional. An owned top-level Tool window can raise the
        # PEARL main window whenever the detached map is clicked on Windows.
        super().__init__(None)
        self.setWindowTitle("PEARL")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAutoFillBackground(False)
        self.setStyleSheet("QWidget { background: transparent; }")
        self.setMinimumSize(135, 95)
        self.resize(760, 520)
        self._always_on_top = False
        self._handles_visible = False
        self._interaction_locked = False
        self._applying_flags = False
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.map_host = QWidget(self)
        self.map_holder = QStackedLayout(self.map_host)
        self.map_holder.setContentsMargins(0, 0, 0, 0)
        self.map_holder.setStackingMode(QStackedLayout.StackingMode.StackOne)
        self._map_widget: QWidget | None = None
        self._pathfinder_widget: QWidget | None = None
        self._surface = "map"
        root.addWidget(self.map_host, 1)

        # The handles float above the live map instead of occupying layout rows.
        # This keeps them visible/clickable and does not change the map geometry.
        self.anchor = DragAnchor(self)
        self.resize_anchor = ResizeAnchor(self)
        self.set_handles_visible(False)
        self._apply_flags()

    def apply_translations(self, translator) -> None:  # type: ignore[no-untyped-def]
        """Refresh text owned by the detached native map window."""
        self.setWindowTitle(translator("map_detached_window_title"))
        self.anchor.label.setText(translator("map_detached_move"))
        self.anchor.setToolTip(translator("map_detached_move_tooltip"))
        self.resize_anchor.setToolTip(translator("map_detached_resize_tooltip"))

    def _apply_flags(self) -> None:
        # Recreating a visible native window with setWindowFlags() can reset its
        # geometry and break later drag/resize operations. On Windows, update
        # only the native Z-order. The fallback is used by non-Windows tests.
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

    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        self._apply_flags()

    def set_interaction_locked(self, enabled: bool) -> None:
        self._interaction_locked = bool(enabled)
        interactive = self._handles_visible and not self._interaction_locked
        self.anchor.setEnabled(interactive)
        self.resize_anchor.setEnabled(interactive)

    def set_handles_visible(self, enabled: bool) -> None:
        self._handles_visible = bool(enabled)
        self.anchor.setVisible(self._handles_visible)
        self.resize_anchor.setVisible(self._handles_visible)
        interactive = self._handles_visible and not self._interaction_locked
        self.anchor.setEnabled(interactive)
        self.resize_anchor.setEnabled(interactive)
        if self._handles_visible:
            self.anchor.raise_()
            self.resize_anchor.raise_()
            self._position_handles()

    def set_map_widget(self, widget: QWidget) -> None:
        self._map_widget = widget
        if self.map_holder.indexOf(widget) < 0:
            self.map_holder.addWidget(widget)
        if self._surface == "map":
            self.map_holder.setCurrentWidget(widget)

    def release_map_widget(self, widget: QWidget | None = None) -> QWidget | None:
        """Detach the live map cleanly before it returns to PEARL's splitter.

        QStackedLayout may keep a reparented current widget hidden.  Explicitly
        removing it from the detached layout prevents the map from becoming an
        invisible child after the first detach/attach cycle on Windows.
        """
        target = widget if widget is not None else self._map_widget
        if target is None:
            return None
        if self.map_holder.indexOf(target) >= 0:
            self.map_holder.removeWidget(target)
        if target is self._map_widget:
            self._map_widget = None
        return target

    def set_pathfinder_widget(self, widget: QWidget | None) -> None:
        if widget is None:
            return
        self._pathfinder_widget = widget
        if self.map_holder.indexOf(widget) < 0:
            self.map_holder.addWidget(widget)
        if self._surface == "pathfinder":
            self.map_holder.setCurrentWidget(widget)

    def show_surface(self, surface: str) -> None:
        requested = "pathfinder" if str(surface).casefold() == "pathfinder" else "map"
        target = self._pathfinder_widget if requested == "pathfinder" else self._map_widget
        if target is None:
            requested = "map"
            target = self._map_widget
        self._surface = requested
        if target is not None:
            self.map_holder.setCurrentWidget(target)

    def relocate(self, available: QRect, *, preserve_size: bool = True) -> None:
        """Place the map safely on a visible monitor without changing options."""

        width = self.width() if preserve_size else min(760, available.width())
        height = self.height() if preserve_size else min(520, available.height())
        width = max(self.minimumWidth(), min(width, max(self.minimumWidth(), available.width())))
        height = max(self.minimumHeight(), min(height, max(self.minimumHeight(), available.height())))
        x = available.center().x() - width // 2
        y = available.center().y() - height // 2
        self.setGeometry(x, y, width, height)
        self.show()

    def _position_handles(self) -> None:
        if not hasattr(self, "anchor"):
            return
        available_width = max(160, self.width() - 64)
        anchor_width = max(160, min(360, available_width))
        self.anchor.resize(anchor_width, self.anchor.height())
        self.anchor.move(max(4, (self.width() - anchor_width) // 2), 5)
        self.resize_anchor.move(
            max(0, self.width() - self.resize_anchor.width() - 3),
            max(0, self.height() - self.resize_anchor.height() - 3),
        )

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._position_handles()
        self.resized.emit()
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
        self.closing.emit()
        event.ignore()
