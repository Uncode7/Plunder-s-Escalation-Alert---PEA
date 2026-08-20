from __future__ import annotations

import logging
import math
import time
from collections.abc import Callable
from typing import Any

from PySide6.QtCore import QPoint, QPointF, Qt, QTimer, Signal
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QResizeEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QCompleter,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsScene,
    QGraphicsSimpleTextItem,
    QGraphicsView,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QSplitter,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .data import MapDataRepository
from .static_markers import ice_systems, jove_observatory_systems
from .markers import (
    INTEL_TTL_SECONDS,
    MARKET_TTL_SECONDS,
    intel_marker_state,
    market_marker_state,
)
from ..navigation import JUMP_PROFILES, jump_profile_range_ly
from ..app_paths import resource_path
from ..map_live_data import METALIMINAL_STORM_EFFECTS
from ..crash_diagnostics import runtime_marker


LOGGER = logging.getLogger(__name__)
ROLE_NAME = 0
ROLE_KIND = 1


class NoWheelComboBox(QComboBox):
    def wheelEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        event.ignore()


class NoWheelSpinBox(QSpinBox):
    def wheelEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        event.ignore()


class NoWheelDoubleSpinBox(QDoubleSpinBox):
    def wheelEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        event.ignore()


class InteractiveMapView(QGraphicsView):
    systemClicked = Signal(str)
    systemDoubleClicked = Signal(str)
    regionClicked = Signal(str)
    setOriginRequested = Signal(str)
    setTemporaryDestinationRequested = Signal(str)
    quickJumpRequested = Signal(str)
    findPharoluxRequested = Signal()
    jumpRangeRequested = Signal(str, str)
    clearJumpRangesRequested = Signal()
    manualRegionSelected = Signal()
    setEsiDestinationRequested = Signal(str)
    setDestinationForCharacterRequested = Signal(str, object)
    setAnsiblexEndpointRequested = Signal(str, int)
    removeAnsiblexRequested = Signal(str)
    disableAnsiblexRequested = Signal(str)
    addFavoriteRequested = Signal(str)
    toggleEscalationMonitoringRequested = Signal(str)
    selectEscalationRequested = Signal(str)
    completeEscalationRequested = Signal(str)
    marketOfferActionRequested = Signal(str, str, str)
    systemHovered = Signal(str)
    zoomChanged = Signal(float)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self._background_color = QColor("#07100c")
        self.setBackgroundBrush(Qt.BrushStyle.NoBrush)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.viewport().setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.viewport().setAutoFillBackground(False)
        # The splitter, not the view's size hint, decides how much room the map
        # receives. It may collapse almost completely on narrow windows.
        self.setMinimumSize(80, 60)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.BoundingRectViewportUpdate)
        self._context_characters: list[tuple[int, str]] = []
        self._context_active_character_id = 0
        self._context_market_offers: dict[str, list[dict[str, object]]] = {}
        self._context_jump_profiles: list[tuple[str, str]] = [
            (profile.key, profile.label) for profile in JUMP_PROFILES.values()
        ]
        self._last_hovered_system = ""
        self._context_escalation_monitored_systems: set[str] = set()
        self._context_escalations: dict[str, list[dict[str, object]]] = {}
        self._context_menu_reset_generation = 0
        self._context_menu_open = False
        self._context_interaction_locked_until = 0.0
        self._context_frozen_transform = None
        self._context_frozen_h_scroll = 0
        self._context_frozen_v_scroll = 0
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)

<<<<<<< HEAD
        # Map help intentionally does not live inside the QGraphicsView.  It is
        # owned by MapToolWidget's fixed toolbar so zoom/pan/scrollbar geometry
        # can never move it or make it appear attached to a solar-system node.
=======
        # Tiny overlay legend control. It belongs to the viewport instead of a
        # layout, so it never changes the map size and follows the same live
        # QGraphicsView when the map is detached into its floating window.
        self._map_help_button = QToolButton(self.viewport())
        self._map_help_button.setText("?")
        self._map_help_button.setFixedSize(22, 22)
        self._map_help_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._map_help_button.setCursor(Qt.CursorShape.WhatsThisCursor)
        self._map_help_button.setStyleSheet(
            "QToolButton { background: rgba(15, 28, 21, 205); color: #e7eee9; "
            "border: 1px solid #638271; border-radius: 11px; font-weight: 800; padding: 0; }"
            "QToolButton:hover { background: rgba(43, 75, 57, 235); border-color: #d8b65a; }"
        )
        self._position_map_help_button()

    def set_help_tooltip(self, text: str) -> None:
        self._map_help_button.setToolTip(str(text or ""))

    def _position_map_help_button(self) -> None:
        if not hasattr(self, "_map_help_button"):
            return
        margin = 6
        x = max(margin, self.viewport().width() - self._map_help_button.width() - margin)
        self._map_help_button.move(x, margin)
        self._map_help_button.raise_()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._position_map_help_button()
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

    def set_background_opacity(self, value: int) -> None:
        alpha = max(0, min(255, round(int(value) * 2.55)))
        self._background_color = QColor(7, 16, 12, alpha)
        self.viewport().update()

    def drawBackground(self, painter: QPainter, rect) -> None:  # type: ignore[no-untyped-def]
        # Paint only the scene background with alpha. Graphics items are drawn
        # later by QGraphicsView and therefore retain full opacity.
        painter.save()
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        painter.fillRect(rect, self._background_color)
        painter.restore()

    def mouseMoveEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        if self._context_interaction_locked():
            self._restore_context_view_state()
            self.viewport().setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        grabber = QWidget.mouseGrabber()
        if (
            not (event.buttons() & Qt.MouseButton.LeftButton)
            and (grabber is self or grabber is self.viewport())
        ):
            self._reset_scroll_hand_drag()
        name, kind = self._named_item_at(event.position().toPoint())
        hovered_system = name if kind == "system" else ""
        if hovered_system != self._last_hovered_system:
            self._last_hovered_system = hovered_system
            self.systemHovered.emit(hovered_system)
        if kind in {"system", "region"} and name:
            self.viewport().setCursor(Qt.CursorShape.PointingHandCursor)
        elif event.buttons() & Qt.MouseButton.LeftButton:
            self.viewport().setCursor(Qt.CursorShape.ClosedHandCursor)
        else:
            self.viewport().setCursor(Qt.CursorShape.OpenHandCursor)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        if self._context_interaction_locked():
            self._restore_context_view_state()
            event.accept()
            return
        super().mouseReleaseEvent(event)
        if event.button() == Qt.MouseButton.LeftButton:
            self._schedule_context_menu_drag_reset()

    def focusOutEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        self._schedule_context_menu_drag_reset()
        super().focusOutEvent(event)

    def leaveEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        self.viewport().setCursor(Qt.CursorShape.OpenHandCursor)
        if self._last_hovered_system:
            self._last_hovered_system = ""
            self.systemHovered.emit("")
        super().leaveEvent(event)

    def set_context_characters(
        self,
        characters: list[dict[str, object]],
        active_character_id: int = 0,
    ) -> None:
        values: list[tuple[int, str]] = []
        for item in characters:
            try:
                character_id = int(item.get("character_id", 0) or 0)
            except (TypeError, ValueError):
                continue
            name = str(item.get("name", "") or "").strip()
            if character_id > 0 and name:
                values.append((character_id, name))
        self._context_characters = values
        self._context_active_character_id = int(active_character_id or 0)


    def set_context_jump_profiles(self, profiles: list[tuple[str, str]]) -> None:
        values: list[tuple[str, str]] = []
        for key, label in profiles:
            normalized = str(key or "").strip()
            title = str(label or normalized).strip()
            if normalized and title:
                values.append((normalized, title))
        self._context_jump_profiles = values

    def set_context_market_offers(
        self, offers: dict[str, list[dict[str, object]]]
    ) -> None:
        self._context_market_offers = {
            str(system).strip().upper(): [dict(item) for item in values if isinstance(item, dict)]
            for system, values in offers.items()
            if isinstance(values, list)
        }

    def set_context_escalation_monitored_systems(
        self, systems: object
    ) -> None:
        values = systems if isinstance(systems, (set, list, tuple)) else ()
        self._context_escalation_monitored_systems = {
            str(system).strip().upper()
            for system in values
            if str(system).strip()
        }

    def set_context_escalations(
        self, escalations: dict[str, list[dict[str, object]]]
    ) -> None:
        self._context_escalations = {
            str(system).strip().upper(): [dict(item) for item in values if isinstance(item, dict)]
            for system, values in escalations.items()
            if isinstance(values, list)
        }

    def _context_interaction_locked(self) -> bool:
        return self._context_menu_open or time.monotonic() < self._context_interaction_locked_until

    def _set_host_interaction_locked(self, enabled: bool) -> None:
        setter = getattr(self.window(), "set_interaction_locked", None)
        if callable(setter):
            try:
                setter(bool(enabled))
            except RuntimeError:
                pass

    def _capture_context_view_state(self) -> None:
        self._context_frozen_transform = self.transform()
        self._context_frozen_h_scroll = self.horizontalScrollBar().value()
        self._context_frozen_v_scroll = self.verticalScrollBar().value()

    def _restore_context_view_state(self) -> None:
        transform = self._context_frozen_transform
        if transform is not None:
            self.setTransform(transform)
        self.horizontalScrollBar().setValue(self._context_frozen_h_scroll)
        self.verticalScrollBar().setValue(self._context_frozen_v_scroll)

    def _begin_context_menu_lock(self) -> None:
        """Freeze pan, zoom and the detached view while the popup is active."""
        self._context_menu_open = True
        self._context_interaction_locked_until = float("inf")
        self._capture_context_view_state()
        self._set_host_interaction_locked(True)
        self._reset_scroll_hand_drag()
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.viewport().setCursor(Qt.CursorShape.ArrowCursor)

    def _end_context_menu_lock(self) -> None:
        """Absorb the click-through that dismisses a transparent popup.

        Windows can deliver the outside click to the map after QMenu.exec()
        returns. Keeping the map frozen for one second prevents that press from
        starting QGraphicsView's private ScrollHandDrag state.
        """
        self._context_menu_open = False
        self._context_interaction_locked_until = time.monotonic() + 1.0
        self._reset_scroll_hand_drag()
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self._restore_context_view_state()

        generation = self._context_menu_reset_generation = self._context_menu_reset_generation + 1

        def keep_frozen() -> None:
            if generation != self._context_menu_reset_generation:
                return
            self._restore_context_view_state()
            self._reset_scroll_hand_drag()
            if not self._context_interaction_locked():
                self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
                self.viewport().setCursor(Qt.CursorShape.OpenHandCursor)
                self._set_host_interaction_locked(False)

        for delay in (0, 40, 140, 320, 600, 1000, 1050):
            QTimer.singleShot(delay, keep_frozen)

    def _reset_scroll_hand_drag(self) -> None:
        """Cancel a QGraphicsView hand drag that survived a popup menu.

        On Windows, dismissing a context menu by clicking through a fully
        transparent detached map can deliver the press without its matching
        release. Recreating the drag mode clears QGraphicsView's private hand
        scrolling state without changing the current zoom or scroll position.
        """
        grabber = QWidget.mouseGrabber()
        if grabber is self or grabber is self.viewport():
            try:
                grabber.releaseMouse()
            except RuntimeError:
                pass
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        if not self._context_interaction_locked():
            self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
            self.viewport().setCursor(Qt.CursorShape.OpenHandCursor)

    def _schedule_context_menu_drag_reset(self) -> None:
        self._context_menu_reset_generation += 1
        generation = self._context_menu_reset_generation

        def reset_if_current() -> None:
            if (
                generation == self._context_menu_reset_generation
                and not (QApplication.mouseButtons() & Qt.MouseButton.LeftButton)
            ):
                self._reset_scroll_hand_drag()
                if self._context_interaction_locked():
                    self._restore_context_view_state()

        # Delayed passes cover both synchronous and click-through mouse events
        # generated while the native popup is closing. A real left-button drag
        # is never interrupted.
        for delay in (0, 40, 140, 320):
            QTimer.singleShot(delay, reset_if_current)

    def _named_item_at(self, position: QPoint) -> tuple[str, str]:
        for item in self.items(position):
            name = item.data(ROLE_NAME)
            kind = item.data(ROLE_KIND)
            if name and kind:
                return str(name), str(kind)
        return "", ""

    def wheelEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        if self._context_interaction_locked():
            self._restore_context_view_state()
            event.accept()
            return
        factor = 1.18 if event.angleDelta().y() > 0 else 1 / 1.18
        current = self.transform().m11()
        if (factor > 1 and current < 12.0) or (factor < 1 and current > 0.04):
            self.scale(factor, factor)
            self.zoomChanged.emit(self.transform().m11())
        event.accept()

    def mousePressEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        if self._context_interaction_locked():
            self._restore_context_view_state()
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton:
            name, kind = self._named_item_at(event.position().toPoint())
            if kind == "system":
                self.systemClicked.emit(name)
            elif kind == "region":
                self.regionClicked.emit(name)
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        name, kind = self._named_item_at(event.position().toPoint())
        if kind == "system":
            self.systemDoubleClicked.emit(name)
            event.accept()
            return
        if kind == "region":
            self.regionClicked.emit(name)
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def contextMenuEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        name, kind = self._named_item_at(event.pos())
        if kind != "system" or not name:
            super().contextMenuEvent(event)
            return
        self._begin_context_menu_lock()
        menu = QMenu(self)
        origin = menu.addAction(self.property("label_set_origin") or "Use as route origin")
        temporary = menu.addAction(
            self.property("label_quick_gate") or "Quick route (active character)"
        )
        quick_jump = menu.addAction(
            self.property("label_quick_jump") or "Quick jump with saved presets"
        )
        pharolux = menu.addAction(
            self.property("label_find_pharolux") or "Find accessible Pharolux"
        )
        jump_range_menu = menu.addMenu(
            self.property("label_jump_range_menu") or "Show jump range"
        )
        jump_range_actions: dict[object, str] = {}
        for profile_key, profile_label in self._context_jump_profiles:
            action = jump_range_menu.addAction(profile_label)
            jump_range_actions[action] = profile_key
        clear_jump_ranges = menu.addAction(
            self.property("label_clear_jump_ranges") or "Remove jump distances"
        )
        active_name = next(
            (
                character_name
                for character_id, character_name in self._context_characters
                if character_id == self._context_active_character_id
            ),
            "",
        )
        destination_base_label = self.property("label_set_esi") or "Set route in EVE"
        active_destination_action = None
        if self._context_active_character_id:
            direct_label = (
                f"{destination_base_label} ({active_name})"
                if active_name else destination_base_label
            )
            active_destination_action = menu.addAction(direct_label)
        destination_menu = menu.addMenu(
            self.property("label_choose_destination_character") or "Choose character…"
        )
        destination_actions: dict[object, object] = {}
        all_action = destination_menu.addAction(
            self.property("label_destination_all") or "All characters"
        )
        destination_actions[all_action] = "all"
        if self._context_characters:
            destination_menu.addSeparator()
        ordered_characters = sorted(
            self._context_characters,
            key=lambda item: (
                item[0] != self._context_active_character_id,
                item[1].casefold(),
            ),
        )
        active_action = None
        for character_id, character_name in ordered_characters:
            action = destination_menu.addAction(character_name)
            destination_actions[action] = character_id
            if character_id == self._context_active_character_id:
                active_action = action
        if active_action is not None:
            destination_menu.setDefaultAction(active_action)
        ansiblex_menu = menu.addMenu(
            self.property("label_ansiblex") or "Ansiblex"
        )
        ansiblex_first = ansiblex_menu.addAction(
            self.property("label_ansiblex_first") or "Select first Ansiblex"
        )
        ansiblex_second = ansiblex_menu.addAction(
            self.property("label_ansiblex_second") or "Select second Ansiblex"
        )
        ansiblex_menu.addSeparator()
        ansiblex_disable = ansiblex_menu.addAction(
            self.property("label_ansiblex_disable") or "Disable Ansiblex for 24 hours"
        )
        ansiblex_remove = ansiblex_menu.addAction(
            self.property("label_ansiblex_remove") or "Remove Ansiblex"
        )
        menu.addSeparator()
        monitored_here = name.strip().upper() in self._context_escalation_monitored_systems
        escalation_monitor = menu.addAction(
            (self.property("label_remove_escalation_monitor") or "Remove from escalation monitoring")
            if monitored_here
            else (self.property("label_add_escalation_monitor") or "Add to escalation monitoring")
        )
        favorite = menu.addAction(self.property("label_add_favorite") or "Add to favorites")
        complete_actions: dict[object, str] = {}
        active_escalations = self._context_escalations.get(name.strip().upper(), [])
        if active_escalations:
            complete_menu = menu.addMenu(
                self.property("label_complete_escalation_here") or "Complete escalation here"
            )
            for index, entry in enumerate(active_escalations, start=1):
                remaining = str(entry.get("remaining_text", "") or "").strip()
                label = remaining or f"10/10 #{index}"
                action = complete_menu.addAction(label)
                complete_actions[action] = str(entry.get("id", "") or "")
        offer_actions: dict[object, tuple[str, str]] = {}
        available_offers = [
            dict(item)
            for item in self._context_market_offers.get(name.strip().upper(), [])
            if str(item.get("state", "available") or "available") == "available"
        ]
        if available_offers:
            offers_menu = menu.addMenu(
                self.property("label_market_offers") or "10/10 offers"
            )
            for index, offer in enumerate(available_offers, start=1):
                seller = str(offer.get("seller", "") or "").strip()
                stamp = str(offer.get("display_time", "") or "").strip()
                label = " · ".join(value for value in (stamp, seller) if value)
                offer_menu = offers_menu.addMenu(label or f"10/10 #{index}")
                acquire = offer_menu.addAction(
                    self.property("label_market_acquire") or "Acquire"
                )
                unavailable = offer_menu.addAction(
                    self.property("label_market_unavailable") or "Unavailable"
                )
                event_id = str(offer.get("id", "") or "")
                offer_actions[acquire] = (event_id, "acquire")
                offer_actions[unavailable] = (event_id, "unavailable")
        chosen = None
        try:
            chosen = menu.exec(event.globalPos())
        finally:
            self._schedule_context_menu_drag_reset()
            self._end_context_menu_lock()
        if chosen is origin:
            self.setOriginRequested.emit(name)
        elif chosen is temporary:
            self.setTemporaryDestinationRequested.emit(name)
        elif chosen is quick_jump:
            self.quickJumpRequested.emit(name)
        elif chosen is pharolux:
            self.findPharoluxRequested.emit()
        elif chosen in jump_range_actions:
            self.jumpRangeRequested.emit(name, jump_range_actions[chosen])
        elif chosen is clear_jump_ranges:
            self.clearJumpRangesRequested.emit()
        elif chosen is active_destination_action:
            self.setDestinationForCharacterRequested.emit(
                name, self._context_active_character_id
            )
        elif chosen in destination_actions:
            self.setDestinationForCharacterRequested.emit(name, destination_actions[chosen])
        elif chosen is ansiblex_first:
            self.setAnsiblexEndpointRequested.emit(name, 1)
        elif chosen is ansiblex_second:
            self.setAnsiblexEndpointRequested.emit(name, 2)
        elif chosen is ansiblex_disable:
            self.disableAnsiblexRequested.emit(name)
        elif chosen is ansiblex_remove:
            self.removeAnsiblexRequested.emit(name)
        elif chosen is escalation_monitor:
            self.toggleEscalationMonitoringRequested.emit(name)
        elif chosen is favorite:
            self.addFavoriteRequested.emit(name)
        elif chosen in complete_actions:
            entry_id = complete_actions[chosen]
            if entry_id:
                self.completeEscalationRequested.emit(entry_id)
        elif chosen in offer_actions:
            event_id, action = offer_actions[chosen]
            self.marketOfferActionRequested.emit(name, event_id, action)


