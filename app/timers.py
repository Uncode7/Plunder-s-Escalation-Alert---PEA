from __future__ import annotations

import time
import uuid
from datetime import datetime
from typing import Any, Callable

from PySide6.QtCore import QByteArray, QTimer, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSlider,
    QSizePolicy,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
)


from .detached_timer import DetachedTimerWindow

def format_duration(seconds: float) -> str:
    total = max(0, int(round(seconds)))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}" if hours else f"{minutes:02d}:{secs:02d}"


class NoWheelComboBox(QComboBox):
    """Prevent accidental selection changes while the timer page scrolls."""

    def wheelEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        event.ignore()


class ActivityTimerWidget(QWidget):
    """Independent activity stopwatch and compact history."""

    def __init__(
        self,
        config: Any,
        translator: Callable[..., str],
        escalations_provider: Callable[[], list[dict[str, object]]],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        # The tab must remain usable on smaller windows. Its three major
        # regions are manually resizable through a vertical splitter.
        self.setMinimumSize(720, 620)
        self.config = config
        self._demo_ui = False
        self.translate = translator
        self.escalations_provider = escalations_provider
        self._started_monotonic: float | None = None
        self._elapsed_before_start = 0.0
        self._running = False
        self._overlay_window: DetachedTimerWindow | None = None
        self._overlay_settings_dialog: QDialog | None = None
        self._overlay_geometry_save_timer = QTimer(self)
        self._overlay_geometry_save_timer.setSingleShot(True)
        self._overlay_geometry_save_timer.setInterval(300)
        self._overlay_geometry_save_timer.timeout.connect(self._save_overlay_geometry)
        self._splitter_save_timer = QTimer(self)
        self._splitter_save_timer.setSingleShot(True)
        self._splitter_save_timer.setInterval(300)
        self._splitter_save_timer.timeout.connect(self._persist_splitter_sizes)
        self._build_ui()
        self._load_history()
        self.refresh_escalations()
        self.apply_translations()
        self.timer = QTimer(self)
        self.timer.setInterval(200)
        self.timer.timeout.connect(self._update_display)
        self.timer.start()

    def text(self, key: str, **values: object) -> str:
        return self.translate(key, **values)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(0)

        self.main_splitter = QSplitter(Qt.Orientation.Vertical)
        self.main_splitter.setObjectName("activityTimerVerticalSplitter")
        self.main_splitter.setChildrenCollapsible(False)
        self.main_splitter.setHandleWidth(8)
        self.main_splitter.splitterMoved.connect(self._save_splitter_sizes)

        current = QGroupBox()
        current.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        form = QGridLayout(current)
        form.setContentsMargins(10, 12, 10, 9)
        form.setHorizontalSpacing(7)
        form.setVerticalSpacing(5)
        self.clock_label = QLabel("00:00")
        font = self.clock_label.font()
        font.setPointSize(25)
        font.setBold(True)
        self.clock_label.setFont(font)
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.clock_label.setMinimumHeight(46)
        self.activity_label = QLabel()
        self.activity_edit = QLineEdit()
        self.activity_edit.setPlaceholderText(self.text("timers_activity_placeholder"))
        self.escalation_label = QLabel()
        self.escalation_combo = NoWheelComboBox()
        self.system_label = QLabel()
        self.system_edit = QLineEdit()
        self.system_edit.setPlaceholderText(self.text("timers_system_placeholder"))
        self.notes_label = QLabel()
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText(self.text("timers_notes_placeholder"))
        self.notes_edit.setMinimumHeight(38)
        self.notes_edit.setMaximumHeight(72)
        for editor in (self.activity_edit, self.escalation_combo, self.system_edit):
            editor.setMinimumHeight(26)
        form.addWidget(self.activity_label, 0, 0)
        form.addWidget(self.activity_edit, 0, 1, 1, 2)
        form.addWidget(self.escalation_label, 1, 0)
        form.addWidget(self.escalation_combo, 1, 1, 1, 2)
        form.addWidget(self.system_label, 2, 0)
        form.addWidget(self.system_edit, 2, 1, 1, 2)
        form.addWidget(self.notes_label, 3, 0)
        form.addWidget(self.notes_edit, 3, 1, 1, 2)
        # Keep the stopwatch in a dedicated right-hand panel. Its controls live
        # directly below the digits so the form on the left keeps its full width.
        clock_panel = QWidget()
        clock_panel_layout = QVBoxLayout(clock_panel)
        clock_panel_layout.setContentsMargins(4, 0, 0, 0)
        clock_panel_layout.setSpacing(6)
        clock_panel_layout.addWidget(self.clock_label, 1)
        actions = QGridLayout()
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setSpacing(5)
        self.start_button = QPushButton()
        self.pause_button = QPushButton()
        self.finish_button = QPushButton()
        self.cancel_button = QPushButton()
        self.start_button.setObjectName("primaryButton")
        self.cancel_button.setObjectName("dangerButton")
        self.start_button.clicked.connect(self.start_or_resume)
        self.pause_button.clicked.connect(self.pause)
        self.finish_button.clicked.connect(self.finish)
        self.cancel_button.clicked.connect(self.cancel)
        for button in (
            self.start_button, self.pause_button, self.finish_button, self.cancel_button
        ):
            button.setMinimumHeight(28)
        actions.addWidget(self.start_button, 0, 0)
        actions.addWidget(self.pause_button, 0, 1)
        actions.addWidget(self.finish_button, 1, 0)
        actions.addWidget(self.cancel_button, 1, 1)
        clock_panel_layout.addLayout(actions)
        overlay_row = QHBoxLayout()
        overlay_row.setContentsMargins(0, 0, 0, 0)
        overlay_row.setSpacing(4)
        self.overlay_button = QPushButton()
        self.overlay_button.clicked.connect(self.toggle_overlay)
        self.overlay_settings_button = QToolButton()
        self.overlay_settings_button.setText("⚙")
        self.overlay_settings_button.setObjectName("compactGearButton")
        self.overlay_settings_button.setAutoRaise(True)
        self.overlay_settings_button.clicked.connect(self.show_overlay_settings)
        overlay_row.addWidget(self.overlay_button, 1)
        overlay_row.addWidget(self.overlay_settings_button)
        clock_panel_layout.addLayout(overlay_row)
        form.addWidget(clock_panel, 0, 3, 4, 1)
        form.setColumnStretch(1, 4)
        form.setColumnStretch(2, 3)
        form.setColumnStretch(3, 3)
        current.setMinimumHeight(175)
        self.main_splitter.addWidget(current)
        self.current_group = current

        summary = QGroupBox()
        summary.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        summary_layout = QHBoxLayout(summary)
        summary_layout.setContentsMargins(10, 10, 10, 8)
        summary_layout.setSpacing(8)
        self.last_label = QLabel()
        self.best_label = QLabel()
        self.average_label = QLabel()
        self.count_label = QLabel()
        for label in (self.last_label, self.best_label, self.average_label, self.count_label):
            label.setWordWrap(True)
            summary_layout.addWidget(label)
        summary_layout.addStretch()
        summary.setMinimumHeight(44)
        self.main_splitter.addWidget(summary)
        self.summary_group = summary

        history_group = QGroupBox()
        history_group.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        history_layout = QVBoxLayout(history_group)
        history_layout.setContentsMargins(10, 12, 10, 9)
        history_layout.setSpacing(6)
        filter_row = QHBoxLayout()
        self.filter_label = QLabel()
        self.filter_combo = NoWheelComboBox()
        self.filter_combo.currentIndexChanged.connect(self.apply_history_filter)
        filter_row.addWidget(self.filter_label)
        filter_row.addWidget(self.filter_combo, 1)
        history_layout.addLayout(filter_row)
        self.history_table = QTableWidget(0, 6)
        self.history_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.history_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.history_table.setAlternatingRowColors(True)
        self.history_table.verticalHeader().setVisible(False)
        header = self.history_table.horizontalHeader()
        for column in range(5):
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        self.history_table.setMinimumHeight(90)
        history_layout.addWidget(self.history_table, 1)
        row = QHBoxLayout()
        self.duplicate_button = QPushButton()
        self.delete_button = QPushButton()
        self.clear_button = QPushButton()
        self.delete_button.setObjectName("dangerButton")
        self.clear_button.setObjectName("dangerButton")
        self.duplicate_button.clicked.connect(self.duplicate_selected)
        self.delete_button.clicked.connect(self.delete_selected)
        self.clear_button.clicked.connect(self.clear_history)
        row.addWidget(self.duplicate_button)
        row.addWidget(self.delete_button)
        row.addStretch()
        row.addWidget(self.clear_button)
        history_layout.addLayout(row)
        history_group.setMinimumHeight(125)
        self.main_splitter.addWidget(history_group)
        self.history_group = history_group

        self.main_splitter.setStretchFactor(0, 3)
        self.main_splitter.setStretchFactor(1, 1)
        self.main_splitter.setStretchFactor(2, 3)
        saved = self.config.get("activity_timer_splitter_sizes", [])
        if isinstance(saved, list) and len(saved) == 3:
            try:
                sizes = [max(0, int(value)) for value in saved]
            except (TypeError, ValueError):
                sizes = []
            if sum(sizes) > 0:
                self.main_splitter.setSizes(sizes)
            else:
                self.main_splitter.setSizes([250, 70, 250])
        else:
            self.main_splitter.setSizes([250, 70, 250])
        root.addWidget(self.main_splitter, 1)
        self.set_responsive_scale(1.0)

    def resizeEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        super().resizeEvent(event)
        local_scale = min(
            max(1.0, float(self.width())) / 1180.0,
            max(1.0, float(self.height())) / 650.0,
        )
        self.set_responsive_scale(local_scale)

    def _save_splitter_sizes(self, *_args: object) -> None:
        if hasattr(self, "_splitter_save_timer"):
            self._splitter_save_timer.start()

    def _persist_splitter_sizes(self) -> None:
        if not hasattr(self, "main_splitter"):
            return
        sizes = self.main_splitter.sizes()
        self.config.data["activity_timer_splitter_sizes"] = sizes
        stored = self.config.get("ui_splitter_sizes", {})
        splitters = dict(stored) if isinstance(stored, dict) else {}
        splitters["activityTimerVerticalSplitter"] = sizes
        self.config.data["ui_splitter_sizes"] = splitters
        self.config.save()

    def set_responsive_scale(self, scale: float) -> None:
        """Adjust timer typography while preserving manually chosen panel sizes."""

        scale = max(0.78, min(1.18, float(scale)))
        clock_font = self.clock_label.font()
        clock_font.setPointSizeF(max(18.0, 27.0 * scale))
        clock_font.setBold(True)
        self.clock_label.setFont(clock_font)
        self.clock_label.setMinimumHeight(max(38, int(round(50 * scale))))
        row_height = max(24, int(round(28 * scale)))
        for editor in (self.activity_edit, self.escalation_combo, self.system_edit):
            editor.setMinimumHeight(row_height)
        for button in (
            self.start_button, self.pause_button, self.finish_button,
            self.cancel_button, self.duplicate_button, self.delete_button,
            self.clear_button, self.overlay_button,
        ):
            button.setMinimumHeight(row_height)

    def apply_translations(self) -> None:
        self.current_group.setTitle(self.text("timers_current_group"))
        self.summary_group.setTitle(self.text("timers_summary_group"))
        self.history_group.setTitle(self.text("timers_history_group"))
        self.activity_label.setText(self.text("timers_activity"))
        self.escalation_label.setText(self.text("timers_escalation"))
        self.system_label.setText(self.text("timers_system"))
        self.notes_label.setText(self.text("timers_notes"))
        self.activity_edit.setPlaceholderText(self.text("timers_activity_placeholder"))
        self.system_edit.setPlaceholderText(self.text("timers_system_placeholder"))
        self.notes_edit.setPlaceholderText(self.text("timers_notes_placeholder"))
        self.start_button.setText(self.text("timers_start" if not self._elapsed_before_start else "timers_resume"))
        self.pause_button.setText(self.text("timers_pause"))
        self.finish_button.setText(self.text("timers_finish"))
        self.cancel_button.setText(self.text("timers_stop"))
        self.overlay_button.setText(
            self.text("timers_overlay_attach")
            if self._overlay_window is not None and self._overlay_window.isVisible()
            else self.text("timers_overlay_detach")
        )
        self.overlay_settings_button.setToolTip(self.text("timers_overlay_settings"))
        if self._overlay_window is not None:
            self._overlay_window.anchor.label.setText(self.text("timers_overlay_move"))
            self._overlay_window.refresh_from_source()
        self.duplicate_button.setText(self.text("timers_duplicate"))
        self.delete_button.setText(self.text("timers_delete"))
        self.clear_button.setText(self.text("timers_clear"))
        self.filter_label.setText(self.text("timers_filter"))
        if self.filter_combo.count():
            self.filter_combo.setItemText(0, self.text("timers_filter_all"))
        headers = ["timers_date", "timers_activity", "timers_escalation", "timers_system", "timers_duration", "timers_notes"]
        self.history_table.setHorizontalHeaderLabels([self.text(key) for key in headers])
        self._refresh_summary()

    def _ensure_overlay_window(self) -> DetachedTimerWindow:
        if self._overlay_window is None:
            window = DetachedTimerWindow(self)
            window.closing.connect(self._on_overlay_hidden)
            window.geometryChanged.connect(self._queue_overlay_geometry_save)
            window.set_background_opacity(
                int(self.config.get("detached_timer_background_opacity", 0) or 0)
            )
            window.set_always_on_top(
                bool(self.config.get("detached_timer_always_on_top", False))
            )
            window.set_handles_visible(
                bool(self.config.get("detached_timer_handles_visible", True))
            )
            raw = str(self.config.get("detached_timer_geometry", "") or "").strip()
            restored = False
            if raw:
                try:
                    restored = bool(
                        window.restoreGeometry(QByteArray.fromBase64(raw.encode("ascii")))
                    )
                except (ValueError, TypeError, RuntimeError):
                    restored = False
            if not restored:
                screen = self.window().screen() or QApplication.primaryScreen()
                if screen is not None:
                    window.relocate(
                        screen.availableGeometry(), preserve_size=False, show=False
                    )
            self._overlay_window = window
        return self._overlay_window

    def toggle_overlay(self) -> None:
        window = self._ensure_overlay_window()
        if window.isVisible():
            self._save_overlay_geometry()
            window.hide()
        else:
            window.show()
            window.raise_()
            window.refresh_from_source()
        self.apply_translations()

    def _on_overlay_hidden(self) -> None:
        self._save_overlay_geometry()
        self.apply_translations()

    def _queue_overlay_geometry_save(self) -> None:
        if self._overlay_window is not None and self._overlay_window.isVisible():
            self._overlay_geometry_save_timer.start()

    def _save_overlay_geometry(self) -> None:
        window = self._overlay_window
        if window is None:
            return
        try:
            encoded = bytes(window.saveGeometry().toBase64()).decode("ascii")
        except RuntimeError:
            return
        self.config.set("detached_timer_geometry", encoded)

    def show_overlay_settings(self) -> None:
        if self._overlay_settings_dialog is None:
            dialog = QDialog(self)
            dialog.setWindowTitle(self.text("timers_overlay_settings"))
            layout = QGridLayout(dialog)
            layout.setContentsMargins(10, 10, 10, 10)
            layout.setHorizontalSpacing(8)
            layout.setVerticalSpacing(7)
            opacity_label = QLabel()
            opacity_slider = QSlider(Qt.Orientation.Horizontal)
            opacity_slider.setRange(0, 100)
            opacity_slider.valueChanged.connect(self.set_overlay_opacity)
            always_top = QPushButton()
            always_top.setCheckable(True)
            always_top.toggled.connect(self.set_overlay_always_on_top)
            handles = QPushButton()
            handles.setCheckable(True)
            handles.toggled.connect(self.set_overlay_handles_visible)
            reset = QPushButton()
            reset.setObjectName("dangerButton")
            reset.clicked.connect(self.reset_overlay_settings)
            layout.addWidget(opacity_label, 0, 0)
            layout.addWidget(opacity_slider, 0, 1)
            layout.addWidget(always_top, 1, 0, 1, 2)
            layout.addWidget(handles, 2, 0, 1, 2)
            layout.addWidget(reset, 3, 0, 1, 2)
            dialog.opacity_label = opacity_label
            dialog.opacity_slider = opacity_slider
            dialog.always_top_button = always_top
            dialog.handles_button = handles
            dialog.reset_button = reset
            self._overlay_settings_dialog = dialog
        dialog = self._overlay_settings_dialog
        dialog.setWindowTitle(self.text("timers_overlay_settings"))
        dialog.opacity_label.setText(self.text("timers_overlay_opacity"))
        dialog.always_top_button.setText(self.text("timers_overlay_always_on_top"))
        dialog.handles_button.setText(self.text("timers_overlay_show_handles"))
        dialog.reset_button.setText(self.text("timers_overlay_reset"))
        for widget in (
            dialog.opacity_slider,
            dialog.always_top_button,
            dialog.handles_button,
        ):
            widget.blockSignals(True)
        dialog.opacity_slider.setValue(
            int(self.config.get("detached_timer_background_opacity", 0) or 0)
        )
        dialog.always_top_button.setChecked(
            bool(self.config.get("detached_timer_always_on_top", False))
        )
        dialog.handles_button.setChecked(
            bool(self.config.get("detached_timer_handles_visible", True))
        )
        for widget in (
            dialog.opacity_slider,
            dialog.always_top_button,
            dialog.handles_button,
        ):
            widget.blockSignals(False)
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def set_overlay_opacity(self, value: int) -> None:
        self.config.set("detached_timer_background_opacity", int(value))
        self._ensure_overlay_window().set_background_opacity(int(value))

    def set_overlay_always_on_top(self, enabled: bool) -> None:
        self.config.set("detached_timer_always_on_top", bool(enabled))
        self._ensure_overlay_window().set_always_on_top(bool(enabled))

    def set_overlay_handles_visible(self, enabled: bool) -> None:
        self.config.set("detached_timer_handles_visible", bool(enabled))
        self._ensure_overlay_window().set_handles_visible(bool(enabled))

    def reset_overlay_settings(self) -> None:
        self.config.data["detached_timer_geometry"] = ""
        self.config.data["detached_timer_background_opacity"] = 0
        self.config.data["detached_timer_always_on_top"] = False
        self.config.data["detached_timer_handles_visible"] = True
        self.config.save()
        window = self._ensure_overlay_window()
        was_visible = window.isVisible()
        window.set_background_opacity(0)
        window.set_always_on_top(False)
        window.set_handles_visible(True)
        screen = self.window().screen() or QApplication.primaryScreen()
        if screen is not None:
            window.resize(340, 126)
            window.relocate(
                screen.availableGeometry(), preserve_size=True, show=was_visible
            )
        self.show_overlay_settings()
        self._save_overlay_geometry()

    def shutdown_overlay(self) -> None:
        self._overlay_geometry_save_timer.stop()
        if self._overlay_settings_dialog is not None:
            self._overlay_settings_dialog.hide()
        window = self._overlay_window
        if window is None:
            return
        self._save_overlay_geometry()
        window.setProperty("pearlShuttingDown", True)
        window.blockSignals(True)
        window.hide()
        window.close()
        window.deleteLater()
        self._overlay_window = None

    def refresh_escalations(self) -> None:
        current_id = self.escalation_combo.currentData()
        self.escalation_combo.blockSignals(True)
        self.escalation_combo.clear()
        self.escalation_combo.addItem(self.text("timers_no_escalation"), "")
        for item in self.escalations_provider():
            status = str(item.get("status", "") or "").casefold()
            if status in {"completed", "removed", "expired"}:
                continue
            identifier = str(item.get("id", "") or "")
            system = str(item.get("system", "") or "")
            kind = str(item.get("escalation_type", item.get("faction", "")) or "")
            self.escalation_combo.addItem(f"{system} · {kind}".strip(" ·"), identifier)
        index = self.escalation_combo.findData(current_id)
        self.escalation_combo.setCurrentIndex(max(0, index))
        if self._demo_ui and self.escalation_combo.count() == 1:
            # Display-only option. Empty data keeps it detached from real escalations.
            self.escalation_combo.addItem(self.text("timers_demo_activity"), "")
            self.escalation_combo.setCurrentIndex(1)
        self.escalation_combo.blockSignals(False)

    def elapsed(self) -> float:
        if self._running and self._started_monotonic is not None:
            return self._elapsed_before_start + (time.monotonic() - self._started_monotonic)
        return self._elapsed_before_start

    def start_or_resume(self) -> None:
        if self._running:
            return
        self._started_monotonic = time.monotonic()
        self._running = True
        self.start_button.setEnabled(False)
        self.pause_button.setEnabled(True)

    def pause(self) -> None:
        if not self._running:
            return
        self._elapsed_before_start = self.elapsed()
        self._started_monotonic = None
        self._running = False
        self.start_button.setEnabled(True)
        self.start_button.setText(self.text("timers_resume"))

    def cancel(self) -> None:
        self._running = False
        self._started_monotonic = None
        self._elapsed_before_start = 0.0
        self.clock_label.setText("00:00")
        self.start_button.setEnabled(True)
        self.start_button.setText(self.text("timers_start"))

    def finish(self) -> None:
        duration = self.elapsed()
        if duration < 1.0:
            return
        escalation_id = str(self.escalation_combo.currentData() or "")
        escalation_text = self.escalation_combo.currentText() if escalation_id else ""
        escalation_type = ""
        if escalation_id:
            selected = next((
                item for item in self.escalations_provider()
                if str(item.get("id", "") or "") == escalation_id
            ), None)
            if selected is not None:
                escalation_type = str(selected.get("escalation_type", selected.get("faction", "")) or "")
        entry = {
            "id": uuid.uuid4().hex,
            "finished_at": datetime.now().isoformat(timespec="seconds"),
            "activity": self.activity_edit.text().strip() or escalation_text or self.text("timers_default_activity"),
            "escalation_id": escalation_id,
            "escalation": escalation_text,
            "escalation_type": escalation_type,
            "system": self.system_edit.text().strip().upper(),
            "duration_seconds": round(duration, 3),
            "notes": self.notes_edit.toPlainText().strip(),
        }
        history = self._history()
        history.append(entry)
        self.config.set("activity_timer_history", history[-500:])
        self.cancel()
        self._load_history()

    def _demo_history(self) -> list[dict[str, object]]:
        """Non-persistent rows used only to calibrate a fully populated Timer tab."""
        return list(reversed([
            {
                "id": "demo-timer-1",
                "finished_at": "2026-08-04T10:42:00",
                "activity": "Angel Cartel Naval Shipyard",
                "escalation": "10/10 · UALX-3",
                "escalation_type": "10/10",
                "system": "UALX-3",
                "duration_seconds": 1122,
                "notes": self.text("timers_demo_note_loot_fuel"),
            },
            {
                "id": "demo-timer-2",
                "finished_at": "2026-08-04T09:58:00",
                "activity": "Blood Raider Naval Shipyard",
                "escalation": "10/10 · ABE-M2",
                "escalation_type": "10/10",
                "system": "ABE-M2",
                "duration_seconds": 1387,
                "notes": self.text("timers_demo_note_ansiblex_return"),
            },
            {
                "id": "demo-timer-3",
                "finished_at": "2026-08-03T23:16:00",
                "activity": "The Maze",
                "escalation": "10/10 · 3L3N-X",
                "escalation_type": "10/10",
                "system": "3L3N-X",
                "duration_seconds": 981,
                "notes": self.text("timers_demo_note_best_time"),
            },
            {
                "id": "demo-timer-4",
                "finished_at": "2026-08-03T22:38:00",
                "activity": "Guristas Military Operations",
                "escalation": "7/10 · 6X7-JO",
                "escalation_type": "7/10",
                "system": "6X7-JO",
                "duration_seconds": 754,
                "notes": self.text("timers_demo_note_gates_only"),
            },
            {
                "id": "demo-timer-5",
                "finished_at": "2026-08-03T21:49:00",
                "activity": "Centus Assembly T.P. Co.",
                "escalation": "10/10 · IL-YTR",
                "escalation_type": "10/10",
                "system": "IL-YTR",
                "duration_seconds": 1256,
                "notes": self.text("timers_demo_note_reused"),
            },
        ]))

    def _history(self) -> list[dict[str, object]]:
        raw = self.config.get("activity_timer_history", [])
        return [dict(item) for item in raw if isinstance(item, dict)] if isinstance(raw, list) else []

    def _display_history(self) -> list[dict[str, object]]:
        history = self._history()
        return history if history or not self._demo_ui else self._demo_history()

    def _load_history(self) -> None:
        history = list(reversed(self._display_history()))
        selected_filter = self.filter_combo.currentData() or self.config.get("activity_timer_filter", "all")
        types = sorted({
            str(entry.get("escalation_type", "") or "")
            for entry in history
            if str(entry.get("escalation_type", "") or "")
        }, key=str.casefold)
        self.filter_combo.blockSignals(True)
        self.filter_combo.clear()
        self.filter_combo.addItem(self.text("timers_filter_all"), "all")
        for kind in types:
            self.filter_combo.addItem(kind, kind)
        self.filter_combo.setCurrentIndex(max(0, self.filter_combo.findData(selected_filter)))
        self.filter_combo.blockSignals(False)
        self.history_table.setRowCount(len(history))
        for row, entry in enumerate(history):
            values = (
                str(entry.get("finished_at", "")),
                str(entry.get("activity", "")),
                str(entry.get("escalation", "")),
                str(entry.get("system", "")),
                format_duration(float(entry.get("duration_seconds", 0) or 0)),
                str(entry.get("notes", "")),
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setData(Qt.ItemDataRole.UserRole, str(entry.get("id", "")))
                item.setData(Qt.ItemDataRole.UserRole + 1, str(entry.get("escalation_type", "") or ""))
                self.history_table.setItem(row, column, item)
        self.apply_history_filter()
        self._refresh_summary()

    def apply_history_filter(self, *_args: object) -> None:
        selected = str(self.filter_combo.currentData() or "all")
        self.config.set("activity_timer_filter", selected)
        for row in range(self.history_table.rowCount()):
            item = self.history_table.item(row, 0)
            kind = str(item.data(Qt.ItemDataRole.UserRole + 1) or "") if item else ""
            self.history_table.setRowHidden(row, selected != "all" and kind != selected)

    def _refresh_summary(self) -> None:
        history = self._display_history()
        durations = [float(item.get("duration_seconds", 0) or 0) for item in history if float(item.get("duration_seconds", 0) or 0) > 0]
        self.last_label.setText(self.text("timers_last", value=format_duration(durations[-1]) if durations else "—"))
        self.best_label.setText(self.text("timers_best", value=format_duration(min(durations)) if durations else "—"))
        self.average_label.setText(self.text("timers_average", value=format_duration(sum(durations) / len(durations)) if durations else "—"))
        self.count_label.setText(self.text("timers_count", value=len(durations)))

    def _selected_id(self) -> str:
        row = self.history_table.currentRow()
        item = self.history_table.item(row, 0) if row >= 0 else None
        return str(item.data(Qt.ItemDataRole.UserRole) or "") if item else ""

    def duplicate_selected(self) -> None:
        selected = self._selected_id()
        entry = next((item for item in self._display_history() if str(item.get("id", "")) == selected), None)
        if not entry:
            return
        self.activity_edit.setText(str(entry.get("activity", "")))
        self.system_edit.setText(str(entry.get("system", "")))
        self.notes_edit.setPlainText(str(entry.get("notes", "")))
        escalation_id = str(entry.get("escalation_id", ""))
        index = self.escalation_combo.findData(escalation_id)
        self.escalation_combo.setCurrentIndex(max(0, index))

    def delete_selected(self) -> None:
        selected = self._selected_id()
        if not selected or selected.startswith("demo-timer-"):
            return
        self.config.set("activity_timer_history", [item for item in self._history() if str(item.get("id", "")) != selected])
        self._load_history()

    def clear_history(self) -> None:
        if not self._history():
            return
        if QMessageBox.question(self, self.text("timers_clear_title"), self.text("timers_clear_confirm")) != QMessageBox.StandardButton.Yes:
            return
        self.config.set("activity_timer_history", [])
        self._load_history()

    def _update_display(self) -> None:
        elapsed = self.elapsed()
        if self._demo_ui and not self._running and elapsed <= 0 and not self._history():
            self.clock_label.setText("18:42")
            return
        self.clock_label.setText(format_duration(elapsed))