class MapToolWidget(QWidget):
    """Interactive universe/region map sharing PEARL state without duplicate services."""

    setOriginRequested = Signal(str)
    setTemporaryDestinationRequested = Signal(str)
    quickJumpRequested = Signal(str)
    findPharoluxRequested = Signal()
    refreshAllRequested = Signal()
    manualRegionSelected = Signal()
    setEsiDestinationRequested = Signal(str)
    setDestinationForCharacterRequested = Signal(str, object)
    setAnsiblexEndpointRequested = Signal(str, int)
    removeAnsiblexRequested = Signal(str)
    disableAnsiblexRequested = Signal(str)
    clearRoutesRequested = Signal()
    addFavoriteRequested = Signal(str)
    toggleEscalationMonitoringRequested = Signal(str)
    selectEscalationRequested = Signal(str)
    completeEscalationRequested = Signal(str)
    marketOfferActionRequested = Signal(str, str, str)
    systemHovered = Signal(str)

    CALIBRATION_DEFAULTS: dict[str, float] = {
        "system_radius": 8.0,
        "system_font": 11.0,
        "system_label_x": 10.0,
        "system_label_y": -10.0,
        "region_radius": 36.0,
        "region_font": 20.5,
        "region_label_x": -53.0,
        "region_label_y": -21.0,
        "adm_font": 8.5,
        "adm_label_x": 9.0,
        "adm_label_y": 10.0,
        "gate_width": 1.8,
        "marker_scale": 1.0,
        "tactical_icon_scale": 0.82,
        "tactical_icon_offset_x": 0.0,
        "tactical_icon_offset_y": 0.0,
        "tactical_icon_spacing": 1.0,
        "label_min_zoom": 0.0,
    }

    def __init__(
        self,
        config: Any,
        universe: Any,
        translator: Callable[..., str],
        characters_provider: Callable[[], list[dict[str, object]]],
        escalations_provider: Callable[[], list[dict[str, object]]],
        route_provider: Callable[[], dict[str, object]],
        intel_provider: Callable[[], list[dict[str, object]]],
        active_character_provider: Callable[[], str],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.config = config
        self.universe = universe
        self.translate = translator
        self.data = MapDataRepository()
        self.characters_provider = characters_provider
        self.escalations_provider = escalations_provider
        self.route_provider = route_provider
        self.intel_provider = intel_provider
        self.active_character_provider = active_character_provider
        self.selected_system = ""
        self._node_items: dict[str, QGraphicsEllipseItem] = {}
        self._label_items: list[QGraphicsSimpleTextItem] = []
        self._last_state_signature: tuple[object, ...] | None = None
        self._character_combo_signature: tuple[tuple[int, str, str], ...] = ()
        self._route_gate_visibility: dict[str, bool] = {}
        self._route_gate_signature: tuple[str, ...] | None = None
        self._animated_intel_markers: list[dict[str, object]] = []
        self._animated_market_markers: list[dict[str, object]] = []
        self._animated_pharolux_markers: list[dict[str, object]] = []
        self._animated_wormhole_markers: list[dict[str, object]] = []
        self._animated_route_items: list[dict[str, object]] = []
        self._jump_range_simulations: list[dict[str, object]] = []
        self._loading_route_visibility = False
        self._loading = True
        self._lite_mode = bool(self.config.get("lite_mode", False))
        self._last_render_duration_ms = 0.0
        self._hover_highlight_items: list[QGraphicsEllipseItem] = []
        self._detached_mode = False
        self._live_metric_key = ""
        self._live_metric_scale = 100
        self._live_metric_data: dict[str, dict[str, object]] = {}
        self._adm_data: dict[str, dict[str, object]] = {}
        self._sovereignty_data: dict[str, dict[str, object]] = {}
        self._blue_sovereignty_alliance_ids: set[int] = set()
        self._wormhole_connections: list[dict[str, object]] = []
        self._pathfinder_connections: list[dict[str, object]] = []
<<<<<<< HEAD
        self._incursions: list[dict[str, object]] = []
        self._metaliminal_storms: list[dict[str, object]] = []
        self._map_icon_pixmaps: dict[str, QPixmap] = {}
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

        self._build_ui()
        self._restore_settings()
        self._connect_signals()
        self.apply_translations()
        self._loading = False
        self.render_map(fit=True)

        # Low-frequency, visible-only sync prevents the former periodic UI hitch.
        self.refresh_timer = QTimer(self)
        self.refresh_timer.setTimerType(Qt.TimerType.VeryCoarseTimer)
        self.refresh_timer.setInterval(90_000 if self._lite_mode else 30_000)
        self.refresh_timer.timeout.connect(self.sync_dynamic_state)
        self.refresh_timer.start()

        # One shared lightweight timer updates only marker geometry/opacity. It
        # never rebuilds the static map scene and stops doing work when hidden.
        self.animation_timer = QTimer(self)
        self.animation_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.animation_timer.setInterval(33)
        self.animation_timer.timeout.connect(self._update_animated_markers)
        if not self._lite_mode:
            self.animation_timer.start()

    def set_lite_mode(self, enabled: bool) -> None:
        self._lite_mode = bool(enabled)
        self.refresh_timer.setInterval(90_000 if self._lite_mode else 30_000)
        if self._lite_mode:
            self.animation_timer.stop()
            # Redraw once in a stable phase so pulsing/dashed items stop moving.
            self.render_map(fit=False)
        elif not self.animation_timer.isActive():
            self.animation_timer.start()

    def set_detached_background_opacity(self, value: int) -> None:
        self.view.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.view.viewport().setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.view.viewport().setAutoFillBackground(False)
        self.view.setStyleSheet("QGraphicsView { background: transparent; border: none; }")
        self.view.viewport().setStyleSheet("background: transparent;")
        self.view.set_background_opacity(int(value))

    def set_detached_mode(self, enabled: bool) -> None:
        """Show only the scalable map when hosted by the detached window."""

        self._detached_mode = bool(enabled)
        # The live view is the only widget reparented into the detached host.
        # Search, region, layer and calibration controls stay usable in PEARL.
        self.toolbar_widget.setVisible(True)
        self.calibration_group.setVisible(self.calibration_toggle.isChecked())
        if self._detached_mode:
            self.setMinimumSize(80, 60)
            self.view.setMinimumSize(60, 40)
            self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.layout().setContentsMargins(0, 0, 0, 0)
            QTimer.singleShot(0, self.fit_map)
        else:
            self.setMinimumSize(0, 0)
            self.view.setMinimumSize(0, 0)
            self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            self.view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            self.layout().setContentsMargins(5, 5, 5, 5)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if self._detached_mode:
            # Re-fit after the resize event has updated the viewport so the map
            # scales instead of exposing QGraphicsView scroll bars.
            QTimer.singleShot(0, self.fit_map)

    def text(self, key: str, **values: object) -> str:
        return self.translate(key, **values)

    def set_live_metric_overlay(
        self,
        metric_key: str,
        data: dict[str, dict[str, object]] | None,
        scale: int,
    ) -> None:
        """Update the optional public-data metric layer without changing map layout."""
        key = str(metric_key or "").strip()
        normalized = {
            str(system).strip().upper(): dict(value)
            for system, value in (data or {}).items()
            if str(system).strip() and isinstance(value, dict)
        }
        new_scale = max(25, min(250, int(scale)))
        if (key, normalized, new_scale) == (self._live_metric_key, self._live_metric_data, self._live_metric_scale):
            return
        self._live_metric_key = key
        self._live_metric_data = normalized
        self._live_metric_scale = new_scale
        self.render_map(fit=False)

    def set_adm_details(self, data: dict[str, dict[str, object]] | None) -> None:
        normalized = {
            str(system).strip().upper(): dict(value)
            for system, value in (data or {}).items()
            if str(system).strip() and isinstance(value, dict)
        }
        if normalized == self._adm_data:
            return
        self._adm_data = normalized
        self.render_map(fit=False)

    @staticmethod
    def _format_adm_component(value: object) -> str:
        try:
            return f"{float(value):.1f}"
        except (TypeError, ValueError):
            return "--"

    def _adm_tooltip(self, system: str, entry: dict[str, object]) -> str:
        indexes = entry.get("indexes", {})
        indexes = indexes if isinstance(indexes, dict) else {}
        return self.text(
            "map_metric_adm_tooltip",
            system=system,
            adm=self._format_adm_component(entry.get("adm", entry.get("value"))),
            military=self._format_adm_component(indexes.get("military")),
            industry=self._format_adm_component(indexes.get("industry")),
            strategic=self._format_adm_component(indexes.get("strategic")),
        )

    def set_sovereignty_overlay(
        self,
        data: dict[str, dict[str, object]] | None,
        blue_alliance_ids: set[int] | None = None,
    ) -> None:
        normalized = {
            str(system).strip().upper(): dict(value)
            for system, value in (data or {}).items()
            if str(system).strip() and isinstance(value, dict)
        }
        blue_ids = {int(value) for value in (blue_alliance_ids or set()) if int(value) > 0}
        if normalized == self._sovereignty_data and blue_ids == self._blue_sovereignty_alliance_ids:
            return
        self._sovereignty_data = normalized
        self._blue_sovereignty_alliance_ids = blue_ids
        self.render_map(fit=False)

    def set_wormhole_connections(self, connections: list[dict[str, object]] | None) -> None:
        normalized = [dict(item) for item in (connections or []) if isinstance(item, dict)]
        if normalized == self._wormhole_connections:
            return
        self._wormhole_connections = normalized
        self.render_map(fit=False)

    def set_pathfinder_connections(self, connections: list[dict[str, object]] | None) -> None:
        normalized = [dict(item) for item in (connections or []) if isinstance(item, dict)]
        if normalized == self._pathfinder_connections:
            return
        self._pathfinder_connections = normalized
        self.render_map(fit=False)

<<<<<<< HEAD
    def set_environmental_overlays(
        self,
        incursions: list[dict[str, object]] | None,
        storms: list[dict[str, object]] | None,
    ) -> None:
        normalized_incursions = [
            dict(item) for item in (incursions or []) if isinstance(item, dict)
        ]
        normalized_storms = [
            dict(item) for item in (storms or []) if isinstance(item, dict)
        ]
        if (
            normalized_incursions == self._incursions
            and normalized_storms == self._metaliminal_storms
        ):
            return
        self._incursions = normalized_incursions
        self._metaliminal_storms = normalized_storms
        self.render_map(fit=False)

    def _incursions_by_system(self) -> dict[str, list[dict[str, object]]]:
        result: dict[str, list[dict[str, object]]] = {}
        for row in self._incursions:
            systems = row.get("systems", [])
            if not isinstance(systems, list):
                systems = []
            values = {
                str(system).strip().upper()
                for system in systems
                if str(system).strip()
            }
            staging = str(row.get("staging_system", "") or "").strip().upper()
            if staging:
                values.add(staging)
            for system in values:
                result.setdefault(system, []).append(row)
        return result

    def _storms_by_system(self) -> dict[str, list[dict[str, object]]]:
        result: dict[str, list[dict[str, object]]] = {}
        for raw in self._metaliminal_storms:
            center = str(raw.get("system", "") or "").strip().upper()
            if center not in self.data.systems:
                continue
            for system, distance in self.data.systems_within_jumps(center, 3).items():
                row = dict(raw)
                row["distance"] = int(distance)
                row["strength"] = "strong" if int(distance) <= 1 else "weak"
                result.setdefault(system, []).append(row)
        return result

    @staticmethod
    def _storm_color(storm_type: str) -> QColor:
        colors = {
            "Electric": QColor("#76d7ff"),
            "Gamma": QColor("#b48cff"),
            "Exotic": QColor("#65d69b"),
            "Plasma": QColor("#ff8b5c"),
        }
        return colors.get(str(storm_type or "").title(), QColor("#b7c3bd"))

    def _storm_tooltip(self, system: str, row: dict[str, object]) -> str:
        storm_type = str(row.get("type", "") or "").title()
        strength = str(row.get("strength", "strong") or "strong").casefold()
        value_index = 1 if strength == "strong" else 2
        effects: list[str] = []
        for effect_key, strong_value, weak_value in METALIMINAL_STORM_EFFECTS.get(storm_type, ()): 
            value = strong_value if value_index == 1 else weak_value
            if not value:
                continue
            label = self.text(f"map_storm_effect_{effect_key}")
            display_value = self.text("map_storm_effect_yes") if value == "yes" else value
            effects.append(f"{label}: {display_value}")
        return self.text(
            "map_storm_tooltip",
            system=system,
            name=str(row.get("name", "") or storm_type),
            type=storm_type,
            center=str(row.get("system", "") or "").upper(),
            strength=self.text(
                "map_storm_strength_strong" if strength == "strong" else "map_storm_strength_weak"
            ),
            distance=int(row.get("distance", 0) or 0),
            report=str(row.get("last_report", "") or "—"),
            hours=int(row.get("hours_in_system", 0) or 0),
            reporter=str(row.get("reported_by", "") or "—"),
            effects="; ".join(effects) or "—",
        )

    def _incursion_tooltip(self, system: str, row: dict[str, object]) -> str:
        try:
            influence = max(0.0, min(1.0, float(row.get("influence", 0.0) or 0.0))) * 100.0
        except (TypeError, ValueError):
            influence = 0.0
        return self.text(
            "map_incursion_tooltip",
            system=system,
            state=str(row.get("state", "") or "—"),
            influence=f"{influence:.0f}%",
            staging=str(row.get("staging_system", "") or "—"),
            faction=str(row.get("faction_name", "") or row.get("faction_id", "") or "—"),
            constellation=str(
                row.get("constellation_name", "")
                or row.get("constellation_id", "")
                or "—"
            ),
            boss=self.text(
                "map_incursion_boss_available"
                if bool(row.get("has_boss", False))
                else "map_incursion_boss_unavailable"
            ),
        )

    def _map_icon_pixmap(self, icon_name: str, tint_color: QColor | None = None) -> QPixmap:
        tint_key = tint_color.name() if tint_color is not None else ""
        cache_key = f"{icon_name}:{tint_key}"
        cached = self._map_icon_pixmaps.get(cache_key)
        if cached is not None:
            return cached
        path = resource_path("resources", "map_icons", f"{icon_name}.png")
        pixmap = QPixmap(str(path))
        if tint_color is not None and not pixmap.isNull():
            tinted = QPixmap(pixmap.size())
            tinted.fill(Qt.GlobalColor.transparent)
            painter = QPainter(tinted)
            painter.drawPixmap(0, 0, pixmap)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
            painter.fillRect(tinted.rect(), QColor(tint_color))
            painter.end()
            pixmap = tinted
        self._map_icon_pixmaps[cache_key] = pixmap
        return pixmap

    def _draw_map_icon_badge(
        self,
        point: QPointF,
        icon_name: str,
        tooltip: str,
        *,
        offset_x: float,
        offset_y: float,
        size: float,
        ring_color: QColor | None = None,
        ring_style: Qt.PenStyle = Qt.PenStyle.SolidLine,
        ring_alpha: int = 220,
        z_value: float = 14.0,
        fallback_symbol: str = "◆",
        tint_color: QColor | None = None,
    ) -> QGraphicsItem:
        target_size = max(6.0, float(size))
        center_x = point.x() + float(offset_x)
        center_y = point.y() + float(offset_y)
        pixmap = self._map_icon_pixmap(icon_name, tint_color)
        if not pixmap.isNull() and pixmap.width() > 0:
            item = self.scene.addPixmap(pixmap)
            item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
            factor = target_size / float(max(1, pixmap.width()))
            item.setScale(factor)
            item.setPos(center_x - target_size * 0.5, center_y - target_size * 0.5)
            item.setToolTip(tooltip)
            item.setZValue(z_value)
            icon_item: QGraphicsItem = item
        else:
            font = QFont("Segoe UI Symbol")
            font.setPointSizeF(max(7.0, target_size * 0.72))
            font.setBold(True)
            text_item = self.scene.addSimpleText(fallback_symbol, font)
            text_item.setBrush(QBrush(ring_color or QColor("#e7eee9")))
            rect = text_item.boundingRect()
            text_item.setPos(center_x - rect.width() * 0.5, center_y - rect.height() * 0.5)
            text_item.setToolTip(tooltip)
            text_item.setZValue(z_value)
            icon_item = text_item

        if ring_color is not None:
            color = QColor(ring_color)
            color.setAlpha(max(20, min(255, int(ring_alpha))))
            radius = target_size * 0.54
            pen = QPen(color, max(0.8, target_size * 0.075))
            pen.setStyle(ring_style)
            ring = self.scene.addEllipse(
                center_x - radius, center_y - radius,
                radius * 2.0, radius * 2.0,
                pen, QBrush(Qt.BrushStyle.NoBrush),
            )
            ring.setToolTip(tooltip)
            ring.setZValue(z_value - 0.02)
        return icon_item

    def _tactical_badge_layout(
        self,
        index: int,
        total: int,
        anchor_radius: float,
        *,
        size_factor: float,
    ) -> tuple[float, float, float]:
        """Return a stable non-overlapping slot for tactical map emblems.

        Incursion, storm and Thera/Turnur emblems share this layout so adding a
        new tactical category cannot silently pile icons on top of one another.
        Global scale/offset/spacing values live in the existing map calibration
        profile and therefore persist with the rest of the map adjustments.
        """
        count = max(1, int(total))
        slot = max(0, min(int(index), count - 1))
        icon_scale = max(0.35, float(self.calibration_controls["tactical_icon_scale"].value()))
        spacing = max(0.5, float(self.calibration_controls["tactical_icon_spacing"].value()))
        global_x = float(self.calibration_controls["tactical_icon_offset_x"].value())
        global_y = float(self.calibration_controls["tactical_icon_offset_y"].value())
        icon_size = max(8.0, float(anchor_radius) * float(size_factor) * icon_scale)

        # One to four symbols use a top semicircle, keeping labels below the
        # node readable. Larger clusters fan around a complete second ring.
        if count == 1:
            angles = (-62.0,)
        elif count == 2:
            angles = (-138.0, -42.0)
        elif count == 3:
            angles = (-150.0, -90.0, -30.0)
        elif count == 4:
            angles = (-165.0, -115.0, -65.0, -15.0)
        else:
            angles = tuple(-90.0 + 360.0 * item / count for item in range(count))
        angle = math.radians(angles[slot])
        cluster_radius = (float(anchor_radius) * (2.15 + 0.18 * max(0, count - 1)) + icon_size * 0.34) * spacing
        return (
            math.cos(angle) * cluster_radius + global_x,
            math.sin(angle) * cluster_radius + global_y,
            icon_size,
        )

    def _draw_incursion_badge(
        self, point: QPointF, tooltip: str, *, offset_x: float, offset_y: float, size: float, z_value: float
    ) -> QGraphicsItem:
        return self._draw_map_icon_badge(
            point, "incursion_skull", tooltip,
            offset_x=offset_x, offset_y=offset_y, size=size,
            ring_color=QColor("#ef5b5b"), ring_alpha=205, z_value=z_value,
            fallback_symbol="☠",
        )

    def _draw_storm_badge(
        self, point: QPointF, row: dict[str, object], tooltip: str, *, offset_x: float, offset_y: float, size: float, z_value: float
    ) -> QGraphicsItem:
        strength = str(row.get("strength", "strong") or "strong").casefold()
        color = self._storm_color(str(row.get("type", "") or ""))
        return self._draw_map_icon_badge(
            point, "storm_lightning", tooltip,
            offset_x=offset_x, offset_y=offset_y, size=size,
            ring_color=color,
            ring_style=(Qt.PenStyle.SolidLine if strength == "strong" else Qt.PenStyle.DashLine),
            ring_alpha=(235 if strength == "strong" else 145),
            z_value=z_value, fallback_symbol="🌩",
        )

    def _draw_wormhole_alert_badge(
        self,
        point: QPointF,
        ring_radius: float,
        hub: str,
        tooltip: str,
        z_value: float,
        *,
        offset_x: float | None = None,
        offset_y: float | None = None,
        size: float | None = None,
    ) -> QGraphicsItem:
        accent = QColor("#f4d35e") if hub == "Thera" else QColor("#e5383b")
        target_size = max(8.0, float(size) if size is not None else ring_radius * 0.92)
        return self._draw_map_icon_badge(
            point, "wormhole_alert", tooltip,
            offset_x=(ring_radius * 0.66 if offset_x is None else float(offset_x)),
            offset_y=(-ring_radius * 0.74 if offset_y is None else float(offset_y)),
            size=target_size, ring_color=accent, ring_alpha=235,
            z_value=z_value, fallback_symbol="⚠", tint_color=accent,
        )

=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    @staticmethod
    def _duration_text(seconds: float) -> str:
        value = max(0, int(seconds))
        hours, remainder = divmod(value, 3600)
        minutes = remainder // 60
        return f"{hours}h {minutes:02d}m" if hours else f"{minutes}m"

    def _live_metric_tooltip(self, system: str, entry: dict[str, object]) -> str:
        key = self._live_metric_key
        count = int(float(entry.get("count", entry.get("value", 0)) or 0))
        if key == "npc_kills":
            return self.text("map_metric_npc_tooltip", system=system, count=count)
        if key == "ship_jumps":
            return self.text("map_metric_jumps_tooltip", system=system, count=count)
        if key == "ship_kills":
            return self.text("map_metric_ship_kills_tooltip", system=system, count=count)
        if key == "pod_kills":
            return self.text("map_metric_pod_kills_tooltip", system=system, count=count)
        if key == "adm":
            return self._adm_tooltip(system, entry)
        if key == "skyhooks":
            now = time.time()
            rows = entry.get("skyhooks", [])
            rows = rows if isinstance(rows, list) else []
            details = []
            for row in rows[:8]:
                if not isinstance(row, dict):
                    continue
                start = row.get("start")
                end = row.get("end")
                try:
                    start_value = float(start) if start is not None else None
                    end_value = float(end) if end is not None else None
                except (TypeError, ValueError):
                    start_value = end_value = None
                if start_value is not None and start_value > now:
                    status = self.text("map_metric_skyhook_in", duration=self._duration_text(start_value - now))
                elif end_value is not None and end_value > now:
                    status = self.text("map_metric_skyhook_for", duration=self._duration_text(end_value - now))
                else:
                    status = self.text("map_metric_skyhook_now")
                details.append(status)
            return self.text(
                "map_metric_skyhooks_tooltip", system=system, count=count, details="; ".join(details)
            )
        return system

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        self.toolbar_widget = QWidget(self)
        toolbar = QHBoxLayout(self.toolbar_widget)
        toolbar.setContentsMargins(0, 0, 0, 0)
        self.universe_button = QToolButton()
        self.universe_button.setText("🌌")
        self.universe_button.setCheckable(True)
        self.universe_button.setFixedSize(30, 26)
        self.universe_button.setAutoRaise(False)
        self.region_label = QLabel()
        self.region_combo = NoWheelComboBox()
<<<<<<< HEAD
        region_names = self.data.region_names()
        for region in region_names:
=======
        self.region_combo.setMinimumWidth(92)
        self.region_combo.setMaximumWidth(155)
        for region in self.data.region_names():
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            self.region_combo.addItem(region, region)
        # Region names such as "The Kalevala Expanse" must remain readable.
        # Keep enough fixed toolbar width for the longest normal region name
        # instead of allowing the combo to collapse to a few characters.
        longest_region = max(
            (self.region_combo.fontMetrics().horizontalAdvance(name) for name in region_names),
            default=120,
        )
        region_combo_width = max(220, min(320, longest_region + 56))
        # This toolbar is reparented into MainWindow.  A mere minimum width can
        # still be violated when the parent layout compresses the embedded
        # toolbar, which is why 1.0.12 could show only "Tener".  Make the
        # selector genuinely fixed and give the toolbar its own minimum hint.
        self.region_combo.setFixedWidth(region_combo_width)
        self.region_combo.setMinimumContentsLength(14)
        self.region_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.region_combo.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.search_edit = QLineEdit()
        self.search_edit.setMinimumWidth(78)
        self.search_edit.setMaximumWidth(180)
        completer = QCompleter(sorted(self.data.systems, key=str.casefold), self.search_edit)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        self.search_edit.setCompleter(completer)
        self.search_button = QPushButton()
        self.fit_button = QPushButton()
        self.refresh_button = QPushButton()
        self.map_help_button = QToolButton()
        self.map_help_button.setText("?")
        self.map_help_button.setFixedSize(24, 24)
        self.map_help_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.map_help_button.setCursor(Qt.CursorShape.WhatsThisCursor)
        self.map_help_button.setStyleSheet(
            "QToolButton { background: rgba(15, 28, 21, 205); color: #e7eee9; "
            "border: 1px solid #638271; border-radius: 12px; font-weight: 800; padding: 0; }"
            "QToolButton:hover { background: rgba(43, 75, 57, 235); border-color: #d8b65a; }"
        )
        self.calibration_toggle = QToolButton()
        self.calibration_toggle.setCheckable(True)
        self.calibration_toggle.setArrowType(Qt.ArrowType.RightArrow)
        toolbar.addWidget(self.universe_button)
        toolbar.addWidget(self.region_label)
        toolbar.addWidget(self.region_combo)
        toolbar.addWidget(self.search_edit)
        toolbar.addWidget(self.search_button)
        toolbar.addWidget(self.fit_button)
        toolbar.addWidget(self.refresh_button)
        toolbar.addStretch(1)
        toolbar.addWidget(self.map_help_button)
        # Reserve enough space for the non-collapsible region selector plus the
        # compact search/actions.  This survives the later MainWindow reparent.
        self.toolbar_widget.setMinimumWidth(region_combo_width + 430)
        self.toolbar_widget.setSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Fixed)
        root.addWidget(self.toolbar_widget)

        self.calibration_group = QGroupBox()
        calibration_layout = QGridLayout(self.calibration_group)
        self.calibration_controls: dict[str, QDoubleSpinBox] = {}
        specs = (
            ("system_radius", 2.0, 30.0, 0.5),
            ("system_font", 5.0, 32.0, 0.5),
            ("system_label_x", -80.0, 80.0, 1.0),
            ("system_label_y", -80.0, 80.0, 1.0),
            ("region_radius", 3.0, 40.0, 0.5),
            ("region_font", 5.0, 36.0, 0.5),
            ("region_label_x", -100.0, 100.0, 1.0),
            ("region_label_y", -100.0, 100.0, 1.0),
            ("adm_font", 5.0, 24.0, 0.5),
            ("adm_label_x", -100.0, 100.0, 1.0),
            ("adm_label_y", -100.0, 100.0, 1.0),
            ("gate_width", 0.2, 8.0, 0.1),
            ("marker_scale", 0.4, 4.0, 0.1),
            ("tactical_icon_scale", 0.35, 2.5, 0.05),
            ("tactical_icon_offset_x", -120.0, 120.0, 1.0),
            ("tactical_icon_offset_y", -120.0, 120.0, 1.0),
            ("tactical_icon_spacing", 0.5, 3.0, 0.05),
            ("label_min_zoom", 0.0, 5.0, 0.05),
        )
        for index, (key, minimum, maximum, step) in enumerate(specs):
            label = QLabel()
            label.setProperty("calibrationKey", key)
            spin = NoWheelDoubleSpinBox()
            spin.setRange(minimum, maximum)
            spin.setDecimals(2)
            spin.setSingleStep(step)
            self.calibration_controls[key] = spin
            spin.setMinimumWidth(92)
            row = index
            calibration_layout.addWidget(label, row, 0)
            calibration_layout.addWidget(spin, row, 1)
        self.calibration_reset_button = QPushButton()
        self.calibration_metrics_label = QLabel()
        self.calibration_metrics_label.setWordWrap(True)
        calibration_layout.addWidget(self.calibration_reset_button, len(specs), 0, 1, 2)
        # The former region/system summary consumed a full line without being an
        # adjustment. Keep the object for compatibility with update helpers but
        # do not place it in the visible calibration panel.
        self.calibration_metrics_label.hide()
        calibration_layout.setColumnStretch(0, 1)
        self.calibration_group.hide()

        splitter = QSplitter(Qt.Orientation.Horizontal)
        self.map_splitter = splitter
        self.scene = QGraphicsScene(self)
        self.view = InteractiveMapView()
        self.view.setScene(self.scene)
        splitter.addWidget(self.view)

        side_scroll = QScrollArea()
        self.side_scroll = side_scroll
        side_scroll.setWidgetResizable(True)
        side_scroll.setFrameShape(QFrame.Shape.NoFrame)
        side_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        side_scroll.setMinimumWidth(0)
        side_scroll.setMaximumWidth(16777215)
        side = QWidget()
        self.side_panel_widget = side
        side.setMinimumWidth(0)
        side_layout = QVBoxLayout(side)
        side_layout.setContentsMargins(5, 0, 4, 0)
        side_layout.setSpacing(3)

        self.layers_group = QGroupBox()
        layers = QVBoxLayout(self.layers_group)
        layers.setContentsMargins(8, 9, 8, 7)
        layers.setSpacing(2)
        self.show_gates = QCheckBox()
        self.show_labels = QCheckBox()
        self.show_security = QCheckBox()
        self.show_sovereignty = QCheckBox()
<<<<<<< HEAD
        self.show_incursions = QCheckBox()
        self.show_storms = QCheckBox()
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        self.show_characters = QCheckBox()
        self.show_escalations = QCheckBox()
        self.show_route = QCheckBox()
        self.show_pharolux = QCheckBox()
        self.show_all_pharolux = QCheckBox()
        self.show_intel = QCheckBox()
        self.show_danger = QCheckBox()
        self.show_jump_range = QCheckBox()
        self.accumulate_jump_ranges = QCheckBox()
        self.clear_jump_ranges_button = QPushButton()
        self.clear_jump_ranges_button.setObjectName("secondaryButton")
        self.follow_active_character = QCheckBox()
        for widget in (
            self.show_gates,
            self.show_labels,
            self.show_security,
            self.show_sovereignty,
<<<<<<< HEAD
            self.show_incursions,
            self.show_storms,
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            self.show_characters,
            self.show_escalations,
            self.show_route,
            self.show_pharolux,
            self.show_all_pharolux,
            self.show_intel,
            self.show_danger,
            self.show_jump_range,
            self.accumulate_jump_ranges,
            self.follow_active_character,
        ):
            layers.addWidget(widget)
        layers.addWidget(self.clear_jump_ranges_button)
        self.layers_toggle = self._collapsible_button(self.layers_group, False)
        side_layout.addWidget(self.layers_toggle)
        side_layout.addWidget(self.layers_group)

        self.expansion_group = QGroupBox()
        expansion_form = QFormLayout(self.expansion_group)
        expansion_form.setContentsMargins(8, 9, 8, 7)
        self.external_depth_spin = NoWheelSpinBox()
        self.external_depth_spin.setRange(0, 6)
        self.auto_expand_danger = QCheckBox()
        expansion_form.addRow(self.external_depth_spin)
        expansion_form.addRow(self.auto_expand_danger)
        self.expansion_toggle = self._collapsible_button(self.expansion_group, False)
        side_layout.addWidget(self.expansion_toggle)
        side_layout.addWidget(self.expansion_group)

        self.selection_group = QGroupBox()
        selection_layout = QVBoxLayout(self.selection_group)
        selection_layout.setContentsMargins(8, 9, 8, 7)
        selection_layout.setSpacing(4)
        self.selection_title = QLabel()
        self.selection_title.setObjectName("mapSelectionTitle")
        font = QFont()
        font.setBold(True)
        font.setPointSize(11)
        self.selection_title.setFont(font)
        self.selection_details = QLabel()
        self.selection_details.setWordWrap(True)
        self.set_origin_button = QPushButton()
        self.set_temporary_button = QPushButton()
        self.set_esi_button = QPushButton()
        self.add_favorite_button = QPushButton()
        self.select_escalation_button = QPushButton()
        selection_layout.addWidget(self.selection_title)
        selection_layout.addWidget(self.selection_details)
        for button in (
            self.set_origin_button,
            self.set_temporary_button,
            self.set_esi_button,
            self.add_favorite_button,
            self.select_escalation_button,
        ):
            selection_layout.addWidget(button)
        self.selection_toggle = self._collapsible_button(self.selection_group, False)
        side_layout.addWidget(self.selection_toggle)
        side_layout.addWidget(self.selection_group)

        self.route_legend_group = QGroupBox()
        legend_layout = QVBoxLayout(self.route_legend_group)
        legend_layout.setContentsMargins(8, 9, 8, 7)
        legend_layout.setSpacing(2)
        self.route_legend_label = QLabel()
        self.route_legend_label.setWordWrap(True)
        self.route_plan_checkbox = QCheckBox()
        self.route_current_checkbox = QCheckBox()
        self.route_ansiblex_checkbox = QCheckBox()
        legend_layout.addWidget(self.route_legend_label)
        legend_layout.addWidget(self.route_plan_checkbox)
        legend_layout.addWidget(self.route_current_checkbox)
        legend_layout.addWidget(self.route_ansiblex_checkbox)
        self.route_gate_label = QLabel()
        legend_layout.addWidget(self.route_gate_label)
        self.route_gate_container = QWidget()
        self.route_gate_layout = QVBoxLayout(self.route_gate_container)
        self.route_gate_layout.setContentsMargins(10, 0, 0, 0)
        self.route_gate_layout.setSpacing(1)
        legend_layout.addWidget(self.route_gate_container)
        self.clear_routes_button = QPushButton()
        self.clear_routes_button.setObjectName("dangerButton")
        legend_layout.addWidget(self.clear_routes_button)
        self.route_legend_toggle = self._collapsible_button(self.route_legend_group, False)
        side_layout.addWidget(self.route_legend_toggle)
        side_layout.addWidget(self.route_legend_group)

        # Visual calibration belongs to the compact control panel.  This keeps
        # all controls inside PEARL while the detached host remains map-only.
        self.calibration_toggle.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        side_layout.addWidget(self.calibration_toggle)
        side_layout.addWidget(self.calibration_group)

        side_layout.addStretch(1)
        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        side_layout.addWidget(self.status_label)
        side_scroll.setWidget(side)
        splitter.addWidget(side_scroll)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 0)
        splitter.setChildrenCollapsible(True)
        splitter.setSizes([980, 0])
        root.addWidget(splitter, 1)

    def set_escalation_monitoring_systems(self, systems: object) -> None:
        self.view.set_context_escalation_monitored_systems(systems)

    def take_compact_controls(self) -> QWidget:
        """Move map controls into PEARL's shared route sidebar."""
        if self.side_scroll.widget() is self.side_panel_widget:
            self.side_scroll.takeWidget()
        self.side_scroll.hide()
        self.map_splitter.setSizes([1, 0])
        self.side_panel_widget.setParent(None)
        self.side_panel_widget.setMaximumWidth(16777215)
        # Inherit the responsive application font instead of pinning this
        # dense panel to a fixed 9 pt size.
        self.side_panel_widget.setStyleSheet("")
        # Every selected-system action already exists in the map context menu.
        # Hiding this duplicate group keeps the route sidebar compact.
        self.selection_toggle.hide()
        self.selection_group.hide()
        self.status_label.hide()
        return self.side_panel_widget

    def _collapsible_button(self, group: QGroupBox, expanded: bool) -> QToolButton:
        button = QToolButton()
        button.setCheckable(True)
        button.setChecked(bool(expanded))
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        button.setArrowType(Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow)
        group.setVisible(bool(expanded))

        def toggle(checked: bool) -> None:
            group.setVisible(bool(checked))
            button.setArrowType(Qt.ArrowType.DownArrow if checked else Qt.ArrowType.RightArrow)
            if not checked:
                return

            def reveal() -> None:
                parent = group.parentWidget()
                while parent is not None and not isinstance(parent, QScrollArea):
                    parent = parent.parentWidget()
                if isinstance(parent, QScrollArea):
                    parent.ensureWidgetVisible(group, 0, 72)
                    bar = parent.verticalScrollBar()
                    bar.setValue(min(bar.maximum(), bar.value() + 64))

            QTimer.singleShot(0, reveal)

        button.toggled.connect(toggle)
        return button

    def _request_full_refresh(self) -> None:
        """Redraw cached layers immediately, then ask the host to refresh data sources."""
        self.sync_dynamic_state(force=True)
        self.refreshAllRequested.emit()

    def _connect_signals(self) -> None:
        self.universe_button.clicked.connect(self._show_universe_from_user)
        self.region_combo.currentIndexChanged.connect(self._on_region_changed)
        self.region_combo.activated.connect(lambda _index: self.manualRegionSelected.emit())
        self.search_button.clicked.connect(self.search_system)
        self.search_edit.returnPressed.connect(self.search_system)
        self.fit_button.clicked.connect(self.fit_map)
        self.refresh_button.clicked.connect(self._request_full_refresh)
        self.calibration_toggle.toggled.connect(self._toggle_calibration)
        self.calibration_reset_button.clicked.connect(self._reset_calibration)
        self.view.zoomChanged.connect(self._on_zoom_changed)
        self.view.systemHovered.connect(self._on_system_hovered)
        self.view.systemClicked.connect(self.select_system)
        self.view.systemDoubleClicked.connect(self._double_click_system)
        self.view.regionClicked.connect(self._show_region_from_user)
        self.view.setOriginRequested.connect(self.setOriginRequested.emit)
        self.view.setTemporaryDestinationRequested.connect(self.setTemporaryDestinationRequested.emit)
        self.view.quickJumpRequested.connect(self.quickJumpRequested.emit)
        self.view.findPharoluxRequested.connect(self.findPharoluxRequested.emit)
        self.view.jumpRangeRequested.connect(self.show_jump_range_simulation)
        self.view.clearJumpRangesRequested.connect(self.clear_jump_range_simulations)
        self.view.setEsiDestinationRequested.connect(self.setEsiDestinationRequested.emit)
        self.view.setDestinationForCharacterRequested.connect(
            self.setDestinationForCharacterRequested.emit
        )
        self.view.setAnsiblexEndpointRequested.connect(
            self.setAnsiblexEndpointRequested.emit
        )
        self.view.removeAnsiblexRequested.connect(self.removeAnsiblexRequested.emit)
        self.view.disableAnsiblexRequested.connect(self.disableAnsiblexRequested.emit)
        self.view.addFavoriteRequested.connect(self.addFavoriteRequested.emit)
        self.view.toggleEscalationMonitoringRequested.connect(
            self.toggleEscalationMonitoringRequested.emit
        )
        self.view.selectEscalationRequested.connect(self.selectEscalationRequested.emit)
        self.view.completeEscalationRequested.connect(
            self.completeEscalationRequested.emit
        )
        self.view.marketOfferActionRequested.connect(
            self.marketOfferActionRequested.emit
        )
        self.set_origin_button.clicked.connect(lambda: self._emit_selected(self.setOriginRequested))
        self.set_temporary_button.clicked.connect(
            lambda: self._emit_selected(self.setTemporaryDestinationRequested)
        )
        self.set_esi_button.clicked.connect(lambda: self._emit_selected(self.setEsiDestinationRequested))
        self.add_favorite_button.clicked.connect(lambda: self._emit_selected(self.addFavoriteRequested))
        self.select_escalation_button.clicked.connect(
            lambda: self._emit_selected(self.selectEscalationRequested)
        )
        for checkbox in (
            self.show_gates,
            self.show_labels,
            self.show_security,
            self.show_sovereignty,
<<<<<<< HEAD
            self.show_incursions,
            self.show_storms,
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            self.show_characters,
            self.show_escalations,
            self.show_route,
            self.show_pharolux,
            self.show_all_pharolux,
            self.show_intel,
            self.show_danger,
            self.show_jump_range,
            self.accumulate_jump_ranges,
            self.follow_active_character,
            self.auto_expand_danger,
        ):
            checkbox.toggled.connect(self._on_option_changed)
        self.external_depth_spin.valueChanged.connect(self._on_option_changed)
        self.clear_jump_ranges_button.clicked.connect(self.clear_jump_range_simulations)
        self.clear_routes_button.clicked.connect(self.clearRoutesRequested.emit)
        for checkbox in (
            self.route_plan_checkbox,
            self.route_current_checkbox,
            self.route_ansiblex_checkbox,
        ):
            checkbox.toggled.connect(self._on_route_visibility_changed)
        for spin in self.calibration_controls.values():
            spin.valueChanged.connect(self._on_calibration_changed)


    def _on_system_hovered(self, system: str) -> None:
        self.highlight_system(system)
        self.systemHovered.emit(system)

    def highlight_system(self, system: str) -> None:
        self.highlight_systems((system,) if str(system or "").strip() else ())

    def highlight_systems(self, systems: object) -> None:
        for item in self._hover_highlight_items:
            try:
                self.scene.removeItem(item)
            except RuntimeError:
                pass
        self._hover_highlight_items.clear()
        values = systems if isinstance(systems, (list, tuple, set)) else ()
        for value in values:
            normalized = str(value or "").strip().upper()
            node = self._node_items.get(normalized)
            if node is None:
                continue
            rect = node.sceneBoundingRect().adjusted(-11.0, -11.0, 11.0, 11.0)
            halo = self.scene.addEllipse(
                rect,
                QPen(QColor(205, 210, 208, 190), 2.2),
                QBrush(QColor(150, 155, 153, 70)),
            )
            halo.setZValue(250)
            self._hover_highlight_items.append(halo)

    def _settings(self) -> dict[str, object]:
        settings = self.config.get("map_settings", {})
        return dict(settings) if isinstance(settings, dict) else {}

    def _calibration_values(self) -> dict[str, float]:
        return {
            key: float(spin.value()) for key, spin in self.calibration_controls.items()
        }

    def _restore_settings(self) -> None:
        settings = self._settings()
        region = str(settings.get("region", "__universe__"))
        if region == "__universe__":
            self.region_combo.setCurrentIndex(-1)
            self.universe_button.setChecked(True)
        else:
            index = self.region_combo.findData(region)
            self.region_combo.setCurrentIndex(index if index >= 0 else -1)
            self.universe_button.setChecked(index < 0)
        defaults = {
            self.show_gates: True,
            self.show_labels: True,
            self.show_security: True,
            self.show_sovereignty: False,
<<<<<<< HEAD
            self.show_incursions: True,
            self.show_storms: True,
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            self.show_characters: True,
            self.show_escalations: True,
            self.show_route: True,
            self.show_pharolux: True,
            self.show_all_pharolux: False,
            self.show_intel: True,
            self.show_danger: True,
            self.show_jump_range: False,
            self.accumulate_jump_ranges: False,
            self.follow_active_character: False,
            self.auto_expand_danger: True,
        }
        keys = {
            self.show_gates: "gates",
            self.show_labels: "labels",
            self.show_security: "security",
            self.show_sovereignty: "sovereignty",
<<<<<<< HEAD
            self.show_incursions: "incursions",
            self.show_storms: "storms",
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            self.show_characters: "characters",
            self.show_escalations: "escalations",
            self.show_route: "route",
            self.show_pharolux: "pharolux",
            self.show_all_pharolux: "all_pharolux",
            self.show_intel: "intel",
            self.show_danger: "danger",
            self.show_jump_range: "jump_range",
            self.accumulate_jump_ranges: "accumulate_jump_ranges",
            self.follow_active_character: "follow_active",
            self.auto_expand_danger: "auto_expand_danger",
        }
        for widget, default in defaults.items():
            widget.setChecked(bool(settings.get(keys[widget], default)))
        self.external_depth_spin.setValue(int(settings.get("external_depth", 0) or 0))
        raw_simulations = settings.get("jump_range_simulations", [])
        self._jump_range_simulations = (
            [dict(item) for item in raw_simulations if isinstance(item, dict)]
            if isinstance(raw_simulations, list) else []
        )
        calibration = settings.get("calibration", {})
        if not isinstance(calibration, dict):
            calibration = {}
        for key, spin in self.calibration_controls.items():
            spin.setValue(float(calibration.get(key, self.CALIBRATION_DEFAULTS[key])))
        route_visibility = settings.get("route_visibility", {})
        if not isinstance(route_visibility, dict):
            route_visibility = {}
        self.route_plan_checkbox.setChecked(bool(route_visibility.get("plan", True)))
        self.route_current_checkbox.setChecked(bool(route_visibility.get("current", True)))
        self.route_ansiblex_checkbox.setChecked(bool(route_visibility.get("ansiblex", True)))
        raw_gate_visibility = route_visibility.get("gate_routes", {})
        self._route_gate_visibility = (
            {str(name): bool(visible) for name, visible in raw_gate_visibility.items()}
            if isinstance(raw_gate_visibility, dict) else {}
        )
        self.calibration_toggle.setChecked(bool(settings.get("calibration_visible", False)))
        self._toggle_calibration(self.calibration_toggle.isChecked())

    def save_settings(self) -> None:
        if self._loading:
            return
        self.config.set(
            "map_settings",
            {
                "region": str(self.region_combo.currentData() or "__universe__"),
                "gates": self.show_gates.isChecked(),
                "labels": self.show_labels.isChecked(),
                "security": self.show_security.isChecked(),
                "sovereignty": self.show_sovereignty.isChecked(),
<<<<<<< HEAD
                "incursions": self.show_incursions.isChecked(),
                "storms": self.show_storms.isChecked(),
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
                "characters": self.show_characters.isChecked(),
                "escalations": self.show_escalations.isChecked(),
                "route": self.show_route.isChecked(),
                "pharolux": self.show_pharolux.isChecked(),
                "all_pharolux": self.show_all_pharolux.isChecked(),
                "intel": self.show_intel.isChecked(),
                "danger": self.show_danger.isChecked(),
                "jump_range": self.show_jump_range.isChecked(),
                "accumulate_jump_ranges": self.accumulate_jump_ranges.isChecked(),
                "jump_range_simulations": [dict(item) for item in self._jump_range_simulations],
                "follow_active": self.follow_active_character.isChecked(),
                "external_depth": self.external_depth_spin.value(),
                "auto_expand_danger": self.auto_expand_danger.isChecked(),
                "calibration_visible": self.calibration_toggle.isChecked(),
                "calibration": self._calibration_values(),
                "route_visibility": {
                    "plan": self.route_plan_checkbox.isChecked(),
                    "current": self.route_current_checkbox.isChecked(),
                    "ansiblex": self.route_ansiblex_checkbox.isChecked(),
                    "gate_routes": dict(self._route_gate_visibility),
                },
            },
        )

    def apply_translations(self) -> None:
        self.region_label.setText(self.text("map_region"))
        self.universe_button.setToolTip(self.text("map_universe_tooltip"))
        self.search_edit.setPlaceholderText(self.text("map_search_placeholder"))
        self.search_button.setText(self.text("map_search"))
        self.fit_button.setText(self.text("map_fit"))
        self.refresh_button.setText(self.text("map_refresh"))
        self.refresh_button.setToolTip(self.text("map_refresh_tooltip"))
        self.calibration_toggle.setText(self.text("map_calibration_toggle"))
        self.calibration_group.setTitle(self.text("map_calibration_title"))
        self.calibration_group.setToolTip(self.text("map_tactical_adjustments_tip"))
        calibration_keys = {
            "system_radius": "map_cal_system_radius",
            "system_font": "map_cal_system_font",
            "system_label_x": "map_cal_system_offset_x",
            "system_label_y": "map_cal_system_offset_y",
            "region_radius": "map_cal_region_radius",
            "region_font": "map_cal_region_font",
            "region_label_x": "map_cal_region_offset_x",
            "region_label_y": "map_cal_region_offset_y",
            "adm_font": "map_cal_adm_font",
            "adm_label_x": "map_cal_adm_offset_x",
            "adm_label_y": "map_cal_adm_offset_y",
            "gate_width": "map_cal_gate_width",
            "marker_scale": "map_cal_marker_scale",
            "tactical_icon_scale": "map_cal_tactical_icon_scale",
            "tactical_icon_offset_x": "map_cal_tactical_icon_offset_x",
            "tactical_icon_offset_y": "map_cal_tactical_icon_offset_y",
            "tactical_icon_spacing": "map_cal_tactical_icon_spacing",
            "label_min_zoom": "map_cal_label_min_zoom",
        }
        for label in self.calibration_group.findChildren(QLabel):
            key = str(label.property("calibrationKey") or "")
            if key in calibration_keys:
                label.setText(self.text(calibration_keys[key]))
        self.calibration_reset_button.setText(self.text("map_cal_reset"))
        self.layers_group.setTitle(self.text("map_layers"))
        self.show_gates.setText(self.text("map_layer_gates"))
        self.show_labels.setText(self.text("map_layer_labels"))
        self.show_security.setText(self.text("map_layer_security"))
        self.show_sovereignty.setText(self.text("map_layer_sovereignty"))
<<<<<<< HEAD
        self.show_incursions.setText(self.text("map_layer_incursions"))
        self.show_storms.setText(self.text("map_layer_storms"))
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        self.show_characters.setText(self.text("map_layer_characters"))
        self.show_escalations.setText(self.text("map_layer_escalations"))
        self.show_route.setText(self.text("map_layer_route"))
        self.show_pharolux.setText(self.text("map_layer_pharolux"))
        self.show_all_pharolux.setText(self.text("map_layer_all_pharolux"))
        self.show_intel.setText(self.text("map_layer_intel"))
        self.show_danger.setText(self.text("map_layer_danger"))
        self.show_jump_range.setText(self.text("map_layer_jump_range"))
        self.accumulate_jump_ranges.setText(self.text("map_accumulate_jump_ranges"))
        self.clear_jump_ranges_button.setText(self.text("map_clear_jump_ranges"))
        self.follow_active_character.setText(self.text("map_follow_active"))
        self.expansion_group.setTitle(self.text("map_expansion_group"))
        self.external_depth_spin.setPrefix(self.text("map_external_depth_prefix"))
        self.external_depth_spin.setSuffix(self.text("map_jumps_suffix"))
        self.auto_expand_danger.setText(self.text("map_auto_expand_danger"))
        self.layers_toggle.setText(self.text("map_layers"))
        self.expansion_toggle.setText(self.text("map_expansion_group"))
        self.selection_toggle.setText(self.text("map_selected_system"))
        self.route_legend_toggle.setText(self.text("map_route_legend"))
        self.route_legend_group.setTitle(self.text("map_route_legend"))
        self.route_legend_label.setText(self.text("map_route_legend_text"))
<<<<<<< HEAD
        self.map_help_button.setToolTip(
            self.text("map_overlay_help_tooltip")
            + "<br><br><i>" + self.text("map_tactical_adjustments_tip") + "</i>"
        )
=======
        self.view.set_help_tooltip(self.text("map_overlay_help_tooltip"))
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        self.route_plan_checkbox.setText(self.text("map_route_plan_layer"))
        self.route_current_checkbox.setText(self.text("map_route_current_layer"))
        self.route_ansiblex_checkbox.setText(self.text("map_route_ansiblex_layer"))
        self.route_gate_label.setText(self.text("map_route_gate_layers"))
        route_payload = self.route_provider()
        self._route_gate_signature = None
        self._sync_route_legend_routes(
            route_payload.get("gate_routes", {}) if isinstance(route_payload, dict) else {}
        )
        self.clear_routes_button.setText(self.text("map_clear_routes"))
        self.selection_group.setTitle(self.text("map_selected_system"))
        self.set_origin_button.setText(self.text("map_set_origin"))
        self.set_temporary_button.setText(self.text("map_calculate_temporary"))
        self.set_esi_button.setText(self.text("map_set_esi_destination"))
        self.add_favorite_button.setText(self.text("map_add_favorite"))
        self.select_escalation_button.setText(self.text("map_select_escalation"))
        self.view.setProperty("label_set_origin", self.text("map_set_origin"))
        self.view.setProperty("label_set_temporary", self.text("map_calculate_temporary"))
        self.view.setProperty("label_quick_gate", self.text("map_quick_gate_active"))
        self.view.setProperty("label_quick_jump", self.text("map_quick_jump_saved"))
        self.view.setProperty("label_find_pharolux", self.text("pharolux_find_short"))
        self.view.setProperty("label_jump_range_menu", self.text("map_jump_range_menu"))
        self.view.setProperty("label_clear_jump_ranges", self.text("map_remove_jump_distances"))
        self.view.set_context_jump_profiles([
            (profile.key, profile.label) for profile in JUMP_PROFILES.values()
        ])
        self.view.setProperty("label_set_esi", self.text("map_set_esi_destination"))
        self.view.setProperty("label_destination_all", self.text("map_destination_all"))
        self.view.setProperty(
            "label_choose_destination_character",
            self.text("map_choose_destination_character"),
        )
        self.view.setProperty(
            "label_complete_escalation_here",
            self.text("map_complete_escalation_here"),
        )
        self.view.setProperty("label_ansiblex", self.text("map_ansiblex_menu"))
        self.view.setProperty("label_ansiblex_first", self.text("map_ansiblex_first"))
        self.view.setProperty("label_ansiblex_second", self.text("map_ansiblex_second"))
        self.view.setProperty("label_ansiblex_disable", self.text("map_ansiblex_disable_24h"))
        self.view.setProperty("label_ansiblex_remove", self.text("map_ansiblex_remove_here"))
        self.view.setProperty("label_add_escalation_monitor", self.text("map_add_escalation_monitor"))
        self.view.setProperty("label_remove_escalation_monitor", self.text("map_remove_escalation_monitor"))
        self.view.setProperty("label_add_favorite", self.text("map_add_favorite"))
        self.view.setProperty("label_select_escalation", self.text("map_select_escalation"))
        self.view.setProperty("label_market_offers", self.text("map_market_offers_menu"))
        self.view.setProperty("label_market_acquire", self.text("map_market_acquire"))
        self.view.setProperty("label_market_unavailable", self.text("map_market_unavailable"))
        self._update_calibration_metrics()
        self._refresh_selection_details()

    def _on_route_visibility_changed(self, *_args: object) -> None:
        if self._loading or self._loading_route_visibility:
            return
        self.save_settings()
        self.render_map(fit=False)

    def _set_gate_route_visibility(self, name: str, visible: bool) -> None:
        if self._loading_route_visibility:
            return
        self._route_gate_visibility[str(name)] = bool(visible)
        if not self._loading:
            self.save_settings()
            self.render_map(fit=False)

    def _sync_route_legend_routes(self, gate_routes: object) -> None:
        names = tuple(sorted(str(name) for name in gate_routes)) if isinstance(gate_routes, dict) else ()
        if names == self._route_gate_signature:
            return
        self._route_gate_signature = names
        self._loading_route_visibility = True
        try:
            while self.route_gate_layout.count():
                item = self.route_gate_layout.takeAt(0)
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()
            for name in names:
                checkbox = QCheckBox(self.text("map_route_gate_character", name=name))
                checkbox.setChecked(self._route_gate_visibility.get(name, True))
                checkbox.toggled.connect(
                    lambda checked, route_name=name: self._set_gate_route_visibility(route_name, checked)
                )
                self.route_gate_layout.addWidget(checkbox)
            self.route_gate_container.setVisible(bool(names))
            self.route_gate_label.setVisible(bool(names))
        finally:
            self._loading_route_visibility = False

    def _toggle_calibration(self, visible: bool) -> None:
        self.calibration_group.setVisible(bool(visible))
        self.calibration_toggle.setArrowType(
            Qt.ArrowType.DownArrow if visible else Qt.ArrowType.RightArrow
        )
        if not self._loading:
            self.save_settings()

    def _reset_calibration(self) -> None:
        for key, value in self.CALIBRATION_DEFAULTS.items():
            self.calibration_controls[key].setValue(value)
        self._on_calibration_changed()

    def _on_calibration_changed(self, *_args: object) -> None:
        if self._loading:
            return
        self.save_settings()
        self.render_map(fit=False)

    def _on_zoom_changed(self, _zoom: float) -> None:
        self._update_label_visibility()
        self._update_calibration_metrics()

    def _update_calibration_metrics(self) -> None:
        if not hasattr(self, "calibration_metrics_label"):
            return
        self.calibration_metrics_label.setText(
            self.text(
                "map_cal_metrics",
                zoom=f"{self.view.transform().m11():.3f}",
                render=f"{self._last_render_duration_ms:.1f}",
            )
        )

    def _emit_selected(self, signal: Signal) -> None:
        if self.selected_system:
            signal.emit(self.selected_system)

    def _on_region_changed(self, *_args: object) -> None:
        if self.region_combo.currentIndex() >= 0:
            self.universe_button.blockSignals(True)
            self.universe_button.setChecked(False)
            self.universe_button.blockSignals(False)
        if not self._loading:
            self.save_settings()
            self.render_map(fit=True)

    def _on_option_changed(self, *_args: object) -> None:
        if not self._loading:
            self.save_settings()
            self.render_map(fit=False)

    def show_jump_range_simulation(self, system: str, profile_key: str) -> None:
        origin = str(system or "").strip().upper()
        profile = str(profile_key or "").strip()
        if origin not in self.data.systems or profile not in JUMP_PROFILES:
            return
        jdc_level = max(0, min(5, int(self.config.get("navigation_jdc_level", 5) or 5)))
        simulation = {
            "origin": origin,
            "profile": profile,
            "jdc_level": jdc_level,
            "range_ly": jump_profile_range_ly(profile, jdc_level),
        }
        if not self.accumulate_jump_ranges.isChecked():
            self._jump_range_simulations = [simulation]
        else:
            key = (origin, profile, jdc_level)
            retained = [
                dict(item)
                for item in self._jump_range_simulations
                if (
                    str(item.get("origin", "") or "").strip().upper(),
                    str(item.get("profile", "") or "").strip(),
                    int(item.get("jdc_level", 5) or 5),
                ) != key
            ]
            retained.append(simulation)
            self._jump_range_simulations = retained[-12:]
        self.show_jump_range.blockSignals(True)
        self.show_jump_range.setChecked(True)
        self.show_jump_range.blockSignals(False)
        self.save_settings()
        self.render_map(fit=False)

    def clear_jump_range_simulations(self) -> None:
        self._jump_range_simulations.clear()
        self.save_settings()
        self.render_map(fit=False)

    def _active_jump_range_simulations(self) -> list[dict[str, object]]:
        simulations: list[dict[str, object]] = []
        for raw in self._jump_range_simulations:
            origin = str(raw.get("origin", "") or "").strip().upper()
            profile_key = str(raw.get("profile", "") or "").strip()
            if origin not in self.data.systems or profile_key not in JUMP_PROFILES:
                continue
            try:
                jdc_level = max(0, min(5, int(raw.get("jdc_level", 5) or 5)))
            except (TypeError, ValueError):
                jdc_level = 5
            maximum = jump_profile_range_ly(profile_key, jdc_level)
            simulations.append({
                "origin": origin,
                "profile": profile_key,
                "profile_label": JUMP_PROFILES[profile_key].label,
                "jdc_level": jdc_level,
                "range_ly": maximum,
                "systems": self.data.systems_within_light_years(origin, maximum),
            })
        return simulations

    def _double_click_system(self, system: str) -> None:
        self.select_system(system)
        self.setTemporaryDestinationRequested.emit(system)

    def _show_region_from_user(self, region: str) -> None:
        self.manualRegionSelected.emit()
        self.show_region(region)

    def _show_universe_from_user(self) -> None:
        self.manualRegionSelected.emit()
        self.region_combo.blockSignals(True)
        self.region_combo.setCurrentIndex(-1)
        self.region_combo.blockSignals(False)
        self.universe_button.setChecked(True)
        self.save_settings()
        self.render_map(fit=True)

    def show_region(self, region: str) -> None:
        canonical = self.data.canonical_region(region)
        if not canonical:
            return
        index = self.region_combo.findData(canonical)
        if index >= 0:
            self.universe_button.setChecked(False)
            self.region_combo.setCurrentIndex(index)

    def search_system(self) -> None:
        system = self.search_edit.text().strip().upper()
        self.manualRegionSelected.emit()
        if system not in self.data.systems:
            candidates = [name for name in self.data.systems if name.startswith(system)]
            if len(candidates) == 1:
                system = candidates[0]
            else:
                self.status_label.setText(self.text("map_system_not_found", system=system))
                return
        region = self.data.system_region(system)
        self.show_region(region)
        self.select_system(system, center=True)

    def fit_map(self) -> None:
        bounds = self.scene.itemsBoundingRect()
        if bounds.isValid() and not bounds.isEmpty():
            padded = bounds.adjusted(-45, -45, 45, 45)
            self.scene.setSceneRect(padded)
            self.view.fitInView(padded, Qt.AspectRatioMode.KeepAspectRatio)
            self._on_zoom_changed(self.view.transform().m11())

    def refresh_characters(self) -> None:
        characters = self.characters_provider()
        signature = tuple(
            sorted(
                (
                    int(item.get("character_id", 0) or 0),
                    str(item.get("name", "") or ""),
                    str(item.get("current_system_name", "") or "").upper(),
                )
                for item in characters
            )
        )
        if signature != self._character_combo_signature:
            self._character_combo_signature = signature
        active_name = str(self.active_character_provider() or "").strip().casefold()
        active_id = next(
            (
                int(item.get("character_id", 0) or 0)
                for item in characters
                if str(item.get("name", "") or "").strip().casefold() == active_name
            ),
            0,
        )
        self.view.set_context_characters(characters, active_id)

    def _selected_danger_ids(self) -> set[int]:
        raw = self.config.get("intel_danger_character_ids", [])
        if not isinstance(raw, list):
            return set()
        result: set[int] = set()
        for value in raw:
            try:
                result.add(int(value))
            except (TypeError, ValueError):
                continue
        return result

    def _danger_origins(self) -> list[tuple[str, str]]:
        selected = self._selected_danger_ids()
        origins: list[tuple[str, str]] = []
        for character in self.characters_provider():
            try:
                character_id = int(character.get("character_id", 0) or 0)
            except (TypeError, ValueError):
                continue
            if character_id not in selected:
                continue
            name = str(character.get("name", "") or "").strip()
            system = str(character.get("current_system_name", "") or "").strip().upper()
            if name and system:
                origins.append((name, system))
        return origins

    def danger_coverage(self) -> tuple[dict[str, int], dict[str, tuple[str, ...]]]:
        jumps = int(self.config.get("intel_danger_jumps", 4) or 4)
        return self.data.combined_danger_coverage(self._danger_origins(), jumps)

    def _market_map_events(self) -> list[dict[str, object]]:
        raw = self.config.get("map_market_events", [])
        if not isinstance(raw, list):
            return []
        cutoff = time.time() - MARKET_TTL_SECONDS
        events: list[dict[str, object]] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            if str(item.get("state", "available") or "available") != "available":
                continue
            try:
                timestamp = float(item.get("timestamp", 0) or 0)
            except (TypeError, ValueError):
                continue
            if timestamp >= cutoff:
                events.append(dict(item))
        return events

    @staticmethod
    def _marker_color(color: QColor, opacity: float) -> QColor:
        result = QColor(color)
        result.setAlphaF(max(0.0, min(1.0, float(opacity))))
        return result

    def _update_animated_markers(self) -> None:
        if self._lite_mode:
            return
        if not (self.isVisible() or self.view.isVisible()) or not (
            self._animated_intel_markers
            or self._animated_market_markers
            or self._animated_pharolux_markers
            or self._animated_wormhole_markers
            or self._animated_route_items
        ):
            return
        now = time.time()
        pulse_phase = (math.sin(now * 7.0) + 1.0) * 0.5
        for marker in self._animated_intel_markers:
            try:
                age = now - float(marker["timestamp"])
                state = intel_marker_state(age)
                item = marker["item"]
                point = marker["point"]
                base_radius = float(marker["base_radius"])
                color = marker["color"]
            except (KeyError, TypeError, ValueError):
                continue
            if not isinstance(item, QGraphicsEllipseItem) or not isinstance(point, QPointF) or not isinstance(color, QColor):
                continue
            item.setVisible(state.visible)
            if not state.visible:
                continue
            radius = base_radius * state.radius_factor
            item.setRect(point.x() - radius, point.y() - radius, radius * 2.0, radius * 2.0)
            fill = self._marker_color(color, state.opacity)
            edge_source = marker.get("edge_color")
            if not isinstance(edge_source, QColor):
                edge_source = color.lighter(145)
            edge = self._marker_color(edge_source, min(1.0, state.opacity + 0.18))
            item.setBrush(QBrush(fill))
            item.setPen(QPen(edge, max(1.5, base_radius * 0.22)))

        for marker in self._animated_market_markers:
            try:
                age = now - float(marker["timestamp"])
                state = market_marker_state(age, pulse_phase)
                item = marker["item"]
                text_item = marker["text"]
                point = marker["point"]
                base_radius = float(marker["base_radius"])
            except (KeyError, TypeError, ValueError):
                continue
            if not isinstance(item, QGraphicsEllipseItem) or not isinstance(text_item, QGraphicsSimpleTextItem) or not isinstance(point, QPointF):
                continue
            item.setVisible(state.visible)
            text_item.setVisible(state.visible)
            if not state.visible:
                continue
            radius = base_radius * state.radius_factor * state.pulse
            item.setRect(point.x() - radius, point.y() - radius, radius * 2.0, radius * 2.0)
            item.setOpacity(state.opacity)
            text_item.setOpacity(min(1.0, state.opacity + 0.18))
            bounds = text_item.boundingRect()
            text_item.setPos(point.x() - bounds.width() * 0.5, point.y() - bounds.height() * 0.55)

        pharolux_phase = (math.sin(now * 4.2) + 1.0) * 0.5
        for marker in self._animated_pharolux_markers:
            try:
                outer = marker["outer"]
                inner = marker["inner"]
                point = marker["point"]
                base_radius = float(marker["base_radius"])
                highlighted = bool(marker.get("route_available", False))
            except (KeyError, TypeError, ValueError):
                continue
            if not (
                isinstance(outer, QGraphicsEllipseItem)
                and isinstance(inner, QGraphicsEllipseItem)
                and isinstance(point, QPointF)
            ):
                continue
            outer_radius = base_radius * ((2.35 if highlighted else 2.05) + pharolux_phase * (0.55 if highlighted else 0.20))
            inner_radius = base_radius * ((1.62 if highlighted else 1.48) + (1.0 - pharolux_phase) * (0.34 if highlighted else 0.12))
            outer.setRect(
                point.x() - outer_radius, point.y() - outer_radius,
                outer_radius * 2.0, outer_radius * 2.0,
            )
            inner.setRect(
                point.x() - inner_radius, point.y() - inner_radius,
                inner_radius * 2.0, inner_radius * 2.0,
            )
            cyan = QColor("#28d7ff")
            cyan.setAlphaF((0.52 if highlighted else 0.30) + pharolux_phase * (0.44 if highlighted else 0.18))
            inner_cyan = QColor("#8eeeff")
            inner_cyan.setAlphaF((0.60 if highlighted else 0.36) + (1.0 - pharolux_phase) * (0.34 if highlighted else 0.16))
            outer.setPen(QPen(cyan, max(1.8, base_radius * (0.26 if highlighted else 0.18))))
            inner.setPen(QPen(inner_cyan, max(1.4, base_radius * (0.20 if highlighted else 0.14))))

        for marker in self._animated_wormhole_markers:
            outer = marker.get("outer")
            stripe = marker.get("stripe")
            if not isinstance(outer, QGraphicsEllipseItem) or not isinstance(stripe, QGraphicsEllipseItem):
                continue
            pen = stripe.pen()
            try:
                speed = float(marker.get("speed", 4.0) or 4.0)
            except (TypeError, ValueError):
                speed = 4.0
            pen.setDashOffset(-(now * speed))
            stripe.setPen(pen)
            # The rotating hazard stripe now also breathes/blinks. Keep the
            # minimum opacity high enough that the connection never disappears
            # completely and remains readable on the dark map.
            phase_offset = 0.0 if str(marker.get("hub", "")) == "Thera" else math.pi * 0.58
            blink = (math.sin(now * 4.8 + phase_offset) + 1.0) * 0.5
            outer.setOpacity(0.42 + blink * 0.48)
            stripe.setOpacity(0.62 + blink * 0.38)

        for marker in self._animated_route_items:
            try:
                speed = float(marker.get("speed", 10.0) or 10.0)
                pulse_speed = float(marker.get("pulse_speed", 5.0) or 5.0)
            except (TypeError, ValueError):
                speed, pulse_speed = 10.0, 5.0
            try:
                pulse_min = float(marker.get("pulse_min", 0.76) or 0.0)
                pulse_span = float(marker.get("pulse_span", 0.24) or 0.0)
            except (TypeError, ValueError):
                pulse_min, pulse_span = 0.76, 0.24
            pulse_phase = (math.sin(now * pulse_speed) + 1.0) * 0.5
            route_pulse = max(0.0, min(1.0, pulse_min + pulse_phase * pulse_span))
            dash_offset = -(now * speed)
            item = marker.get("item")
            base_pen = marker.get("pen")
            outline_item = marker.get("outline_item")
            base_outline_pen = marker.get("outline_pen")
            if item is None or not isinstance(base_pen, QPen) or not hasattr(item, "setPen"):
                continue
            pen = QPen(base_pen)
            pen.setDashOffset(dash_offset)
            outline_pen = (
                QPen(base_outline_pen)
                if isinstance(base_outline_pen, QPen)
                else None
            )
            if outline_pen is not None:
                outline_pen.setDashOffset(dash_offset)
            try:
                if outline_item is not None and outline_pen is not None and hasattr(outline_item, "setPen"):
                    outline_item.setPen(outline_pen)
                    outline_item.setOpacity(min(1.0, route_pulse + 0.08))
                item.setPen(pen)
                item.setOpacity(route_pulse)
            except RuntimeError:
                continue

    def _state_signature(self) -> tuple[object, ...]:
        characters = tuple(
            sorted(
                (
                    int(item.get("character_id", 0) or 0),
                    str(item.get("current_system_name", "") or "").upper(),
                )
                for item in self.characters_provider()
            )
        )
        escalations = tuple(
            sorted(
                (
                    str(item.get("id", "")),
                    str(item.get("system", "") or "").upper(),
                    str(item.get("status", "")),
                )
                for item in self.escalations_provider()
            )
        )
        route = self.route_provider()
        route_signature = repr(route) if isinstance(route, dict) else ""
        intel = tuple(
            (
                str(item.get("system", "") or "").upper(),
                str(item.get("state", "active")),
                int(float(item.get("timestamp", 0) or 0)),
            )
            for item in self.intel_provider()[-60:]
        )
        market = tuple(
            (
                str(item.get("id", "") or ""),
                str(item.get("system", "") or "").upper(),
                str(item.get("state", "available") or "available"),
                int(float(item.get("timestamp", 0) or 0)),
            )
            for item in self._market_map_events()
        )
        try:
            active = str(self.active_character_provider() or "")
        except Exception:  # noqa: BLE001 - external provider boundary
            active = ""
        return (
            characters,
            escalations,
            route_signature,
            intel,
            market,
            active,
            tuple(sorted(self._selected_danger_ids())),
            int(self.config.get("intel_danger_jumps", 4) or 4),
            str(self.config.get("intel_jump_profile", "black_ops") or "black_ops"),
            int(self.config.get("intel_jump_jdc", 5) or 5),
            int(self.config.get("intel_jump_range_character_id", 0) or 0),
            self.show_jump_range.isChecked(),
            self.accumulate_jump_ranges.isChecked(),
            repr(self._jump_range_simulations),
        )

    def focus_active_character_region(self, *, fit: bool = True) -> bool:
        active_name = str(self.active_character_provider() or "").strip().casefold()
        if not active_name:
            return False
        active_system = ""
        for character in self.characters_provider():
            if str(character.get("name", "") or "").strip().casefold() == active_name:
                active_system = str(character.get("current_system_name", "") or "").upper()
                break
        if not active_system:
            return False
        active_region = self.data.system_region(active_system)
        region_changed = False
        if active_region:
            index = self.region_combo.findData(active_region)
            if index >= 0 and self.region_combo.currentIndex() != index:
                self.region_combo.setCurrentIndex(index)
                region_changed = True
        self.selected_system = active_system
<<<<<<< HEAD
        # A client-focus action targets the solar system itself, never merely
        # the containing region. Resetting to a deterministic transform avoids
        # carrying the universe-map zoom into the newly selected region.
        self.render_map(fit=False)
        item = self._node_items.get(active_system)
        if item is not None:
            if fit:
                self.view.resetTransform()
                self.view.scale(2.35, 2.35)
                self._on_zoom_changed(self.view.transform().m11())
            elif region_changed and float(self.view.transform().m11() or 0.0) < 0.35:
                # When force-zoom is disabled, preserve a useful regional scale
                # without forcing the close-up used by the explicit option.
                self.view.resetTransform()
                self.view.scale(1.0, 1.0)
                self._on_zoom_changed(self.view.transform().m11())
=======
        # Focusing a client means focusing its system, not fitting the complete
        # region. A full-region fit made the active client appear tiny/far away.
        self.render_map(fit=False)
        item = self._node_items.get(active_system)
        if item is not None:
            if fit or region_changed:
                current_scale = float(self.view.transform().m11() or 0.0)
                if current_scale < 1.20:
                    self.view.resetTransform()
                    self.view.scale(1.45, 1.45)
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            self.view.centerOn(item)
        self._refresh_selection_details()
        return True

    def sync_dynamic_state(self, force: bool = False) -> None:
        # The graphics view can be reparented into the detached map window while
        # this controls widget remains hidden. Keep dynamic data and animations
        # alive whenever either surface is visible.
        if not force and not (self.isVisible() or self.view.isVisible()):
            return
        signature = self._state_signature()
        if force or signature != self._last_state_signature:
            self._last_state_signature = signature
            self.refresh_characters()
            if self.follow_active_character.isChecked():
                previous_region = self.region_combo.currentData()
                if self.focus_active_character_region(fit=False):
                    if self.region_combo.currentData() != previous_region:
                        return
            self.render_map(fit=False)

    def clear_route_visuals(self) -> None:
        """Drop every animated route item immediately, before the next render."""
        for marker in list(self._animated_route_items):
            item = marker.get("item") if isinstance(marker, dict) else None
            if item is None:
                continue
            try:
                self.scene.removeItem(item)
            except RuntimeError:
                pass
        self._animated_route_items.clear()
        self._last_state_signature = None
        self._route_gate_signature = None
        self.render_map(fit=False)

    @staticmethod
    def _security_color(security: float) -> QColor:
        if security >= 0.5:
            return QColor("#55c985")
        if security > 0.0:
            return QColor("#e3b650")
        return QColor("#d85e65")

    def render_map(self, fit: bool = False) -> None:
        started = time.perf_counter()
        current_region = str(self.region_combo.currentData() or "__universe__")
        runtime_marker(
            "map_render_start", region=current_region, fit=fit, detached=self._detached_mode
        )
        try:
            self.scene.clear()
            self._node_items.clear()
            self._label_items.clear()
            self._animated_intel_markers.clear()
            self._animated_market_markers.clear()
            self._animated_pharolux_markers.clear()
            self._animated_wormhole_markers.clear()
            self._animated_route_items.clear()
            current = str(self.region_combo.currentData() or "__universe__")
            danger, danger_owners = self.danger_coverage()
            if current == "__universe__":
                self._render_universe(danger)
            else:
                self._render_region(current, danger, danger_owners)
            bounds = self.scene.itemsBoundingRect()
            if bounds.isValid() and not bounds.isEmpty():
                self.scene.setSceneRect(bounds.adjusted(-60, -60, 60, 60))
            if fit:
                QTimer.singleShot(0, self.fit_map)
            self._update_label_visibility()
            self._update_animated_markers()
            self._refresh_selection_details()
        except Exception as error:  # noqa: BLE001 - keep map failure isolated from PEARL
            LOGGER.exception("Interactive map rendering failed")
            self.scene.clear()
            self._animated_intel_markers.clear()
            self._animated_market_markers.clear()
            self._animated_pharolux_markers.clear()
            self._animated_wormhole_markers.clear()
            self._animated_route_items.clear()
            self.status_label.setText(self.text("map_render_error", error=str(error)))
        finally:
            self._last_render_duration_ms = (time.perf_counter() - started) * 1000.0
            if self._last_render_duration_ms >= 150.0:
                LOGGER.warning(
                    "Interactive map render took %.1f ms",
                    self._last_render_duration_ms,
                )
            runtime_marker(
                "map_render_done",
                region=current_region,
                elapsed_ms=round(self._last_render_duration_ms, 1),
                detached=self._detached_mode,
            )
            self._update_calibration_metrics()

    def _font(self, size: float, bold: bool = False) -> QFont:
        font = QFont()
        font.setPointSizeF(max(1.0, float(size)))
        font.setBold(bold)
        return font

    def _wormhole_rows_tooltip(
        self, hub: str, system: str, rows: list[dict[str, object]]
    ) -> str:
        details: list[str] = []
        now_wormhole = time.time()
        for row in rows:
            signature = str(row.get("signature", "") or "").strip()
            status = str(row.get("status", "active") or "active")
            try:
                expires = float(row.get("expires")) if row.get("expires") is not None else None
            except (TypeError, ValueError):
                expires = None
            remaining = (
                self._duration_text(expires - now_wormhole)
                if expires is not None and expires > now_wormhole
                else self.text("wormhole_time_unknown")
            )
            details.append(
                self.text(
                    "wormhole_map_detail",
                    signature=signature or "?",
                    status=status,
                    remaining=remaining,
                )
            )
        return self.text(
            "wormhole_map_tooltip", hub=hub, system=system, details="\n".join(details)
        )

    def _draw_wormhole_ring(
        self, point: QPointF, ring_radius: float, hub: str, tooltip: str, z_value: float
    ) -> None:
        accent = QColor("#f4d35e") if hub == "Thera" else QColor("#e5383b")
        base_ring = self.scene.addEllipse(
            point.x() - ring_radius, point.y() - ring_radius,
            ring_radius * 2.0, ring_radius * 2.0,
            QPen(QColor("#080808"), max(4.0, ring_radius * 0.20)),
            QBrush(Qt.BrushStyle.NoBrush),
        )
        stripe_pen = QPen(accent, max(3.0, ring_radius * 0.14))
        stripe_pen.setStyle(Qt.PenStyle.CustomDashLine)
        stripe_pen.setDashPattern([2.2, 2.2])
        stripe = self.scene.addEllipse(
            point.x() - ring_radius, point.y() - ring_radius,
            ring_radius * 2.0, ring_radius * 2.0,
            stripe_pen, QBrush(Qt.BrushStyle.NoBrush),
        )
        base_ring.setToolTip(tooltip)
        stripe.setToolTip(tooltip)
        base_ring.setZValue(z_value)
        stripe.setZValue(z_value + 0.01)
        self._animated_wormhole_markers.append({
            "outer": base_ring,
            "stripe": stripe,
            "speed": 3.6 if hub == "Thera" else 5.0,
            "hub": hub,
        })

    def _render_universe(self, danger: dict[str, int]) -> None:
        calibration = self._calibration_values()
        regions = {
            name: details
            for name, details in self.data.regions.items()
            if not bool(details.get("meta", False))
        }
        positions: dict[str, QPointF] = {}
        for name, details in regions.items():
            raw = details.get("universe", [0, 0])
            if isinstance(raw, list) and len(raw) == 2:
                positions[name] = QPointF(float(raw[0]), float(raw[1]))
        danger_regions = {self.data.system_region(system) for system in danger}
        wormhole_regions: dict[str, dict[str, list[dict[str, object]]]] = {}
        pathfinder_regions: dict[str, list[dict[str, object]]] = {}
        for row in self._pathfinder_connections:
            if not isinstance(row, dict):
                continue
            for side in ("source", "target"):
                system = str(row.get(side, "") or "").strip().upper()
                region = self.data.system_region(system)
                if region in positions:
                    pathfinder_regions.setdefault(region, []).append(row)
        for row in self._wormhole_connections:
            if not isinstance(row, dict):
                continue
            system = str(row.get("system", "") or "").strip().upper()
            hub = str(row.get("hub", "") or "").strip().title()
            region = self.data.system_region(system)
            if region in positions and hub in {"Thera", "Turnur"}:
                wormhole_regions.setdefault(region, {}).setdefault(hub, []).append(row)
<<<<<<< HEAD

        incursion_regions: dict[str, list[dict[str, object]]] = {}
        if self.show_incursions.isChecked():
            for row in self._incursions:
                raw_systems = row.get("systems", [])
                systems = raw_systems if isinstance(raw_systems, list) else []
                staging = str(row.get("staging_system", "") or "").strip().upper()
                affected_regions = {
                    self.data.system_region(str(system).strip().upper())
                    for system in systems
                    if str(system).strip()
                }
                if staging:
                    affected_regions.add(self.data.system_region(staging))
                for affected_region in affected_regions:
                    if affected_region in positions:
                        incursion_regions.setdefault(affected_region, []).append(row)

        storm_regions: dict[str, list[dict[str, object]]] = {}
        if self.show_storms.isChecked():
            for raw in self._metaliminal_storms:
                center = str(raw.get("system", "") or "").strip().upper()
                if center not in self.data.systems:
                    continue
                distance_by_region: dict[str, int] = {}
                for system, distance in self.data.systems_within_jumps(center, 3).items():
                    affected_region = self.data.system_region(system)
                    if affected_region not in positions:
                        continue
                    previous = distance_by_region.get(affected_region)
                    if previous is None or int(distance) < previous:
                        distance_by_region[affected_region] = int(distance)
                for affected_region, distance in distance_by_region.items():
                    row = dict(raw)
                    row["distance"] = distance
                    row["strength"] = "strong" if distance <= 1 else "weak"
                    storm_regions.setdefault(affected_region, []).append(row)
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        if self.show_gates.isChecked():
            drawn: set[tuple[str, str]] = set()
            for name, details in regions.items():
                for neighbor in details.get("links", []):
                    other = str(neighbor)
                    edge = tuple(sorted((name, other)))
                    if edge in drawn or name not in positions or other not in positions:
                        continue
                    drawn.add(edge)
                    line = self.scene.addLine(
                        positions[name].x(), positions[name].y(),
                        positions[other].x(), positions[other].y(),
                        QPen(QColor("#29483a"), calibration["gate_width"]),
                    )
                    line.setZValue(-10)
        radius = calibration["region_radius"]
        for name, point in positions.items():
<<<<<<< HEAD
            tactical_badges: list[tuple[str, object, str, float, float]] = []
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            by_hub = wormhole_regions.get(name, {})
            for hub_index, hub in enumerate(("Thera", "Turnur")):
                rows = by_hub.get(hub, [])
                if not rows:
                    continue
                systems = sorted({str(row.get("system", "") or "").strip().upper() for row in rows if str(row.get("system", "") or "").strip()})
                tooltip = self.text(
                    "wormhole_universe_tooltip",
                    hub=hub,
                    region=name,
                    systems=", ".join(systems),
                )
<<<<<<< HEAD
                ring_radius = radius * (1.55 + hub_index * 0.34)
                ring_z = -1.7 + hub_index * 0.03
                self._draw_wormhole_ring(point, ring_radius, hub, tooltip, ring_z)
                tactical_badges.append((
                    "wormhole", hub, tooltip, ring_radius, 8.35 + hub_index * 0.03
                ))
=======
                self._draw_wormhole_ring(
                    point,
                    radius * (1.55 + hub_index * 0.34),
                    hub,
                    tooltip,
                    -1.7 + hub_index * 0.03,
                )
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            pf_region_rows = pathfinder_regions.get(name, [])
            if pf_region_rows:
                destinations = sorted({
                    str(row.get("source", "") or "").strip().upper()
                    for row in pf_region_rows
                    if str(row.get("source", "") or "").strip()
                } | {
                    str(row.get("target", "") or "").strip().upper()
                    for row in pf_region_rows
                    if str(row.get("target", "") or "").strip()
                })
                pf_ring = self.scene.addEllipse(
                    point.x() - radius * 1.98, point.y() - radius * 1.98,
                    radius * 3.96, radius * 3.96,
                    QPen(QColor("#35d7ff"), 2.4), QBrush(Qt.BrushStyle.NoBrush),
                )
                pf_ring.setToolTip(self.text(
                    "pathfinder_universe_tooltip", region=name, systems=", ".join(destinations)
                ))
                pf_ring.setZValue(-1.55)
<<<<<<< HEAD
            for incursion in incursion_regions.get(name, []):
                staging = str(incursion.get("staging_system", "") or "").strip().upper()
                tactical_badges.append((
                    "incursion", incursion, self._incursion_tooltip(staging or name, incursion),
                    0.0, 8.0 + len(tactical_badges) * 0.01,
                ))
            for storm in storm_regions.get(name, []):
                row = dict(storm)
                center = str(row.get("system", "") or "").strip().upper()
                tactical_badges.append((
                    "storm", row, self._storm_tooltip(center or name, row),
                    0.0, 8.0 + len(tactical_badges) * 0.01,
                ))
            for badge_index, (badge_kind, payload, tooltip, ring_radius, badge_z) in enumerate(tactical_badges):
                offset_x, offset_y, badge_size = self._tactical_badge_layout(
                    badge_index, len(tactical_badges), radius, size_factor=1.62
                )
                if badge_kind == "wormhole":
                    self._draw_wormhole_alert_badge(
                        point, ring_radius, str(payload), tooltip, badge_z,
                        offset_x=offset_x, offset_y=offset_y, size=badge_size,
                    )
                elif badge_kind == "incursion":
                    self._draw_incursion_badge(
                        point, tooltip, offset_x=offset_x, offset_y=offset_y,
                        size=badge_size, z_value=badge_z,
                    )
                else:
                    storm_row = payload if isinstance(payload, dict) else {}
                    self._draw_storm_badge(
                        point, storm_row, tooltip, offset_x=offset_x, offset_y=offset_y,
                        size=badge_size, z_value=badge_z,
                    )
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            if self.show_danger.isChecked() and name in danger_regions:
                halo = self.scene.addEllipse(
                    point.x() - radius * 1.8,
                    point.y() - radius * 1.8,
                    radius * 3.6,
                    radius * 3.6,
                    QPen(QColor(236, 205, 76, 150), 2.0),
                    QBrush(Qt.BrushStyle.NoBrush),
                )
                halo.setZValue(-2)
            item = self.scene.addEllipse(
                point.x() - radius,
                point.y() - radius,
                radius * 2,
                radius * 2,
                QPen(QColor("#87b99e"), 1.5),
                QBrush(QColor("#1e5c45")),
            )
            item.setData(ROLE_NAME, name)
            item.setData(ROLE_KIND, "region")
            item.setCursor(Qt.CursorShape.PointingHandCursor)
            item.setToolTip(name)
            item.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
            if self.show_labels.isChecked():
                label = self.scene.addSimpleText(name, self._font(calibration["region_font"], True))
                label.setBrush(QBrush(QColor("#e0f0e7")))
                label.setPos(
                    point.x() + calibration["region_label_x"],
                    point.y() + calibration["region_label_y"],
                )
                label.setData(ROLE_NAME, name)
                label.setData(ROLE_KIND, "region")
                label.setCursor(Qt.CursorShape.PointingHandCursor)
                label.setZValue(2)
                self._label_items.append(label)
        self.status_label.setText(
            self.text("map_universe_status", regions=len(positions), systems=len(self.data.systems))
        )

    @staticmethod
    def _route_steps(payload: object, default_kind: str = "jump") -> list[dict[str, object]]:
        if not isinstance(payload, dict):
            return []
        raw_steps = payload.get("steps", [])
        if isinstance(raw_steps, list) and raw_steps:
            return [dict(step) for step in raw_steps if isinstance(step, dict)]
        systems = [
            str(value).strip().upper()
            for value in payload.get("systems", [])
            if str(value).strip()
        ] if isinstance(payload.get("systems", []), (list, tuple)) else []
        return [
            {"from": start, "to": end, "kind": default_kind}
            for start, end in zip(systems, systems[1:])
        ]

    def _route_exit_point(self, start: str, end: str, point: QPointF) -> QPointF:
        start_data = self.data.system(start)
        end_data = self.data.system(end)
        start_pos = start_data.get("position") if isinstance(start_data, dict) else None
        end_pos = end_data.get("position") if isinstance(end_data, dict) else None
        dx = 1.0
        dy = 0.0
        if (
            isinstance(start_pos, list) and len(start_pos) == 3
            and isinstance(end_pos, list) and len(end_pos) == 3
        ):
            try:
                dx = float(end_pos[0]) - float(start_pos[0])
                # EVE map north/south is represented by Z on the cluster map.
                dy = -(float(end_pos[2]) - float(start_pos[2]))
            except (TypeError, ValueError):
                dx, dy = 1.0, 0.0
        length = max(1.0, (dx * dx + dy * dy) ** 0.5)
        distance = 95.0
        return QPointF(point.x() + dx / length * distance, point.y() + dy / length * distance)

    def _draw_route_segment(
        self,
        start: str,
        end: str,
        kind: str,
        positions: dict[str, QPointF],
        pen: QPen,
        label: str = "",
        z_value: float = -5.0,
        animate: bool = False,
        tooltip: str = "",
        animation_speed: float | None = None,
        pulse_speed: float | None = None,
        pulse_min: float = 0.76,
        pulse_span: float = 0.24,
    ) -> None:
        start = start.strip().upper()
        end = end.strip().upper()
        start_point = positions.get(start)
        end_point = positions.get(end)
        if start_point is None and end_point is None:
            return
        reversed_segment = False
        if start_point is None and end_point is not None:
            start, end = end, start
            start_point = end_point
            end_point = None
            reversed_segment = True
        if start_point is None:
            return
        if end_point is None:
            end_point = self._route_exit_point(start, end, start_point)
        path: QPainterPath | None = None
        if kind == "ansiblex":
            path = QPainterPath(start_point)
            dx = end_point.x() - start_point.x()
            dy = end_point.y() - start_point.y()
            length = max(1.0, (dx * dx + dy * dy) ** 0.5)
            curve = min(58.0, max(18.0, length * 0.22))
            nx, ny = -dy / length, dx / length
            control_1 = QPointF(start_point.x() + dx * 0.33 + nx * curve, start_point.y() + dy * 0.33 + ny * curve)
            control_2 = QPointF(start_point.x() + dx * 0.66 + nx * curve, start_point.y() + dy * 0.66 + ny * curve)
            path.cubicTo(control_1, control_2, end_point)
            item = self.scene.addPath(path, pen)
        else:
            item = self.scene.addLine(start_point.x(), start_point.y(), end_point.x(), end_point.y(), pen)
        item.setZValue(z_value)
        if tooltip:
            item.setToolTip(tooltip)
        if animate:
            animated_pen = QPen(pen)
            animated_pen.setStyle(Qt.PenStyle.CustomDashLine)
            animated_pen.setDashPattern([4.0, 3.0])
            animated_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            outline_pen = QPen(animated_pen)
            outline_pen.setColor(QColor(5, 9, 14, 225))
            outline_pen.setWidthF(
                animated_pen.widthF() + max(2.4, animated_pen.widthF() * 0.62)
            )
            if path is not None:
                outline_item = self.scene.addPath(path, outline_pen)
            else:
                outline_item = self.scene.addLine(
                    start_point.x(), start_point.y(), end_point.x(), end_point.y(),
                    outline_pen,
                )
            outline_item.setZValue(z_value - 0.03)
            if tooltip:
                outline_item.setToolTip(tooltip)
            item.setPen(animated_pen)
            self._animated_route_items.append({
                "item": item,
                "pen": animated_pen,
                "outline_item": outline_item,
                "outline_pen": outline_pen,
                "speed": (
                    float(animation_speed)
                    if animation_speed is not None
                    else 18.0 if kind == "bridge"
                    else 7.0 if kind == "gate"
                    else 9.0 if kind == "ansiblex"
                    else 13.0 if kind == "wormhole"
                    else 11.0
                ),
                "pulse_speed": (
                    float(pulse_speed)
                    if pulse_speed is not None
                    else 7.0 if kind == "bridge" else 5.0
                ),
                "pulse_min": max(0.0, min(1.0, float(pulse_min))),
                "pulse_span": max(0.0, min(1.0, float(pulse_span))),
            })
        if end not in positions:
            direction = QPointF(end_point.x() - start_point.x(), end_point.y() - start_point.y())
            length = max(1.0, (direction.x() ** 2 + direction.y() ** 2) ** 0.5)
            ux, uy = direction.x() / length, direction.y() / length
            nx, ny = -uy, ux
            tip = end_point
            base = QPointF(tip.x() - ux * 13.0, tip.y() - uy * 13.0)
            polygon = QPolygonF([
                tip,
                QPointF(base.x() + nx * 6.0, base.y() + ny * 6.0),
                QPointF(base.x() - nx * 6.0, base.y() - ny * 6.0),
            ])
            arrow = self.scene.addPolygon(polygon, pen, QBrush(pen.color()))
            arrow.setZValue(z_value + 0.2)
            if tooltip:
                arrow.setToolTip(tooltip)
            destination_region = self.data.system_region(end)
            text = label or f"{end} · {destination_region}"
            if reversed_segment:
                text = f"{text} ←"
            tag = self.scene.addSimpleText(text, self._font(8.5, True))
            tag.setBrush(QBrush(pen.color()))
            tag.setPos(tip.x() + 6.0, tip.y() - 12.0)
            tag.setZValue(z_value + 0.4)
            if tooltip:
                tag.setToolTip(tooltip)

    def _draw_saved_ansiblex(
        self,
        links: object,
        positions: dict[str, QPointF],
        calibration: dict[str, float],
        skipped_pairs: set[tuple[str, str]] | None = None,
    ) -> None:
        if not isinstance(links, list):
            return
        skipped = skipped_pairs or set()
        drawn: set[tuple[str, str]] = set()
        for raw in links:
            if not isinstance(raw, dict):
                continue
            start = str(raw.get("from_system", raw.get("from", "")) or "").upper()
            end = str(raw.get("to_system", raw.get("to", "")) or "").upper()
            pair = tuple(sorted((start, end)))
            if pair in skipped or pair in drawn:
                continue
            drawn.add(pair)
            # Saved links leaving the selected region remain available to route
            # planning and system hover details, but are not rendered as long
            # green exit lines that obscure the regional map.
            if start not in positions or end not in positions:
                continue
            enabled = bool(raw.get("enabled", not bool(raw.get("disabled", False))))
            state = str(raw.get("state", "active" if enabled else "disabled") or "").casefold()
            color = QColor("#42ff9b") if enabled and state != "disabled" else QColor("#ff4f5f")
            pen = QPen(color, max(2.2, calibration["gate_width"] * 1.8))
            self._draw_route_segment(start, end, "ansiblex", positions, pen, z_value=-13.0)

    def _draw_route_payload(
        self,
        payload: object,
        positions: dict[str, QPointF],
        base_color: QColor,
        calibration: dict[str, float],
        default_kind: str,
        dashed: bool = False,
        z_value: float = -5.0,
        color_by_kind: bool = True,
        animate: bool = True,
        width_multiplier: float = 2.0,
        bridge_tooltips: bool = False,
        tooltip_override: str = "",
        route_role: str = "normal",
    ) -> None:
        role = str(route_role or "normal").casefold()
        normal_colors = {
            "bridge": QColor("#e9a55a"),
            "ansiblex": QColor("#8bd5a8"),
            "gate": QColor("#cbd8d1"),
            "wormhole": QColor("#e3d18b"),
        }
        conduit_speeds = {
            "jump": 25.0, "gate": 34.0, "ansiblex": 38.0,
            "bridge": 29.0, "wormhole": 31.0,
        }
        cyno_speeds = {
            "jump": 3.0, "gate": 3.5, "ansiblex": 4.2,
            "bridge": 2.7, "wormhole": 3.8,
        }
        normal_speeds = {
            "jump": 11.0, "gate": 7.5, "ansiblex": 9.5,
            "bridge": 17.0, "wormhole": 13.0,
        }
        for step in self._route_steps(payload, default_kind):
            start = str(step.get("from", "") or "").upper()
            end = str(step.get("to", "") or "").upper()
            kind = str(step.get("kind", default_kind) or default_kind).casefold()
            color = QColor(base_color)
            effective_width = width_multiplier
            animation_speed = normal_speeds.get(kind, 10.0)
            route_pulse_speed = 5.0
            pulse_min = 0.72
            pulse_span = 0.26

            if role == "conduit":
                # A conduit fleet is intentionally thin, fast and above the
                # slower cyno support route. Gate/Ansiblex travel is the risky
                # part, so it receives an intense cyan warning blink.
                effective_width = min(width_multiplier, 1.45)
                animation_speed = conduit_speeds.get(kind, 30.0)
                if kind in {"gate", "ansiblex"}:
                    color = QColor("#22e6ff")
                    route_pulse_speed = 11.5
                    pulse_min = 0.25
                    pulse_span = 0.75
                else:
                    color = QColor("#78d8e5")
                    route_pulse_speed = 7.5
                    pulse_min = 0.62
                    pulse_span = 0.36
            elif role == "cyno":
                # Cyno support is deliberately heavier and slower so it remains
                # visually distinct under the conduit route.
                effective_width = max(width_multiplier, 3.35)
                animation_speed = cyno_speeds.get(kind, 3.2)
                route_pulse_speed = 2.4
                pulse_min = 0.72
                pulse_span = 0.24
                if kind == "bridge":
                    color = QColor("#ff82bd")
                elif kind == "ansiblex":
                    color = QColor("#d7a6ff")
                elif kind == "gate":
                    color = QColor("#c59be6")
                elif kind == "wormhole":
                    color = QColor("#e5b4ff")
                else:
                    color = QColor("#d18cff")
            elif color_by_kind and kind in normal_colors:
                color = QColor(normal_colors[kind])

            pen = QPen(
                color,
                max(1.55 if role == "conduit" else 2.0, calibration["gate_width"] * effective_width),
            )
            if dashed:
                pen.setStyle(Qt.PenStyle.DashLine)
            tooltip = tooltip_override
            if not tooltip and kind == "bridge":
                tooltip = self.text("map_cyno_bridge_tooltip", start=start, end=end)
            elif not tooltip and bridge_tooltips and kind in {"gate", "ansiblex", "wormhole"}:
                travel_key = (
                    "route_step_ansiblex" if kind == "ansiblex"
                    else "route_step_wormhole" if kind == "wormhole"
                    else "route_step_gate"
                )
                tooltip = self.text(
                    "map_cyno_travel_tooltip",
                    start=start,
                    end=end,
                    travel=self.text(travel_key),
                )
            elif not tooltip and bridge_tooltips and kind == "jump":
                tooltip = self.text("map_cyno_bridge_tooltip", start=start, end=end)
            self._draw_route_segment(
                start, end, kind, positions, pen, z_value=z_value,
                animate=animate, tooltip=tooltip,
                animation_speed=animation_speed,
                pulse_speed=route_pulse_speed,
                pulse_min=pulse_min,
                pulse_span=pulse_span,
            )

    def _draw_cyno_route_payload(
        self,
        payload: object,
        positions: dict[str, QPointF],
        calibration: dict[str, float],
        dashed: bool = True,
        z_value: float = -5.4,
    ) -> None:
        if not isinstance(payload, dict):
            return
        if str(payload.get("jump_profile", "") or "") == "gates":
            return
        raw_steps = payload.get("cyno_steps", payload.get("gate_steps", []))
        raw_systems = payload.get("cyno_route", payload.get("gate_route", []))
        steps = [dict(step) for step in raw_steps if isinstance(step, dict)] if isinstance(raw_steps, list) else []
        systems = [str(value).strip().upper() for value in raw_systems if str(value).strip()] if isinstance(raw_systems, list) else []
        if not steps and len(systems) < 2:
            return
        self._draw_route_payload(
            {"steps": steps, "systems": systems},
            positions,
            QColor("#d18cff"),
            calibration,
            "gate",
            dashed=dashed,
            z_value=z_value,
            color_by_kind=True,
            width_multiplier=3.35,
            bridge_tooltips=True,
            route_role="cyno",
        )

    def _draw_escalation_waypoints(
        self,
        payload: dict[str, object],
        positions: dict[str, QPointF],
        calibration: dict[str, float],
    ) -> None:
        raw_targets = payload.get("targets", [])
        targets = [str(value).upper() for value in raw_targets] if isinstance(raw_targets, list) else []
        scale = max(0.5, float(calibration.get("marker_scale", 1.0)))
        for order, system in enumerate(targets, start=1):
            point = positions.get(system)
            if point is None:
                continue
            outer = 11.0 * scale
            inner = outer * 0.43
            path = QPainterPath()
            for index in range(10):
                angle = -math.pi / 2.0 + index * math.pi / 5.0
                radius = outer if index % 2 == 0 else inner
                vertex = QPointF(point.x() + math.cos(angle) * radius, point.y() + math.sin(angle) * radius)
                if index == 0:
                    path.moveTo(vertex)
                else:
                    path.lineTo(vertex)
            path.closeSubpath()
            star = self.scene.addPath(
                path, QPen(QColor("#fff0a6"), 1.6), QBrush(QColor("#f5bf32"))
            )
            star.setZValue(35)
            star.setToolTip(f"{order}. {system}")
            label = self.scene.addSimpleText(str(order), self._font(7.5 * scale, True))
            label.setBrush(QBrush(QColor("#251700")))
            bounds = label.boundingRect()
            label.setPos(point.x() - bounds.width() / 2.0, point.y() - bounds.height() / 2.0)
            label.setZValue(36)

    def _active_route_ansiblex_pairs(self, payload: dict[str, object]) -> set[tuple[str, str]]:
        pairs: set[tuple[str, str]] = set()
        candidates: list[object] = [
            payload.get("escalation_plan", {}),
            payload.get("current_jump", {}),
        ]
        gate_routes = payload.get("gate_routes", {})
        if isinstance(gate_routes, dict):
            candidates.extend(gate_routes.values())
        for candidate in candidates:
            for step in self._route_steps(candidate, "jump"):
                if str(step.get("kind", "")).casefold() != "ansiblex":
                    continue
                start = str(step.get("from", "") or "").upper()
                end = str(step.get("to", "") or "").upper()
                if start and end:
                    pairs.add(tuple(sorted((start, end))))
        return pairs

    def _draw_route_layers(
        self,
        payload: dict[str, object],
        positions: dict[str, QPointF],
        calibration: dict[str, float],
        _region: str,
    ) -> None:
        draw_standard_routes = self.show_route.isChecked()
        if draw_standard_routes and self.route_ansiblex_checkbox.isChecked():
            self._draw_saved_ansiblex(
                payload.get("ansiblex_links", []),
                positions,
                calibration,
                self._active_route_ansiblex_pairs(payload),
            )
        if draw_standard_routes and self.route_plan_checkbox.isChecked():
            escalation_plan = payload.get("escalation_plan", {})
            escalation_role = (
                "conduit"
                if isinstance(escalation_plan, dict)
                and int(escalation_plan.get("fuel_passengers", 0) or 0) > 0
                else "normal"
            )
            self._draw_route_payload(
                escalation_plan, positions, QColor("#d9bd72"), calibration,
                "jump", dashed=True,
                z_value=1.20 if escalation_role == "conduit" else 0.55,
                bridge_tooltips=True, route_role=escalation_role,
            )
            self._draw_cyno_route_payload(
                escalation_plan, positions, calibration, dashed=True, z_value=0.50
            )
            if isinstance(escalation_plan, dict):
                self._draw_escalation_waypoints(escalation_plan, positions, calibration)
        if draw_standard_routes and self.route_current_checkbox.isChecked():
            current_jump = payload.get("current_jump", {})
            current_role = (
                "conduit"
                if isinstance(current_jump, dict)
                and int(current_jump.get("fuel_passengers", 0) or 0) > 0
                else "normal"
            )
            self._draw_route_payload(
                current_jump, positions, QColor("#87cbd3"), calibration,
                "jump", dashed=False,
                z_value=1.28 if current_role == "conduit" else 0.78,
                bridge_tooltips=True, route_role=current_role,
            )
            self._draw_cyno_route_payload(
                current_jump, positions, calibration, dashed=True, z_value=0.72
            )
        gate_routes = payload.get("gate_routes", {})
        self._sync_route_legend_routes(gate_routes)
        palette = (QColor("#a9d6ff"), QColor("#d5a6ff"), QColor("#ffb5a7"), QColor("#bde0a8"), QColor("#f4d58d"))
        if draw_standard_routes and isinstance(gate_routes, dict):
            for index, (name, route) in enumerate(sorted(gate_routes.items())):
                if not self._route_gate_visibility.get(str(name), True):
                    continue
                self._draw_route_payload(
                    route, positions, palette[index % len(palette)], calibration,
                    "gate", dashed=False, z_value=0.32 - index * 0.01,
                )
        if draw_standard_routes and not any(
            key in payload for key in ("escalation_plan", "current_jump", "gate_routes")
        ):
            self._draw_route_payload(
                payload, positions, QColor("#52d4e6"), calibration, "jump",
                bridge_tooltips=True,
            )
        # Route-aware Pharolux remain visible as beacon markers. Their actual
        # BRIDGE/gate support is drawn once through the cyno route, preventing
        # duplicate animated branches.

    @staticmethod
    def _position_bounds(
        names: list[str], positions: dict[str, QPointF]
    ) -> tuple[float, float, float, float] | None:
        points = [positions[name] for name in names if name in positions]
        if not points:
            return None
        return (
            min(point.x() for point in points),
            max(point.x() for point in points),
            min(point.y() for point in points),
            max(point.y() for point in points),
        )

    @staticmethod
    def _bounds_overlap(
        first: tuple[float, float, float, float],
        second: tuple[float, float, float, float],
        margin: float,
    ) -> bool:
        return not (
            first[1] + margin < second[0]
            or second[1] + margin < first[0]
            or first[3] + margin < second[2]
            or second[3] + margin < first[2]
        )

    def _separate_danger_region_clusters(
        self,
        selected_region: str,
        layouts: dict[str, dict[str, object]],
        positions: dict[str, QPointF],
        danger: dict[str, int],
    ) -> None:
        """Keep expanded Danger Zone region groups outside each other.

        The imported map coordinates are authoritative inside each region, but
        neighbouring regions can share the same visual footprint when several
        Danger Zones expand at once. Move each external region as one rigid
        cluster, preserving its internal gates while enforcing a minimum gap
        from the selected region and previously placed neighbour clusters.
        """

        main_names = [
            name for name in positions
            if not bool(layouts.get(name, {}).get("out", False))
        ]
        main_bounds = self._position_bounds(main_names, positions)
        if main_bounds is None:
            return
        main_center = (
            (main_bounds[0] + main_bounds[1]) / 2.0,
            (main_bounds[2] + main_bounds[3]) / 2.0,
        )
        danger_regions = {
            self.data.system_region(name)
            for name in danger
            if name in positions and self.data.system_region(name) != selected_region
        }
        clusters: dict[str, list[str]] = {}
        for name in positions:
            if not bool(layouts.get(name, {}).get("out", False)):
                continue
            region_name = self.data.system_region(name)
            if region_name in danger_regions:
                clusters.setdefault(region_name, []).append(name)

        def cluster_angle(item: tuple[str, list[str]]) -> float:
            _region_name, names = item
            bounds = self._position_bounds(names, positions)
            if bounds is None:
                return 0.0
            cx = (bounds[0] + bounds[1]) / 2.0
            cy = (bounds[2] + bounds[3]) / 2.0
            return math.atan2(cy - main_center[1], cx - main_center[0])

        placed: list[tuple[float, float, float, float]] = []
        for region_name, names in sorted(clusters.items(), key=cluster_angle):
            bounds = self._position_bounds(names, positions)
            if bounds is None:
                continue
            cx = (bounds[0] + bounds[1]) / 2.0
            cy = (bounds[2] + bounds[3]) / 2.0
            dx = cx - main_center[0]
            dy = cy - main_center[1]
            length = math.hypot(dx, dy)
            if length < 1.0:
                # Stable fallback direction for a perfectly overlapping cluster.
                angle = (sum(ord(char) for char in region_name) % 360) * math.pi / 180.0
                dx, dy = math.cos(angle), math.sin(angle)
                length = 1.0
            unit_x, unit_y = dx / length, dy / length
            for _attempt in range(30):
                bounds = self._position_bounds(names, positions)
                if bounds is None:
                    break
                overlaps_main = self._bounds_overlap(bounds, main_bounds, 88.0)
                overlaps_cluster = any(
                    self._bounds_overlap(bounds, previous, 62.0)
                    for previous in placed
                )
                if not overlaps_main and not overlaps_cluster:
                    break
                for name in names:
                    point = positions[name]
                    point.setX(point.x() + unit_x * 52.0)
                    point.setY(point.y() + unit_y * 52.0)
            final_bounds = self._position_bounds(names, positions)
            if final_bounds is not None:
                placed.append(final_bounds)

    def _render_region(
        self,
        region: str,
        danger: dict[str, int],
        danger_owners: dict[str, tuple[str, ...]],
    ) -> None:
        calibration = self._calibration_values()
        route_payload = (
            self.route_provider()
            if (
                self.show_route.isChecked()
                or self.show_pharolux.isChecked()
                or self.show_all_pharolux.isChecked()
            )
            else {}
        )
        included_systems = set()
        if self.auto_expand_danger.isChecked():
            included_systems.update(
                self.data.relevant_danger_systems_for_region(
                    region,
                    self._danger_origins(),
                    danger_owners,
                )
            )
        # Pharolux markers must respect the selected region and configured
        # external depth. Merely enabling the layer must never pull remote
        # systems into the regional layout. Active route systems are already
        # supplied by the route renderer and can use edge arrows when outside.
        layouts = self.data.expanded_region_systems(
            region,
            self.external_depth_spin.value(),
            included_systems,
        )
        if not layouts:
            self.status_label.setText(self.text("map_no_layout", region=region))
            return
        positions: dict[str, QPointF] = {}
        for name, details in layouts.items():
            try:
                positions[name] = QPointF(float(details.get("x", 0)), float(details.get("y", 0)))
            except (TypeError, ValueError):
                continue
        if not positions:
            raise ValueError(f"{region}: no valid system coordinates")

        # Some imported layouts place connected systems from neighbouring
        # regions inside the selected region's footprint. Push only those
        # translucent external nodes beyond the nearest edge while preserving
        # their relative direction and gate connectivity.
        main_points = [
            point for name, point in positions.items()
            if not bool(layouts.get(name, {}).get("out", False))
        ]
        if main_points:
            min_x = min(point.x() for point in main_points)
            max_x = max(point.x() for point in main_points)
            min_y = min(point.y() for point in main_points)
            max_y = max(point.y() for point in main_points)
            center_x = (min_x + max_x) / 2.0
            center_y = (min_y + max_y) / 2.0
            margin = 72.0
            for name, point in list(positions.items()):
                if not bool(layouts.get(name, {}).get("out", False)):
                    continue
                if min_x - 12.0 <= point.x() <= max_x + 12.0 and min_y - 12.0 <= point.y() <= max_y + 12.0:
                    dx = point.x() - center_x
                    dy = point.y() - center_y
                    if abs(dx) >= abs(dy):
                        point.setX((max_x + margin) if dx >= 0 else (min_x - margin))
                    else:
                        point.setY((max_y + margin) if dy >= 0 else (min_y - margin))

        self._separate_danger_region_clusters(region, layouts, positions, danger)

        if self.show_gates.isChecked():
            drawn: set[tuple[str, str]] = set()
            for name in positions:
                for neighbor in self.data.neighbors(name):
                    edge = tuple(sorted((name, neighbor)))
                    if edge in drawn or neighbor not in positions:
                        continue
                    drawn.add(edge)
                    pen = QPen(QColor("#315c49"), calibration["gate_width"])
                    if layouts[name].get("out") or layouts[neighbor].get("out"):
                        pen.setStyle(Qt.PenStyle.DashLine)
                    line = self.scene.addLine(
                        positions[name].x(), positions[name].y(),
                        positions[neighbor].x(), positions[neighbor].y(), pen,
                    )
                    line.setZValue(-20)

        characters = self.characters_provider() if self.show_characters.isChecked() else []
        active_character_name = str(self.active_character_provider() or "").strip().casefold()
        active_system = ""
        character_counts: dict[str, list[str]] = {}
        for record in characters:
            system_name = str(record.get("current_system_name", "") or "").upper()
            character_name = str(record.get("name", "") or "")
            if system_name:
                character_counts.setdefault(system_name, []).append(character_name)
                if character_name.strip().casefold() == active_character_name:
                    active_system = system_name

        escalations = self.escalations_provider() if self.show_escalations.isChecked() else []
        escalation_counts: dict[str, int] = {}
        escalation_context: dict[str, list[dict[str, object]]] = {}
        now_epoch = time.time()
        for entry in escalations:
            status = str(entry.get("status", "") or "").casefold()
            if status in {"completed", "removed", "expired"}:
                continue
            system_name = str(entry.get("system", "") or "").upper()
            if system_name:
                escalation_counts[system_name] = escalation_counts.get(system_name, 0) + 1
                context_entry = dict(entry)
                remaining_text = ""
                expires_at = str(entry.get("expires_at", "") or "").strip()
                if expires_at:
                    try:
                        from datetime import datetime
                        remaining = max(0, int(datetime.fromisoformat(expires_at).timestamp() - now_epoch))
                        hours, rem = divmod(remaining, 3600)
                        minutes = rem // 60
                        remaining_text = f"{hours}h {minutes:02d}m"
                    except (TypeError, ValueError):
                        remaining_text = ""
                context_entry["remaining_text"] = remaining_text
                escalation_context.setdefault(system_name, []).append(context_entry)
        self.view.set_context_escalations(escalation_context)

        market_counts: dict[str, int] = {}
        market_newest: dict[str, float] = {}
        market_offers_by_system: dict[str, list[dict[str, object]]] = {}
        if self.show_escalations.isChecked():
            for event in self._market_map_events():
                system_name = str(event.get("system", "") or "").upper()
                if not system_name:
                    continue
                try:
                    timestamp = float(event.get("timestamp", 0) or 0)
                except (TypeError, ValueError):
                    continue
                market_counts[system_name] = market_counts.get(system_name, 0) + 1
                market_newest[system_name] = max(market_newest.get(system_name, 0.0), timestamp)
                context_event = dict(event)
                context_event["display_time"] = (
                    time.strftime("%H:%M", time.localtime(timestamp)) if timestamp else ""
                )
                market_offers_by_system.setdefault(system_name, []).append(context_event)
        self.view.set_context_market_offers(market_offers_by_system)

        jump_range_simulations = (
            self._active_jump_range_simulations()
            if self.show_jump_range.isChecked() else []
        )

        intel_by_system: dict[str, dict[str, object]] = {}
        if self.show_intel.isChecked():
            now = time.time()
            for event in self.intel_provider():
                system_name = str(event.get("system", "") or "").upper()
                state = str(event.get("state", "active") or "active")
                try:
                    timestamp = float(event.get("timestamp", 0) or 0)
                    age = max(0.0, now - timestamp)
                except (TypeError, ValueError):
                    continue
                if system_name and state in {"alert", "clear", "neutral"} and age <= INTEL_TTL_SECONDS:
                    previous = intel_by_system.get(system_name)
                    if previous is None or timestamp > float(previous.get("timestamp", 0.0) or 0.0):
                        intel_by_system[system_name] = {
                            "timestamp": timestamp,
                            "state": state,
                            "message": str(event.get("message", "") or ""),
                            "author": str(event.get("author", "") or ""),
                            "channel": str(event.get("channel", "") or ""),
                        }

        ansiblex_by_system: dict[str, list[str]] = {}
        pharolux_by_system: dict[str, list[dict[str, object]]] = {}
        all_pharolux_by_system: dict[str, list[dict[str, object]]] = {}
        if isinstance(route_payload, dict):
            if self.show_all_pharolux.isChecked():
                seen_all_pharolux: set[tuple[int, str]] = set()
                raw_beacons = route_payload.get("pharolux_beacons", [])
                if isinstance(raw_beacons, list):
                    for beacon in raw_beacons:
                        if not isinstance(beacon, dict):
                            continue
                        system = str(beacon.get("system", "") or "").strip().upper()
                        structure_id = int(beacon.get("structure_id", 0) or 0)
                        if not system or (structure_id, system) in seen_all_pharolux:
                            continue
                        seen_all_pharolux.add((structure_id, system))
                        all_pharolux_by_system.setdefault(system, []).append(dict(beacon))
            if self.show_pharolux.isChecked():
                raw_suggestions = route_payload.get("pharolux_suggestions", [])
                if isinstance(raw_suggestions, list):
                    for suggestion in raw_suggestions:
                        if not isinstance(suggestion, dict):
                            continue
                        system = str(suggestion.get("system", "") or "").strip().upper()
                        structure_id = int(suggestion.get("structure_id", 0) or 0)
                        if not system:
                            continue
                        row = dict(suggestion)
                        row["route_available"] = True
                        existing = pharolux_by_system.setdefault(system, [])
                        replaced = False
                        for index, old_row in enumerate(existing):
                            if int(old_row.get("structure_id", 0) or 0) == structure_id and structure_id > 0:
                                existing[index] = row
                                replaced = True
                                break
                        if not replaced:
                            existing.append(row)
            if self.show_route.isChecked() or self.show_pharolux.isChecked():
                self._draw_route_layers(route_payload, positions, calibration, region)
                raw_links = route_payload.get("ansiblex_links", [])
                if isinstance(raw_links, list):
                    for raw in raw_links:
                        if not isinstance(raw, dict):
                            continue
                        start = str(raw.get("from_system", raw.get("from", "")) or "").upper()
                        end = str(raw.get("to_system", raw.get("to", "")) or "").upper()
                        enabled = bool(raw.get("enabled", not bool(raw.get("disabled", False))))
                        if not start or not end or not enabled:
                            continue
                        ansiblex_by_system.setdefault(start, []).append(end)
                        ansiblex_by_system.setdefault(end, []).append(start)

        base_radius = calibration["system_radius"]
        marker_scale = calibration["marker_scale"]

        # Precompute optional overlay state once per render.  The previous
        # prototype scanned every metric row and every wormhole connection for
        # each system, which made the cost grow quadratically on large maps.
        # Keeping these lookup tables outside the node loop preserves the
        # lightweight feel of the existing map even with live overlays enabled.
        metric_maximum = 0.0
        if self._live_metric_key:
            for metric_system, metric_row in self._live_metric_data.items():
                if metric_system not in positions or not isinstance(metric_row, dict):
                    continue
                try:
                    metric_value = max(0.0, float(metric_row.get("value", 0.0) or 0.0))
                except (TypeError, ValueError):
                    metric_value = 0.0
                metric_maximum = max(metric_maximum, metric_value)

        wormholes_by_system: dict[str, dict[str, list[dict[str, object]]]] = {}
        for row in self._wormhole_connections:
            if not isinstance(row, dict):
                continue
            system = str(row.get("system", "") or "").strip().upper()
            hub = str(row.get("hub", "") or "").strip().title()
            if system in positions and hub in {"Thera", "Turnur"}:
                wormholes_by_system.setdefault(system, {}).setdefault(hub, []).append(row)

        pathfinder_by_system: dict[str, list[dict[str, object]]] = {}
        for row in self._pathfinder_connections:
            if not isinstance(row, dict):
                continue
            source = str(row.get("source", "") or "").strip().upper()
            target = str(row.get("target", "") or "").strip().upper()
            if source in positions:
                endpoint = dict(row)
                endpoint["destination"] = target
                pathfinder_by_system.setdefault(source, []).append(endpoint)
            if target in positions:
                endpoint = dict(row)
                endpoint["destination"] = source
                pathfinder_by_system.setdefault(target, []).append(endpoint)

<<<<<<< HEAD
        incursions_by_system = (
            self._incursions_by_system() if self.show_incursions.isChecked() else {}
        )
        storms_by_system = (
            self._storms_by_system() if self.show_storms.isChecked() else {}
        )

=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        jump_palette = (
            QColor("#55a7ff"), QColor("#b78cff"), QColor("#ffb75e"),
            QColor("#6bd6c2"), QColor("#ef7da8"), QColor("#d7cf69"),
        )
        jove_marker_systems = jove_observatory_systems()
        ice_marker_systems = ice_systems()
        for name, point in positions.items():
            system_overlay_tooltip_items: list[object] = []
            system_details = self.data.system(name)
            security = float(system_details.get("security", 0.0) or 0.0)
            out_of_region = bool(layouts[name].get("out", False))
            base_color = self._security_color(security) if self.show_security.isChecked() else QColor("#5aa67d")
            if out_of_region:
                base_color = QColor(base_color.red(), base_color.green(), base_color.blue(), 140)

            for simulation_index, simulation in enumerate(jump_range_simulations):
                reachable = simulation.get("systems", set())
                if not isinstance(reachable, set) or name not in reachable:
                    continue
                color = QColor(jump_palette[simulation_index % len(jump_palette)])
                is_origin = name == str(simulation.get("origin", "") or "")
                halo_radius = base_radius * (2.10 + simulation_index * 0.34) * marker_scale
                fill = QColor(color)
                fill.setAlpha(62 if is_origin else 26)
                pen = QColor(color)
                pen.setAlpha(235 if is_origin else 165)
                halo = self.scene.addEllipse(
                    point.x() - halo_radius, point.y() - halo_radius,
                    halo_radius * 2, halo_radius * 2,
                    QPen(pen, 2.2 if is_origin else 1.1), QBrush(fill),
                )
                halo.setToolTip(self.text(
                    "map_jump_range_tooltip",
                    origin=str(simulation.get("origin", "")),
                    profile=str(simulation.get("profile_label", "")),
                    jdc=int(simulation.get("jdc_level", 5) or 5),
                    range=f"{float(simulation.get('range_ly', 0.0) or 0.0):.2f}",
                ))
                halo.setZValue(-3 - simulation_index * 0.01)
            if self.show_danger.isChecked() and name in danger:
                distance = danger[name]
                halo_radius = base_radius * 2.65 * marker_scale
                alpha = max(45, 145 - distance * 15)
                halo = self.scene.addEllipse(
                    point.x() - halo_radius, point.y() - halo_radius,
                    halo_radius * 2, halo_radius * 2,
                    QPen(QColor(236, 205, 76, alpha), 1.6),
                    QBrush(Qt.BrushStyle.NoBrush),
                )
                owners = danger_owners.get(name, ())
                if owners:
                    halo.setToolTip(self.text("map_danger_owners", names=", ".join(owners), jumps=distance))
                halo.setZValue(-2)
            sovereignty_entry = self._sovereignty_data.get(name) if self.show_sovereignty.isChecked() else None
            if isinstance(sovereignty_entry, dict):
                try:
                    owner_id = int(sovereignty_entry.get("owner_id", 0) or 0)
                except (TypeError, ValueError):
                    owner_id = 0
                if owner_id > 0:
                    owner_name = str(sovereignty_entry.get("owner_name", "") or owner_id)
                    friendly = owner_id in self._blue_sovereignty_alliance_ids
                    sov_color = QColor("#5bc0ff" if friendly else "#b98cff")
                    sov_fill = QColor(sov_color)
                    sov_fill.setAlpha(28 if friendly else 22)
                    sov_radius = base_radius * 1.85 * marker_scale
                    sov_ring = self.scene.addEllipse(
                        point.x() - sov_radius, point.y() - sov_radius,
                        sov_radius * 2.0, sov_radius * 2.0,
                        QPen(sov_color, max(1.4, base_radius * 0.17)),
                        QBrush(sov_fill),
                    )
                    sov_ring.setToolTip(
                        self.text(
                            "map_metric_sov_tooltip",
                            system=name,
                            owner=owner_name,
                        )
                    )
                    sov_ring.setZValue(-3.3)

            if name in intel_by_system:
                intel_event = intel_by_system[name]
                latest_timestamp = float(intel_event.get("timestamp", 0.0) or 0.0)
                state = str(intel_event.get("state", "neutral") or "neutral")
                if state in {"neutral", "hostile", "red", "trigger", "always"}:
                    color = QColor("#e5383b")
                    edge_color = QColor("#ff6b6b")
                elif state == "clear":
                    # CLR markers shrink/fade in white so they cannot be
                    # confused with the yellow escalation overlays.
                    color = QColor("#ffffff")
                    edge_color = QColor("#ffffff")
                else:
                    color = QColor("#e5383b")
                    edge_color = QColor("#ff9f1c")
                halo = self.scene.addEllipse(
                    point.x(), point.y(), 1.0, 1.0,
                    QPen(color.lighter(145), 2.0), QBrush(color),
                )
                halo.setZValue(-1)
                self._animated_intel_markers.append({
                    "item": halo,
                    "point": point,
                    "base_radius": base_radius * marker_scale,
                    "timestamp": latest_timestamp,
                    "color": color,
                    "edge_color": edge_color,
                })

            metric_entry = self._live_metric_data.get(name) if self._live_metric_key else None
            if isinstance(metric_entry, dict):
                try:
                    metric_value = max(0.0, float(metric_entry.get("value", 0.0) or 0.0))
                except (TypeError, ValueError):
                    metric_value = 0.0
                if metric_value > 0 and metric_maximum > 0:
                    factor = metric_value / metric_maximum
                    user_factor = self._live_metric_scale / 100.0
                    metric_radius = base_radius * (1.45 + 4.20 * factor) * marker_scale * user_factor
                    white = QColor(255, 255, 255, 38)
                    white_edge = QColor(255, 255, 255, 205)
                    metric_circle = self.scene.addEllipse(
                        point.x() - metric_radius, point.y() - metric_radius,
                        metric_radius * 2.0, metric_radius * 2.0,
                        QPen(white_edge, max(1.0, base_radius * 0.14)), QBrush(white),
                    )
                    metric_circle.setToolTip(self._live_metric_tooltip(name, metric_entry))
                    metric_circle.setZValue(-4.0)

<<<<<<< HEAD
            tactical_badges: list[tuple[str, object, str, float, float]] = []
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            by_hub = wormholes_by_system.get(name, {})
            for hub_index, hub in enumerate(("Thera", "Turnur")):
                rows = by_hub.get(hub, [])
                if not rows:
                    continue
                ring_radius = base_radius * (2.25 + hub_index * 0.55) * marker_scale
                tooltip = self._wormhole_rows_tooltip(hub, name, rows)
<<<<<<< HEAD
                ring_z = 9.55 + hub_index * 0.1
                self._draw_wormhole_ring(point, ring_radius, hub, tooltip, ring_z)
                tactical_badges.append((
                    "wormhole", hub, tooltip, ring_radius, 10.35 + hub_index * 0.1
                ))
=======
                self._draw_wormhole_ring(
                    point, ring_radius, hub, tooltip, 9.55 + hub_index * 0.1
                )
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

            pathfinder_rows = pathfinder_by_system.get(name, [])
            if pathfinder_rows:
                destinations = sorted({
                    str(row.get("destination", "") or "").strip().upper()
                    for row in pathfinder_rows
                    if str(row.get("destination", "") or "").strip()
                })
                maps = sorted({
                    str(row.get("map_name", "") or "").strip()
                    for row in pathfinder_rows
                    if str(row.get("map_name", "") or "").strip()
                }, key=str.casefold)
                pf_radius = base_radius * 3.05 * marker_scale
                pf_pen = QPen(QColor("#35d7ff"), max(1.8, base_radius * 0.18))
                pf_pen.setStyle(Qt.PenStyle.DashLine)
                pf_ring = self.scene.addEllipse(
                    point.x() - pf_radius, point.y() - pf_radius,
                    pf_radius * 2.0, pf_radius * 2.0,
                    pf_pen, QBrush(Qt.BrushStyle.NoBrush),
                )
                pf_tooltip = self.text(
                    "pathfinder_map_tooltip",
                    system=name,
                    destinations=", ".join(destinations) or "?",
                    maps=", ".join(maps) or "Pathfinder",
                )
                pf_ring.setToolTip(pf_tooltip)
                pf_ring.setZValue(9.82)
                if self.show_labels.isChecked():
                    label_text = (
                        self.text("pathfinder_map_label", destination=destinations[0])
                        if len(destinations) == 1
                        else self.text("pathfinder_map_label_multiple", count=len(destinations))
                    )
                    pf_label = self.scene.addSimpleText(label_text, QFont("Segoe UI", max(7, int(calibration["system_font"] * 0.72)), QFont.Weight.DemiBold))
                    pf_label.setBrush(QBrush(QColor("#83e9ff")))
                    pf_label.setPos(point.x() + pf_radius * 0.62, point.y() + pf_radius * 0.42)
                    pf_label.setToolTip(pf_tooltip)
                    pf_label.setZValue(11.2)
                    self._label_items.append(pf_label)

<<<<<<< HEAD
            # Incursion, storm and Thera/Turnur emblems are one tactical-icon
            # category. Build the complete cluster first so symbols sharing the
            # same solar system receive deterministic non-overlapping slots.
            for incursion in incursions_by_system.get(name, []):
                tactical_badges.append((
                    "incursion", incursion, self._incursion_tooltip(name, incursion),
                    0.0, 12.8 + len(tactical_badges) * 0.01,
                ))
            for storm in storms_by_system.get(name, []):
                tactical_badges.append((
                    "storm", storm, self._storm_tooltip(name, storm),
                    0.0, 12.8 + len(tactical_badges) * 0.01,
                ))
            for badge_index, (badge_kind, payload, tooltip, ring_radius, badge_z) in enumerate(tactical_badges):
                offset_x, offset_y, badge_size = self._tactical_badge_layout(
                    badge_index, len(tactical_badges), base_radius, size_factor=2.25
                )
                if badge_kind == "wormhole":
                    self._draw_wormhole_alert_badge(
                        point, ring_radius, str(payload), tooltip, badge_z,
                        offset_x=offset_x, offset_y=offset_y, size=badge_size,
                    )
                elif badge_kind == "incursion":
                    self._draw_incursion_badge(
                        point, tooltip, offset_x=offset_x, offset_y=offset_y,
                        size=badge_size, z_value=badge_z,
                    )
                else:
                    storm_row = payload if isinstance(payload, dict) else {}
                    self._draw_storm_badge(
                        point, storm_row, tooltip, offset_x=offset_x, offset_y=offset_y,
                        size=badge_size, z_value=badge_z,
                    )

=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            all_pharolux_entries = all_pharolux_by_system.get(name, [])
            if self.show_all_pharolux.isChecked() and all_pharolux_entries:
                all_details = "\n".join(dict.fromkeys(
                    self.text(
                        "map_all_pharolux_tooltip",
                        name=str(entry.get("name", "") or "Pharolux"),
                        system=str(entry.get("system", "") or name),
                    )
                    for entry in all_pharolux_entries
                ))
                pink_radius = base_radius * 1.72 * marker_scale
                pink_fill = QColor("#ff4fa3")
                pink_fill.setAlpha(188)
                pink_edge = QColor("#ffb0d7")
                pink_edge.setAlpha(245)
                pink = self.scene.addEllipse(
                    point.x() - pink_radius, point.y() - pink_radius,
                    pink_radius * 2.0, pink_radius * 2.0,
                    QPen(pink_edge, max(1.5, base_radius * 0.18)),
                    QBrush(pink_fill),
                )
                pink.setToolTip(all_details)
                pink.setZValue(8.7)
                system_overlay_tooltip_items.append(pink)

            pharolux_entries = pharolux_by_system.get(name, [])
            if self.show_pharolux.isChecked() and pharolux_entries:
                details: list[str] = []
                route_available = any(bool(entry.get("route_available", False)) for entry in pharolux_entries)
                for entry in pharolux_entries:
                    if bool(entry.get("route_available", False)):
                        details.append(
                            self.text(
                                "map_pharolux_tooltip",
                                name=str(entry.get("name", "") or "Pharolux"),
                                jump_from=str(entry.get("jump_from", "") or "—"),
                                system=str(entry.get("system", "") or name),
                                waypoint=str(entry.get("waypoint", "") or "—"),
                                distance=int(entry.get("distance", 0) or 0),
                                gates=int(entry.get("gate_count", 0) or 0),
                                ansiblex=int(entry.get("ansiblex_count", 0) or 0),
                                light_years=f"{float(entry.get('bridge_distance_ly', 0.0) or 0.0):.3f}",
                            )
                        )
                    else:
                        details.append(
                            self.text(
                                "map_pharolux_active_tooltip",
                                name=str(entry.get("name", "") or "Pharolux"),
                                system=str(entry.get("system", "") or name),
                            )
                        )
                pharolux_tooltip = "\n".join(dict.fromkeys(details))
                outer = self.scene.addEllipse(
                    point.x(), point.y(), 1.0, 1.0,
                    QPen(QColor("#28d7ff"), 2.0), QBrush(Qt.BrushStyle.NoBrush),
                )
                inner = self.scene.addEllipse(
                    point.x(), point.y(), 1.0, 1.0,
                    QPen(QColor("#8eeeff"), 1.8), QBrush(Qt.BrushStyle.NoBrush),
                )
                outer.setToolTip(pharolux_tooltip)
                inner.setToolTip(pharolux_tooltip)
                system_overlay_tooltip_items.extend((outer, inner))
                outer.setZValue(9.0)
                inner.setZValue(9.1)
                self._animated_pharolux_markers.append({
                    "outer": outer,
                    "inner": inner,
                    "point": point,
                    "base_radius": base_radius * marker_scale,
                    "route_available": route_available,
                })

            radius = base_radius
            pen = QPen(QColor("#d7e6dd"), 1.0)
            if name == active_system:
                radius *= 1.55
                pen = QPen(QColor("#ffffff"), 3.0)
            elif name == self.selected_system:
                radius *= 1.45
                pen = QPen(QColor("#f4d35e"), 2.5)
            elif name in escalation_counts:
                radius *= 1.28
                pen = QPen(QColor("#ee9b45"), 2.2)
            elif name in character_counts:
                radius *= 1.28
                pen = QPen(QColor("#75d4ff"), 2.3)
            item = self.scene.addEllipse(
                point.x() - radius, point.y() - radius, radius * 2, radius * 2,
                pen, QBrush(base_color),
            )
            item.setData(ROLE_NAME, name)
            item.setData(ROLE_KIND, "system")
            item.setCursor(Qt.CursorShape.PointingHandCursor)

            # Compact static-resource glyphs. The Jove marker sits inside the
            # system sphere; ice is kept just outside so both remain readable
            # when a system has both properties. They behave like the node for
            # hit-testing and inherit its complete tooltip below.
            if name in jove_marker_systems:
                jove_icon = self.scene.addSimpleText(
                    "⌬",
                    QFont(
                        "Segoe UI Symbol",
                        max(5, int(float(calibration["system_font"]) * 0.58)),
                        QFont.Weight.DemiBold,
                    ),
                )
                jove_icon.setBrush(QBrush(QColor("#e3d5ff")))
                bounds = jove_icon.boundingRect()
                jove_icon.setPos(
                    point.x() - bounds.width() * 0.5,
                    point.y() - bounds.height() * 0.52,
                )
                jove_icon.setData(ROLE_NAME, name)
                jove_icon.setData(ROLE_KIND, "system")
                jove_icon.setCursor(Qt.CursorShape.PointingHandCursor)
                jove_icon.setZValue(2.4)
                system_overlay_tooltip_items.append(jove_icon)
            if name in ice_marker_systems:
                ice_icon = self.scene.addSimpleText(
                    "❄",
                    QFont(
                        "Segoe UI Symbol",
                        max(5, int(float(calibration["system_font"]) * 0.60)),
                        QFont.Weight.DemiBold,
                    ),
                )
                ice_icon.setBrush(QBrush(QColor("#c9f2ff")))
                ice_icon.setPos(
                    point.x() + radius * 0.62,
                    point.y() - radius * 1.48,
                )
                ice_icon.setData(ROLE_NAME, name)
                ice_icon.setData(ROLE_KIND, "system")
                ice_icon.setCursor(Qt.CursorShape.PointingHandCursor)
                ice_icon.setZValue(2.5)
                system_overlay_tooltip_items.append(ice_icon)

            tooltip = [name, f"{self.data.system_region(name)} · {security:.2f}"]
            if name in jove_marker_systems:
                tooltip.append(self.text("map_jove_observatory_tooltip"))
            if name in ice_marker_systems:
                tooltip.append(self.text("map_ice_system_tooltip"))
            adm_entry = self._adm_data.get(name)
            if isinstance(adm_entry, dict):
                tooltip.append(self._adm_tooltip(name, adm_entry))
            if character_counts.get(name):
                tooltip.append(self.text("map_characters_here", names=", ".join(character_counts[name])))
            if escalation_counts.get(name):
                tooltip.append(self.text("map_escalations_here", count=escalation_counts[name]))
            sovereignty_entry = self._sovereignty_data.get(name) if self.show_sovereignty.isChecked() else None
            if isinstance(sovereignty_entry, dict) and int(sovereignty_entry.get("owner_id", 0) or 0) > 0:
                tooltip.append(
                    self.text(
                        "map_metric_sov_tooltip",
                        system=name,
                        owner=str(sovereignty_entry.get("owner_name", "") or sovereignty_entry.get("owner_id", "?")),
                    )
                )
            intel_event = intel_by_system.get(name)
            intel_tooltip = ""
            if intel_event:
                timestamp = float(intel_event.get("timestamp", 0.0) or 0.0)
                stamp = time.strftime("%H:%M", time.localtime(timestamp)) if timestamp else ""
                author = str(intel_event.get("author", "") or "")
                channel = str(intel_event.get("channel", "") or "")
                message = str(intel_event.get("message", "") or "")
                header = " · ".join(value for value in (stamp, channel, author) if value)
                intel_tooltip = (header + "\n" if header else "") + message
            for hub in ("Thera", "Turnur"):
                rows = wormholes_by_system.get(name, {}).get(hub, [])
                if not rows:
                    continue
                details: list[str] = []
                now_wormhole = time.time()
                for row in rows:
                    signature = str(row.get("signature", "") or "").strip()
                    status = str(row.get("status", "active") or "active")
                    try:
                        expires = float(row.get("expires")) if row.get("expires") is not None else None
                    except (TypeError, ValueError):
                        expires = None
                    remaining = (
                        self._duration_text(expires - now_wormhole)
                        if expires is not None and expires > now_wormhole
                        else self.text("wormhole_time_unknown")
                    )
                    details.append(
                        self.text(
                            "wormhole_map_detail",
                            signature=signature or "?",
                            status=status,
                            remaining=remaining,
                        )
                    )
                tooltip.append(
                    self.text(
                        "wormhole_map_tooltip",
                        hub=hub,
                        system=name,
                        details="\n".join(details),
                    )
                )
            if pathfinder_by_system.get(name):
                destinations = sorted({str(row.get("destination", "") or "").strip().upper() for row in pathfinder_by_system[name] if str(row.get("destination", "") or "").strip()})
                maps = sorted({str(row.get("map_name", "") or "").strip() for row in pathfinder_by_system[name] if str(row.get("map_name", "") or "").strip()}, key=str.casefold)
                tooltip.append(self.text(
                    "pathfinder_map_tooltip", system=name,
                    destinations=", ".join(destinations) or "?",
                    maps=", ".join(maps) or "Pathfinder",
                ))
            if pharolux_by_system.get(name):
                for entry in pharolux_by_system[name]:
                    if bool(entry.get("route_available", False)):
                        tooltip.append(
                            self.text(
                                "map_pharolux_tooltip",
                                name=str(entry.get("name", "") or "Pharolux"),
                                jump_from=str(entry.get("jump_from", "") or "—"),
                                system=str(entry.get("system", "") or name),
                                waypoint=str(entry.get("waypoint", "") or "—"),
                                distance=int(entry.get("distance", 0) or 0),
                                gates=int(entry.get("gate_count", 0) or 0),
                                ansiblex=int(entry.get("ansiblex_count", 0) or 0),
                                light_years=f"{float(entry.get('bridge_distance_ly', 0.0) or 0.0):.3f}",
                            )
                        )
                    else:
                        tooltip.append(
                            self.text(
                                "map_pharolux_active_tooltip",
                                name=str(entry.get("name", "") or "Pharolux"),
                                system=str(entry.get("system", "") or name),
                            )
                        )
            endpoints = sorted(set(ansiblex_by_system.get(name, ())), key=str.casefold)
            if endpoints:
                endpoint_text = ", ".join(
                    f"{endpoint} ({self.data.system_region(endpoint)})"
                    for endpoint in endpoints
                )
                tooltip.append(f"Ansiblex: {endpoint_text}")
            if intel_tooltip:
                tooltip.append("* * * * *")
                tooltip.append(self.text("map_intel_alerts_detected", details=intel_tooltip))
            item.setToolTip("\n".join(tooltip))
            for overlay_item in system_overlay_tooltip_items:
                try:
                    overlay_item.setToolTip(item.toolTip())
                except AttributeError:
                    pass
            item.setZValue(1)
            self._node_items[name] = item
            hit_radius = max(radius + 5.0, 12.0)
            hit = self.scene.addEllipse(
                point.x() - hit_radius, point.y() - hit_radius,
                hit_radius * 2.0, hit_radius * 2.0,
                QPen(Qt.PenStyle.NoPen), QBrush(Qt.BrushStyle.NoBrush),
            )
            hit.setData(ROLE_NAME, name)
            hit.setData(ROLE_KIND, "system")
            hit.setCursor(Qt.CursorShape.PointingHandCursor)
            hit.setToolTip(item.toolTip())
            hit.setZValue(0.8)

            if name in market_counts:
                gold = QColor("#f5bf32")
                offer_marker = self.scene.addEllipse(
                    point.x(), point.y(), 1.0, 1.0,
                    QPen(QColor("#fff0a6"), 2.2),
                    QBrush(QColor(245, 191, 50, 205)),
                )
                offer_marker.setZValue(7)
                offer_marker.setToolTip(
                    self.text("map_market_offers_here", count=market_counts[name])
                )
                offer_text = self.scene.addSimpleText(
                    str(market_counts[name]), self._font(11.0 * marker_scale, True)
                )
                offer_text.setBrush(QBrush(QColor("#201600")))
                offer_text.setZValue(8)
                self._animated_market_markers.append({
                    "item": offer_marker,
                    "text": offer_text,
                    "point": point,
                    "base_radius": base_radius * marker_scale,
                    "timestamp": market_newest[name],
                })

            badge_size = max(10.0, 11.0 * marker_scale)
            if name in character_counts:
                badge = self.scene.addEllipse(
                    point.x() + radius * 0.7, point.y() - radius * 1.8,
                    badge_size, badge_size,
                    QPen(QColor("#d4f3ff"), 1.0), QBrush(QColor("#23759b")),
                )
                badge.setZValue(5)
                count_text = self.scene.addSimpleText(str(len(character_counts[name])), self._font(7.0 * marker_scale, True))
                count_text.setBrush(QBrush(QColor("white")))
                count_text.setPos(point.x() + radius * 0.9, point.y() - radius * 1.95)
                count_text.setZValue(6)
            if name in escalation_counts:
                badge = self.scene.addEllipse(
                    point.x() - radius * 1.8, point.y() - radius * 1.8,
                    badge_size, badge_size,
                    QPen(QColor("#ffe0b2"), 1.0), QBrush(QColor("#a65c1b")),
                )
                badge.setZValue(5)
                count_text = self.scene.addSimpleText(str(escalation_counts[name]), self._font(7.0 * marker_scale, True))
                count_text.setBrush(QBrush(QColor("white")))
                count_text.setPos(point.x() - radius * 1.55, point.y() - radius * 1.95)
                count_text.setZValue(6)

            if self._live_metric_key == "adm" and isinstance(metric_entry, dict):
                try:
                    adm_value = float(metric_entry.get("adm", metric_entry.get("value", 0.0)) or 0.0)
                except (TypeError, ValueError):
                    adm_value = 0.0
                if adm_value > 0:
                    indexes = metric_entry.get("indexes", {})
                    indexes = indexes if isinstance(indexes, dict) else {}
                    adm_text = (
                        f"ADM {adm_value:.1f} · "
                        f"M {self._format_adm_component(indexes.get('military'))} · "
                        f"I {self._format_adm_component(indexes.get('industry'))} · "
                        f"S {self._format_adm_component(indexes.get('strategic'))}"
                    )
                    adm_label = self.scene.addSimpleText(
                        adm_text,
                        self._font(calibration["adm_font"], True),
                    )
                    adm_label.setBrush(QBrush(QColor("#ffffff")))
                    adm_label.setPos(
                        point.x() + calibration["adm_label_x"],
                        point.y() + calibration["adm_label_y"],
                    )
                    adm_label.setToolTip(self._adm_tooltip(name, metric_entry))
                    adm_label.setData(ROLE_NAME, name)
                    adm_label.setData(ROLE_KIND, "system")
                    adm_label.setCursor(Qt.CursorShape.PointingHandCursor)
                    adm_label.setZValue(3.15)

            if self.show_labels.isChecked():
                label = self.scene.addSimpleText(name, self._font(calibration["system_font"], True))
                label.setBrush(QBrush(QColor("#e3f0e9" if not out_of_region else "#8ba799")))
                label.setPos(
                    point.x() + calibration["system_label_x"],
                    point.y() + calibration["system_label_y"],
                )
                label.setData(ROLE_NAME, name)
                label.setData(ROLE_KIND, "system")
                label.setCursor(Qt.CursorShape.PointingHandCursor)
                label.setZValue(3)
                self._label_items.append(label)
                if out_of_region and int(layouts[name].get("external_depth", 1) or 1) == 1:
                    boundary_region = str(layouts[name].get("region", "") or self.data.system_region(name)).strip()
                    current_region = str(self.region_combo.currentData() or "").strip()
                    if boundary_region and boundary_region != current_region:
                        region_label = self.scene.addSimpleText(
                            boundary_region, self._font(max(7.0, calibration["system_font"] * 0.76), True)
                        )
                        region_label.setBrush(QBrush(QColor("#f0c864")))
                        region_label.setPos(
                            point.x() + calibration["system_label_x"],
                            point.y() + calibration["system_label_y"] - max(15.0, calibration["system_font"] * 1.45),
                        )
                        region_label.setToolTip(self.text("map_boundary_region_tooltip", region=boundary_region, system=name))
                        region_label.setZValue(3.05)
                        self._label_items.append(region_label)

        main_count = sum(1 for item in layouts.values() if not item.get("out"))
        external_count = len(layouts) - main_count
        self.status_label.setText(
            self.text(
                "map_region_status_extended",
                region=region,
                systems=main_count,
                external=external_count,
                characters=sum(len(value) for value in character_counts.values()),
                escalations=sum(escalation_counts.values()),
            )
        )

    def _update_label_visibility(self) -> None:
        threshold = self.calibration_controls["label_min_zoom"].value()
        visible = self.show_labels.isChecked() and self.view.transform().m11() >= threshold
        for item in self._label_items:
            item.setVisible(visible)

    def select_system(self, system: str, center: bool = False) -> None:
        normalized = system.strip().upper()
        if normalized not in self.data.systems:
            return
        self.selected_system = normalized
        current_region = str(self.region_combo.currentData() or "")
        target_region = self.data.system_region(normalized)
        if current_region not in {target_region, "__universe__"}:
            self.show_region(target_region)
        else:
            self.render_map(fit=False)
        if center:
            item = self._node_items.get(normalized)
            if item is not None:
                self.view.centerOn(item)
        self._refresh_selection_details()

    def _refresh_selection_details(self) -> None:
        system = self.selected_system
        available = bool(system and system in self.data.systems)
        for button in (
            self.set_origin_button,
            self.set_temporary_button,
            self.set_esi_button,
            self.add_favorite_button,
            self.select_escalation_button,
        ):
            button.setEnabled(available)
        if not available:
            self.selection_title.setText(self.text("map_none_selected"))
            self.selection_details.setText(self.text("map_select_hint"))
            return
        details = self.data.system(system)
        region = str(details.get("region", ""))
        security = float(details.get("security", 0.0) or 0.0)
        constellation = str(details.get("constellation", "") or "")
        characters = [
            str(item.get("name", ""))
            for item in self.characters_provider()
            if str(item.get("current_system_name", "") or "").upper() == system
        ]
        escalation_count = sum(
            1 for item in self.escalations_provider()
            if str(item.get("system", "") or "").upper() == system
            and str(item.get("status", "") or "").casefold() not in {"completed", "removed", "expired"}
        )
        danger, owners = self.danger_coverage()
        self.selection_title.setText(system)
        lines = [
            self.text("map_selected_details", region=region, security=f"{security:.2f}", constellation=constellation or "—"),
            self.text("map_selected_characters", names=", ".join(characters) if characters else "—"),
            self.text("map_selected_escalations", count=escalation_count),
        ]
        if system in danger:
            lines.append(
                self.text(
                    "map_selected_danger",
                    jumps=danger[system],
                    names=", ".join(owners.get(system, ())) or "—",
                )
            )
        self.selection_details.setText("\n".join(lines))
