from __future__ import annotations

import html
import logging
import json
import locale
import re
import time
import uuid
from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Iterable

LOGGER = logging.getLogger(__name__)

from PySide6.QtCore import QByteArray, QEvent, QLocale, QMetaObject, QThread, QTimer, Qt, QUrl
from PySide6.QtGui import QAction, QCloseEvent, QColor, QDesktopServices, QIcon, QKeySequence
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QCompleter,
    QDialog,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSlider,
    QSizePolicy,
    QSpinBox,
    QSplitter,
    QSystemTrayIcon,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .alerts import SOUND_PRESETS, SoundManager
from .background_tasks import BackgroundTaskHub
from .build_compat import (
    RECOMMENDATION_ID,
    current_python_runtime,
    should_warn_about_python_runtime,
)
from .escalation_alarms import due_escalation_alarm
from .fleet_alerts import detect_regional_fleet_spike
from . import __version__
from .app_paths import crash_log_path, log_path, resource_path, universe_data_path
from .crash_diagnostics import runtime_marker
from .autostart import set_start_with_windows
from .chatlogs import (
    ChatMessage,
    discover_channels,
    discover_character_names,
    find_chatlogs_directory,
    is_private_chat_log,
)
from .config import DEFAULT_FACTION_FILTERS, ConfigStore
from .ansiblex import (
    ANSIBLEX_TYPE_ID,
    PHAROLUX_TYPE_ID,
    AnsiblexLink,
    infer_ansiblex_from_structure,
    load_ansiblex_links,
    merge_ansiblex_links,
    parse_ansiblex_text,
    remove_links_for_system,
    serialize_ansiblex_links,
    temporarily_disable_links_for_system,
)
from .esi import (
    DEFAULT_ESI_CLIENT_ID,
    DEFAULT_REDIRECT_URI,
    EsiAuthManager,
    EsiClient,
    EsiTemporaryError,
)
from .esi_settings import CONTACT_ESI_SCOPES, ESI_SCOPES, OPTIONAL_STRUCTURE_ESI_SCOPES
from .fuel import (
    DEFAULT_ISOTOPE_PRICES,
    JumpShip,
    estimate_jump_fuel,
    is_jump_freighter,
    jump_ship_catalog,
    ships_for_profile,
)
from .mail_sync import (
    MAIL_SYNC_MAX_HEADERS,
    build_mail_sync_messages,
    find_latest_complete_mail_sync,
)
from .matcher import MANUAL_REGION, AlertMatcher, MatchResult, SystemMatch
from .location_escalation_import import (
    location_clipboard_preview_rows,
    location_row_identity,
    parse_locations_clipboard,
)
from .preview_tool import PreviewToolWidget, WindowsApi
from .map_tool.widget import MapToolWidget
from .map_live_data import LiveMapDataClient, METRIC_KEYS
from .timers import ActivityTimerWidget
from .teamwork import closed_teamwork_source_ids
from .teamwork_widget import TeamworkFCWidget
from .pathfinder import is_wormhole_system, normalize_pathfinder_connections
from .route_integrity import audit_route_payload, normalize_route_payload
from .pharolux_access import (
    DEFAULT_ALLOWED_ALLIANCE_NAMES,
    allowed_pharolux_alliance_ids,
    pharolux_owner_allowed,
)
from .pathfinder_widget import PathfinderWidget
from .industry_widget import IndustryProductionWidget
from .industry_mining_widget import IndustryMiningWidget
from .detached_map import DetachedMapWindow
from .killfeed import (
    MiniBattleReport,
    RegionalLoss,
    compact_recent_losses,
    recent_player_losses,
    fetch_character_affiliations,
    fetch_regional_losses,
    merge_loss_cache,
    positive_contact_ids,
)
from .map_tool.markers import INTEL_TTL_SECONDS, MARKET_TTL_SECONDS
from .performance import log_ui_stall
from .intel import evaluate_intel_message, normalize_terms
from .navigation import (
    JUMP_PROFILES,
    HybridStep,
    distance_ly,
    is_highsec_system,
    jump_profile_range_ly,
    jump_ship_can_enter_highsec,
    plan_gate_multi_stop_route,
    plan_gate_route_with_ansiblex,
    plan_hybrid_jump_route,
    plan_hybrid_multi_stop_route,
    plan_cyno_support_route,
    pharolux_support_options,
)
from .transfer import build_transfer_payload, import_transfer_payload
from .translations import LANGUAGE_OPTIONS, translate
from .universe import USER_AGENT, UniverseDatabase, download_and_build_universe
from .workers import ChatMonitorWorker
from .update_manager import (
    GITHUB_RELEASES_URL,
    ReleaseInfo,
    fetch_latest_stable_release,
    is_newer_version,
)

APP_TITLE = "PEARL - Plunder's Escalation Alerts, Routes and Locals"
DONATE_URL = "https://zkillboard.com/character/2116662655/"
SDE_DOWNLOAD_ESTIMATE = "100-150 MB"
HISTORY_MIN_CONTENT_HEIGHT = 520
MY_ESCALATIONS_MIN_CONTENT_HEIGHT = 560
NAVIGATION_MIN_CONTENT_HEIGHT = 0
APP_UPDATE_CACHE_SECONDS = 3 * 60 * 60


def split_lines(text: str) -> list[str]:
    values: list[str] = []
    for line in text.replace(",", "\n").replace(";", "\n").splitlines():
        value = line.strip()
        if value and value not in values:
            values.append(value)
    return values


def alert_keywords(text: str) -> list[str]:
    return [
        value for value in split_lines(text)
        if value.casefold() not in {"motd", "wtb"}
    ]


def message_marks_offer_unavailable(text: str, system: str, seller: str) -> bool:
    """Match short market replies such as "WSK x" or "Seller Name x"."""
    return message_selects_offer(text, system, seller, (system,))


def offer_reply_quantities(
    text: str,
    seller: str,
    offered_systems: Iterable[str],
) -> dict[str, int]:
    """Return how many units a market reply selects for each offered system.

    ``SYSTEM x`` selects one repeated offer, while ``SYSTEM x2`` or ``2x SYSTEM``
    selects two. A seller-name reply without a system keeps the legacy behavior and
    selects every unit in that offer.
    """
    normalized = text.casefold()
    if not re.search(r"(?<!\w)(?:x\s*\d{0,2}|\d{1,2}\s*x)(?!\w)", text, re.IGNORECASE):
        return {}
    offered = [str(value).upper() for value in offered_systems]
    available_counts: dict[str, int] = {}
    for value in offered:
        available_counts[value] = available_counts.get(value, 0) + 1

    tokens = list(re.finditer(r"[A-Z0-9-]{3,}", text.upper()))
    referenced: dict[str, int] = {}
    for token_match in tokens:
        token = token_match.group(0)
        matches = [system for system in available_counts if system.startswith(token)]
        if len(matches) != 1:
            continue
        system = matches[0]
        before = text[max(0, token_match.start() - 10):token_match.start()]
        after = text[token_match.end():token_match.end() + 10]
        quantity = 1
        before_match = re.search(r"(?:^|[\s,;])(\d{1,2})\s*x?\s*$", before, re.IGNORECASE)
        after_match = re.search(r"^\s*x\s*(\d{1,2})?", after, re.IGNORECASE)
        if after_match:
            quantity = int(after_match.group(1) or 1)
        elif before_match and re.search(r"x", before, re.IGNORECASE):
            quantity = int(before_match.group(1))
        referenced[system] = min(
            available_counts[system],
            referenced.get(system, 0) + max(1, quantity),
        )

    if referenced:
        if len(referenced) == 1:
            global_quantity = re.search(r"(?<!\w)x\s*(\d{1,2})(?!\w)", text, re.IGNORECASE)
            if global_quantity:
                system = next(iter(referenced))
                referenced[system] = min(available_counts[system], int(global_quantity.group(1)))
        return referenced

    seller_name = seller.strip().casefold()
    if seller_name and seller_name in normalized:
        return dict(available_counts)
    return {}


def message_selects_offer(
    text: str,
    system: str,
    seller: str,
    offered_systems: Iterable[str],
) -> bool:
    return offer_reply_quantities(text, seller, offered_systems).get(system.upper(), 0) > 0


def market_reply_action(
    text: str,
    author: str,
    buyer_characters: Iterable[str],
    system: str,
    seller: str,
    offered_systems: Iterable[str],
) -> str:
    if not message_selects_offer(text, system, seller, offered_systems):
        return ""
    buyers = {
        str(character).strip().casefold()
        for character in buyer_characters
        if str(character).strip()
    }
    return "purchased" if author.strip().casefold() in buyers else "unavailable"


def should_mark_offer_outdated(
    previous_channel: str,
    previous_seller: str,
    previous_state: str,
    new_channel: str,
    new_seller: str,
) -> bool:
    return (
        previous_state == "ready"
        and previous_channel == new_channel
        and bool(new_seller.strip())
        and previous_seller.strip().casefold() == new_seller.strip().casefold()
    )


def find_route_segment(
    route_systems: Iterable[str],
    leg_distances: Iterable[float],
    origin: str,
    destination: str,
) -> tuple[int, int, tuple[float, ...]] | None:
    systems = [str(system).upper() for system in route_systems]
    legs = [float(distance) for distance in leg_distances]
    start_name = origin.strip().upper()
    end_name = destination.strip().upper()
    for start in range(len(systems) - 1):
        if systems[start] != start_name:
            continue
        for end in range(start + 1, len(systems)):
            if systems[end] != end_name:
                continue
            segment = tuple(legs[start:end])
            if len(segment) == end - start:
                return start, end, segment
    return None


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


class ClickOnlyComboBox(QComboBox):
    """Prevent accidental value changes while the user scrolls the page."""

    def wheelEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        event.ignore()


class CompactStatusLabel(QLabel):
    """Stable one-line status label that never resizes the route sidebar."""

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


def is_primary_region(region: str) -> bool:
    """Hide wormhole/Jove-style code regions from the normal region list."""
    compact = region.strip()
    return not bool(
        re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)+", compact)
        or re.fullmatch(r"[A-Z]-R\d{5}", compact)
        or re.fullmatch(r"ADR\d+", compact)
    )


class MainWindow(QMainWindow):
    def __init__(self, start_minimized: bool = False) -> None:
        super().__init__()
        self.config = ConfigStore()
        self._lite_mode = bool(self.config.get("lite_mode", False))
        stored_regions = self.config.get("selected_regions", [])
        self._selected_region_names = {
            str(region).strip()
            for region in stored_regions
            if str(region).strip()
        } if isinstance(stored_regions, list) else set()
        saved_language = str(self.config.get("language", "") or "")
        self.language = saved_language if saved_language in dict(LANGUAGE_OPTIONS) else detect_language()

        self.universe = UniverseDatabase()
        self.live_map_client = LiveMapDataClient()
        self._live_map_metrics: dict[str, dict[str, dict[str, object]]] = {}
<<<<<<< HEAD
        self._live_incursions: list[dict[str, object]] = []
        self._metaliminal_storms: list[dict[str, object]] = []
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        self._wormhole_connections: list[dict[str, object]] = []
        self._pathfinder_connections: list[dict[str, object]] = []
        self._pathfinder_snapshot: dict[str, object] = {}
        self.sound_manager = SoundManager()
        self.background_tasks = BackgroundTaskHub(runtime_marker)
        self.channels: dict[str, Path] = {}
        self.chatlogs_dir: Path | None = None
        self.channel_sound_widgets: dict[str, dict[str, object]] = {}
        self.channel_custom_paths: dict[str, str] = {}
        self.history_escalation_buttons: dict[str, QPushButton] = {}
        self.history_offer_buttons: list[QPushButton] = []
        self.history_fuel_labels: dict[str, QLabel] = {}
        self.escalation_row_by_id: dict[str, int] = {}
        self.matcher = AlertMatcher({}, [], [], [], [], exact_system_match=True)

        self.monitoring = False
        # Guided first-run market setup. These flags are transient UI state;
        # the actual channel/region choices remain persisted by ConfigStore.
        self._market_setup_channel_dialog_pending = False
        self._market_setup_waiting_for_target = False
        self.monitor_thread: QThread | None = None
        self.monitor_worker: ChatMonitorWorker | None = None
        self.quitting = False
        self._app_update_manual_check = False
        self._app_update_notified_version = ""
        self._app_update_notice_box: QMessageBox | None = None
        self.ansiblex_success_callback: Callable[[object], None] | None = None
        self._ansiblex_interactive_search = False
        self.pharolux_success_callback: Callable[[object], None] | None = None
        self._pharolux_interactive_search = False
        self._last_pharolux_notice_signature: tuple[tuple[object, ...], ...] = ()
        self._fleet_spike_last_alert_monotonic = 0.0
        self._intel_last_alert_monotonic = 0.0
        self._market_last_alert_monotonic = 0.0
        self._contacts_authorization_pending = False
        self._contacts_authorization_character_id = 0
        self._intel_hover_systems: tuple[str, ...] = ()
        self._detached_map_window: DetachedMapWindow | None = None
        self._detached_pathfinder_view: QWidget | None = None
        self._map_attached = True
        self._restoring_detached_geometry = False
        self._destroying_detached_map = False
        self._explicit_map_route_source = ""
        self._navigation_generation = 0
        self._navigation_task_generation = 0
        self._last_active_map_character = ""
        self.mail_sync_success_callback: Callable[[object], None] | None = None
        self.navigation_success_callback: Callable[[object], None] | None = None
        self._calculate_after_location_refresh = False
        self._calculate_temporary_after_location_refresh = False
        self._recommend_after_location_refresh = False
        # Calculated route presentation is transient by default. Route input/settings
        # still persist, but old animated lines must not reappear on a fresh launch
        # unless the user explicitly opted into route persistence.
        self._route_persist_on_close = bool(self.config.get("route_persist_on_close", False))
        if not self._route_persist_on_close:
            self.config.data["map_escalation_plan"] = {}
            self.config.data["map_character_gate_routes"] = {}
            self.config.data["map_current_route"] = {}
            self.config.save()
        stored_plan = self.config.get("map_escalation_plan", {})
        self.recommended_route_result: dict[str, object] | None = (
            dict(stored_plan) if self._route_persist_on_close and isinstance(stored_plan, dict) and stored_plan else None
        )
        stored_current_route = self.config.get("map_current_route", {})
        self.temporary_route_result: dict[str, object] | None = (
            dict(stored_current_route)
            if self._route_persist_on_close and isinstance(stored_current_route, dict) and stored_current_route
            else None
        )
        self.current_fuel_result: dict[str, object] | None = None
        self.current_jump_route_result: dict[str, object] | None = (
            dict(self.temporary_route_result) if isinstance(self.temporary_route_result, dict) else None
        )
        stored_gate_routes = self.config.get("map_character_gate_routes", {})
        self.character_gate_routes: dict[str, dict[str, object]] = (
            {str(name): dict(route) for name, route in stored_gate_routes.items() if isinstance(route, dict)}
            if self._route_persist_on_close and isinstance(stored_gate_routes, dict) else {}
        )
        self.ansiblex_pending_first = ""
        self._ansiblex_authorization_pending = False
        self._ansiblex_auto_discovery_started = False
        self.esi_auth = EsiAuthManager(self)
        self.esi_auth.login_succeeded.connect(self.on_esi_login_succeeded)
        self.esi_auth.login_failed.connect(self.on_esi_login_failed)
        self.esi_client = EsiClient(USER_AGENT)
        self._loading_regions = False
        self._loading_buyer_characters = False
        self._loading_channels = False
        self._loading_intel_channels = False
        self._intel_channels_populated = False
        self._initial_map_layout_applied = False
        stored_splitters = self.config.get("ui_splitter_sizes", {})
        self._startup_saved_splitter_names: set[str] = set()
        if isinstance(stored_splitters, dict):
            for splitter_name, raw_sizes in stored_splitters.items():
                if not isinstance(raw_sizes, list) or not raw_sizes:
                    continue
                try:
                    sizes = [max(0, int(value)) for value in raw_sizes]
                except (TypeError, ValueError):
                    continue
                if sum(sizes) > 0:
                    self._startup_saved_splitter_names.add(str(splitter_name))
        self._loading_intel_characters = False
        self._loading_my_escalations = False
        self._loading_navigation_ui = False
        self._restoring_settings = True
        self._loading_faction_profile = False
        self.faction_profiles = deepcopy(DEFAULT_FACTION_FILTERS)
        self._active_faction_code = ""
        self._restart_pending = False
        self._universe_prompt_shown = False
        self._start_monitor_after_map_update = False
        self._map_attention_state = False
        self._start_attention_state = False
        self._profit_pulse_state = False
        self._preview_host_topmost_state: bool | None = None
        self.map_attention_timer = QTimer(self)
        self.map_attention_timer.setInterval(650)
        self.map_attention_timer.timeout.connect(self.toggle_map_attention)
        self.start_attention_timer = QTimer(self)
        self.start_attention_timer.setInterval(700)
        self.start_attention_timer.timeout.connect(self.toggle_start_attention)
        self.escalation_timer = QTimer(self)
        self.escalation_timer.setInterval(30_000)
        self.escalation_timer.timeout.connect(self.refresh_escalation_timers)
        self.profit_pulse_timer = QTimer(self)
        self.profit_pulse_timer.setInterval(650)
        self.profit_pulse_timer.timeout.connect(self.toggle_profit_pulse)
        self.location_refresh_timer = QTimer(self)
        self.location_refresh_timer.setTimerType(Qt.TimerType.CoarseTimer)
        self.location_refresh_timer.setInterval(10_000)
        self.location_refresh_timer.timeout.connect(self.auto_refresh_esi_locations)
        self.location_ui_buffer_timer = QTimer(self)
        self.location_ui_buffer_timer.setSingleShot(True)
        self.location_ui_buffer_timer.setTimerType(Qt.TimerType.CoarseTimer)
        self.location_ui_buffer_timer.setInterval(220)
        self.location_ui_buffer_timer.timeout.connect(
            self._apply_buffered_location_ui
        )
        self.structure_refresh_timer = QTimer(self)
        self.structure_refresh_timer.setInterval(7_200_000)
        self.structure_refresh_timer.timeout.connect(self.refresh_structure_caches)
        self.app_update_timer = QTimer(self)
        self.app_update_timer.setTimerType(Qt.TimerType.VeryCoarseTimer)
        self.app_update_timer.setInterval(6 * 60 * 60 * 1000)
        self.app_update_timer.timeout.connect(self.check_for_app_update)
        self.live_map_refresh_timer = QTimer(self)
        self.live_map_refresh_timer.setTimerType(Qt.TimerType.VeryCoarseTimer)
        self.live_map_refresh_timer.setInterval(15 * 60 * 1000)
        self.live_map_refresh_timer.timeout.connect(self.refresh_live_map_data)
        self.wormhole_refresh_timer = QTimer(self)
        self.wormhole_refresh_timer.setTimerType(Qt.TimerType.VeryCoarseTimer)
        self.wormhole_refresh_timer.setInterval(5 * 60 * 1000)
        self.wormhole_refresh_timer.timeout.connect(self.refresh_wormhole_connections)
        self.toast_timer = QTimer(self)
        self.toast_timer.setSingleShot(True)
        self.toast_timer.timeout.connect(lambda: self.toast_label.hide())
        self._ui_heartbeat_interval_ms = 250
        self._ui_heartbeat_last = time.perf_counter()
        self._ui_stall_samples: list[dict[str, object]] = []
        self.ui_heartbeat_timer = QTimer(self)
        self.ui_heartbeat_timer.setInterval(self._ui_heartbeat_interval_ms)
        self.ui_heartbeat_timer.timeout.connect(self._check_ui_heartbeat)
        self.background_task_timer = QTimer(self)
        self.background_task_timer.setInterval(40)
        self.background_task_timer.timeout.connect(self._drain_background_tasks)

        self._responsive_scale_timer = QTimer(self)
        self._responsive_scale_timer.setSingleShot(True)
        self._responsive_scale_timer.setInterval(120)
        self._responsive_scale_timer.timeout.connect(self._apply_responsive_scale)
        self._layout_save_timer = QTimer(self)
        self._layout_save_timer.setSingleShot(True)
        self._layout_save_timer.setInterval(350)
        self._layout_save_timer.timeout.connect(self._save_ui_layout_state)
        self._intel_autosave_timer = QTimer(self)
        self._intel_autosave_timer.setSingleShot(True)
        self._intel_autosave_timer.setInterval(300)
        self._intel_autosave_timer.timeout.connect(self._save_intel_settings_automatic)
        self._detached_geometry_save_timer = QTimer(self)
        self._detached_geometry_save_timer.setSingleShot(True)
        self._detached_geometry_save_timer.setInterval(350)
        self._detached_geometry_save_timer.timeout.connect(self._save_detached_map_geometry)
        application_font = QApplication.font()
        self._base_ui_font_point_size = float(application_font.pointSizeF() or 9.0)
        self._last_responsive_scale = 1.0
        self._last_ui_measurements: dict[str, object] = {}
        self._demo_ui = False

        self.setWindowTitle(APP_TITLE)
        # Keep the whole application resizable. Individual dense areas use
        # scroll views or splitters instead of forcing the desktop window to
        # remain wider than smaller monitors.
        self.setMinimumSize(640, 420)
        self.resize(1344, 820)
        icon_path = resource_path("resources", "pearl.ico")
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        self._build_ui()
        self._build_tray()
        self._restore_settings()
        self._restoring_settings = False
        self.retranslate_ui()
        self._apply_lite_mode_runtime(self._lite_mode)
        self.populate_my_escalations()
        self.escalation_timer.start()
        self.location_refresh_timer.start()
        self.structure_refresh_timer.start()
        self.app_update_timer.start()
        self.live_map_refresh_timer.start()
        self.wormhole_refresh_timer.start()
        self._ui_heartbeat_last = time.perf_counter()
        self.ui_heartbeat_timer.start()
        self.background_task_timer.start()
        self._set_monitor_ui_state(False)
        self.refresh_channels()
        self.populate_regions()
        self.rebuild_matcher()
        self.refresh_universe_status()
        QTimer.singleShot(700, self.finish_startup)
        QTimer.singleShot(1800, self.auto_refresh_esi_locations)
        QTimer.singleShot(2800, self.auto_refresh_blue_contacts)
        QTimer.singleShot(1200, self.auto_discover_ansiblex_esi)
        QTimer.singleShot(250, self.refresh_cached_pharolux_background)
        QTimer.singleShot(1800, self._check_escalation_expiry_alarms)
        QTimer.singleShot(3200, self.refresh_live_map_data)
        QTimer.singleShot(4200, self.refresh_wormhole_connections)
        QTimer.singleShot(3500, self.check_for_app_update)
        QTimer.singleShot(0, self._ensure_map_splitter_visibility)
        if not start_minimized:
            QTimer.singleShot(900, self._show_build_python_warning_if_needed)

        if start_minimized:
            QTimer.singleShot(0, self.hide)

    def _show_build_python_warning_if_needed(self) -> None:
        runtime = current_python_runtime()
        dismissed = self.config.get("build_python_warning_dismissed_recommendation", "")
        if not should_warn_about_python_runtime(runtime, dismissed):
            return
        runtime_marker(
            "python_build_warning",
            runtime=runtime.version_text,
            recommended=RECOMMENDATION_ID,
            frozen=runtime.frozen,
        )
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle(self.tr("build_python_warning_title"))
        body_key = (
            "build_python_warning_body_frozen"
            if runtime.frozen
            else "build_python_warning_body_source"
        )
        box.setText(self.tr(body_key, version=runtime.version_text))
        box.setInformativeText(self.tr("build_python_warning_info"))
        box.setStandardButtons(QMessageBox.StandardButton.Ok)
        dont_show = box.addButton(
            self.tr("build_python_warning_dont_show"),
            QMessageBox.ButtonRole.ActionRole,
        )
        box.exec()
        if box.clickedButton() is dont_show:
            self.config.set(
                "build_python_warning_dismissed_recommendation",
                RECOMMENDATION_ID,
            )

    def _drain_background_tasks(self) -> None:
        # Only this GUI-thread timer executes completion callbacks. Worker
        # threads never own or manipulate Qt objects.
        self.background_tasks.drain(maximum=24, time_budget_ms=8.0)

    def tr(self, key: str, **values: object) -> str:
        return translate(self.language, key, **values)

    def market_alert_volume(self) -> float:
        value = (
            self.market_volume_slider.value()
            if hasattr(self, "market_volume_slider")
            else int(self.config.get("market_alert_volume", 100) or 100)
        )
        return max(0.0, min(1.0, float(value) / 100.0))

    def intel_alert_volume(self) -> float:
        value = (
            self.intel_volume_slider.value()
            if hasattr(self, "intel_volume_slider")
            else int(self.config.get("intel_alert_volume", 100) or 100)
        )
        return max(0.0, min(1.0, float(value) / 100.0))

    def _claim_alert_cooldown(self, kind: str) -> bool:
        """Return True only for alerts allowed to notify immediately.

        Messages received during a cooldown are intentionally not queued. They
        can still update history/map state, but they never produce a delayed
        sound or notification after the pause expires.
        """
        now = time.monotonic()
        if kind == "market":
            seconds = max(5, int(self.config.get("market_alert_cooldown_seconds", 5) or 5))
            if now - self._market_last_alert_monotonic < seconds:
                return False
            self._market_last_alert_monotonic = now
            return True
        seconds = max(15, int(self.config.get("intel_alert_cooldown_seconds", 15) or 15))
        if now - self._intel_last_alert_monotonic < seconds:
            return False
        self._intel_last_alert_monotonic = now
        return True

    def on_volume_changed(self, *_args: object) -> None:
        if hasattr(self, "market_volume_value_label"):
            self.market_volume_value_label.setText(
                f"{self.market_volume_slider.value()}%"
            )
        if hasattr(self, "intel_volume_value_label"):
            self.intel_volume_value_label.setText(
                f"{self.intel_volume_slider.value()}%"
            )
        if (
            hasattr(self, "volume_save_timer")
            and not self._restoring_settings
        ):
            self.volume_save_timer.start()

    def save_volume_settings(self) -> None:
        if not hasattr(self, "market_volume_slider"):
            return
        self.config.data["market_alert_volume"] = self.market_volume_slider.value()
        self.config.data["intel_alert_volume"] = self.intel_volume_slider.value()
        self.config.save()

    def _check_ui_heartbeat(self) -> None:
        now = time.perf_counter()
        elapsed_ms = (now - self._ui_heartbeat_last) * 1000.0
        self._ui_heartbeat_last = now
        expected = float(self._ui_heartbeat_interval_ms)
        if elapsed_ms > expected + 60.0:
            self._ui_stall_samples.append({
                "timestamp": datetime.now().astimezone().isoformat(timespec="milliseconds"),
                "elapsed_ms": round(elapsed_ms, 3),
                "expected_ms": expected,
                "excess_ms": round(max(0.0, elapsed_ms - expected), 3),
            })
            self._ui_stall_samples = self._ui_stall_samples[-240:]
        if elapsed_ms <= expected + 200.0:
            return
        log_ui_stall(elapsed_ms, expected)
        # Keep diagnostics for short hitches, but only interrupt the user with
        # a balloon when the UI was actually blocked for three seconds or more.
        if elapsed_ms >= 3000.0 and hasattr(self, "toast_label"):
            self.show_toast(
                self.tr("performance_stall", ms=int(round(elapsed_ms)))
                + " " + self.tr("performance_log_hint"),
                6000,
            )

    def resizeEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        super().resizeEvent(event)
        if hasattr(self, "_responsive_scale_timer"):
            self._responsive_scale_timer.start()

    def _apply_responsive_scale(self) -> None:
        """Scale inherited UI fonts without changing the user's splitter sizes."""

        central = self.centralWidget()
        if central is None:
            return
        width_scale = max(1.0, float(central.width())) / 1344.0
        height_scale = max(1.0, float(central.height())) / 820.0
        scale = max(0.80, min(1.18, min(width_scale, height_scale)))
        if abs(scale - self._last_responsive_scale) < 0.015:
            return
        self._last_responsive_scale = scale
        font = QApplication.font()
        font.setPointSizeF(max(7.2, self._base_ui_font_point_size * scale))
        central.setFont(font)
        if hasattr(self, "timers_widget"):
            self.timers_widget.set_responsive_scale(scale)

    def _queue_ui_layout_save(self, *_args: object) -> None:
        if hasattr(self, "_layout_save_timer") and not self._restoring_settings:
            self._layout_save_timer.start()

    def _named_splitters(self) -> dict[str, QSplitter]:
        result: dict[str, QSplitter] = {}
        for splitter in self.findChildren(QSplitter):
            name = splitter.objectName().strip()
            if name:
                result[name] = splitter
        return result

    def _restore_ui_layout_state(self) -> None:
        stored = self.config.get("ui_splitter_sizes", {})
        if not isinstance(stored, dict):
            return
        for name, splitter in self._named_splitters().items():
            values = stored.get(name)
            if not isinstance(values, list) or len(values) != splitter.count():
                continue
            try:
                sizes = [max(0, int(value)) for value in values]
            except (TypeError, ValueError):
                continue
            if sum(sizes) > 0:
                splitter.setSizes(sizes)

    def _save_ui_layout_state(self) -> None:
        splitters = {
            name: splitter.sizes()
            for name, splitter in self._named_splitters().items()
        }
        self.config.data["ui_splitter_sizes"] = splitters
        self.config.data["ui_responsive_scale"] = round(self._last_responsive_scale, 4)
        self.config.save()

    def _has_saved_splitter_layout(self, name: str, count: int) -> bool:
        # Use the startup snapshot rather than the live config. Generic
        # save_settings() can run before the user ever opens the map tab and
        # must not turn Qt's temporary hidden-tab geometry into a user choice.
        if name not in getattr(self, "_startup_saved_splitter_names", set()):
            return False
        stored = self.config.get("ui_splitter_sizes", {})
        if not isinstance(stored, dict):
            return False
        values = stored.get(name)
        return isinstance(values, list) and len(values) == count

    def _apply_initial_map_splitter_defaults(self) -> None:
        """Apply first-run map proportions only when no saved layout exists.

        The map tab is built while hidden, so QSplitter can redistribute most
        later width to its stretchable map child and leave the route panel
        nearly collapsed. Apply proportions after the tab becomes visible.
        Once persisted, the user's splitter sizes always win.
        """
        if self._initial_map_layout_applied:
            return
        if not all(hasattr(self, name) for name in (
            "map_workspace_splitter", "map_routes_splitter", "map_feeds_splitter"
        )):
            return

        changed = False
        if not self._has_saved_splitter_layout("mapWorkspaceHorizontalSplitter", 2):
            total = max(1, self.map_workspace_splitter.width(), sum(self.map_workspace_splitter.sizes()))
            feeds = max(90, int(round(total * 0.15)))
            feeds = min(feeds, max(1, total - 360))
            self.map_workspace_splitter.setSizes([feeds, max(1, total - feeds)])
            changed = True

        if not self._has_saved_splitter_layout("mapRoutesHorizontalSplitter", 2):
            total = max(1, self.map_routes_splitter.width(), sum(self.map_routes_splitter.sizes()))
            panels = max(250, int(round(total * 0.29)))
            panels = min(panels, max(1, total - 320))
            self.map_routes_splitter.setSizes([max(1, total - panels), panels])
            changed = True

        if not self._has_saved_splitter_layout("mapFeedsVerticalSplitter", 2):
            total = max(1, self.map_feeds_splitter.height(), sum(self.map_feeds_splitter.sizes()))
            top = max(90, total // 2)
            self.map_feeds_splitter.setSizes([top, max(90, total - top)])
            changed = True

        self._initial_map_layout_applied = True
        if changed:
            # Persist the healthy first-run proportions immediately. Any user
            # drag afterwards is saved by splitterMoved as usual.
            QTimer.singleShot(0, self._save_ui_layout_state)

    @staticmethod
    def _measurement_rect(rect) -> dict[str, int]:  # type: ignore[no-untyped-def]
        return {
            "x": int(rect.x()), "y": int(rect.y()),
            "width": int(rect.width()), "height": int(rect.height()),
        }

    @staticmethod
    def _measurement_size(size) -> dict[str, int]:  # type: ignore[no-untyped-def]
        return {"width": int(size.width()), "height": int(size.height())}

    @staticmethod
    def _enum_text(value: object) -> str:
        return str(getattr(value, "name", value))

    def _measurement_widget_path(self, widget: QWidget) -> str:
        parts: list[str] = []
        current: QWidget | None = widget
        while current is not None:
            name = current.objectName().strip()
            part = name or current.metaObject().className()
            parent = current.parentWidget()
            if parent is not None and not name:
                siblings = [
                    child for child in parent.children()
                    if isinstance(child, QWidget)
                    and child.metaObject().className() == current.metaObject().className()
                ]
                try:
                    part += f"[{siblings.index(current)}]"
                except ValueError:
                    pass
            parts.append(part)
            current = parent
        return "/".join(reversed(parts))

    def _widget_measurement(self, widget: QWidget) -> dict[str, object]:
        font = widget.font()
        policy = widget.sizePolicy()
        layout = widget.layout()
        point = widget.mapToGlobal(widget.rect().topLeft())
        entry: dict[str, object] = {
            "path": self._measurement_widget_path(widget),
            "class": widget.metaObject().className(),
            "object_name": widget.objectName(),
            "visible": widget.isVisible(),
            "enabled": widget.isEnabled(),
            "geometry": self._measurement_rect(widget.geometry()),
            "global_position": {"x": int(point.x()), "y": int(point.y())},
            "size": self._measurement_size(widget.size()),
            "minimum_size": self._measurement_size(widget.minimumSize()),
            "maximum_size": self._measurement_size(widget.maximumSize()),
            "size_hint": self._measurement_size(widget.sizeHint()),
            "minimum_size_hint": self._measurement_size(widget.minimumSizeHint()),
            "device_pixel_ratio": float(widget.devicePixelRatioF()),
            "font": {
                "family": font.family(),
                "point_size": float(font.pointSizeF()),
                "pixel_size": int(font.pixelSize()),
                "bold": bool(font.bold()),
                "italic": bool(font.italic()),
            },
            "size_policy": {
                "horizontal": self._enum_text(policy.horizontalPolicy()),
                "vertical": self._enum_text(policy.verticalPolicy()),
                "horizontal_stretch": int(policy.horizontalStretch()),
                "vertical_stretch": int(policy.verticalStretch()),
            },
        }
        if layout is not None:
            margins = layout.contentsMargins()
            entry["layout"] = {
                "class": layout.metaObject().className(),
                "count": int(layout.count()),
                "spacing": int(layout.spacing()),
                "margins": {
                    "left": int(margins.left()), "top": int(margins.top()),
                    "right": int(margins.right()), "bottom": int(margins.bottom()),
                },
            }
        if isinstance(widget, QSplitter):
            entry["splitter"] = {
                "orientation": self._enum_text(widget.orientation()),
                "sizes": [int(value) for value in widget.sizes()],
                "handle_width": int(widget.handleWidth()),
                "children_collapsible": bool(widget.childrenCollapsible()),
            }
        if isinstance(widget, QTabWidget):
            entry["tabs"] = {
                "current_index": int(widget.currentIndex()),
                "labels": [widget.tabText(index) for index in range(widget.count())],
                "tab_bar_size": self._measurement_size(widget.tabBar().size()),
            }
        if isinstance(widget, QTableWidget):
            entry["table"] = {
                "rows": int(widget.rowCount()), "columns": int(widget.columnCount()),
                "column_widths": [widget.columnWidth(i) for i in range(widget.columnCount())],
                "row_heights": [widget.rowHeight(i) for i in range(widget.rowCount())],
                "viewport_size": self._measurement_size(widget.viewport().size()),
            }
        if isinstance(widget, QScrollArea):
            entry["scroll_area"] = {
                "viewport_size": self._measurement_size(widget.viewport().size()),
                "widget_resizable": bool(widget.widgetResizable()),
                "horizontal_policy": self._enum_text(widget.horizontalScrollBarPolicy()),
                "vertical_policy": self._enum_text(widget.verticalScrollBarPolicy()),
            }
        return entry

    @staticmethod
    def _application_log_tail(maximum_lines: int = 800) -> list[str]:
        try:
            path = log_path()
            if not path.exists():
                return []
            return path.read_text(encoding="utf-8", errors="replace").splitlines()[-maximum_lines:]
        except OSError:
            return []

    @staticmethod
    def _crash_log_tail(maximum_lines: int = 500) -> list[str]:
        try:
            path = crash_log_path()
            if not path.exists():
                return []
            return path.read_text(encoding="utf-8", errors="replace").splitlines()[-maximum_lines:]
        except OSError:
            return []

    def collect_ui_measurements(self) -> dict[str, object]:
        screen = self.screen()
        palette = self.palette()
        roles = {
            "window": palette.window().color().name(QColor.NameFormat.HexArgb),
            "base": palette.base().color().name(QColor.NameFormat.HexArgb),
            "text": palette.text().color().name(QColor.NameFormat.HexArgb),
            "button": palette.button().color().name(QColor.NameFormat.HexArgb),
            "highlight": palette.highlight().color().name(QColor.NameFormat.HexArgb),
        }
        roots: list[QWidget] = [
            widget for widget in QApplication.topLevelWidgets()
            if widget is self or widget.parent() is self or widget.windowTitle().startswith("PEARL")
        ]
        widgets: list[QWidget] = []
        seen: set[int] = set()
        for root in roots:
            for widget in [root, *root.findChildren(QWidget)]:
                marker = id(widget)
                if marker in seen:
                    continue
                seen.add(marker)
                widgets.append(widget)
        payload: dict[str, object] = {
            "schema": "pearl-ui-measurements-v1",
            "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "pearl_version": __version__,
            "language": self.language,
            "responsive_scale": round(self._last_responsive_scale, 4),
            "qt_style": QApplication.style().objectName(),
            "main_window": {
                "geometry": self._measurement_rect(self.geometry()),
                "frame_geometry": self._measurement_rect(self.frameGeometry()),
                "minimum_size": self._measurement_size(self.minimumSize()),
                "maximum_size": self._measurement_size(self.maximumSize()),
                "window_state": self._enum_text(self.windowState()),
                "current_main_tab": int(self.tabs.currentIndex()),
            },
            "screen": {
                "name": screen.name(),
                "geometry": self._measurement_rect(screen.geometry()),
                "available_geometry": self._measurement_rect(screen.availableGeometry()),
                "logical_dpi": float(screen.logicalDotsPerInch()),
                "physical_dpi": float(screen.physicalDotsPerInch()),
                "device_pixel_ratio": float(screen.devicePixelRatio()),
            } if screen is not None else {},
            "screens": [
                {
                    "name": item.name(),
                    "geometry": self._measurement_rect(item.geometry()),
                    "available_geometry": self._measurement_rect(item.availableGeometry()),
                    "logical_dpi": float(item.logicalDotsPerInch()),
                    "physical_dpi": float(item.physicalDotsPerInch()),
                    "device_pixel_ratio": float(item.devicePixelRatio()),
                }
                for item in QApplication.screens()
            ],
            "visual_style": {
                "application_font": {
                    "family": QApplication.font().family(),
                    "point_size": float(QApplication.font().pointSizeF()),
                    "pixel_size": int(QApplication.font().pixelSize()),
                },
                "stylesheet": self.styleSheet(),
            },
            "palette": roles,
            "splitter_sizes": {
                name: splitter.sizes()
                for name, splitter in self._named_splitters().items()
            },
            "diagnostics": {
                "ui_stall_samples": list(self._ui_stall_samples),
                "background_tasks": {
                    "active": list(self.background_tasks.active_keys()),
                    "queued": list(self.background_tasks.queued_keys()),
                },
                "active_timers": [
                    {
                        "object_name": timer.objectName(),
                        "interval_ms": int(timer.interval()),
                        "remaining_ms": int(timer.remainingTime()),
                        "active": bool(timer.isActive()),
                        "single_shot": bool(timer.isSingleShot()),
                    }
                    for timer in self.findChildren(QTimer)
                ],
                "status_message": self.statusBar().currentMessage(),
                "log_path": str(log_path()),
                "log_tail": self._application_log_tail(),
                "crash_log_path": str(crash_log_path()),
                "crash_log_tail": self._crash_log_tail(),
            },
            "widgets": [self._widget_measurement(widget) for widget in widgets],
        }
        return payload

    def export_ui_measurements(self) -> None:
        started = time.perf_counter()
        runtime_marker("ui_measurements_collect_start", tab=self.tabs.currentIndex())
        payload = self.collect_ui_measurements()
        runtime_marker(
            "ui_measurements_collect_done",
            elapsed_ms=round((time.perf_counter() - started) * 1000.0, 1),
            widgets=len(payload.get("widgets", [])),
        )
        self._last_ui_measurements = payload
        # Store the compact, reusable layout values in the normal settings as
        # well as the complete diagnostic export selected by the user.
        self.config.data["ui_splitter_sizes"] = payload.get("splitter_sizes", {})
        self.config.data["ui_measurement_summary"] = {
            "generated_at": payload.get("generated_at", ""),
            "main_window": payload.get("main_window", {}),
            "screen": payload.get("screen", {}),
            "responsive_scale": payload.get("responsive_scale", 1.0),
        }
        self.config.save()
        desktop = Path.home() / "Desktop"
        directory = desktop if desktop.exists() else Path.home()
        default_path = directory / (
            f"PEARL-{__version__}-UI-MEASURES-"
            f"{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
        )
        filename, _selected_filter = QFileDialog.getSaveFileName(
            self,
            self.tr("ui_export_measurements_title"),
            str(default_path),
            "JSON (*.json)",
        )
        if not filename:
            return
        target = Path(filename)
        if target.suffix.casefold() != ".json":
            target = target.with_suffix(".json")
        try:
            target.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as exc:
            QMessageBox.warning(
                self,
                self.tr("ui_export_measurements_title"),
                self.tr("ui_export_measurements_failed", error=str(exc)),
            )
            return
        self.config.data["ui_measurements_last_path"] = str(target)
        self.config.save()
        self.show_toast(
            self.tr("ui_export_measurements_done", path=str(target)),
            6500,
        )

    def refresh_map_route_context(self) -> None:
        if not hasattr(self, "map_route_context_label"):
            return
        active_name = self._active_preview_character() or "—"
        active_system = "—"
        for character in self._esi_characters():
            if str(character.get("name", "") or "").casefold() == active_name.casefold():
                active_system = str(
                    character.get("current_system_name", "") or "—"
                ).upper()
                break
        route = self._map_route_payload()
        route_count = 0
        if isinstance(route, dict):
            current = route.get("current_jump", {})
            plan = route.get("escalation_plan", {})
            chosen = current if isinstance(current, dict) and current else plan
            if isinstance(chosen, dict):
                systems = chosen.get("jump_route", chosen.get("route_systems", chosen.get("systems", [])))
                if isinstance(systems, (list, tuple)):
                    route_count = len(systems)
        danger_jumps = int(self.config.get("intel_danger_jumps", 4) or 4)
        self.map_route_context_label.setText(
            self.tr(
                "map_route_context",
                character=active_name,
                system=active_system,
                danger=danger_jumps,
                route=route_count,
            )
        )

    # ---------------------------- UI ----------------------------
    def _build_ui(self) -> None:
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(10, 7, 10, 7)
        root.setSpacing(6)

        title_row = QHBoxLayout()
        self.app_title_label = QLabel(APP_TITLE)
        self.app_title_label.setObjectName("appTitle")
        self.app_subtitle_label = QLabel(self.tr("app_subtitle"))
        self.app_subtitle_label.setObjectName("appSubtitle")
        title_row.addWidget(self.app_title_label)
        title_row.addWidget(self.app_subtitle_label)
        title_row.addStretch()

        self.layout_export_button = QToolButton()
        self.layout_export_button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextOnly
        )
        self.layout_export_button.clicked.connect(self.export_ui_measurements)
        title_row.addWidget(self.layout_export_button)

        language_box = QHBoxLayout()
        self.language_label = QLabel()
        self.language_combo = ClickOnlyComboBox()
        for code, name in LANGUAGE_OPTIONS:
            self.language_combo.addItem(name, code)
        self.language_combo.setMinimumWidth(160)
        self.language_combo.setMaximumWidth(230)
        language_box.addWidget(self.language_label)
        language_box.addWidget(self.language_combo)
        title_row.addLayout(language_box)
        self.esi_toggle_button = QToolButton()
        self.esi_toggle_button.setCheckable(True)
        self.esi_toggle_button.setArrowType(Qt.ArrowType.RightArrow)
        self.esi_toggle_button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        self.esi_toggle_button.clicked.connect(self.toggle_esi_panel)
        self.app_settings_toggle = QToolButton()
        self.app_settings_toggle.setCheckable(True)
        self.app_settings_toggle.setArrowType(Qt.ArrowType.RightArrow)
        self.app_settings_toggle.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        root.addLayout(title_row)

        self.esi_top_container = QWidget()
        self.esi_top_layout = QVBoxLayout(self.esi_top_container)
        self.esi_top_layout.setContentsMargins(0, 0, 0, 0)
        self.esi_top_container.setVisible(False)
        root.addWidget(self.esi_top_container)

        # The monitor control belongs to the market-monitoring page rather than
        # consuming vertical space above every major section.
        self.monitor_status_group = QGroupBox()
        self.monitor_status_group.setObjectName("monitorStatusGroup")
        monitor_status_layout = QGridLayout(self.monitor_status_group)
        self.summary_group = QGroupBox()
        self.summary_group.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        summary_layout = QVBoxLayout(self.summary_group)
        self.rule_summary_label = QLabel()
        self.rule_summary_label.setWordWrap(True)
        self.rule_summary_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        summary_layout.addWidget(self.rule_summary_label)
        self.start_button = QPushButton()
        self.start_button.setObjectName("monitorToggle")
        self.start_button.setMinimumHeight(42)
        self.start_button.clicked.connect(self.toggle_monitoring)
        self.summary_toggle_button = QToolButton()
        self.summary_toggle_button.setCheckable(True)
        self.summary_toggle_button.clicked.connect(self.toggle_rule_summary)
        monitor_status_layout.addWidget(self.start_button, 0, 0)
        monitor_status_layout.addWidget(self.summary_toggle_button, 0, 1)
        monitor_status_layout.addWidget(self.summary_group, 1, 0, 1, 2)
        monitor_status_layout.setColumnStretch(0, 1)

        self.tabs = QTabWidget()
        self.tabs.setObjectName("mainTabs")
        self.tabs.setUsesScrollButtons(True)
        self.tabs.setElideMode(Qt.TextElideMode.ElideNone)
        self.tabs.tabBar().setObjectName("mainTabBar")
        self.tabs.tabBar().setExpanding(False)
        self.tabs.tabBar().setMinimumHeight(36)

        self.planner_tabs = QTabWidget()
        self.planner_tabs.setObjectName("plannerTabs")
        self.planner_tabs.setUsesScrollButtons(True)
        self.planner_tabs.setElideMode(Qt.TextElideMode.ElideNone)
        self.planner_tabs.tabBar().setObjectName("plannerTabBar")
        self.planner_tabs.tabBar().setExpanding(False)
        # The former "Chats monitorados" page is now a compact control inside
        # Market Monitoring. Build its settings window first, then expose only
        # the monitoring button and gear beside the market help action.
        self.monitor_config_page = self._build_monitor_tab()
        self.planner_tabs.addTab(self._build_history_tab(), "")
        self.planner_tabs.addTab(self._build_my_escalations_tab(), "")
        self.market_rules_tabs = QTabWidget()
        self.market_rules_tabs.setObjectName("marketRulesTabs")
        self.market_rules_tabs.setUsesScrollButtons(True)
        self.market_rules_tabs.setElideMode(Qt.TextElideMode.ElideNone)
        self.market_rules_tabs.tabBar().setObjectName("marketRulesTabBar")
        self.market_rules_tabs.tabBar().setExpanding(False)
        self.market_rules_tabs.addTab(self._build_regions_tab(), "")
        self.market_rules_tabs.addTab(self._build_filters_tab(), "")
        self.planner_tabs.addTab(self.market_rules_tabs, "")
        # Compatibility alias for older helper code and saved UI assumptions.
        self.market_monitoring_tabs = self.planner_tabs
        self.tabs.addTab(self.planner_tabs, "")

        self.tabs.addTab(self._build_intel_monitoring_tab(), "")

        self.map_tool = MapToolWidget(
            self.config,
            self.universe,
            self.tr,
            self._esi_characters,
            self._my_escalations,
            self._map_route_payload,
            self._map_intel_events,
            self._active_preview_character,
            self,
        )
        self.map_tool.setOriginRequested.connect(self.map_set_manual_origin)
        self.map_tool.setTemporaryDestinationRequested.connect(
            self.map_calculate_quick_gate_route
        )
        self.map_tool.quickJumpRequested.connect(self.map_calculate_quick_jump_route)
        self.map_tool.findPharoluxRequested.connect(self.find_accessible_pharolux)
        self.map_tool.refreshAllRequested.connect(self.refresh_all_map_data)
        self.map_tool.manualRegionSelected.connect(self._disable_follow_active_client)
        self.map_tool.setEsiDestinationRequested.connect(self.map_set_esi_destination)
        self.map_tool.setDestinationForCharacterRequested.connect(
            self.map_set_destination_for_character
        )
        self.map_tool.setAnsiblexEndpointRequested.connect(self.map_set_ansiblex_endpoint)
        self.map_tool.removeAnsiblexRequested.connect(self.map_remove_ansiblex)
        self.map_tool.disableAnsiblexRequested.connect(self.map_disable_ansiblex)
        self.map_tool.clearRoutesRequested.connect(self.clear_map_routes)
        self._restore_live_map_state()
        self.map_tool.addFavoriteRequested.connect(self.map_add_navigation_favorite)
        self.map_tool.toggleEscalationMonitoringRequested.connect(
            self.map_toggle_escalation_monitoring
        )
        self.map_tool.selectEscalationRequested.connect(self.map_select_escalation)
        self.map_tool.completeEscalationRequested.connect(
            self.complete_escalation_with_profit
        )
        self.map_tool.marketOfferActionRequested.connect(
            self.handle_map_market_offer_action
        )
        self.map_tool.systemHovered.connect(self.on_map_system_hovered)
        self.map_tool.set_escalation_monitoring_systems(self.matcher.targets)

        navigation_panel = self._build_navigation_page()
        navigation_panel.setObjectName("mapNavigationScroll")
        navigation_panel.setMinimumSize(0, 0)
        navigation_panel.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        navigation_panel.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

        self.map_routes_page = QWidget()
        self.map_routes_page.setMinimumSize(0, 0)
        map_routes_layout = QVBoxLayout(self.map_routes_page)
        map_routes_layout.setContentsMargins(4, 4, 4, 4)
        map_routes_layout.setSpacing(4)
        self.map_route_context_label = QLabel()
        self.map_route_context_label.setObjectName("mapRouteContext")
        self.map_route_context_label.setWordWrap(True)
        # The old permanent summary duplicated information already visible on
        # the map and in the route panels. Keep the compatibility widget hidden
        # so older update helpers can still write to it without spending space.
        self.map_route_context_label.hide()

        map_window_controls = QHBoxLayout()
        map_window_controls.setContentsMargins(0, 0, 0, 0)
        map_window_controls.setSpacing(4)
        self.map_detach_button = QPushButton()
        self.map_detach_button.clicked.connect(self.toggle_detached_map)
        self.map_display_settings_button = QToolButton()
        self.map_display_settings_button.setText("⚙")
        self.map_display_settings_button.setObjectName("compactGearButton")
        self.map_display_settings_button.setAutoRaise(True)
        self.map_display_settings_button.clicked.connect(self.show_map_display_settings)
        self.map_opacity_label = QLabel()
        self.map_opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.map_opacity_slider.setRange(0, 100)
        self.map_opacity_slider.setValue(int(self.config.get("detached_map_background_opacity", 82) or 82))
        self.map_opacity_slider.valueChanged.connect(self.on_detached_map_opacity_changed)
        self.map_always_top_checkbox = QCheckBox()
        self.map_always_top_checkbox.setChecked(bool(self.config.get("detached_map_always_on_top", False)))
        self.map_always_top_checkbox.toggled.connect(self.on_detached_map_top_changed)
        self.map_handles_checkbox = QCheckBox()
        self.map_handles_checkbox.setChecked(
            bool(self.config.get("detached_map_handles_visible", True))
        )
        self.map_handles_checkbox.toggled.connect(self.on_detached_map_handles_changed)
        self.map_follow_zoom_checkbox = QCheckBox()
        self.map_follow_zoom_checkbox.setChecked(
            bool(self.config.get("map_follow_active_force_zoom", True))
        )
        self.map_follow_zoom_checkbox.toggled.connect(
            lambda enabled: self.config.set("map_follow_active_force_zoom", bool(enabled))
        )
        self.map_reset_detached_button = QPushButton()
        self.map_reset_detached_button.clicked.connect(self.reset_detached_map_geometry)
        self.map_return_attached_button = QPushButton()
        self.map_return_attached_button.clicked.connect(self.attach_map)
        self.map_display_settings_close_button = QPushButton()

        # Keep the map configuration independent from the main window.  A
        # child dialog can become trapped behind an always-on-top detached map
        # on Windows, leaving no way to turn the option off.
        self.map_display_settings_dialog = QDialog(None)
        self.map_display_settings_dialog.setModal(False)
        self.map_display_settings_dialog.setMinimumWidth(390)
        map_display_layout = QVBoxLayout(self.map_display_settings_dialog)
        map_display_form = QGridLayout()
        map_display_form.addWidget(self.map_opacity_label, 0, 0)
        map_display_form.addWidget(self.map_opacity_slider, 0, 1)
        map_display_form.addWidget(self.map_always_top_checkbox, 1, 0, 1, 2)
        map_display_form.addWidget(self.map_handles_checkbox, 2, 0, 1, 2)
        map_display_form.addWidget(self.map_follow_zoom_checkbox, 3, 0, 1, 2)
        map_display_layout.addLayout(map_display_form)
        map_display_actions = QHBoxLayout()
        map_display_actions.addWidget(self.map_reset_detached_button)
        map_display_actions.addWidget(self.map_return_attached_button)
        map_display_actions.addStretch()
        map_display_actions.addWidget(self.map_display_settings_close_button)
        map_display_layout.addLayout(map_display_actions)
        self.map_display_settings_close_button.clicked.connect(
            self.map_display_settings_dialog.hide
        )

        self.map_feeds_toggle_button = QToolButton()
        self.map_feeds_toggle_button.setCheckable(True)
        self.map_feeds_toggle_button.setChecked(
            bool(self.config.get("map_feeds_visible", True))
        )
        self.map_feeds_toggle_button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        self.map_feeds_toggle_button.toggled.connect(self._toggle_map_feeds)
        self.map_panels_toggle_button = QToolButton()
        self.map_panels_toggle_button.setCheckable(True)
        self.map_panels_toggle_button.setChecked(
            bool(self.config.get("map_panels_visible", True))
        )
        self.map_panels_toggle_button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        self.map_panels_toggle_button.toggled.connect(self._toggle_map_panels)
        self.map_follow_active_button = QToolButton()
        self.map_follow_active_button.setObjectName("mapFollowActiveButton")
        self.map_follow_active_button.setCheckable(True)
        self.map_follow_active_button.setChecked(
            bool(self.config.get("map_follow_active_client", False))
        )
        self.map_follow_active_button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        self.map_follow_active_button.setEnabled(True)
        self.map_follow_active_button.setProperty(
            "following", self.map_follow_active_button.isChecked()
        )
        self.map_follow_active_button.setProperty("pulse", False)
        self.map_follow_active_button.toggled.connect(
            self._toggle_follow_active_client
        )
        self._map_follow_pulse_phase = False
        self._map_follow_pulse_timer = QTimer(self)
        self._map_follow_pulse_timer.setInterval(650)
        self._map_follow_pulse_timer.timeout.connect(
            self._animate_follow_active_button
        )
        if self.map_follow_active_button.isChecked() and not self._lite_mode:
            self._map_follow_pulse_timer.start()
        self.map_tool.follow_active_character.setChecked(
            self.map_follow_active_button.isChecked()
        )
        # One compact toolbar above the workspace. The feed and route-panel
        # toggles stay at opposite ends while region/search/map actions remain
        # accessible even when the live map itself is detached.
        map_window_controls.addWidget(self.map_feeds_toggle_button)
        map_window_controls.addWidget(self.map_tool.toolbar_widget, 1)
        map_window_controls.addWidget(self.map_follow_active_button)
        map_window_controls.addWidget(self.map_detach_button)
        map_window_controls.addWidget(self.map_display_settings_button)
        map_window_controls.addWidget(self.map_panels_toggle_button)
        map_routes_layout.addLayout(map_window_controls)

        self.map_attached_holder = QWidget()
        self.map_attached_holder.setMinimumSize(0, 0)
        self.map_attached_layout = QVBoxLayout(self.map_attached_holder)
        self.map_attached_layout.setContentsMargins(0, 0, 0, 0)
        self.map_attached_layout.addWidget(self.map_tool, 1)
        self.map_live_controls = self._build_map_live_controls()
        self.map_attached_layout.addWidget(self.map_live_controls, 0)

        # SMT-inspired workspace: compact live feeds on the left, the map in
        # the center and PEARL's route/escalation controls on the right. Every
        # section is collapsible to zero through splitters or the top toggles.
        self.map_killfeed_group = self._build_map_killfeed_group()
        self.map_killfeed_group.setMinimumSize(0, 0)
        self.map_killfeed_box = QGroupBox()
        self.map_killfeed_box.setObjectName("mapKillfeedCompactBox")
        killfeed_box_layout = QVBoxLayout(self.map_killfeed_box)
        killfeed_box_layout.setContentsMargins(1, 3, 1, 1)
        killfeed_box_layout.addWidget(self.map_killfeed_group)

        self.intel_history_group.setParent(self.map_routes_page)
        self.intel_history_group.setMinimumSize(0, 0)

        self.map_feeds_splitter = QSplitter(Qt.Orientation.Vertical)
        self.map_feeds_splitter.setObjectName("mapFeedsVerticalSplitter")
        self.map_feeds_splitter.setChildrenCollapsible(True)
        self.map_feeds_splitter.setHandleWidth(1)
        self.map_feeds_splitter.addWidget(self.map_killfeed_box)
        self.map_feeds_splitter.addWidget(self.intel_history_group)
        self.map_feeds_splitter.setStretchFactor(0, 1)
        self.map_feeds_splitter.setStretchFactor(1, 1)
        self.map_feeds_splitter.setSizes([300, 300])
        self.map_feeds_splitter.splitterMoved.connect(self._queue_ui_layout_save)

        self.map_routes_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.map_routes_splitter.setObjectName("mapRoutesHorizontalSplitter")
        self.map_routes_splitter.setChildrenCollapsible(True)
        self.map_routes_splitter.setHandleWidth(5)
        self.map_routes_splitter.setMinimumSize(0, 0)
        self.map_routes_splitter.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.map_routes_splitter.addWidget(self.map_attached_holder)
        self.map_routes_splitter.addWidget(navigation_panel)
        self.map_routes_splitter.setStretchFactor(0, 1)
        self.map_routes_splitter.setStretchFactor(1, 0)
        self.map_routes_splitter.setSizes([760, 340])
        self.map_routes_splitter.splitterMoved.connect(self._queue_ui_layout_save)
        self.map_navigation_panel = navigation_panel

        self.map_workspace_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.map_workspace_splitter.setObjectName("mapWorkspaceHorizontalSplitter")
        self.map_workspace_splitter.setChildrenCollapsible(True)
        self.map_workspace_splitter.setHandleWidth(5)
        self.map_workspace_splitter.setMinimumSize(0, 0)
        self.map_workspace_splitter.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.map_workspace_splitter.addWidget(self.map_feeds_splitter)
        self.map_workspace_splitter.addWidget(self.map_routes_splitter)
        self.map_workspace_splitter.setStretchFactor(0, 0)
        self.map_workspace_splitter.setStretchFactor(1, 1)
        self.map_workspace_splitter.setSizes([275, 1045])
        self.map_workspace_splitter.splitterMoved.connect(self._queue_ui_layout_save)
        map_routes_layout.addWidget(self.map_workspace_splitter, 1)
        map_routes_layout.setStretch(1, 1)

        # Compatibility aliases retained for exported measurements and older
        # saved layout data. The map page itself is no longer wrapped in an
        # outer scroll area; its splitters resize naturally with the window.
        self.map_content_splitter = self.map_workspace_splitter
        self.map_lower_tabs = None
        self.map_routes_scroll = self.map_routes_page
        self.tabs.addTab(self.map_routes_page, "")
        QTimer.singleShot(0, lambda: self._toggle_map_feeds(self.map_feeds_toggle_button.isChecked()))
        QTimer.singleShot(0, lambda: self._toggle_map_panels(self.map_panels_toggle_button.isChecked()))

        self.timers_widget = ActivityTimerWidget(self.config, self.tr, self._my_escalations, self)
        self.timers_scroll = self._make_scrollable(self.timers_widget)
        self.tabs.addTab(self.timers_scroll, "")

        self.preview_tool = PreviewToolWidget(self.config, self)
        self.tabs.addTab(self.preview_tool, "")
        self.teamwork_tool = TeamworkFCWidget(
            self.config,
            self.tr,
            self._my_escalations,
            self._esi_characters,
            self.esi_client,
            self.background_tasks,
            self,
        )
        self.teamwork_tool.runChanged.connect(self._on_teamwork_run_changed)
        self.teamwork_tool.escalationChanged.connect(self._on_teamwork_escalation_changed)
<<<<<<< HEAD
        self.teamwork_tool.archivedEscalations.connect(self._on_teamwork_escalations_archived)
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        self.teamwork_tool.createEscalationRequested.connect(self._create_teamwork_escalation)
        self.teamwork_tool.destinationRequested.connect(self.map_set_destination_for_character)
        self.teamwork_tool.quickRouteRequested.connect(self._teamwork_quick_route)
        self.planner_tabs.insertTab(2, self.teamwork_tool, "")
        self.planner_tabs.currentChanged.connect(self.on_planner_tab_changed)
        self.pathfinder_tool = PathfinderWidget(self.config, self.tr, self)
        self.pathfinder_tool.snapshotChanged.connect(self._on_pathfinder_snapshot)
        self.tabs.addTab(self.pathfinder_tool, "")

        # Industrial Works shares one production chain and inventory snapshot.
        # Mining consumes the refined-material requirements from Production and
        # converts them into raw asteroid/moon/ice targets using reprocessing
        # station, rig, implant and ESI skill bonuses.
        self.industrial_tabs = QTabWidget()
        self.industrial_tabs.setObjectName("industrialWorksTabBar")
        self.industrial_production_page = IndustryProductionWidget(
            self.config, self.tr, self.background_tasks, self.esi_client, self
        )
        self.industrial_mining_page = IndustryMiningWidget(
            self.config, self.tr, self.industrial_production_page, self
        )
        self.industrial_tabs.addTab(self.industrial_mining_page, "")
        self.industrial_tabs.addTab(self.industrial_production_page, "")
        self.tabs.addTab(self.industrial_tabs, "")
        self.tabs.currentChanged.connect(self.on_main_tab_changed)
        try:
            self.preview_tool.manager.activeClientChanged.connect(
                self._on_preview_foreground_changed
            )
            # Native foreground/client events remain fallback synchronization
            # paths for mouse/taskbar switches outside Preview hotkeys.
            self.preview_tool.manager.window_events.foregroundChanged.connect(
                self._on_preview_foreground_changed
            )
            self.preview_tool.manager.clientsChanged.connect(
                self._on_preview_foreground_changed
            )
        except AttributeError:
            pass

        # ESI and global settings remain compact groups rather than new tabs.
        # QTabWidget's corner accepts one widget, so a tiny vertical stack keeps
        # both controls aligned with the main tab bar without consuming a full
        # row above the application.
        self.tabs_corner_widget = QWidget(self.tabs)
        tabs_corner_layout = QVBoxLayout(self.tabs_corner_widget)
        tabs_corner_layout.setContentsMargins(2, 0, 2, 0)
        tabs_corner_layout.setSpacing(0)
        for button in (self.esi_toggle_button, self.app_settings_toggle):
            button.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
            tabs_corner_layout.addWidget(button)
        self.tabs.setCornerWidget(self.tabs_corner_widget, Qt.Corner.TopRightCorner)

        self.planner_tab_index = 0
        self.market_monitoring_tab_index = 0
        self.intel_monitoring_tab_index = 1
        self.map_tool_tab_index = 2
        self.timers_tab_index = 3
        self.preview_tool_tab_index = 4
        self.teamwork_planner_tab_index = 2
        self.regions_filters_planner_tab_index = 3
        self.pathfinder_tab_index = 5
        self.industrial_works_tab_index = 6
        root.addWidget(self.tabs, 1)

        self.app_settings_group = QGroupBox()
        self.app_settings_group.setVisible(False)
        app_settings_layout = QVBoxLayout(self.app_settings_group)
        app_settings_layout.setContentsMargins(8, 8, 8, 8)
        self.app_settings_toggle.toggled.connect(
            lambda checked: self._set_collapsible_group(self.app_settings_toggle, self.app_settings_group, checked)
        )
        # Keep both compact controls at the top, side by side.  The expanded
        # settings body is inserted above the main tabs rather than in the
        # permanent footer.
        root.insertWidget(2, self.app_settings_group)

        self.start_windows_checkbox = QCheckBox()
        self.minimize_tray_checkbox = QCheckBox()
        self.monitor_start_checkbox = QCheckBox()
        self.preview_top_checkbox = QCheckBox()
        self.disable_windows_notifications_checkbox = QCheckBox()
        self.lite_mode_checkbox = QCheckBox()
        self.lite_mode_checkbox.setChecked(bool(self.config.get("lite_mode", False)))
        self.lite_mode_checkbox.toggled.connect(self.on_lite_mode_toggled)
        # Long settings are deliberately separated into their own paragraphs.
        # This keeps translated labels readable on smaller Windows scaling.
        for setting_widget in (
            self.start_windows_checkbox,
            self.minimize_tray_checkbox,
            self.monitor_start_checkbox,
            self.preview_top_checkbox,
            self.disable_windows_notifications_checkbox,
            self.lite_mode_checkbox,
        ):
            setting_row = QHBoxLayout()
            setting_row.setContentsMargins(0, 0, 0, 0)
            setting_row.addWidget(setting_widget)
            setting_row.addStretch(1)
            app_settings_layout.addLayout(setting_row)
        self.donate_label = QLabel()
        self.donate_label.setObjectName("donateLabel")
        self.donate_button = QPushButton()
        self.donate_button.setObjectName("donateButton")
        self.donate_button.clicked.connect(self.open_donate_link)
        self.version_label = QLabel(f"v{__version__}")
        self.version_label.setObjectName("versionLabel")
        self.donate_label.hide()
        self.statusBar().addPermanentWidget(self.donate_button)
        self.statusBar().addPermanentWidget(self.version_label)
        volume_row = QHBoxLayout()
        volume_row.setContentsMargins(0, 0, 0, 0)
        volume_row.setSpacing(6)
        volume_row.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.market_volume_label = QLabel()
        self.market_volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.market_volume_slider.setRange(0, 100)
        self.market_volume_slider.setMaximumWidth(190)
        self.market_volume_slider.setValue(
            int(self.config.get("market_alert_volume", 100) or 100)
        )
        self.market_volume_value_label = QLabel()
        self.intel_volume_label = QLabel()
        self.intel_volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.intel_volume_slider.setRange(0, 100)
        self.intel_volume_slider.setMaximumWidth(190)
        self.intel_volume_slider.setValue(
            int(self.config.get("intel_alert_volume", 100) or 100)
        )
        self.intel_volume_value_label = QLabel()
        for compact_widget in (
            self.market_volume_label,
            self.market_volume_slider,
            self.market_volume_value_label,
            self.intel_volume_label,
            self.intel_volume_slider,
            self.intel_volume_value_label,
        ):
            compact_widget.setMaximumHeight(24)
        volume_row.addWidget(self.market_volume_label)
        volume_row.addWidget(self.market_volume_slider)
        volume_row.addWidget(self.market_volume_value_label)
        volume_row.addSpacing(16)
        volume_row.addWidget(self.intel_volume_label)
        volume_row.addWidget(self.intel_volume_slider)
        volume_row.addWidget(self.intel_volume_value_label)
        volume_row.addStretch()
        app_settings_layout.addLayout(volume_row)

        updates_row = QHBoxLayout()
        updates_row.setContentsMargins(0, 0, 0, 0)
        updates_row.setSpacing(8)
        self.auto_update_checkbox = QCheckBox()
        self.auto_update_checkbox.setChecked(
            bool(self.config.get("check_updates_automatically", True))
        )
        self.auto_update_checkbox.toggled.connect(self.on_auto_update_toggled)
        self.update_current_version_label = QLabel()
        self.update_latest_version_label = QLabel()
        self.update_check_button = QPushButton()
        self.update_check_button.setObjectName("secondaryButton")
        self.update_check_button.clicked.connect(
            lambda: self.check_for_app_update(manual=True)
        )
        updates_row.addWidget(self.auto_update_checkbox)
        updates_row.addSpacing(10)
        updates_row.addWidget(self.update_current_version_label)
        updates_row.addSpacing(8)
        updates_row.addWidget(self.update_latest_version_label)
        updates_row.addStretch()
        updates_row.addWidget(self.update_check_button)
        app_settings_layout.addLayout(updates_row)

        self.volume_save_timer = QTimer(self)
        self.volume_save_timer.setSingleShot(True)
        self.volume_save_timer.setInterval(350)
        self.volume_save_timer.timeout.connect(self.save_volume_settings)
        self.market_volume_slider.valueChanged.connect(self.on_volume_changed)
        self.intel_volume_slider.valueChanged.connect(self.on_volume_changed)
        self.on_volume_changed()

        self.toast_label = QLabel(central)
        self.toast_label.setObjectName("toastBalloon")
        self.toast_label.setWordWrap(True)
        self.toast_label.setMaximumWidth(390)
        self.toast_label.setMinimumWidth(280)
        self.toast_label.setContentsMargins(12, 9, 12, 9)
        self.toast_label.hide()

        # ESI and global settings use independent resizable windows. This avoids
        # expanding the main window upward or clipping the active tab.
        self.esi_settings_dialog = QDialog(self)
        self.esi_settings_dialog.setModal(False)
        self.esi_settings_dialog.setMinimumSize(520, 240)
        esi_dialog_layout = QVBoxLayout(self.esi_settings_dialog)
        self.esi_group.setVisible(True)
        esi_dialog_layout.addWidget(self.esi_group)
        self.esi_settings_dialog.finished.connect(
            lambda _result: self.esi_toggle_button.setChecked(False)
        )
        self.global_settings_dialog = QDialog(self)
        self.global_settings_dialog.setModal(False)
        self.global_settings_dialog.setMinimumSize(720, 300)
        self.global_settings_dialog.resize(980, 345)
        settings_dialog_layout = QVBoxLayout(self.global_settings_dialog)
        settings_dialog_layout.setContentsMargins(8, 8, 8, 8)
        settings_dialog_layout.setSpacing(0)
        self.app_settings_group.setVisible(True)
        self.app_settings_group.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        settings_dialog_layout.addWidget(
            self.app_settings_group, 0, Qt.AlignmentFlag.AlignTop
        )
        self.global_settings_dialog.finished.connect(
            lambda _result: self.app_settings_toggle.setChecked(False)
        )
        try:
            self.app_settings_toggle.toggled.disconnect()
        except (TypeError, RuntimeError):
            pass
        self.app_settings_toggle.toggled.connect(self.toggle_settings_panel)

        self.setCentralWidget(central)
        self._apply_flexible_widget_sizes()
        self._apply_style()
        self._restore_ui_layout_state()
        QTimer.singleShot(0, self._apply_responsive_scale)

        self.language_combo.currentIndexChanged.connect(self.on_language_changed)
        self.start_windows_checkbox.toggled.connect(self.on_start_windows_toggled)
        self.minimize_tray_checkbox.toggled.connect(self.save_settings)
        self.monitor_start_checkbox.toggled.connect(self.save_settings)
        self.preview_top_checkbox.toggled.connect(self.on_preview_top_setting_changed)
        self.disable_windows_notifications_checkbox.toggled.connect(self.save_settings)

    @staticmethod
    def _compact_table_header(text: str, maximum_line: int = 13) -> str:
        if len(text) <= maximum_line or "\n" in text:
            return text
        if " (" in text:
            return text.replace(" (", "\n(", 1)
        spaces = [index for index, char in enumerate(text) if char == " "]
        if not spaces:
            return text
        split_at = min(spaces, key=lambda index: abs(index - len(text) / 2))
        return text[:split_at] + "\n" + text[split_at + 1:]

    def _set_compact_long_button(
        self, button: QPushButton, text: str, *, split: bool = True
    ) -> None:
        """Keep long translated actions inside narrow side panels.

        QPushButton does not wrap automatically. Insert one deliberate line break
        near the middle and use a font 30% smaller than the normal application
        button font. The unbroken caption remains available as a tooltip.
        """
        original = str(text or "")
        display = original
        if split and "\n" not in display and len(display) > 22:
            spaces = [index for index, char in enumerate(display) if char == " "]
            if spaces:
                split_at = min(spaces, key=lambda index: abs(index - len(display) / 2))
                display = display[:split_at] + "\n" + display[split_at + 1:]
        button.setText(display)
        base = button.property("pearlBasePointSize")
        try:
            base_size = float(base)
        except (TypeError, ValueError):
            base_size = float(button.font().pointSizeF() or 10.0)
            button.setProperty("pearlBasePointSize", base_size)
        font = button.font()
        font.setPointSizeF(max(7.0, base_size * 0.70))
        button.setFont(font)
        button.setToolTip(original.replace("\n", " "))
        button.setMinimumWidth(0)
        if "\n" in display:
            button.setMinimumHeight(max(38, button.minimumHeight()))
        button.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)

    def _fit_navigation_route_label_column(self) -> None:
        """Keep route labels compact while respecting the active language."""
        labels = (
            getattr(self, "navigation_origin_label", None),
            getattr(self, "navigation_temporary_label", None),
            getattr(self, "navigation_jump_profile_label", None),
        )
        visible = [label for label in labels if isinstance(label, QLabel)]
        if not visible:
            return
        measured = max(
            label.fontMetrics().horizontalAdvance(label.text().replace("&", ""))
            for label in visible
        )
        width = max(42, min(118, measured + 12))
        for label in visible:
            label.setFixedWidth(width)
        self.navigation_origin_combo.setMinimumWidth(max(168, 232 - width))

    @staticmethod
    def _make_scrollable(content: QWidget) -> QScrollArea:
        """Give every dense page two unobtrusive fallback scrollbars."""
        scroll = QScrollArea()
        scroll.setObjectName("thinPageScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setMinimumSize(0, 0)
        scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        content.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        scroll.setWidget(content)
        return scroll

    def _apply_flexible_widget_sizes(self) -> None:
        """Let controls yield to their panel instead of widening the window.

        Qt's default combo-box size hint follows the longest item, which was
        forcing the navigation panel to scroll sideways. These policies keep
        text accessible through the popup/tooltips while the control itself may
        shrink with splitters and smaller monitors.
        """

        central = self.centralWidget()
        if central is None:
            return
        for widget in central.findChildren(QLineEdit):
            widget.setMinimumWidth(0)
            widget.setSizePolicy(QSizePolicy.Policy.Expanding, widget.sizePolicy().verticalPolicy())
        for widget in central.findChildren(QComboBox):
            if widget is self.language_combo:
                continue
            if widget is getattr(self, "navigation_origin_combo", None):
                widget.setMinimumWidth(168)
            else:
                widget.setMinimumWidth(0)
            widget.setMinimumContentsLength(1)
            widget.setSizeAdjustPolicy(
                QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
            )
            widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        for widget in central.findChildren(QPushButton):
            widget.setMinimumWidth(0)
            # Preferred carries Qt's ShrinkFlag, unlike the QPushButton default
            # Minimum policy. Long translated captions may therefore elide or
            # clip locally instead of making the complete panel wider.
            widget.setSizePolicy(
                QSizePolicy.Policy.Preferred,
                widget.sizePolicy().verticalPolicy(),
            )
        for widget in central.findChildren(QToolButton):
            widget.setMinimumWidth(0)
            widget.setSizePolicy(
                QSizePolicy.Policy.Preferred,
                widget.sizePolicy().verticalPolicy(),
            )
        for widget in central.findChildren(QCheckBox):
            widget.setMinimumWidth(0)
            widget.setSizePolicy(
                QSizePolicy.Policy.Preferred,
                widget.sizePolicy().verticalPolicy(),
            )
        for widget in central.findChildren(QLabel):
            if widget.objectName() not in {"appTitle", "appSubtitle"}:
                widget.setMinimumWidth(0)
                widget.setSizePolicy(
                    QSizePolicy.Policy.Preferred,
                    widget.sizePolicy().verticalPolicy(),
                )

    def _ensure_map_splitter_visibility(self) -> None:
        """Repair zero-sized restored panes without preventing manual collapse."""

        if not all(hasattr(self, name) for name in (
            "map_workspace_splitter", "map_routes_splitter", "map_feeds_splitter"
        )):
            return
        workspace_total = max(1, sum(self.map_workspace_splitter.sizes()))
        workspace_sizes = self.map_workspace_splitter.sizes()
        if self.map_feeds_splitter.isVisible() and workspace_sizes[0] < 210:
            feeds = min(max(260, int(workspace_total * 0.24)), max(210, workspace_total - 280))
            self.map_workspace_splitter.setSizes([feeds, max(1, workspace_total - feeds)])
        routes_total = max(1, sum(self.map_routes_splitter.sizes()))
        route_sizes = self.map_routes_splitter.sizes()
        if self.map_navigation_panel.isVisible() and route_sizes[1] < 250:
            panels = min(max(310, int(routes_total * 0.34)), max(250, routes_total - 220))
            self.map_routes_splitter.setSizes([max(1, routes_total - panels), panels])
        feed_total = max(1, sum(self.map_feeds_splitter.sizes()))
        feed_sizes = self.map_feeds_splitter.sizes()
        if self.map_feeds_splitter.isVisible() and min(feed_sizes or [0]) < 90:
            top = max(90, feed_total // 2)
            self.map_feeds_splitter.setSizes([top, max(90, feed_total - top)])

    def _toggle_map_feeds(self, visible: bool) -> None:
        if not hasattr(self, "map_feeds_splitter"):
            return
        self.map_feeds_splitter.setVisible(bool(visible))
        self.map_feeds_toggle_button.setArrowType(
            Qt.ArrowType.DownArrow if visible else Qt.ArrowType.RightArrow
        )
        self.config.set("map_feeds_visible", bool(visible))
        if visible:
            QTimer.singleShot(0, self._ensure_map_splitter_visibility)

    def _toggle_map_panels(self, visible: bool) -> None:
        if not hasattr(self, "map_navigation_panel"):
            return
        self.map_navigation_panel.setVisible(bool(visible))
        self.map_panels_toggle_button.setArrowType(
            Qt.ArrowType.DownArrow if visible else Qt.ArrowType.RightArrow
        )
        self.config.set("map_panels_visible", bool(visible))
        if visible:
            QTimer.singleShot(0, self._ensure_map_splitter_visibility)

    def _disable_follow_active_client(self) -> None:
        if not hasattr(self, "map_follow_active_button"):
            return
        if self.map_follow_active_button.isChecked():
            self.map_follow_active_button.setChecked(False)

    def _refresh_follow_active_button_style(self) -> None:
        button = getattr(self, "map_follow_active_button", None)
        if button is None:
            return
        button.style().unpolish(button)
        button.style().polish(button)
        button.update()

    def _animate_follow_active_button(self) -> None:
        button = getattr(self, "map_follow_active_button", None)
        if button is None or not button.isChecked():
            if button is not None:
                button.setProperty("pulse", False)
                self._refresh_follow_active_button_style()
            return
        self._map_follow_pulse_phase = not bool(self._map_follow_pulse_phase)
        button.setProperty("pulse", self._map_follow_pulse_phase)
        self._refresh_follow_active_button_style()

    def _toggle_follow_active_client(self, enabled: bool) -> None:
        self.config.set("map_follow_active_client", bool(enabled))
        button = getattr(self, "map_follow_active_button", None)
        if button is not None:
            button.setProperty("following", bool(enabled))
            self._map_follow_pulse_phase = bool(enabled)
            button.setProperty("pulse", bool(enabled))
            if enabled and not self._lite_mode:
                self._map_follow_pulse_timer.start()
            else:
                self._map_follow_pulse_timer.stop()
            self._refresh_follow_active_button_style()
        if hasattr(self, "map_tool"):
            self.map_tool.follow_active_character.setChecked(bool(enabled))
            if enabled:
                self.map_tool.focus_active_character_region(
                    fit=bool(self.map_follow_zoom_checkbox.isChecked())
                )

    def _on_preview_foreground_changed(self) -> None:
        if not getattr(self, "map_follow_active_button", None):
            return
        if not self.map_follow_active_button.isChecked():
            return
        active = self._active_preview_character()
        if active == self._last_active_map_character:
            return
        self._last_active_map_character = active
        if hasattr(self, "map_tool"):
            self.map_tool.sync_dynamic_state(force=True)
            self.map_tool.focus_active_character_region(
                fit=bool(self.map_follow_zoom_checkbox.isChecked())
            )

    def _build_monitor_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        self.monitor_settings_button = QToolButton()
        self.monitor_settings_button.setText("⚙")
        self.monitor_settings_button.setObjectName("compactGearButton")
        self.monitor_settings_button.setAutoRaise(True)
        self.monitor_settings_button.clicked.connect(self.show_monitor_settings)
        status_layout = self.monitor_status_group.layout()
        if isinstance(status_layout, QGridLayout):
            status_layout.addWidget(self.monitor_settings_button, 0, 2)
        layout.addWidget(self.monitor_status_group)

        self.monitor_compact_hint = QLabel()
        self.monitor_compact_hint.setWordWrap(True)
        layout.addWidget(self.monitor_compact_hint)
        layout.addStretch(1)

        # Chat source, monitored channels and their help now live in one
        # independent settings window.  This keeps the "Chats monitored" tab
        # focused on the monitoring switch and current state.
        self.monitor_settings_dialog = QDialog(self)
        self.monitor_settings_dialog.setModal(False)
        self.monitor_settings_dialog.resize(920, 680)
        self.monitor_settings_dialog.setMinimumSize(620, 430)
        self.monitor_settings_dialog.finished.connect(self._on_monitor_settings_closed)
        dialog_layout = QVBoxLayout(self.monitor_settings_dialog)
        dialog_layout.setContentsMargins(10, 10, 10, 10)
        dialog_layout.setSpacing(8)

        dialog_header = QHBoxLayout()
        self.monitor_help_button = QPushButton()
        self.monitor_help_button.clicked.connect(lambda: self.show_help("monitor"))
        dialog_header.addStretch()
        dialog_header.addWidget(self.monitor_help_button)
        dialog_layout.addLayout(dialog_header)
        # Rule summary/help are part of monitoring configuration now that the
        # former dedicated Chats monitored tab no longer exists.
        self.summary_toggle_button.setParent(self.monitor_settings_dialog)
        self.summary_group.setParent(self.monitor_settings_dialog)
        dialog_layout.addWidget(self.summary_toggle_button)
        dialog_layout.addWidget(self.summary_group)

        self.source_group = QGroupBox()
        self.source_group.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        source_layout = QGridLayout(self.source_group)
        self.chatlogs_folder_label = QLabel()
        self.chatlogs_path_edit = QLineEdit()
        self.chatlogs_path_edit.setReadOnly(True)
        self.choose_folder_button = QPushButton()
        self.choose_folder_button.clicked.connect(self.choose_chatlogs_folder)
        self.refresh_channels_button = QPushButton()
        self.refresh_channels_button.clicked.connect(self.refresh_channels)
        source_layout.addWidget(self.chatlogs_folder_label, 0, 0)
        source_layout.addWidget(self.chatlogs_path_edit, 0, 1)
        source_layout.addWidget(self.choose_folder_button, 0, 2)
        source_layout.addWidget(self.refresh_channels_button, 1, 2)
        source_layout.setColumnStretch(1, 1)
        dialog_layout.addWidget(self.source_group)

        self.channels_group = QGroupBox()
        channels_layout = QVBoxLayout(self.channels_group)
        self.channels_info_label = QLabel()
        self.channels_info_label.setWordWrap(True)
        channels_layout.addWidget(self.channels_info_label)
        channel_tools = QHBoxLayout()
        self.show_private_channels_checkbox = QCheckBox()
        self.show_private_channels_checkbox.toggled.connect(self.on_show_private_channels_toggled)
        self.clear_private_channels_button = QPushButton()
        self.clear_private_channels_button.clicked.connect(self.clear_private_channel_profiles)
        channel_tools.addWidget(self.show_private_channels_checkbox)
        channel_tools.addWidget(self.clear_private_channels_button)
        channel_tools.addStretch()
        channels_layout.addLayout(channel_tools)
        self.channel_table = QTableWidget(0, 5)
        self.channel_table.setMinimumHeight(280)
        self.channel_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.channel_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.channel_table.setAlternatingRowColors(True)
        self.channel_table.verticalHeader().setVisible(False)
        self.channel_table.verticalHeader().setDefaultSectionSize(42)
        header_view = self.channel_table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header_view.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header_view.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header_view.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header_view.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.channel_table.itemChanged.connect(self.on_channel_item_changed)
        channels_layout.addWidget(self.channel_table, 1)
        dialog_layout.addWidget(self.channels_group, 1)
        return page

    def show_monitor_settings(self) -> None:
        self.monitor_settings_dialog.show()
        self.monitor_settings_dialog.raise_()
        self.monitor_settings_dialog.activateWindow()

    def _build_intel_monitoring_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(9)

        self.intel_info_label = QLabel()
        self.intel_info_label.setWordWrap(True)
        layout.addWidget(self.intel_info_label)

        top_split = QSplitter(Qt.Orientation.Horizontal)
        top_split.setObjectName("intelTopSplitter")
        top_split.setChildrenCollapsible(False)
        top_split.setHandleWidth(7)
        self.intel_top_splitter = top_split
        top_split.splitterMoved.connect(self._queue_ui_layout_save)

        channels_panel = QGroupBox()
        channels_layout = QVBoxLayout(channels_panel)
        filter_row = QHBoxLayout()
        self.intel_channel_patterns_label = QLabel()
        self.intel_channel_patterns_edit = QTextEdit()
        self.intel_channel_patterns_edit.setAcceptRichText(False)
        self.intel_channel_patterns_edit.setMinimumHeight(74)
        self.intel_channel_patterns_edit.setMaximumHeight(110)
        self.intel_channel_patterns_edit.textChanged.connect(
            self._on_intel_channel_patterns_changed
        )
        self.intel_refresh_channels_button = QPushButton()
        self.intel_refresh_channels_button.clicked.connect(self.refresh_channels)
        filter_row.addWidget(self.intel_channel_patterns_label)
        filter_row.addWidget(self.intel_channel_patterns_edit, 1)
        filter_row.addWidget(self.intel_refresh_channels_button)
        channels_layout.addLayout(filter_row)
        self.intel_channel_list = QListWidget()
        self.intel_channel_list.setAlternatingRowColors(True)
        self.intel_channel_list.setMinimumHeight(155)
        self.intel_channel_list.itemChanged.connect(self.on_intel_channel_selection_changed)
        channels_layout.addWidget(self.intel_channel_list, 1)
        top_split.addWidget(channels_panel)
        self.intel_channels_group = channels_panel

        danger_panel = QGroupBox()
        danger_layout = QVBoxLayout(danger_panel)
        danger_top = QHBoxLayout()
        self.intel_danger_jumps_label = QLabel()
        self.intel_danger_jumps_combo = ClickOnlyComboBox()
        for jumps in range(1, 11):
            self.intel_danger_jumps_combo.addItem(str(jumps), jumps)
        self.intel_danger_jumps_combo.currentIndexChanged.connect(
            self.on_intel_settings_changed
        )
        danger_top.addWidget(self.intel_danger_jumps_label)
        danger_top.addWidget(self.intel_danger_jumps_combo)
        danger_top.addStretch()
        danger_layout.addLayout(danger_top)

        range_grid = QGridLayout()
        self.intel_jump_profile_label = QLabel()
        self.intel_jump_profile_combo = ClickOnlyComboBox()
        for profile in JUMP_PROFILES.values():
            self.intel_jump_profile_combo.addItem(profile.label, profile.key)
        self.intel_jump_profile_combo.currentIndexChanged.connect(self.on_intel_settings_changed)
        self.intel_jump_jdc_label = QLabel()
        self.intel_jump_jdc_combo = ClickOnlyComboBox()
        for level in range(0, 6):
            self.intel_jump_jdc_combo.addItem(str(level), level)
        self.intel_jump_jdc_combo.currentIndexChanged.connect(self.on_intel_settings_changed)
        self.intel_jump_character_label = QLabel()
        self.intel_jump_character_combo = ClickOnlyComboBox()
        self.intel_jump_character_combo.currentIndexChanged.connect(self.on_intel_settings_changed)
        self.intel_jump_range_value_label = QLabel()
        self.intel_jump_range_value_label.setObjectName("mapRouteContext")
        range_grid.addWidget(self.intel_jump_profile_label, 0, 0)
        range_grid.addWidget(self.intel_jump_profile_combo, 0, 1)
        range_grid.addWidget(self.intel_jump_jdc_label, 1, 0)
        range_grid.addWidget(self.intel_jump_jdc_combo, 1, 1)
        range_grid.addWidget(self.intel_jump_character_label, 2, 0)
        range_grid.addWidget(self.intel_jump_character_combo, 2, 1)
        range_grid.addWidget(self.intel_jump_range_value_label, 3, 0, 1, 2)
        # Jump-drive navigation belongs to the dedicated Jump Planner on the
        # map page.  Keep these legacy widgets alive only for loading older
        # configuration values; they are intentionally not shown here.
        for legacy_widget in (
            self.intel_jump_profile_label,
            self.intel_jump_profile_combo,
            self.intel_jump_jdc_label,
            self.intel_jump_jdc_combo,
            self.intel_jump_character_label,
            self.intel_jump_character_combo,
            self.intel_jump_range_value_label,
        ):
            legacy_widget.hide()

        self.intel_characters_hint = QLabel()
        self.intel_characters_hint.setWordWrap(True)
        danger_layout.addWidget(self.intel_characters_hint)
        self.intel_character_list = QListWidget()
        self.intel_character_list.setAlternatingRowColors(True)
        self.intel_character_list.setMinimumHeight(155)
        self.intel_character_list.itemChanged.connect(
            self.on_intel_character_selection_changed
        )
        danger_layout.addWidget(self.intel_character_list, 1)
        top_split.addWidget(danger_panel)
        self.intel_danger_group = danger_panel
        top_split.setSizes([650, 650])
        layout.addWidget(top_split)

        self.intel_rules_group = QGroupBox()
        rules_layout = QGridLayout(self.intel_rules_group)
        self.intel_triggers_label = QLabel()
        self.intel_clear_label = QLabel()
        self.intel_ignore_label = QLabel()
        self.intel_always_label = QLabel()
        self.intel_triggers_edit = QTextEdit()
        self.intel_clear_edit = QTextEdit()
        self.intel_ignore_edit = QTextEdit()
        self.intel_always_edit = QTextEdit()
        for editor in (
            self.intel_triggers_edit,
            self.intel_clear_edit,
            self.intel_ignore_edit,
            self.intel_always_edit,
        ):
            editor.setMinimumHeight(90)
            editor.setMaximumHeight(125)
            editor.textChanged.connect(self._queue_intel_settings_autosave)
        rules_layout.addWidget(self.intel_triggers_label, 0, 0)
        rules_layout.addWidget(self.intel_clear_label, 0, 1)
        rules_layout.addWidget(self.intel_ignore_label, 0, 2)
        rules_layout.addWidget(self.intel_always_label, 0, 3)
        rules_layout.addWidget(self.intel_triggers_edit, 1, 0)
        rules_layout.addWidget(self.intel_clear_edit, 1, 1)
        rules_layout.addWidget(self.intel_ignore_edit, 1, 2)
        rules_layout.addWidget(self.intel_always_edit, 1, 3)
        for column in range(4):
            rules_layout.setColumnStretch(column, 1)
        layout.addWidget(self.intel_rules_group)

        controls = QHBoxLayout()
        self.intel_sound_label = QLabel()
        self.intel_sound_combo = ClickOnlyComboBox()
        self._populate_sound_combo(
            self.intel_sound_combo,
            str(self.config.get("intel_sound_preset", "siren") or "siren"),
        )
        self.intel_custom_sound_button = QPushButton()
        self.intel_custom_sound_button.clicked.connect(self.choose_intel_custom_sound)
        self.intel_sound_combo.currentIndexChanged.connect(
            self.update_intel_custom_sound_button
        )
        self.intel_sound_combo.currentIndexChanged.connect(
            self._queue_intel_settings_autosave
        )
        self.intel_test_sound_button = QPushButton()
        self.intel_test_sound_button.clicked.connect(self.test_intel_sound)
        self.intel_extras_button = QToolButton()
        self.intel_extras_button.setText("⋯")
        self.intel_extras_button.setObjectName("compactGearButton")
        self.intel_extras_button.setAutoRaise(True)
        self.intel_extras_button.clicked.connect(self.show_intel_extras)
        controls.addWidget(self.intel_sound_label)
        controls.addWidget(self.intel_sound_combo)
        controls.addWidget(self.intel_custom_sound_button)
        controls.addWidget(self.intel_test_sound_button)
        controls.addWidget(self.intel_extras_button)
        controls.addStretch()
        layout.addLayout(controls)

        # A deliberately unobtrusive extra: large fleet-count callouts can
        # follow the active character's region or a manually selected region.
        self.intel_extras_dialog = QDialog(self)
        self.intel_extras_dialog.setModal(False)
        self.intel_extras_dialog.resize(580, 330)
        self.intel_extras_dialog.setMinimumSize(520, 300)
        extras_layout = QGridLayout(self.intel_extras_dialog)
        self.fleet_spike_enabled_checkbox = QCheckBox()
        self.fleet_spike_enabled_checkbox.setChecked(
            bool(self.config.get("fleet_spike_trigger_enabled", True))
        )
        self.fleet_spike_minimum_label = QLabel()
        self.fleet_spike_minimum_spin = QSpinBox()
        self.fleet_spike_minimum_spin.setRange(10, 1000)
        self.fleet_spike_minimum_spin.setValue(
            int(self.config.get("fleet_spike_minimum", 60) or 60)
        )
        self.fleet_spike_region_mode_label = QLabel()
        self.fleet_spike_region_mode_combo = ClickOnlyComboBox()
        self.fleet_spike_region_mode_combo.addItem("", "current")
        self.fleet_spike_region_mode_combo.addItem("", "manual")
        mode = str(self.config.get("fleet_spike_region_mode", "current") or "current")
        self.fleet_spike_region_mode_combo.setCurrentIndex(
            max(0, self.fleet_spike_region_mode_combo.findData(mode))
        )
        self.fleet_spike_manual_region_label = QLabel()
        self.fleet_spike_manual_region_combo = ClickOnlyComboBox()
        current_manual_region = str(self.config.get("fleet_spike_manual_region", "") or "")
        # The Intel page is built before MapToolWidget. Use the universe database
        # that is already loaded in MainWindow instead of touching self.map_tool
        # before that attribute exists.
        for region_name in sorted(self.universe.regions, key=str.casefold):
            self.fleet_spike_manual_region_combo.addItem(region_name, region_name)
        manual_index = self.fleet_spike_manual_region_combo.findData(current_manual_region)
        if manual_index >= 0:
            self.fleet_spike_manual_region_combo.setCurrentIndex(manual_index)
        self.fleet_spike_sound_label = QLabel()
        self.fleet_spike_sound_combo = ClickOnlyComboBox()
        self._populate_fleet_spike_sound_combo(
            self.fleet_spike_sound_combo,
            str(self.config.get("fleet_spike_sound", "stay_calm") or "stay_calm"),
        )
        self.fleet_spike_custom_button = QPushButton()
        self.fleet_spike_custom_button.clicked.connect(self.choose_fleet_spike_custom_sound)
        self.fleet_spike_test_button = QPushButton()
        self.fleet_spike_test_button.clicked.connect(self.test_fleet_spike_sound)
        self.fleet_spike_hint_label = QLabel()
        self.fleet_spike_hint_label.setWordWrap(True)
        extras_layout.addWidget(self.fleet_spike_enabled_checkbox, 0, 0, 1, 4)
        extras_layout.addWidget(self.fleet_spike_minimum_label, 1, 0)
        extras_layout.addWidget(self.fleet_spike_minimum_spin, 1, 1)
        extras_layout.addWidget(self.fleet_spike_region_mode_label, 2, 0)
        extras_layout.addWidget(self.fleet_spike_region_mode_combo, 2, 1, 1, 3)
        extras_layout.addWidget(self.fleet_spike_manual_region_label, 3, 0)
        extras_layout.addWidget(self.fleet_spike_manual_region_combo, 3, 1, 1, 3)
        extras_layout.addWidget(self.fleet_spike_sound_label, 4, 0)
        extras_layout.addWidget(self.fleet_spike_sound_combo, 4, 1)
        extras_layout.addWidget(self.fleet_spike_custom_button, 4, 2)
        extras_layout.addWidget(self.fleet_spike_test_button, 4, 3)
        extras_layout.addWidget(self.fleet_spike_hint_label, 5, 0, 1, 4)

        self.wormhole_alert_enabled_checkbox = QCheckBox()
        self.wormhole_alert_enabled_checkbox.setChecked(
            bool(self.config.get("wormhole_alert_enabled", True))
        )
        self.wormhole_sound_label = QLabel()
        self.wormhole_sound_combo = ClickOnlyComboBox()
        self._populate_sound_combo(
            self.wormhole_sound_combo,
            str(self.config.get("wormhole_alert_sound_preset", "siren") or "siren"),
        )
        self.wormhole_custom_button = QPushButton()
        self.wormhole_custom_button.clicked.connect(self.choose_wormhole_custom_sound)
        self.wormhole_test_button = QPushButton()
        self.wormhole_test_button.clicked.connect(self.test_wormhole_sound)
        self.wormhole_volume_hint = QLabel()
        self.wormhole_volume_hint.setWordWrap(True)
        extras_layout.addWidget(self.wormhole_alert_enabled_checkbox, 6, 0, 1, 4)
        extras_layout.addWidget(self.wormhole_sound_label, 7, 0)
        extras_layout.addWidget(self.wormhole_sound_combo, 7, 1)
        extras_layout.addWidget(self.wormhole_custom_button, 7, 2)
        extras_layout.addWidget(self.wormhole_test_button, 7, 3)
        extras_layout.addWidget(self.wormhole_volume_hint, 8, 0, 1, 4)
        self.wormhole_alert_enabled_checkbox.toggled.connect(self.save_wormhole_alert_settings)
        self.wormhole_sound_combo.currentIndexChanged.connect(self.save_wormhole_alert_settings)
        self.wormhole_sound_combo.currentIndexChanged.connect(self.update_wormhole_custom_button)
        self.update_wormhole_custom_button()
        extras_layout.setColumnStretch(1, 1)
        for control in (
            self.fleet_spike_enabled_checkbox,
            self.fleet_spike_minimum_spin,
            self.fleet_spike_region_mode_combo,
            self.fleet_spike_manual_region_combo,
            self.fleet_spike_sound_combo,
        ):
            if isinstance(control, QCheckBox):
                control.toggled.connect(self.save_fleet_spike_settings)
            elif isinstance(control, QSpinBox):
                control.valueChanged.connect(self.save_fleet_spike_settings)
            else:
                control.currentIndexChanged.connect(self.save_fleet_spike_settings)
                if control is self.fleet_spike_sound_combo:
                    control.currentIndexChanged.connect(self.update_fleet_spike_custom_button)
                else:
                    control.currentIndexChanged.connect(self.update_fleet_spike_region_controls)
        self.update_fleet_spike_custom_button()
        self.update_fleet_spike_region_controls()

        self.intel_history_group = QGroupBox()
        self.intel_history_group.setTitle("")
        self.intel_history_group.setObjectName("compactFeedBox")
        history_layout = QVBoxLayout(self.intel_history_group)
        history_layout.setContentsMargins(2, 2, 2, 2)
        history_layout.setSpacing(1)
        history_header = QHBoxLayout()
        history_header.setContentsMargins(0, 0, 0, 0)
        self.intel_history_title_label = QLabel()
        self.intel_history_title_label.setObjectName("compactFeedTitle")
        self.intel_history_settings_button = QToolButton()
        self.intel_history_settings_button.setText("⚙")
        self.intel_history_settings_button.setObjectName("compactGearButton")
        self.intel_history_settings_button.setAutoRaise(True)
        self.intel_history_settings_button.clicked.connect(self.show_intel_history_settings)
        history_header.addWidget(self.intel_history_title_label)
        history_header.addStretch()
        history_header.addWidget(self.intel_history_settings_button)
        history_layout.addLayout(history_header)

        self.intel_history_config_dialog = QDialog(self)
        self.intel_history_config_dialog.setModal(False)
        self.intel_history_config_dialog.setMinimumSize(380, 170)
        self.intel_history_config_dialog.resize(470, 190)
        intel_config_layout = QVBoxLayout(self.intel_history_config_dialog)
        intel_config_form = QGridLayout()
        self.intel_history_channel_filter_label = QLabel()
        self.intel_history_channel_filter = ClickOnlyComboBox()
        self.intel_history_channel_filter.setMinimumWidth(150)
        self.intel_history_channel_filter.addItem("", "")
        self.intel_history_channel_filter.currentIndexChanged.connect(self.apply_intel_history_filters)
        self.intel_history_type_filter_label = QLabel()
        self.intel_history_type_filter = ClickOnlyComboBox()
        self.intel_history_type_filter.setMinimumWidth(220)
        for key in ("all", "trigger", "clear", "ignore", "always", "wormhole"):
            self.intel_history_type_filter.addItem("", key)
        self.intel_history_type_filter.currentIndexChanged.connect(self.apply_intel_history_filters)
        intel_config_form.addWidget(self.intel_history_channel_filter_label, 0, 0)
        intel_config_form.addWidget(self.intel_history_channel_filter, 0, 1)
        intel_config_form.addWidget(self.intel_history_type_filter_label, 1, 0)
        intel_config_form.addWidget(self.intel_history_type_filter, 1, 1)
        intel_config_form.setColumnStretch(1, 1)
        intel_config_layout.addLayout(intel_config_form)
        intel_config_actions = QHBoxLayout()
        self.intel_open_monitor_settings_button = QPushButton()
        self.intel_open_monitor_settings_button.clicked.connect(self.open_intel_monitoring_from_feed)
        self.intel_clear_history_button = QPushButton()
        self.intel_clear_history_button.clicked.connect(self.clear_intel_history)
        intel_config_actions.addWidget(self.intel_open_monitor_settings_button)
        intel_config_actions.addStretch()
        intel_config_actions.addWidget(self.intel_clear_history_button)
        intel_config_layout.addLayout(intel_config_actions)

        self.intel_history_table = QTableWidget(0, 2)
        self.intel_history_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.intel_history_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.intel_history_table.setAlternatingRowColors(True)
        self.intel_history_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        # Keep up to roughly three wrapped lines visible. The full event is
        # also available in the tooltip and on the corresponding map system.
        self.intel_history_table.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.intel_history_table.setWordWrap(True)
        self.intel_history_table.setMouseTracking(True)
        self.intel_history_table.cellEntered.connect(self.on_intel_history_hovered)
        self.intel_history_table.cellClicked.connect(self.on_intel_history_clicked)
        self.intel_history_table.viewport().installEventFilter(self)
        self.intel_history_table.verticalHeader().setVisible(False)
        intel_header = self.intel_history_table.horizontalHeader()
        intel_header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        intel_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.intel_history_table.setMinimumSize(0, 0)
        history_layout.addWidget(self.intel_history_table, 1)
        layout.addWidget(self.intel_history_group, 1)
        return self._make_scrollable(page)

    def show_intel_history_settings(self) -> None:
        self.intel_history_config_dialog.adjustSize()
        self.intel_history_config_dialog.show()
        self.intel_history_config_dialog.raise_()
        self.intel_history_config_dialog.activateWindow()

    def open_intel_monitoring_from_feed(self) -> None:
        self.intel_history_config_dialog.hide()
        self.tabs.setCurrentIndex(self.intel_monitoring_tab_index)

    def _build_regions_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        self.regions_help_button = QPushButton()
        self.regions_help_button.clicked.connect(lambda: self.show_help("regions"))
        self.advanced_button = QPushButton()
        self.advanced_button.clicked.connect(self.toggle_advanced_panel)
        header = QHBoxLayout()
        header.addStretch()
        header.addWidget(self.advanced_button)
        header.addWidget(self.regions_help_button)
        layout.addLayout(header)

        self.regions_info_label = QLabel()
        self.regions_info_label.setWordWrap(True)
        layout.addWidget(self.regions_info_label)

        search_row = QHBoxLayout()
        self.search_region_label = QLabel()
        self.region_search = QLineEdit()
        self.region_search.textChanged.connect(self.filter_regions)
        self.select_visible_button = QPushButton()
        self.select_visible_button.clicked.connect(lambda _checked=False: self.set_visible_regions_checked(True))
        self.clear_visible_button = QPushButton()
        self.clear_visible_button.clicked.connect(lambda _checked=False: self.set_visible_regions_checked(False))
        self.show_special_regions_checkbox = QCheckBox()
        self.show_special_regions_checkbox.toggled.connect(self.on_show_special_regions_toggled)
        search_row.addWidget(self.search_region_label)
        search_row.addWidget(self.region_search, 1)
        search_row.addWidget(self.select_visible_button)
        search_row.addWidget(self.clear_visible_button)
        layout.addLayout(search_row)
        layout.addWidget(self.show_special_regions_checkbox)

        self.region_list = QListWidget()
        self.region_list.setMinimumHeight(180)
        self.region_list.setAlternatingRowColors(True)
        self.region_list.itemChanged.connect(self.on_regions_changed)
        layout.addWidget(self.region_list, 1)
        self.region_count_label = QLabel()
        layout.addWidget(self.region_count_label)

        self.universe_dialog = QDialog(self)
        self.universe_dialog.setModal(False)
        self.universe_dialog.setMinimumWidth(620)
        universe_dialog_layout = QVBoxLayout(self.universe_dialog)
        self.universe_group = QGroupBox()
        universe_layout = QVBoxLayout(self.universe_group)
        universe_layout.setSpacing(9)
        self.universe_info_label = QLabel()
        self.universe_info_label.setWordWrap(True)
        self.universe_status_label = QLabel()
        self.universe_status_label.setWordWrap(True)
        self.update_universe_button = QPushButton()
        self.update_universe_button.setObjectName("mapUpdateButton")
        self.update_universe_button.setMinimumHeight(38)
        self.update_universe_button.setMinimumWidth(250)
        self.update_universe_button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.update_universe_button.clicked.connect(self.update_universe)
        self.update_universe_button.setVisible(False)
        self.update_progress = QProgressBar()
        self.update_progress.setRange(0, 100)
        self.update_progress.setValue(0)
        self.update_progress.setVisible(False)
        universe_layout.addWidget(self.universe_info_label)
        universe_layout.addWidget(self.universe_status_label)
        update_button_row = QHBoxLayout()
        update_button_row.addWidget(self.update_universe_button)
        update_button_row.addStretch()
        universe_layout.addLayout(update_button_row)
        universe_layout.addWidget(self.update_progress)
        universe_dialog_layout.addWidget(self.universe_group)
        return self._make_scrollable(page)

    def _build_filters_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)
        self.filters_help_button = QPushButton()
        self.filters_help_button.clicked.connect(lambda: self.show_help("filters"))
        header = QHBoxLayout()
        header.addStretch()
        header.addWidget(self.filters_help_button)
        layout.addLayout(header)

        self.systems_group = QGroupBox()
        systems_layout = QGridLayout(self.systems_group)
        self.extra_systems_label = QLabel()
        self.ignored_systems_label = QLabel()
        self.extra_systems_edit = QTextEdit()
        self.extra_systems_edit.setMinimumHeight(120)
        self.extra_systems_edit.setMaximumHeight(170)
        self.ignored_systems_edit = QTextEdit()
        self.ignored_systems_edit.setMinimumHeight(120)
        self.ignored_systems_edit.setMaximumHeight(170)
        systems_layout.addWidget(self.extra_systems_label, 0, 0)
        systems_layout.addWidget(self.ignored_systems_label, 0, 1)
        systems_layout.addWidget(self.extra_systems_edit, 1, 0)
        systems_layout.addWidget(self.ignored_systems_edit, 1, 1)
        systems_layout.setRowStretch(1, 1)
        self.systems_group.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout.addWidget(self.systems_group)

        self.faction_group = QGroupBox()
        faction_layout = QGridLayout(self.faction_group)
        self.faction_selector_label = QLabel()
        self.faction_combo = ClickOnlyComboBox()
        for code in DEFAULT_FACTION_FILTERS:
            self.faction_combo.addItem(code, code)
        self.faction_combo.currentIndexChanged.connect(self.on_faction_selector_changed)
        self.faction_enabled_checkbox = QCheckBox()
        self.faction_aliases_label = QLabel()
        self.faction_aliases_edit = QTextEdit()
        self.faction_aliases_edit.setMinimumHeight(100)
        self.faction_aliases_edit.setMaximumHeight(140)
        self.allow_unknown_faction_checkbox = QCheckBox()
        faction_layout.addWidget(self.faction_selector_label, 0, 0)
        faction_layout.addWidget(self.faction_combo, 0, 1)
        faction_layout.addWidget(self.faction_enabled_checkbox, 1, 0, 1, 2)
        faction_layout.addWidget(self.faction_aliases_label, 2, 0, 1, 2)
        faction_layout.addWidget(self.faction_aliases_edit, 3, 0, 1, 2)
        faction_layout.addWidget(self.allow_unknown_faction_checkbox, 4, 0, 1, 2)
        layout.addWidget(self.faction_group)

        self.buyer_characters_group = QGroupBox()
        buyer_characters_layout = QGridLayout(self.buyer_characters_group)
        self.buyer_characters_label = QLabel()
        self.buyer_characters_edit = QLineEdit()
        self.buyer_characters_load_button = QPushButton()
        self.buyer_characters_load_button.clicked.connect(
            self.refresh_buyer_character_options
        )
        self.buyer_characters_list = QListWidget()
        self.buyer_characters_list.setMaximumHeight(96)
        self.buyer_characters_list.itemChanged.connect(
            self.on_buyer_character_selection_changed
        )
        self.buyer_characters_hint = QLabel()
        self.buyer_characters_hint.setWordWrap(True)
        buyer_characters_layout.addWidget(self.buyer_characters_label, 0, 0)
        buyer_characters_layout.addWidget(self.buyer_characters_edit, 0, 1)
        buyer_characters_layout.addWidget(self.buyer_characters_load_button, 0, 2)
        buyer_characters_layout.addWidget(self.buyer_characters_list, 1, 1, 1, 2)
        buyer_characters_layout.addWidget(self.buyer_characters_hint, 2, 0, 1, 3)
        buyer_characters_layout.setColumnStretch(1, 1)
        layout.addWidget(self.buyer_characters_group)

        self.keyword_group = QGroupBox()
        self.keyword_group.setMinimumHeight(330)
        self.keyword_group.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        keyword_layout = QGridLayout(self.keyword_group)
        self.keyword_hint_label = QLabel()
        self.keyword_hint_label.setWordWrap(True)
        self.one_per_line_label = QLabel()
        self.keywords_edit = QTextEdit()
        self.keywords_edit.setMinimumHeight(145)
        self.keywords_edit.setMaximumHeight(175)
        self.keywords_edit.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.keyword_rule_label = QLabel()
        self.keyword_mode_combo = ClickOnlyComboBox()
        self.exact_system_checkbox = QCheckBox()
        self.exact_system_checkbox.toggled.connect(self.on_match_mode_changed)
        self.prefix_hint_label = QLabel()
        self.prefix_hint_label.setWordWrap(True)
        keyword_layout.addWidget(self.keyword_hint_label, 0, 0, 1, 2)
        keyword_layout.addWidget(self.one_per_line_label, 1, 0)
        keyword_layout.addWidget(self.keywords_edit, 2, 0, 1, 2)
        keyword_layout.addWidget(self.keyword_rule_label, 3, 0)
        keyword_layout.addWidget(self.keyword_mode_combo, 3, 1)
        keyword_layout.addWidget(self.exact_system_checkbox, 4, 0, 1, 2)
        keyword_layout.addWidget(self.prefix_hint_label, 5, 0, 1, 2)
        keyword_layout.setRowStretch(2, 1)
        layout.addWidget(self.keyword_group)

        self.test_group = QGroupBox()
        test_layout = QHBoxLayout(self.test_group)
        self.test_message_edit = QLineEdit("wts guristas 10-10 JQP 150m")
        self.test_rule_button = QPushButton()
        self.test_rule_button.clicked.connect(self.test_rule)
        test_layout.addWidget(self.test_message_edit, 1)
        test_layout.addWidget(self.test_rule_button)
        layout.addWidget(self.test_group)

        controls = QHBoxLayout()
        controls.setContentsMargins(0, 4, 0, 4)
        controls.addStretch()
        self.save_filters_button = QPushButton()
        self.save_filters_button.clicked.connect(self.save_and_rebuild)
        controls.addWidget(self.save_filters_button)
        layout.addLayout(controls)
        layout.addStretch(0)
        return self._make_scrollable(page)

    def _build_history_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)

        header = QHBoxLayout()
        header.setSpacing(6)
        self.start_button.setParent(page)
        self.start_button.setMinimumHeight(30)
        self.start_button.setMaximumHeight(34)
        self.monitor_settings_button.setParent(page)
        header.addWidget(self.start_button)
        header.addWidget(self.monitor_settings_button)
        header.addStretch()
        self.history_help_button = QPushButton()
        self.history_help_button.clicked.connect(lambda: self.show_help("history"))
        header.addWidget(self.history_help_button)
        layout.addLayout(header)

        # The compact market view keeps only information that is not already
        # repeated inside the offer summary itself.
        self.history_table = QTableWidget(0, 4)
        self.history_table.setMinimumHeight(360)
        self.history_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.history_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.history_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.history_table.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.history_table.setWordWrap(True)
        self.history_table.verticalHeader().setMinimumSectionSize(76)
        self.history_table.verticalHeader().setDefaultSectionSize(82)
        history_header = self.history_table.horizontalHeader()
        history_header.setStretchLastSection(False)
        history_header.setMinimumHeight(38)
        history_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        history_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        history_header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        history_header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.history_table, 1)

        controls = QHBoxLayout()
        controls.addStretch()
        self.clear_history_button = QPushButton()
        self.clear_history_button.clicked.connect(self.clear_history)
        controls.addWidget(self.clear_history_button)
        layout.addLayout(controls)
        return page

    def _build_my_escalations_tab(self) -> QWidget:
        records_page = QWidget()
        records_page.setMinimumHeight(MY_ESCALATIONS_MIN_CONTENT_HEIGHT)
        layout = QVBoxLayout(records_page)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Keep only the location entry permanently visible. Type, value,
        # duration and default purchase price live in the adjacent settings
        # dialog so the active-escalation list keeps most of the tab.
        self.manual_escalation_settings_button = QToolButton()
        self.manual_escalation_settings_button.setText("⚙")
        self.manual_escalation_settings_button.setObjectName("compactGearButton")
        self.manual_escalation_settings_button.setAutoRaise(True)
        self.manual_escalation_settings_button.clicked.connect(
            self.show_manual_escalation_settings
        )

        settings_group = QGroupBox()
        settings_layout = QGridLayout(settings_group)
        settings_layout.setContentsMargins(10, 10, 10, 10)
        settings_layout.setHorizontalSpacing(8)
        settings_layout.setVerticalSpacing(8)
        self.default_purchase_price_label = QLabel()
        self.default_purchase_price_edit = QLineEdit()
        self.default_purchase_price_edit.setMaximumWidth(140)
        self.default_purchase_price_edit.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.default_purchase_price_edit.editingFinished.connect(self.on_default_purchase_price_changed)
        self.my_escalations_settings_group = settings_group

        self.manual_escalation_group = QGroupBox()
        manual_layout = QHBoxLayout(self.manual_escalation_group)
        manual_layout.setContentsMargins(8, 7, 8, 7)
        manual_layout.setSpacing(6)
        self.manual_escalation_type_label = QLabel()
        self.manual_escalation_type_combo = ClickOnlyComboBox()
        self.manual_escalation_type_combo.setEditable(True)
        for escalation_type in ("10-10", "9-10", "8-10", "7-10"):
            self.manual_escalation_type_combo.addItem(escalation_type)
        self.manual_escalation_value_label = QLabel()
        self.manual_escalation_value_edit = QLineEdit()
        self.manual_escalation_value_edit.setMaximumWidth(120)
        self.manual_escalation_duration_label = QLabel()
        self.manual_escalation_duration_edit = QLineEdit()
        self.manual_escalation_duration_edit.setMaximumWidth(120)
        self.manual_escalation_locations_label = QLabel()
        self.manual_escalation_locations_edit = QLineEdit()
        self.manual_escalation_edit = self.manual_escalation_locations_edit
        self.manual_escalation_button = QPushButton()
        self.manual_escalation_button.clicked.connect(
            self.add_manual_escalations_from_text
        )
        self.locations_import_button = QPushButton()
        self.locations_import_button.setObjectName("secondaryButton")
        self.locations_import_button.clicked.connect(self.show_locations_import_dialog)
        self.manual_escalation_locations_edit.returnPressed.connect(
            self.add_manual_escalations_from_text
        )
        for widget in (
            self.manual_escalation_type_combo,
            self.manual_escalation_value_edit,
            self.manual_escalation_duration_edit,
        ):
            if isinstance(widget, QLineEdit):
                widget.editingFinished.connect(self.save_settings)
            else:
                widget.currentTextChanged.connect(self.save_settings)
        manual_layout.addWidget(self.manual_escalation_locations_label)
        manual_layout.addWidget(self.manual_escalation_locations_edit, 1)
        manual_layout.addWidget(self.manual_escalation_button)
        manual_layout.addWidget(self.locations_import_button)
        manual_layout.addWidget(self.manual_escalation_settings_button)
        layout.addWidget(self.manual_escalation_group)

        self.locations_import_dialog = QDialog(self)
        self.locations_import_dialog.setModal(False)
        self.locations_import_dialog.resize(980, 520)
        locations_import_layout = QVBoxLayout(self.locations_import_dialog)
        self.locations_import_hint = QLabel()
        self.locations_import_hint.setWordWrap(True)
        locations_import_layout.addWidget(self.locations_import_hint)
        # Keep the raw clipboard text as the import source, but show the user a
        # proper column-based preview.  EVE labels may contain CJK characters
        # and names of very different lengths, so a proportional/plain text
        # preview quickly becomes unreadable even when the clipboard still has
        # perfect tab delimiters.
        self.locations_import_edit = QTextEdit()
        self.locations_import_edit.setAcceptRichText(False)
        self.locations_import_edit.hide()
        self.locations_import_preview = QTableWidget(0, 9)
        self.locations_import_preview.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.locations_import_preview.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.locations_import_preview.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.locations_import_preview.setAlternatingRowColors(True)
        self.locations_import_preview.setWordWrap(False)
        self.locations_import_preview.verticalHeader().setVisible(False)
        self.locations_import_preview.installEventFilter(self)
        preview_header = self.locations_import_preview.horizontalHeader()
        preview_header.setStretchLastSection(False)
        for column in range(9):
            preview_header.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        preview_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        preview_header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        preview_header.setSectionResizeMode(8, QHeaderView.ResizeMode.ResizeToContents)
        locations_import_layout.addWidget(self.locations_import_preview, 1)
        self.locations_import_status = QLabel()
        self.locations_import_status.setWordWrap(True)
        locations_import_layout.addWidget(self.locations_import_status)
        locations_import_actions = QHBoxLayout()
        self.locations_import_paste_button = QPushButton()
        self.locations_import_paste_button.clicked.connect(self.paste_locations_clipboard)
        self.locations_import_actions_spacer = QWidget()
        self.locations_import_actions_spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.locations_import_add_button = QPushButton()
        self.locations_import_add_button.setObjectName("primaryButton")
        self.locations_import_add_button.clicked.connect(self.import_locations_clipboard)
        self.locations_import_close_button = QPushButton()
        self.locations_import_close_button.clicked.connect(self.locations_import_dialog.hide)
        locations_import_actions.addWidget(self.locations_import_paste_button)
        locations_import_actions.addWidget(self.locations_import_actions_spacer)
        locations_import_actions.addWidget(self.locations_import_add_button)
        locations_import_actions.addWidget(self.locations_import_close_button)
        locations_import_layout.addLayout(locations_import_actions)

        self.manual_escalation_settings_dialog = QDialog(self)
        self.manual_escalation_settings_dialog.setModal(False)
        self.manual_escalation_settings_dialog.setMinimumSize(600, 480)
        manual_settings_root = QVBoxLayout(self.manual_escalation_settings_dialog)
        settings_layout.addWidget(self.manual_escalation_type_label, 0, 0)
        settings_layout.addWidget(self.manual_escalation_type_combo, 0, 1)
        settings_layout.addWidget(self.manual_escalation_value_label, 1, 0)
        settings_layout.addWidget(self.manual_escalation_value_edit, 1, 1)
        settings_layout.addWidget(self.manual_escalation_duration_label, 2, 0)
        settings_layout.addWidget(self.manual_escalation_duration_edit, 2, 1)
        settings_layout.addWidget(self.default_purchase_price_label, 3, 0)
        settings_layout.addWidget(self.default_purchase_price_edit, 3, 1)
        settings_layout.setColumnStretch(1, 1)
        manual_settings_root.addWidget(settings_group)

        self.escalation_alarm_group = QGroupBox()
        alarm_layout = QGridLayout(self.escalation_alarm_group)
        alarm_layout.setContentsMargins(8, 9, 8, 7)
        alarm_layout.setHorizontalSpacing(6)
        alarm_layout.setVerticalSpacing(4)
        self.escalation_alarm_enabled_checkbox = QCheckBox()
        self.escalation_alarm_enabled_checkbox.setChecked(
            bool(self.config.get("escalation_alarm_enabled", True))
        )
        self.escalation_alarm_enabled_checkbox.toggled.connect(
            self._on_escalation_alarm_settings_changed
        )
        alarm_layout.addWidget(self.escalation_alarm_enabled_checkbox, 0, 0, 1, 7)

        self.escalation_alarm_warning_label = QLabel()
        self.escalation_alarm_warning_minutes = QSpinBox()
        self.escalation_alarm_warning_minutes.setRange(1, 1440)
        self.escalation_alarm_warning_minutes.setValue(
            int(self.config.get("escalation_alarm_warning_minutes", 60) or 60)
        )
        self.escalation_alarm_warning_sound = ClickOnlyComboBox()
        self._populate_sound_combo(
            self.escalation_alarm_warning_sound,
            str(self.config.get("escalation_alarm_warning_sound", "quick_adventure") or "quick_adventure"),
        )
        self.escalation_alarm_warning_muted = QCheckBox()
        self.escalation_alarm_warning_muted.setChecked(
            bool(self.config.get("escalation_alarm_warning_muted", False))
        )
        self.escalation_alarm_warning_custom_button = QPushButton()
        self.escalation_alarm_warning_custom_button.clicked.connect(
            lambda: self.choose_escalation_alarm_custom_sound("warning")
        )
        self.escalation_alarm_warning_test_button = QPushButton()
        self.escalation_alarm_warning_test_button.clicked.connect(
            lambda: self.test_escalation_alarm_sound("warning")
        )

        self.escalation_alarm_urgent_label = QLabel()
        self.escalation_alarm_urgent_minutes = QSpinBox()
        self.escalation_alarm_urgent_minutes.setRange(1, 1440)
        self.escalation_alarm_urgent_minutes.setValue(
            int(self.config.get("escalation_alarm_urgent_minutes", 30) or 30)
        )
        self.escalation_alarm_urgent_sound = ClickOnlyComboBox()
        self._populate_sound_combo(
            self.escalation_alarm_urgent_sound,
            str(self.config.get("escalation_alarm_urgent_sound", "twenty_minutes") or "twenty_minutes"),
        )
        self.escalation_alarm_urgent_muted = QCheckBox()
        self.escalation_alarm_urgent_muted.setChecked(
            bool(self.config.get("escalation_alarm_urgent_muted", False))
        )
        self.escalation_alarm_urgent_custom_button = QPushButton()
        self.escalation_alarm_urgent_custom_button.clicked.connect(
            lambda: self.choose_escalation_alarm_custom_sound("urgent")
        )
        self.escalation_alarm_urgent_test_button = QPushButton()
        self.escalation_alarm_urgent_test_button.clicked.connect(
            lambda: self.test_escalation_alarm_sound("urgent")
        )

        for row, label, minutes, sound, muted, custom, test in (
            (1, self.escalation_alarm_warning_label, self.escalation_alarm_warning_minutes,
             self.escalation_alarm_warning_sound, self.escalation_alarm_warning_muted,
             self.escalation_alarm_warning_custom_button, self.escalation_alarm_warning_test_button),
            (2, self.escalation_alarm_urgent_label, self.escalation_alarm_urgent_minutes,
             self.escalation_alarm_urgent_sound, self.escalation_alarm_urgent_muted,
             self.escalation_alarm_urgent_custom_button, self.escalation_alarm_urgent_test_button),
        ):
            alarm_layout.addWidget(label, row, 0)
            alarm_layout.addWidget(minutes, row, 1)
            alarm_layout.addWidget(sound, row, 2, 1, 2)
            alarm_layout.addWidget(muted, row, 4)
            alarm_layout.addWidget(custom, row, 5)
            alarm_layout.addWidget(test, row, 6)
            minutes.valueChanged.connect(self._on_escalation_alarm_settings_changed)
            sound.currentIndexChanged.connect(self._on_escalation_alarm_settings_changed)
            sound.currentIndexChanged.connect(self._update_escalation_alarm_custom_buttons)
            muted.toggled.connect(self._on_escalation_alarm_settings_changed)
        alarm_layout.setColumnStretch(3, 1)
        manual_settings_root.addWidget(self.escalation_alarm_group)
        self._update_escalation_alarm_custom_buttons()

        profit_cards = QHBoxLayout()
        profit_cards.setSpacing(10)
        self.investment_card = QLabel()
        self.investment_card.setObjectName("investmentCard")
        self.loot_card = QLabel()
        self.loot_card.setObjectName("lootCard")
        self.profit_card = QLabel()
        self.profit_card.setObjectName("profitCard")
        for card in (self.investment_card, self.loot_card, self.profit_card):
            card.setMinimumHeight(66)
            card.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            profit_cards.addWidget(card)
        layout.addLayout(profit_cards)

        self.my_escalations_table = QTableWidget(0, 11)
        self.my_escalations_table.setMinimumHeight(430)
        self.my_escalations_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.my_escalations_table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.my_escalations_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.my_escalations_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.my_escalations_table.customContextMenuRequested.connect(
            self.show_my_escalations_context_menu
        )
        self.my_escalations_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.my_escalations_table.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.my_escalations_table.cellDoubleClicked.connect(
            self.edit_active_escalation_timer
        )
        self.my_escalations_table.verticalHeader().setVisible(False)
        self.my_escalations_table.verticalHeader().setDefaultSectionSize(76)
        my_header = self.my_escalations_table.horizontalHeader()
        my_header.setMinimumHeight(46)
        for column in range(11):
            my_header.setSectionResizeMode(column, QHeaderView.ResizeMode.Interactive)
        my_header.setMinimumSectionSize(82)
        for column, width in enumerate((100, 165, 82, 95, 100, 115, 140, 100, 100, 90, 105)):
            self.my_escalations_table.setColumnWidth(column, width)
        layout.addWidget(self.my_escalations_table, 1)

        bulk_controls = QHBoxLayout()
        bulk_controls.addStretch()
        self.reset_fuel_investment_button = QPushButton()
        self.reset_fuel_investment_button.clicked.connect(
            self.reset_fuel_investments
        )
        self.remove_selected_escalations_button = QPushButton()
        self.remove_selected_escalations_button.setObjectName("dangerButton")
        self.remove_selected_escalations_button.clicked.connect(
            self.remove_selected_escalations
        )
        self.complete_all_escalations_button = QPushButton()
        self.complete_all_escalations_button.clicked.connect(self.complete_all_escalations)
        self.remove_all_escalations_button = QPushButton()
        self.remove_all_escalations_button.setObjectName("dangerButton")
        self.remove_all_escalations_button.clicked.connect(self.remove_all_escalations)
        bulk_controls.addWidget(self.reset_fuel_investment_button)
        bulk_controls.addWidget(self.remove_selected_escalations_button)
        bulk_controls.addWidget(self.complete_all_escalations_button)
        bulk_controls.addWidget(self.remove_all_escalations_button)
        layout.addLayout(bulk_controls)

        transfer_group = QGroupBox()
        transfer_layout = QGridLayout(transfer_group)
        transfer_layout.setContentsMargins(8, 8, 8, 8)
        transfer_layout.setHorizontalSpacing(6)
        transfer_layout.setVerticalSpacing(6)
        self.import_escalations_button = QPushButton()
        self.import_escalations_button.clicked.connect(self.import_escalations)
        self.export_escalations_button = QPushButton()
        self.export_escalations_button.clicked.connect(self.export_escalations)
        self.mail_sync_sender_label = QLabel()
        self.mail_sync_sender_combo = ClickOnlyComboBox()
        self.mail_sync_sender_combo.currentIndexChanged.connect(self.save_settings)
        self.mail_sync_target_label = QLabel()
        self.mail_sync_target_edit = QLineEdit()
        self.mail_sync_target_edit.editingFinished.connect(self.save_settings)
        self.mail_sync_info_button = QToolButton()
        self.mail_sync_info_button.setText("!")
        self.mail_sync_info_button.setObjectName("compactGearButton")
        self.mail_sync_info_button.setAutoRaise(True)
        self.mail_sync_info_button.clicked.connect(self.show_mail_sync_explanation)
        self.mail_sync_send_button = QPushButton()
        self.mail_sync_send_button.setObjectName("primaryButton")
        self.mail_sync_send_button.clicked.connect(self.send_escalations_to_eve_mail)
        self.mail_sync_load_button = QPushButton()
        self.mail_sync_load_button.clicked.connect(self.load_escalations_from_eve_mail)
        self.mail_sync_status_label = QLabel()
        self.mail_sync_status_label.setWordWrap(True)
        transfer_layout.addWidget(self.import_escalations_button, 0, 0)
        transfer_layout.addWidget(self.export_escalations_button, 0, 1)
        transfer_layout.addWidget(self.mail_sync_sender_label, 1, 0)
        transfer_layout.addWidget(self.mail_sync_sender_combo, 1, 1)
        transfer_layout.addWidget(self.mail_sync_target_label, 1, 2)
        transfer_layout.addWidget(self.mail_sync_target_edit, 1, 3)
        transfer_layout.addWidget(self.mail_sync_info_button, 1, 4)
        transfer_layout.addWidget(self.mail_sync_status_label, 2, 0, 1, 5)
        transfer_layout.setColumnStretch(1, 1)
        transfer_layout.setColumnStretch(3, 1)
        self.mail_sync_group = transfer_group
        manual_settings_root.addWidget(self.mail_sync_group)
        manual_settings_root.addStretch(1)
        # Keep the two daily EVE Mail actions beside manual addition while all
        # sender/recipient/import/export options stay behind the existing gear.
        manual_layout.insertWidget(manual_layout.count() - 1, self.mail_sync_send_button)
        manual_layout.insertWidget(manual_layout.count() - 1, self.mail_sync_load_button)
        self.manual_escalation_locations_edit.setMinimumWidth(120)
        return self._make_scrollable(records_page)

    def show_manual_escalation_settings(self) -> None:
        self.manual_escalation_settings_dialog.show()
        self.manual_escalation_settings_dialog.raise_()
        self.manual_escalation_settings_dialog.activateWindow()

    def show_mail_sync_explanation(self) -> None:
        QMessageBox.information(
            self,
            self.tr("mail_sync_group"),
            self.tr("mail_sync_self_explanation"),
        )

    def _build_navigation_page(self) -> QWidget:
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(5)

        # ESI management is shared by the entire application and expands from
        # the compact button at the top of the main window.
        self.esi_group = QGroupBox()
        esi_layout = QGridLayout(self.esi_group)
        self.esi_login_explanation = QLabel()
        self.esi_login_explanation.setWordWrap(True)
        self.esi_add_character_button = QPushButton()
        self.esi_add_character_button.setObjectName("primaryButton")
        self.esi_add_character_button.clicked.connect(self.add_esi_character)
        self.esi_remove_character_button = QPushButton()
        self.esi_remove_character_button.clicked.connect(self.remove_esi_character)
        self.esi_reconnect_button = QPushButton()
        self.esi_reconnect_button.clicked.connect(self.reconnect_selected_esi_character)
        self.esi_connection_status_label = QLabel()
        self.esi_connection_status_label.setWordWrap(True)
        self.esi_characters_label = QLabel()
        self.esi_manage_character_combo = ClickOnlyComboBox()
        self.esi_manage_character_combo.currentIndexChanged.connect(
            self._update_esi_connection_status
        )
        self.esi_characters_summary = QLabel()
        self.esi_characters_summary.setWordWrap(True)
        esi_layout.addWidget(self.esi_login_explanation, 0, 0, 1, 4)
        esi_layout.addWidget(self.esi_characters_label, 1, 0)
        esi_layout.addWidget(self.esi_manage_character_combo, 1, 1, 1, 3)
        esi_layout.addWidget(self.esi_connection_status_label, 2, 0, 1, 4)
        esi_layout.addWidget(self.esi_characters_summary, 3, 0, 1, 4)
        character_buttons = QHBoxLayout()
        character_buttons.addWidget(self.esi_add_character_button)
        character_buttons.addWidget(self.esi_reconnect_button)
        character_buttons.addWidget(self.esi_remove_character_button)
        character_buttons.addStretch()
        esi_layout.addLayout(character_buttons, 4, 0, 1, 4)
        esi_layout.setColumnStretch(1, 1)
        self.esi_top_layout.addWidget(self.esi_group)

        # -------------------------- A -> B route --------------------------
        self.navigation_group = QGroupBox()
        route_layout = QGridLayout(self.navigation_group)
        route_layout.setContentsMargins(8, 10, 8, 8)
        route_layout.setHorizontalSpacing(5)
        route_layout.setVerticalSpacing(5)

        self.navigation_target_label = QLabel()
        self.navigation_target_combo = ClickOnlyComboBox()
        self.navigation_target_combo.currentIndexChanged.connect(self.show_cached_navigation)
        self.navigation_target_label.hide()
        self.navigation_target_combo.hide()

        self.navigation_origin_label = QLabel()
        # A standard combo avoids the tiny detached-looking popup produced by
        # the previous custom source selector on some Windows styles.
        self.navigation_origin_combo = ClickOnlyComboBox()
        self.navigation_origin_combo.setMaxVisibleItems(8)
        self.navigation_origin_combo.setMinimumWidth(168)
        self.navigation_origin_combo.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.navigation_origin_combo.currentIndexChanged.connect(self.on_navigation_origin_changed)
        # This compatibility label must stay parented and hidden. In the
        # previous build it had no layout parent, so showing it created a tiny
        # independent Windows window titled "Origem manual".
        self.navigation_manual_label = QLabel(self.navigation_group)
        self.navigation_manual_label.hide()
        self.navigation_manual_edit = QLineEdit()
        self.navigation_manual_edit.editingFinished.connect(self.save_settings)
        self._install_system_completer(self.navigation_manual_edit)

        self.navigation_temporary_label = QLabel()
        self.navigation_temporary_destination_edit = QLineEdit()
        self.navigation_temporary_destination_edit.editingFinished.connect(self.save_settings)
        self._install_system_completer(self.navigation_temporary_destination_edit)
        self.navigation_destination_escalation_button = QToolButton()
        self.navigation_destination_escalation_button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextOnly
        )
        self.navigation_destination_escalation_button.clicked.connect(
            self.show_destination_escalation_menu
        )

        self.navigation_jump_profile_label = QLabel()
        self.navigation_jump_profile_combo = ClickOnlyComboBox()
        self.navigation_jump_profile_combo.addItem("", "gates")
        for profile in JUMP_PROFILES.values():
            self.navigation_jump_profile_combo.addItem(profile.label, profile.key)
        self.navigation_jump_profile_combo.currentIndexChanged.connect(self.on_jump_profile_changed)
        self.navigation_jump_settings_button = QToolButton()
        self.navigation_jump_settings_button.setText("⚙")
        self.navigation_jump_settings_button.setObjectName("compactGearButton")
        self.navigation_jump_settings_button.setAutoRaise(True)
        self.navigation_jump_settings_button.clicked.connect(self.show_route_jump_settings)
        self.fuel_ship_label = QLabel()
        self.fuel_ship_combo = ClickOnlyComboBox()

        self.route_ansiblex_use_checkbox = QCheckBox()
        self.route_ansiblex_use_checkbox.toggled.connect(self.on_route_hybrid_settings_changed)
        self.route_wormhole_use_checkbox = QCheckBox()
        self.route_wormhole_use_checkbox.toggled.connect(self.on_route_hybrid_settings_changed)
        self.route_pathfinder_use_checkbox = QCheckBox()
        self.route_pathfinder_use_checkbox.toggled.connect(self.on_route_hybrid_settings_changed)
        self.route_max_gates_label = QLabel()
        self.route_max_gates_combo = ClickOnlyComboBox()
        for count in range(0, 11):
            self.route_max_gates_combo.addItem(str(count), count)
        self.route_max_gates_combo.currentIndexChanged.connect(self.on_route_hybrid_settings_changed)
        self.route_pharolux_distance_label = QLabel()
        self.route_pharolux_distance_combo = ClickOnlyComboBox()
        for count in range(0, 21):
            self.route_pharolux_distance_combo.addItem(str(count), count)
        self.route_pharolux_distance_combo.currentIndexChanged.connect(
            self.on_route_hybrid_settings_changed
        )

        self.navigation_destination_character_label = QLabel()
        self.navigation_destination_character_combo = ClickOnlyComboBox()
        self.navigation_destination_character_combo.currentIndexChanged.connect(self.save_settings)
        self.navigation_destination_character_combo.currentIndexChanged.connect(
            lambda _index: self.map_tool.sync_dynamic_state(force=True)
        )
        self.navigation_clear_route_checkbox = QCheckBox()
        self.route_persist_checkbox = QCheckBox()
        self.route_persist_checkbox.setChecked(bool(self.config.get("route_persist_on_close", False)))
        self.route_persist_checkbox.toggled.connect(self.on_route_persistence_toggled)

        self.navigation_calculate_button = QPushButton()
        self.navigation_calculate_button.clicked.connect(self.calculate_temporary_navigation)
        self.navigation_clear_current_button = QPushButton()
        self.navigation_clear_current_button.setObjectName("dangerButton")
        self.navigation_clear_current_button.clicked.connect(self.clear_current_navigation_route)
        self.navigation_set_destination_button = QPushButton()
        self.navigation_set_destination_button.setObjectName("primaryButton")
        self.navigation_set_destination_button.clicked.connect(self.send_combined_ab_routes)
        self.navigation_send_cyno_route_button = QPushButton()
        self.navigation_send_cyno_route_button.clicked.connect(self.send_cyno_route)

        self.navigation_result_label = QLabel()
        self.navigation_result_label.setWordWrap(True)
        self.navigation_result_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self.navigation_black_ops_route_label = QLabel()
        self.navigation_route_text = QTextEdit()
        self.navigation_route_text.setReadOnly(True)
        self.navigation_route_text.setMaximumHeight(170)
        self.navigation_route_text.setMinimumHeight(48)
        self.navigation_cyno_route_label = QLabel()
        self.navigation_cyno_route_text = QTextEdit()
        self.navigation_cyno_route_text.setReadOnly(True)
        self.navigation_cyno_route_text.setMaximumHeight(170)
        self.navigation_cyno_route_text.setMinimumHeight(48)

        self.navigation_temporary_fuel_label = QLabel()
        self.navigation_temporary_fuel_label.setWordWrap(True)
        self.navigation_temporary_fuel_label.hide()
        self.navigation_temporary_add_fuel_button = QPushButton()
        self.navigation_temporary_add_fuel_button.setObjectName("primaryButton")
        self.navigation_temporary_add_fuel_button.clicked.connect(
            self.add_temporary_fuel_to_expenses
        )
        self.navigation_temporary_add_fuel_button.hide()
        self.navigation_calculate_temporary_button = QPushButton()
        self.navigation_calculate_temporary_button.clicked.connect(self.calculate_temporary_navigation)
        self.navigation_calculate_temporary_button.hide()
        self.navigation_clear_temporary_button = QPushButton()
        self.navigation_clear_temporary_button.clicked.connect(self.clear_temporary_route)
        self.navigation_clear_temporary_button.hide()

        route_layout.addWidget(self.navigation_origin_label, 0, 0)
        origin_row = QHBoxLayout()
        origin_row.setSpacing(4)
        origin_row.addWidget(self.navigation_origin_combo, 3)
        origin_row.addWidget(self.navigation_manual_edit, 2)
        route_layout.addLayout(origin_row, 0, 1)
        self.navigation_manual_label.hide()

        route_layout.addWidget(self.navigation_temporary_label, 1, 0)
        destination_row = QHBoxLayout()
        destination_row.setSpacing(4)
        destination_row.addWidget(self.navigation_temporary_destination_edit, 1)
        destination_row.addWidget(self.navigation_destination_escalation_button)
        route_layout.addLayout(destination_row, 1, 1)

        route_layout.addWidget(self.navigation_jump_profile_label, 2, 0)
        route_mode_row = QHBoxLayout()
        route_mode_row.setSpacing(4)
        route_mode_row.addWidget(self.navigation_jump_profile_combo, 1)
        route_mode_row.addWidget(self.navigation_jump_settings_button)
        route_layout.addLayout(route_mode_row, 2, 1)
        # Long routing options use one row each so translations do not get
        # clipped in the narrow map sidebar. Every option also exposes its full
        # explanation through hover text.
        route_ansiblex_row = QHBoxLayout()
        route_ansiblex_row.setSpacing(4)
        route_ansiblex_row.addWidget(self.route_ansiblex_use_checkbox)
        route_ansiblex_row.addStretch()
        route_layout.addLayout(route_ansiblex_row, 3, 0, 1, 2)
        route_thera_row = QHBoxLayout()
        route_thera_row.setSpacing(4)
        route_thera_row.addWidget(self.route_wormhole_use_checkbox)
        route_thera_row.addStretch()
        route_layout.addLayout(route_thera_row, 4, 0, 1, 2)
        route_pathfinder_row = QHBoxLayout()
        route_pathfinder_row.setSpacing(4)
        route_pathfinder_row.addWidget(self.route_pathfinder_use_checkbox)
        route_pathfinder_row.addStretch()
        route_layout.addLayout(route_pathfinder_row, 5, 0, 1, 2)

        self.navigation_cyno_row_label = self.navigation_destination_character_label
        route_layout.addWidget(self.navigation_clear_route_checkbox, 6, 0, 1, 2)
        action_row = QGridLayout()
        action_row.setContentsMargins(0, 0, 0, 0)
        action_row.setHorizontalSpacing(4)
        action_row.setVerticalSpacing(4)
        action_row.addWidget(self.navigation_calculate_button, 0, 0, 1, 2)
        action_row.addWidget(self.navigation_set_destination_button, 1, 0, 1, 2)
        action_row.addWidget(self.navigation_send_cyno_route_button, 1, 1)
        self.navigation_send_cyno_route_button.hide()
        clear_row = QHBoxLayout()
        clear_row.setContentsMargins(0, 0, 0, 0)
        clear_row.setSpacing(5)
        clear_row.addWidget(self.navigation_clear_current_button, 1)
        clear_row.addWidget(self.route_persist_checkbox, 0)
        action_row.addLayout(clear_row, 2, 0, 1, 2)
        action_row.setColumnStretch(0, 1)
        action_row.setColumnStretch(1, 1)
        route_layout.addLayout(action_row, 7, 0, 1, 2)
        route_layout.setColumnStretch(0, 0)
        route_layout.setColumnStretch(1, 1)
        route_layout.addWidget(self.navigation_result_label, 8, 0, 1, 2)
        route_layout.addWidget(self.navigation_black_ops_route_label, 9, 0, 1, 2)
        route_layout.addWidget(self.navigation_route_text, 10, 0, 1, 2)
        route_layout.addWidget(self.navigation_cyno_route_label, 11, 0, 1, 2)
        route_layout.addWidget(self.navigation_cyno_route_text, 12, 0, 1, 2)
        temporary_fuel_row = QVBoxLayout()
        temporary_fuel_row.setSpacing(14)
        temporary_fuel_row.addWidget(self.navigation_temporary_fuel_label)
        temporary_fuel_row.addWidget(
            self.navigation_temporary_add_fuel_button,
            0,
            Qt.AlignmentFlag.AlignLeft,
        )
        route_layout.addLayout(temporary_fuel_row, 13, 0, 1, 2)
        route_layout.setColumnStretch(1, 1)
        layout.addWidget(self.navigation_group)

        # ---------------------- Escalation route plan ---------------------
        self.escalation_route_group = QGroupBox()
        escalation_layout = QGridLayout(self.escalation_route_group)
        escalation_layout.setContentsMargins(8, 10, 8, 8)
        self.navigation_final_escalation_label = QLabel()
        self.navigation_final_escalation_combo = ClickOnlyComboBox()
        self.navigation_final_escalation_combo.addItem("", "")
        escalation_layout.addWidget(self.navigation_final_escalation_label, 0, 0)
        escalation_layout.addWidget(self.navigation_final_escalation_combo, 0, 1)
        self.escalation_jump_profile_label = QLabel()
        self.escalation_jump_profile_combo = ClickOnlyComboBox()
        self.escalation_jump_profile_combo.addItem("", "gates")
        for profile in JUMP_PROFILES.values():
            self.escalation_jump_profile_combo.addItem(profile.label, profile.key)
        self.escalation_jump_profile_combo.currentIndexChanged.connect(self.on_escalation_profile_changed)
        self.escalation_jump_settings_button = QToolButton()
        self.escalation_jump_settings_button.setText("⚙")
        self.escalation_jump_settings_button.setObjectName("compactGearButton")
        self.escalation_jump_settings_button.setAutoRaise(True)
        self.escalation_jump_settings_button.clicked.connect(self.show_escalation_jump_settings)
        escalation_layout.addWidget(self.escalation_jump_profile_label, 1, 0)
        escalation_mode_row = QHBoxLayout()
        escalation_mode_row.addWidget(self.escalation_jump_profile_combo, 1)
        escalation_mode_row.addWidget(self.escalation_jump_settings_button)
        escalation_layout.addLayout(escalation_mode_row, 1, 1)

        self.ansiblex_use_checkbox = QCheckBox()
        self.ansiblex_use_checkbox.toggled.connect(self.on_ansiblex_settings_changed)
        self.ansiblex_max_gates_label = QLabel()
        self.ansiblex_max_gates_combo = ClickOnlyComboBox()
        for count in range(0, 11):
            self.ansiblex_max_gates_combo.addItem(str(count), count)
        self.ansiblex_max_gates_combo.currentIndexChanged.connect(self.on_ansiblex_settings_changed)
        hybrid_row = QHBoxLayout()
        hybrid_row.addWidget(self.ansiblex_use_checkbox)
        hybrid_row.addWidget(self.ansiblex_max_gates_label)
        hybrid_row.addWidget(self.ansiblex_max_gates_combo)
        hybrid_row.addStretch()
        escalation_layout.addLayout(hybrid_row, 2, 0, 1, 2)
        self.navigation_hybrid_hint_label = QLabel()
        self.navigation_hybrid_hint_label.setWordWrap(True)
        escalation_layout.addWidget(self.navigation_hybrid_hint_label, 3, 0, 1, 2)

        route_display_options = QHBoxLayout()
        self.prioritize_expiring_escalations_checkbox = QCheckBox()
        self.prioritize_expiring_escalations_checkbox.setChecked(
            bool(self.config.get("prioritize_expiring_escalations", False))
        )
        self.prioritize_expiring_escalations_checkbox.toggled.connect(
            self._on_escalation_route_display_options_changed
        )
        self.show_full_escalation_route_checkbox = QCheckBox()
        self.show_full_escalation_route_checkbox.setChecked(
            bool(self.config.get("show_full_escalation_route", False))
        )
        self.show_full_escalation_route_checkbox.toggled.connect(
            self._on_escalation_route_display_options_changed
        )
        self.show_full_escalation_route_help = QToolButton()
        self.show_full_escalation_route_help.setText("?")
        self.show_full_escalation_route_help.setObjectName("compactGearButton")
        self.show_full_escalation_route_help.setAutoRaise(True)
        self.show_full_escalation_route_help.clicked.connect(self.show_escalation_route_help)
        route_display_options.addWidget(self.prioritize_expiring_escalations_checkbox)
        route_display_options.addWidget(self.show_full_escalation_route_checkbox)
        route_display_options.addWidget(self.show_full_escalation_route_help)
        route_display_options.addStretch()
        escalation_layout.addLayout(route_display_options, 4, 0, 1, 2)

        self.navigation_recommend_button = QPushButton()
        self.navigation_recommend_button.clicked.connect(self.calculate_recommended_route)
        self.navigation_send_route_button = QPushButton()
        self.navigation_send_route_button.setObjectName("primaryButton")
        self.navigation_send_route_button.clicked.connect(self.send_combined_recommended_routes)
        self.navigation_send_route_button.setEnabled(False)
        self.navigation_send_cyno_plan_button = QPushButton()
        self.navigation_send_cyno_plan_button.clicked.connect(self.send_recommended_cyno_waypoints)
        self.navigation_send_cyno_plan_button.setEnabled(False)
        self.navigation_clear_recommended_button = QPushButton()
        self.navigation_clear_recommended_button.setObjectName("dangerButton")
        self.navigation_clear_recommended_button.clicked.connect(self.clear_recommended_route)
        multi_actions = QGridLayout()
        multi_actions.setContentsMargins(0, 0, 0, 0)
        multi_actions.setHorizontalSpacing(4)
        multi_actions.setVerticalSpacing(4)
        # Keep the primary optimiser action on its own row so it can never be
        # squeezed out of the narrow route sidebar by the two result actions.
        multi_actions.addWidget(self.navigation_recommend_button, 0, 0, 1, 2)
        multi_actions.addWidget(self.navigation_send_route_button, 1, 0, 1, 2)
        multi_actions.addWidget(self.navigation_send_cyno_plan_button, 1, 1)
        self.navigation_send_cyno_plan_button.hide()
        multi_actions.addWidget(self.navigation_clear_recommended_button, 2, 0, 1, 2)
        multi_actions.setColumnStretch(0, 1)
        multi_actions.setColumnStretch(1, 1)
        escalation_layout.addLayout(multi_actions, 5, 0, 1, 2)

        self.navigation_multi_summary_label = QLabel()
        self.navigation_multi_summary_label.setWordWrap(True)
        self.navigation_multi_black_ops_label = QLabel()
        self.navigation_multi_route_text = QTextEdit()
        self.navigation_multi_route_text.setReadOnly(True)
        self.navigation_multi_route_text.setMaximumHeight(210)
        self.navigation_multi_route_text.setMinimumHeight(48)
        self.navigation_multi_cyno_label = QLabel()
        self.navigation_multi_cyno_route_text = QTextEdit()
        self.navigation_multi_cyno_route_text.setReadOnly(True)
        self.navigation_multi_cyno_route_text.setMaximumHeight(210)
        self.navigation_multi_cyno_route_text.setMinimumHeight(48)
        escalation_layout.addWidget(self.navigation_multi_summary_label, 6, 0, 1, 2)
        escalation_layout.addWidget(self.navigation_multi_black_ops_label, 7, 0, 1, 2)
        escalation_layout.addWidget(self.navigation_multi_route_text, 8, 0, 1, 2)
        escalation_layout.addWidget(self.navigation_multi_cyno_label, 9, 0, 1, 2)
        escalation_layout.addWidget(self.navigation_multi_cyno_route_text, 10, 0, 1, 2)
        escalation_layout.setColumnStretch(1, 1)
        layout.addWidget(self.escalation_route_group)

        self.navigation_status_label = CompactStatusLabel(10)
        self.navigation_status_label.setWordWrap(False)
        layout.addWidget(self.navigation_status_label)

        self.navigation_clear_all_button = QPushButton()
        self.navigation_clear_all_button.setObjectName("dangerButton")
        self.navigation_clear_all_button.clicked.connect(self.clear_map_routes)
        layout.addWidget(self.navigation_clear_all_button)

        # Compact map controls stay closed by default and no longer steal map
        # height.  Calibration is included here with its actual spin controls.
        if hasattr(self, "map_tool"):
            self.map_compact_controls = self.map_tool.take_compact_controls()
            layout.addWidget(self.map_compact_controls)

        # Favorites and manual Ansiblex management remain independent groups.
        self.navigation_favorites_group = QGroupBox()
        favorites_layout = QGridLayout(self.navigation_favorites_group)
        self.navigation_favorite_edit = QLineEdit()
        self._install_system_completer(self.navigation_favorite_edit)
        self.navigation_favorite_add_button = QPushButton()
        self.navigation_favorite_add_button.clicked.connect(self.add_navigation_favorite)
        self.navigation_favorite_remove_button = QPushButton()
        self.navigation_favorite_remove_button.clicked.connect(self.remove_navigation_favorite)
        self.navigation_favorite_origin_button = QPushButton()
        self.navigation_favorite_origin_button.clicked.connect(self.use_favorite_as_origin)
        self.navigation_favorite_destination_button = QPushButton()
        self.navigation_favorite_destination_button.clicked.connect(self.use_favorite_as_destination)
        self.navigation_favorites_list = QListWidget()
        self.navigation_favorites_list.setMaximumHeight(110)
        self.navigation_favorite_edit.returnPressed.connect(self.add_navigation_favorite)
        favorites_layout.addWidget(self.navigation_favorite_edit, 0, 0, 1, 3)
        favorites_layout.addWidget(self.navigation_favorite_add_button, 0, 3)
        favorites_layout.addWidget(self.navigation_favorites_list, 1, 0, 1, 4)
        favorite_actions = QHBoxLayout()
        favorite_actions.addWidget(self.navigation_favorite_origin_button)
        favorite_actions.addWidget(self.navigation_favorite_destination_button)
        favorite_actions.addWidget(self.navigation_favorite_remove_button)
        favorite_actions.addStretch()
        favorites_layout.addLayout(favorite_actions, 2, 0, 1, 4)
        favorites_layout.setColumnStretch(0, 1)
        self.navigation_favorites_toggle_button = QToolButton()
        self.navigation_favorites_toggle_button.setCheckable(True)
        self.navigation_favorites_toggle_button.setArrowType(Qt.ArrowType.RightArrow)
        self.navigation_favorites_toggle_button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        self.navigation_favorites_toggle_button.toggled.connect(
            lambda checked: self._set_collapsible_group(
                self.navigation_favorites_toggle_button,
                self.navigation_favorites_group,
                checked,
            )
        )
        layout.addWidget(self.navigation_favorites_toggle_button)
        self.navigation_favorites_group.setVisible(False)
        self.navigation_favorites_toggle_button.setVisible(False)
        layout.addWidget(self.navigation_favorites_group)

        self.ansiblex_group = QGroupBox()
        ansiblex_layout = QGridLayout(self.ansiblex_group)
        self.ansiblex_list = QListWidget()
        self.ansiblex_list.setMaximumHeight(145)
        self.ansiblex_list.itemDoubleClicked.connect(lambda _item: self.toggle_selected_ansiblex())
        self.ansiblex_import_button = QPushButton()
        self.ansiblex_import_button.clicked.connect(self.import_ansiblex_text)
        self.ansiblex_discover_button = QPushButton()
        self.ansiblex_discover_button.clicked.connect(self.discover_ansiblex_esi)
        self.ansiblex_toggle_button = QPushButton()
        self.ansiblex_toggle_button.clicked.connect(self.toggle_selected_ansiblex)
        self.ansiblex_remove_button = QPushButton()
        self.ansiblex_remove_button.setObjectName("dangerButton")
        self.ansiblex_remove_button.clicked.connect(self.remove_selected_ansiblex)
        ansiblex_layout.addWidget(self.ansiblex_list, 0, 0, 1, 4)
        ansiblex_actions = QHBoxLayout()
        ansiblex_actions.addWidget(self.ansiblex_import_button)
        ansiblex_actions.addWidget(self.ansiblex_discover_button)
        ansiblex_actions.addWidget(self.ansiblex_toggle_button)
        ansiblex_actions.addWidget(self.ansiblex_remove_button)
        ansiblex_layout.addLayout(ansiblex_actions, 1, 0, 1, 4)
        self.ansiblex_panel_toggle_button = QToolButton()
        self.ansiblex_panel_toggle_button.setCheckable(True)
        self.ansiblex_panel_toggle_button.setArrowType(Qt.ArrowType.RightArrow)
        self.ansiblex_panel_toggle_button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        self.ansiblex_panel_toggle_button.toggled.connect(
            lambda checked: self._set_collapsible_group(
                self.ansiblex_panel_toggle_button, self.ansiblex_group, checked
            )
        )
        layout.addWidget(self.ansiblex_panel_toggle_button)
        self.ansiblex_group.setVisible(False)
        layout.addWidget(self.ansiblex_group)

        # ------------------- Vehicle / Jump Planner ----------------------
        self.fuel_group = QGroupBox()
        fuel_layout = QGridLayout(self.fuel_group)
        self.navigation_jdc_label = QLabel()
        self.navigation_jdc_combo = ClickOnlyComboBox()
        for level in range(1, 6):
            self.navigation_jdc_combo.addItem(str(level), level)
        self.fuel_jfc_label = QLabel()
        self.fuel_jfc_combo = ClickOnlyComboBox()
        for level in range(0, 6):
            self.fuel_jfc_combo.addItem(str(level), level)
        self.fuel_jump_freighters_label = QLabel()
        self.fuel_jump_freighters_combo = ClickOnlyComboBox()
        for level in range(0, 6):
            self.fuel_jump_freighters_combo.addItem(str(level), level)
        self.fuel_conduit_checkbox = QCheckBox()
        self.fuel_price_label = QLabel()
        self.fuel_price_edit = QLineEdit()
        self.fuel_price_edit.setMaximumWidth(150)
        self.fuel_price_edit.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.fuel_consumption_label = QLabel()
        self.fuel_consumption_edit = QLineEdit()
        self.fuel_consumption_edit.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.fuel_consumption_edit.setReadOnly(True)
        self.fuel_reset_consumption_button = QPushButton()
        self.fuel_reset_consumption_button.clicked.connect(
            lambda: self.reset_fuel_consumption_override("route")
        )
        self.fuel_note_label = QLabel()
        self.fuel_note_label.setWordWrap(True)
        self.fuel_result_label = QLabel()
        self.fuel_result_label.setWordWrap(True)
        self.fuel_result_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        fuel_layout.addWidget(self.navigation_jdc_label, 0, 0)
        fuel_layout.addWidget(self.navigation_jdc_combo, 0, 1)
        fuel_layout.addWidget(self.fuel_jfc_label, 0, 2)
        fuel_layout.addWidget(self.fuel_jfc_combo, 0, 3)
        fuel_layout.addWidget(self.fuel_jump_freighters_label, 1, 0)
        fuel_layout.addWidget(self.fuel_jump_freighters_combo, 1, 1)
        fuel_layout.addWidget(self.fuel_price_label, 2, 0)
        fuel_layout.addWidget(self.fuel_price_edit, 2, 1)
        fuel_layout.addWidget(self.fuel_consumption_label, 2, 2)
        fuel_layout.addWidget(self.fuel_consumption_edit, 2, 3)
        fuel_layout.addWidget(self.fuel_reset_consumption_button, 2, 4)
        fuel_layout.addWidget(self.fuel_conduit_checkbox, 3, 0, 1, 5)
        fuel_layout.addWidget(self.fuel_note_label, 4, 0, 1, 5)
        fuel_layout.addWidget(self.fuel_result_label, 5, 0, 1, 5)

        self.fuel_pending_label = QLabel()
        self.fuel_pending_label.setWordWrap(True)
        self.fuel_pending_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self.fuel_queue_current_button = QPushButton()
        self.fuel_queue_current_button.clicked.connect(self.queue_current_fuel_estimate)
        self.fuel_queue_current_button.setEnabled(False)
        self.fuel_commit_pending_button = QPushButton()
        self.fuel_commit_pending_button.setObjectName("primaryButton")
        self.fuel_commit_pending_button.clicked.connect(self.commit_pending_fuel_expenses)
        self.fuel_clear_pending_button = QPushButton()
        self.fuel_clear_pending_button.setObjectName("dangerButton")
        self.fuel_clear_pending_button.clicked.connect(self.clear_pending_fuel_expenses)
        fuel_layout.addWidget(self.fuel_pending_label, 6, 0, 1, 4)
        # Pending-expense action buttons duplicated the summary and the route
        # result workflow. Keep the objects for backwards-compatible code but
        # remove them from the visible dialog.
        self.fuel_queue_current_button.hide()
        self.fuel_commit_pending_button.hide()
        self.fuel_clear_pending_button.hide()
        fuel_layout.setColumnStretch(1, 1)
        fuel_layout.setColumnStretch(3, 1)

        self.fuel_toggle_button = QToolButton()
        self.fuel_toggle_button.setCheckable(True)
        self.fuel_toggle_button.setArrowType(Qt.ArrowType.RightArrow)
        self.fuel_toggle_button.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        self.fuel_toggle_button.toggled.connect(
            lambda checked: self._set_collapsible_group(
                self.fuel_toggle_button, self.fuel_group, checked
            )
        )
        self.fuel_toggle_button.hide()
        self.fuel_group.setVisible(True)

        self.fuel_ship_combo.currentIndexChanged.connect(self.on_fuel_settings_changed)
        self.navigation_jdc_combo.currentIndexChanged.connect(self.on_navigation_jdc_changed)
        self.fuel_jfc_combo.currentIndexChanged.connect(self.on_fuel_settings_changed)
        self.fuel_jump_freighters_combo.currentIndexChanged.connect(self.on_fuel_settings_changed)
        self.fuel_conduit_checkbox.toggled.connect(self.on_fuel_settings_changed)
        self.fuel_price_edit.editingFinished.connect(self.on_fuel_price_changed)
        self.fuel_consumption_edit.editingFinished.connect(self.on_fuel_settings_changed)
        self._build_navigation_settings_dialogs()
        self._configure_navigation_panel_responsiveness(content)

        layout.addStretch()
        self.refresh_escalation_route_controls()
        navigation_scroll = self._make_scrollable(content)
        # Route controls must reflow/shrink vertically. A horizontal scrollbar
        # hides the real layout problem and makes the compact side panel hard to
        # use, so this page is deliberately vertical-only.
        navigation_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        return navigation_scroll

    def _configure_navigation_panel_responsiveness(self, content: QWidget) -> None:
        """Make route controls obey the available sidebar width.

        The side panel may be reduced to a few hundred pixels by the map
        splitter. Child size hints must therefore yield to the viewport instead
        of increasing the main-window minimum width or producing horizontal
        scrolling. Advanced jump fields live in separate resizable dialogs.
        """

        content.setMinimumWidth(0)
        content.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        groups = (
            self.navigation_group,
            self.escalation_route_group,
            self.navigation_favorites_group,
            self.ansiblex_group,
            self.map_compact_controls,
        )
        for group in groups:
            group.setMinimumWidth(0)
            group.setMaximumWidth(16777215)
            group.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        for label in (
            self.navigation_origin_label,
            self.navigation_temporary_label,
            self.navigation_jump_profile_label,
            self.navigation_final_escalation_label,
            self.escalation_jump_profile_label,
            self.navigation_hybrid_hint_label,
            self.navigation_result_label,
            self.navigation_multi_summary_label,
            self.navigation_status_label,
        ):
            label.setMinimumWidth(0)
            label.setWordWrap(True)
            label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        for control in (
            self.navigation_origin_combo,
            self.navigation_manual_edit,
            self.navigation_temporary_destination_edit,
            self.navigation_jump_profile_combo,
            self.navigation_final_escalation_combo,
            self.escalation_jump_profile_combo,
            self.navigation_route_text,
            self.navigation_multi_route_text,
        ):
            control.setMinimumWidth(0)
            control.setMaximumWidth(16777215)
            control.setSizePolicy(QSizePolicy.Policy.Ignored, control.sizePolicy().verticalPolicy())
        for button in (
            self.navigation_destination_escalation_button,
            self.navigation_calculate_button,
            self.navigation_set_destination_button,
            self.navigation_clear_current_button,
            self.navigation_recommend_button,
            self.navigation_send_route_button,
            self.navigation_clear_recommended_button,
            self.navigation_clear_all_button,
        ):
            button.setMinimumWidth(0)
            button.setMinimumHeight(38)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

    def _system_names_for_completion(self) -> list[str]:
        names = set(self.universe.system_to_region)
        if hasattr(self, "map_tool"):
            names.update(str(name).upper() for name in self.map_tool.data.systems)
        return sorted(names, key=str.casefold)

    def _install_system_completer(self, edit: QLineEdit) -> None:
        completer = QCompleter(self._system_names_for_completion(), edit)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setFilterMode(Qt.MatchFlag.MatchStartsWith)
        completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        completer.setMaxVisibleItems(5)
        edit.setClearButtonEnabled(True)
        edit.setCompleter(completer)
        edit.textEdited.connect(lambda _text, item=edit: self._prime_system_completion(item))
        edit.returnPressed.connect(lambda item=edit: self._accept_first_system_completion(item))

    @staticmethod
    def _prime_system_completion(edit: QLineEdit) -> None:
        completer = edit.completer()
        if completer is None:
            return
        prefix = edit.text().strip()
        if not prefix:
            completer.popup().hide()
            return
        completer.setCompletionPrefix(prefix)
        # Showing the popup must never select or copy a completion into the
        # editor. Enter is handled separately and explicitly accepts the first
        # prefix match. This keeps a single typed letter editable.
        completer.complete()

    def _accept_first_system_completion(self, edit: QLineEdit) -> None:
        value = edit.text().strip().upper()
        if not value or value in self.universe.system_to_region:
            edit.setText(value)
            return
        matches = [
            name for name in self._system_names_for_completion()
            if name.startswith(value)
        ]
        if matches:
            edit.setText(matches[0])

    def show_destination_escalation_menu(self) -> None:
        menu = QMenu(self.navigation_destination_escalation_button)
        entries = self._active_route_entries()
        if not entries:
            empty = menu.addAction(self.tr("navigation_no_active_escalations"))
            empty.setEnabled(False)
        for entry in entries:
            system = str(entry.get("system", "") or "").upper()
            kind = str(entry.get("escalation_type", entry.get("faction", "")) or "")
            action = menu.addAction(f"{system} · {kind}".strip(" ·"))
            action.triggered.connect(
                lambda _checked=False, value=system: self._set_quick_route_destination(value)
            )
        menu.exec(
            self.navigation_destination_escalation_button.mapToGlobal(
                self.navigation_destination_escalation_button.rect().bottomLeft()
            )
        )

    def _set_quick_route_destination(self, system: str) -> None:
        self.navigation_temporary_destination_edit.setText(str(system).upper())
        self.save_settings()


    def _jump_ship_catalog(self) -> dict[str, JumpShip]:
        return jump_ship_catalog(getattr(self.universe, "jump_ships", {}))

    def _ships_for_profile(self, profile_key: str) -> list[JumpShip]:
        return ships_for_profile(profile_key, getattr(self.universe, "jump_ships", {}))

    def _populate_jump_ship_combo(
        self,
        combo: QComboBox,
        profile_key: str,
        selected_name: str = "",
    ) -> None:
        previous = str(selected_name or combo.currentData() or "")
        ships = self._ships_for_profile(profile_key)
        combo.blockSignals(True)
        combo.clear()
        for ship in ships:
            suffix = "" if ship.consumption_per_ly > 0 else " · configure fuel"
            combo.addItem(f"{ship.name}{suffix}", ship.name)
        if combo.count() == 0:
            profile = JUMP_PROFILES.get(profile_key)
            combo.addItem(profile.label if profile else profile_key, "")
        index = combo.findData(previous)
        combo.setCurrentIndex(index if index >= 0 else 0)
        combo.blockSignals(False)

    def _selected_jump_ship(self, combo: QComboBox) -> JumpShip | None:
        name = str(combo.currentData() or "")
        return self._jump_ship_catalog().get(name)

    def _fuel_consumption_overrides(self) -> dict[str, float]:
        raw = self.config.get("navigation_fuel_consumption_overrides", {})
        result: dict[str, float] = {}
        if isinstance(raw, dict):
            for key, value in raw.items():
                try:
                    parsed = float(value)
                except (TypeError, ValueError):
                    continue
                if parsed > 0:
                    result[str(key)] = parsed
        return result

    def _ship_consumption(self, ship: JumpShip | None, edit: QLineEdit) -> float | None:
        if ship is None:
            return None
        value = self._parse_money_value(edit.text())
        if value is not None and value > 0:
            return float(value)
        override = self._fuel_consumption_overrides().get(str(ship.type_id))
        if override is not None and override > 0:
            return override
        return ship.consumption_per_ly if ship.consumption_per_ly > 0 else None

    def reset_fuel_consumption_override(self, scope: str) -> None:
        combo = self.escalation_ship_combo if scope == "escalation" else self.fuel_ship_combo
        ship = self._selected_jump_ship(combo)
        if ship is None:
            return
        values = self._fuel_consumption_overrides()
        values.pop(str(ship.type_id), None)
        self.config.set("navigation_fuel_consumption_overrides", values)
        self._update_route_ship_fields()
        self._update_escalation_ship_fields()
        self.statusBar().showMessage(
            self.tr("fuel_consumption_reset", ship=ship.name), 4000
        )

    def _populate_character_combo(self, combo: QComboBox, selected_id: object = None) -> None:
        current = selected_id if selected_id is not None else combo.currentData()
        combo.blockSignals(True)
        combo.clear()
        combo.addItem(self.tr("navigation_no_character"), None)
        for character in self._esi_characters():
            character_id = int(character.get("character_id", 0) or 0)
            name = str(character.get("name", "") or character_id)
            system = str(character.get("current_system_name", "") or "—").upper()
            combo.addItem(f"{name} — {system}", character_id)
        index = combo.findData(current)
        combo.setCurrentIndex(index if index >= 0 else 0)
        combo.blockSignals(False)

    def _build_navigation_settings_dialogs(self) -> None:
        # Point-to-point jump settings. The ordinary route panel stays compact;
        # advanced ship/fuel/cyno controls live in this independent window.
        self.route_jump_settings_dialog = QDialog(self)
        self.route_jump_settings_dialog.setModal(False)
        self.route_jump_settings_dialog.setMinimumSize(430, 360)
        route_dialog_layout = QVBoxLayout(self.route_jump_settings_dialog)
        route_form = QGridLayout()
        route_form.setColumnStretch(1, 1)
        route_form.addWidget(self.fuel_ship_label, 0, 0)
        route_form.addWidget(self.fuel_ship_combo, 0, 1)
        route_form.addWidget(self.navigation_destination_character_label, 1, 0)
        route_form.addWidget(self.navigation_destination_character_combo, 1, 1)
        self.route_jump_ansiblex_checkbox = QCheckBox()
        self.route_jump_ansiblex_checkbox.toggled.connect(self._sync_route_jump_ansiblex)
        route_form.addWidget(self.route_jump_ansiblex_checkbox, 2, 0, 1, 2)
        self.route_regional_gates_checkbox = QCheckBox()
        self.route_regional_gates_checkbox.toggled.connect(self.on_route_hybrid_settings_changed)
        route_form.addWidget(self.route_regional_gates_checkbox, 3, 0, 1, 2)
        self.route_use_pharolux_checkbox = QCheckBox()
        self.route_use_pharolux_checkbox.toggled.connect(
            lambda enabled: self._on_pharolux_option_toggled("route", enabled)
        )
        route_form.addWidget(self.route_use_pharolux_checkbox, 4, 0, 1, 2)
        route_form.addWidget(self.route_max_gates_label, 5, 0)
        route_form.addWidget(self.route_max_gates_combo, 5, 1)
        route_form.addWidget(self.route_pharolux_distance_label, 6, 0)
        route_form.addWidget(self.route_pharolux_distance_combo, 6, 1)
        self.route_hybrid_warning_checkbox = QCheckBox()
        self.route_hybrid_warning_checkbox.toggled.connect(
            self._set_hybrid_warning_enabled
        )
        route_form.addWidget(self.route_hybrid_warning_checkbox, 7, 0, 1, 2)
        self.route_mode_tip_checkbox = QCheckBox()
        self.route_mode_tip_checkbox.toggled.connect(self._set_route_mode_tip_enabled)
        route_form.addWidget(self.route_mode_tip_checkbox, 8, 0, 1, 2)
        self.quick_route_auto_show_map_checkbox = QCheckBox()
        self.quick_route_auto_show_map_checkbox.setChecked(
            bool(self.config.get("quick_route_auto_show_map", True))
        )
        self.quick_route_auto_show_map_checkbox.toggled.connect(
            lambda checked: self.config.set("quick_route_auto_show_map", bool(checked))
        )
        route_form.addWidget(self.quick_route_auto_show_map_checkbox, 9, 0, 1, 2)
        route_dialog_layout.addLayout(route_form)
        route_dialog_layout.addWidget(self.fuel_group)
        self.find_pharolux_button = QPushButton()
        self.find_pharolux_button.clicked.connect(self.find_accessible_pharolux)
        route_dialog_layout.addWidget(self.find_pharolux_button)
        route_close = QPushButton()
        route_close.clicked.connect(self.route_jump_settings_dialog.hide)
        self.route_jump_settings_close_button = route_close
        route_dialog_layout.addWidget(route_close, 0, Qt.AlignmentFlag.AlignRight)

        # The escalation optimiser owns its own ship, cyno, skills, fuel and
        # hybrid budget. Nothing in this window changes the A -> B planner.
        self.escalation_jump_settings_dialog = QDialog(self)
        self.escalation_jump_settings_dialog.setModal(False)
        self.escalation_jump_settings_dialog.setMinimumSize(430, 360)
        escalation_dialog_layout = QVBoxLayout(self.escalation_jump_settings_dialog)
        escalation_form = QGridLayout()
        escalation_form.setColumnStretch(1, 1)
        self.escalation_ship_label = QLabel()
        self.escalation_ship_combo = ClickOnlyComboBox()
        self.escalation_origin_character_label = QLabel()
        self.escalation_origin_character_combo = ClickOnlyComboBox()
        self.escalation_destination_character_label = QLabel()
        self.escalation_destination_character_combo = ClickOnlyComboBox()
        self.escalation_jdc_label = QLabel()
        self.escalation_jdc_combo = ClickOnlyComboBox()
        for level in range(1, 6):
            self.escalation_jdc_combo.addItem(str(level), level)
        self.escalation_jfc_label = QLabel()
        self.escalation_jfc_combo = ClickOnlyComboBox()
        for level in range(0, 6):
            self.escalation_jfc_combo.addItem(str(level), level)
        self.escalation_price_label = QLabel()
        self.escalation_price_edit = QLineEdit()
        self.escalation_price_edit.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.escalation_consumption_label = QLabel()
        self.escalation_consumption_edit = QLineEdit()
        self.escalation_consumption_edit.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.escalation_consumption_edit.setReadOnly(True)
        self.escalation_reset_consumption_button = QPushButton()
        self.escalation_reset_consumption_button.clicked.connect(
            lambda: self.reset_fuel_consumption_override("escalation")
        )
        self.escalation_conduit_checkbox = QCheckBox()
        self.escalation_jump_ansiblex_checkbox = QCheckBox()
        self.escalation_regional_gates_checkbox = QCheckBox()
        self.escalation_use_pharolux_checkbox = QCheckBox()
        self.escalation_use_pharolux_checkbox.toggled.connect(
            lambda enabled: self._on_pharolux_option_toggled("escalation", enabled)
        )
        self.escalation_pharolux_distance_label = QLabel()
        self.escalation_pharolux_distance_combo = ClickOnlyComboBox()
        for count in range(0, 21):
            self.escalation_pharolux_distance_combo.addItem(str(count), count)
        self.escalation_pharolux_distance_combo.currentIndexChanged.connect(
            self.on_ansiblex_settings_changed
        )
        self.escalation_note_label = QLabel()
        self.escalation_note_label.setWordWrap(True)
        escalation_form.addWidget(self.escalation_ship_label, 0, 0)
        escalation_form.addWidget(self.escalation_ship_combo, 0, 1)
        escalation_form.addWidget(self.escalation_origin_character_label, 1, 0)
        escalation_form.addWidget(self.escalation_origin_character_combo, 1, 1)
        escalation_form.addWidget(self.escalation_destination_character_label, 2, 0)
        escalation_form.addWidget(self.escalation_destination_character_combo, 2, 1)
        escalation_form.addWidget(self.escalation_jdc_label, 3, 0)
        escalation_form.addWidget(self.escalation_jdc_combo, 3, 1)
        escalation_form.addWidget(self.escalation_jfc_label, 4, 0)
        escalation_form.addWidget(self.escalation_jfc_combo, 4, 1)
        escalation_form.addWidget(self.escalation_price_label, 5, 0)
        escalation_form.addWidget(self.escalation_price_edit, 5, 1)
        escalation_form.addWidget(self.escalation_consumption_label, 6, 0)
        consumption_row = QHBoxLayout()
        consumption_row.addWidget(self.escalation_consumption_edit, 1)
        consumption_row.addWidget(self.escalation_reset_consumption_button)
        escalation_form.addLayout(consumption_row, 6, 1)
        escalation_form.addWidget(self.escalation_conduit_checkbox, 7, 0, 1, 2)
        escalation_form.addWidget(self.escalation_jump_ansiblex_checkbox, 8, 0, 1, 2)
        escalation_form.addWidget(self.escalation_regional_gates_checkbox, 9, 0, 1, 2)
        escalation_form.addWidget(self.escalation_use_pharolux_checkbox, 10, 0, 1, 2)
        escalation_form.addWidget(self.ansiblex_max_gates_label, 11, 0)
        escalation_form.addWidget(self.ansiblex_max_gates_combo, 11, 1)
        escalation_form.addWidget(self.escalation_pharolux_distance_label, 12, 0)
        escalation_form.addWidget(self.escalation_pharolux_distance_combo, 12, 1)
        self.escalation_hybrid_warning_checkbox = QCheckBox()
        self.escalation_hybrid_warning_checkbox.toggled.connect(
            self._set_hybrid_warning_enabled
        )
        escalation_form.addWidget(
            self.escalation_hybrid_warning_checkbox, 13, 0, 1, 2
        )
        self.escalation_route_mode_tip_checkbox = QCheckBox()
        self.escalation_route_mode_tip_checkbox.toggled.connect(self._set_route_mode_tip_enabled)
        escalation_form.addWidget(
            self.escalation_route_mode_tip_checkbox, 14, 0, 1, 2
        )
        escalation_dialog_layout.addLayout(escalation_form)
        escalation_dialog_layout.addWidget(self.escalation_note_label)
        escalation_close = QPushButton()
        escalation_close.clicked.connect(self.escalation_jump_settings_dialog.hide)
        self.escalation_jump_settings_close_button = escalation_close
        escalation_dialog_layout.addWidget(escalation_close, 0, Qt.AlignmentFlag.AlignRight)

        self.fuel_price_edit.setMaximumWidth(16777215)
        self.fuel_ship_combo.currentIndexChanged.connect(self._update_route_ship_fields)
        self.escalation_ship_combo.currentIndexChanged.connect(self._update_escalation_ship_fields)
        self.escalation_origin_character_combo.currentIndexChanged.connect(self._on_escalation_origin_character_changed)
        self.escalation_destination_character_combo.currentIndexChanged.connect(self.save_settings)
        self.escalation_destination_character_combo.currentIndexChanged.connect(
            lambda _index: self.map_tool.sync_dynamic_state(force=True)
        )
        self.escalation_jdc_combo.currentIndexChanged.connect(self.save_settings)
        self.escalation_jfc_combo.currentIndexChanged.connect(self.save_settings)
        self.escalation_conduit_checkbox.toggled.connect(self.save_settings)
        self.escalation_jump_ansiblex_checkbox.toggled.connect(self._sync_escalation_jump_ansiblex)
        self.escalation_regional_gates_checkbox.toggled.connect(self.on_ansiblex_settings_changed)
        self.escalation_price_edit.editingFinished.connect(self._save_escalation_fuel_price)
        # Consumption is fixed by the hull/SDE and JFC skill. Per-isotope price
        # remains editable and is shared by every hull using that isotope.

    def _on_pharolux_option_toggled(self, scope: str, enabled: bool) -> None:
        if self._restoring_settings:
            return
        key = "escalation_use_pharolux" if scope == "escalation" else "route_use_pharolux"
        self.config.set(key, bool(enabled))
        if enabled:
            QMessageBox.warning(
                self,
                self.tr("pharolux_warning_title"),
                self.tr("pharolux_warning_body"),
            )
            self.refresh_cached_pharolux_background()
        self._update_navigation_destination_character_visibility()
        self._update_navigation_send_button_state()
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

    def _pharolux_enabled_for_result(self, result: dict[str, object]) -> bool:
        source = str(result.get("source", "") or "")
        if source == "recommended_escalation_plan":
            return bool(
                self.escalation_use_pharolux_checkbox.isChecked()
                if hasattr(self, "escalation_use_pharolux_checkbox")
                else self.config.get("escalation_use_pharolux", False)
            )
        return bool(
            self.route_use_pharolux_checkbox.isChecked()
            if hasattr(self, "route_use_pharolux_checkbox")
            else self.config.get("route_use_pharolux", False)
        )

    def _pharolux_waypoint_distance_for_result(
        self, result: dict[str, object]
    ) -> int:
        """Return the allowed Pharolux-to-cyno-waypoint travel distance.

        A→B and escalation planning keep independent values. Older portable
        configurations fall back to the former shared key.
        """
        source = str(result.get("source", "") or "")
        if source == "recommended_escalation_plan":
            key = "escalation_pharolux_waypoint_distance"
            combo = getattr(self, "escalation_pharolux_distance_combo", None)
        else:
            key = "route_pharolux_waypoint_distance"
            combo = getattr(self, "route_pharolux_distance_combo", None)
        if combo is not None:
            try:
                return max(0, min(20, int(combo.currentData() or 0)))
            except (TypeError, ValueError):
                pass
        legacy = int(self.config.get("pharolux_nearby_gate_limit", 2) or 2)
        return max(0, min(20, int(self.config.get(key, legacy) or 0)))

    def _pharolux_character_for_result(
        self, result: dict[str, object]
    ) -> dict[str, object] | None:
        character_id = int(result.get("cyno_character_id", 0) or 0)
        if character_id <= 0:
            source = str(result.get("source", "") or "")
            combo_name = (
                "escalation_destination_character_combo"
                if source == "recommended_escalation_plan"
                else "navigation_destination_character_combo"
            )
            combo = getattr(self, combo_name, None)
            configured_key = (
                "escalation_destination_character_id"
                if source == "recommended_escalation_plan"
                else "navigation_destination_character_id"
            )
            raw_character_id = (
                combo.currentData()
                if combo is not None
                else self.config.get(configured_key)
            )
            character_id = int(raw_character_id or 0)
        return self._character_by_id(character_id)

    def _pharolux_search_terms(
        self,
        record: dict[str, object],
        route_result: dict[str, object] | None = None,
    ) -> list[str]:
        """Build compact structure-search terms for the relevant map regions.

        Player structures may use a custom name that does not contain the word
        ``Pharolux``. Searching the active/route systems first and then checking
        the returned structure ``type_id`` is both more reliable and bounded.
        """

        priority_systems: list[str] = []

        def add_system(value: object) -> None:
            system = str(value or "").strip().upper()
            if system and system in self.universe.system_to_region and system not in priority_systems:
                priority_systems.append(system)

        add_system(record.get("current_system_name", ""))
        add_system(self._navigation_origin_system())
        add_system(self._cyno_origin_system())
        for value in self.navigation_favorite_systems()[:8]:
            add_system(value)
        for entry in self._active_route_entries()[:24]:
            add_system(entry.get("system", ""))

        result = route_result if isinstance(route_result, dict) else {}
        for key in ("jump_origin", "cyno_origin", "target"):
            add_system(result.get(key, ""))
        for key in ("black_ops_route", "jump_route", "route_systems", "cyno_route"):
            values = result.get(key, [])
            if isinstance(values, list):
                for value in values:
                    add_system(value)

        regions: list[str] = []
        for system in priority_systems:
            region = str(self.universe.system_to_region.get(system, "") or "")
            if region and region not in regions:
                regions.append(region)
        map_tool = getattr(self, "map_tool", None)
        if map_tool is not None:
            map_region = str(map_tool.region_combo.currentData() or "")
            if map_region and map_region != "__universe__" and map_region not in regions:
                regions.append(map_region)

        terms = ["Pharolux", "Cyno Beacon", *priority_systems]
        # Scan the active/route regions first. The exact structure type is
        # verified from ESI later, so custom beacon names are still accepted.
        for region in regions[:2]:
            region_systems = sorted(
                (
                    system for system, system_region in self.universe.system_to_region.items()
                    if system_region == region
                ),
                key=str.casefold,
            )
            for system in region_systems:
                if system not in terms:
                    terms.append(system)
        if "Beacon" not in terms:
            terms.append("Beacon")
        return terms[:140]

    def _fetch_accessible_pharolux_rows(
        self,
        record: dict[str, object],
        search_terms: Iterable[str] | None = None,
    ) -> dict[str, object]:
        terms = [str(value).strip() for value in (search_terms or ("Pharolux",)) if str(value).strip()]
        ids: list[int] = []
        for query in terms:
            if len(query) < 3:
                continue
            try:
                found = self.esi_client.search_accessible_structures(
                    record, DEFAULT_ESI_CLIENT_ID, query
                )
            except Exception:
                continue
            for structure_id in found:
                if structure_id not in ids:
                    ids.append(structure_id)
                    if len(ids) >= 800:
                        break
            if len(ids) >= 800:
                break

        # ESI's structure search answers "can this character see the structure",
        # which is broader than "can this character activate this Pharolux".
        # Only the character's own alliance and explicitly trusted alliances
        # (BRAVE by default) are accepted for route planning.  All affiliation
        # lookups below are public ESI calls and require no additional scope.
        character_id = int(record.get("character_id", 0) or 0)
        try:
            public_character = self.esi_client.public_character_info(character_id)
        except Exception:
            public_character = {}
        raw_allowed_names = self.config.get(
            "pharolux_allowed_alliance_names", list(DEFAULT_ALLOWED_ALLIANCE_NAMES)
        )
        allowed_names = (
            [str(value).strip() for value in raw_allowed_names if str(value).strip()]
            if isinstance(raw_allowed_names, list)
            else list(DEFAULT_ALLOWED_ALLIANCE_NAMES)
        )
        named_alliance_ids: list[int] = []
        for alliance_name in allowed_names:
            try:
                alliance_id = int(self.esi_client.resolve_alliance_id(alliance_name) or 0)
            except Exception:
                alliance_id = 0
            if alliance_id > 0 and alliance_id not in named_alliance_ids:
                named_alliance_ids.append(alliance_id)
        allowed_alliances, own_corporation_id = allowed_pharolux_alliance_ids(
            record, public_character, named_alliance_ids
        )

        rows: list[dict[str, object]] = []
        filtered_out = 0
        for structure_id in ids[:800]:
            try:
                info = self.esi_client.accessible_structure_info(
                    record, DEFAULT_ESI_CLIENT_ID, structure_id
                )
            except Exception:
                continue
            if int(info.get("type_id", 0) or 0) != PHAROLUX_TYPE_ID:
                continue
            owner_corporation_id = int(info.get("owner_id", 0) or 0)
            try:
                owner_info = self.esi_client.public_corporation_info(owner_corporation_id)
            except Exception:
                owner_info = {}
            owner_alliance_id = int(owner_info.get("alliance_id", 0) or 0) if isinstance(owner_info, dict) else 0
            if not pharolux_owner_allowed(
                owner_corporation_id,
                owner_alliance_id,
                own_corporation_id=own_corporation_id,
                allowed_alliance_ids=allowed_alliances,
            ):
                filtered_out += 1
                continue
            system_id = int(info.get("solar_system_id", 0) or 0)
            system = self.universe.system_name(system_id) or str(system_id)
            rows.append({
                "structure_id": int(structure_id),
                "name": str(info.get("name", "") or "Pharolux Cyno Beacon"),
                "system": system,
                "system_id": system_id,
                "type_id": PHAROLUX_TYPE_ID,
                "owner_corporation_id": owner_corporation_id,
                "owner_alliance_id": owner_alliance_id,
            })
        return {
            "character_id": character_id,
            "character": record,
            "rows": rows,
            "search_count": len(terms),
            "structure_count": len(ids),
            "filtered_out": filtered_out,
            "allowed_alliance_ids": sorted(allowed_alliances),
        }

    @staticmethod
    def _normalize_pharolux_rows(
        rows: Iterable[dict[str, object]],
    ) -> list[dict[str, object]]:
        stored: list[dict[str, object]] = []
        seen: set[int] = set()
        for row in rows:
            if not isinstance(row, dict):
                continue
            structure_id = int(row.get("structure_id", 0) or 0)
            system = str(row.get("system", "") or "").strip().upper()
            if structure_id <= 0 or not system or structure_id in seen:
                continue
            seen.add(structure_id)
            stored.append({
                "structure_id": structure_id,
                "name": str(row.get("name", "") or "Pharolux"),
                "system": system,
                "system_id": int(row.get("system_id", 0) or 0),
                "type_id": PHAROLUX_TYPE_ID,
                "owner_corporation_id": int(row.get("owner_corporation_id", 0) or 0),
                "owner_alliance_id": int(row.get("owner_alliance_id", 0) or 0),
            })
        return stored

    def _store_pharolux_cache(
        self, character_id: int, rows: Iterable[dict[str, object]]
    ) -> None:
        if int(character_id) <= 0:
            return
        now = time.time()
        cache = self.config.get("pharolux_cache", {})
        cache = dict(cache) if isinstance(cache, dict) else {}
        key = str(int(character_id))
        previous = cache.get(key, {})
        previous = dict(previous) if isinstance(previous, dict) else {}
        previous_rows = previous.get("structures", [])
        previous_rows = (
            [dict(row) for row in previous_rows if isinstance(row, dict)]
            if isinstance(previous_rows, list) else []
        )
        stored = self._normalize_pharolux_rows(rows)

        # ESI structure search is name based and every search is necessarily
        # partial. Merge discoveries into the per-character cache instead of
        # replacing it, and never destroy known beacons because one background
        # search found nothing.
        merged_character_rows: dict[int, dict[str, object]] = {}
        for row in self._normalize_pharolux_rows(previous_rows):
            merged_character_rows[int(row["structure_id"])] = row
        for row in stored:
            merged_character_rows[int(row["structure_id"])] = row
        entry_rows = list(merged_character_rows.values())
        if stored:
            updated_at = now
        else:
            updated_at = float(previous.get("updated_at", 0.0) or 0.0)
        cache[key] = {
            "updated_at": updated_at,
            "last_attempt_at": now,
            "structures": entry_rows,
        }

        global_entry = self.config.get("pharolux_global_cache", {})
        global_entry = dict(global_entry) if isinstance(global_entry, dict) else {}
        global_rows = global_entry.get("structures", [])
        merged: dict[int, dict[str, object]] = {}
        if isinstance(global_rows, list):
            for row in global_rows:
                if not isinstance(row, dict):
                    continue
                structure_id = int(row.get("structure_id", 0) or 0)
                if structure_id <= 0:
                    continue
                cached_row = dict(row)
                raw_ids = cached_row.get("character_ids", [])
                cached_row["character_ids"] = sorted({
                    int(value) for value in raw_ids
                    if str(value).strip().isdigit() and int(value) > 0
                }) if isinstance(raw_ids, list) else []
                merged[structure_id] = cached_row
        for row in entry_rows:
            structure_id = int(row.get("structure_id", 0) or 0)
            if structure_id <= 0:
                continue
            cached_row = dict(merged.get(structure_id, {}))
            cached_row.update(row)
            raw_ids = cached_row.get("character_ids", [])
            access_ids = {
                int(value) for value in raw_ids
                if str(value).strip().isdigit() and int(value) > 0
            } if isinstance(raw_ids, list) else set()
            access_ids.add(int(character_id))
            cached_row["character_ids"] = sorted(access_ids)
            merged[structure_id] = cached_row
        self.config.data["pharolux_cache"] = cache
        self.config.data["pharolux_global_cache"] = {
            "updated_at": now if stored else float(global_entry.get("updated_at", 0.0) or 0.0),
            "structures": list(merged.values()),
        }
        self.config.save()

    def _consume_embedded_pharolux_cache(
        self, payload: dict[str, object]
    ) -> dict[str, object]:
        """Persist a route worker's ESI discovery before displaying it.

        Route calculation may perform the first structure lookup itself so it
        can use newly found beacons in that very calculation. The private
        payload is removed here before the route is stored in the config.
        """

        clean = dict(payload)
        refresh = clean.pop("_pharolux_cache_refresh", {})
        if not isinstance(refresh, dict):
            return clean
        rows = refresh.get("rows", [])
        character_id = int(refresh.get("character_id", 0) or 0)
        if character_id > 0 and isinstance(rows, list):
            self._store_pharolux_cache(
                character_id,
                [dict(row) for row in rows if isinstance(row, dict)],
            )
            if hasattr(self, "map_tool"):
                QTimer.singleShot(
                    0, lambda: self.map_tool.sync_dynamic_state(force=True)
                )
        return clean

    def _cached_pharolux_rows(self, character_id: int) -> list[dict[str, object]]:
        cache = self.config.get("pharolux_cache", {})
        entry = (
            cache.get(str(int(character_id)), {})
            if isinstance(cache, dict)
            else {}
        )
        if isinstance(entry, dict):
            rows = entry.get("structures", [])
            if isinstance(rows, list):
                stored = [dict(row) for row in rows if isinstance(row, dict)]
                if stored:
                    return stored
        # Newer caches also keep access metadata in a shared structure snapshot.
        # This keeps routes and the map available immediately after reconnect
        # without weakening the per-character permission filter.
        return self._cached_global_pharolux_rows(character_id)

    def _cached_global_pharolux_rows(self, character_id: int) -> list[dict[str, object]]:
        """Return persisted beacons known to be accessible by this character.

        This is a fallback for startup/reconnect: it never exposes a beacon to a
        character unless that character previously discovered it successfully.
        """
        if int(character_id) <= 0:
            return []
        entry = self.config.get("pharolux_global_cache", {})
        if not isinstance(entry, dict):
            return []
        rows = entry.get("structures", [])
        if not isinstance(rows, list):
            return []
        result: list[dict[str, object]] = []
        for raw in rows:
            if not isinstance(raw, dict):
                continue
            raw_ids = raw.get("character_ids", [])
            if not isinstance(raw_ids, list):
                continue
            try:
                access_ids = {int(value) for value in raw_ids}
            except (TypeError, ValueError):
                continue
            if int(character_id) in access_ids:
                result.append(dict(raw))
        return self._normalize_pharolux_rows(result)

    def _pharolux_cache_is_fresh(self, character_id: int) -> bool:
        cache = self.config.get("pharolux_cache", {})
        if not isinstance(cache, dict):
            return False
        entry = cache.get(str(int(character_id)), {})
        if not isinstance(entry, dict):
            return False
        rows = entry.get("structures", [])
        if not isinstance(rows, list) or not rows:
            return False
        try:
            updated_at = float(entry.get("updated_at", 0) or 0)
        except (TypeError, ValueError):
            return False
        refresh_seconds = max(300, int(self.config.get("structure_cache_refresh_seconds", 7200) or 7200))
        return updated_at > 0 and (time.time() - updated_at) < refresh_seconds

    def _pharolux_cache_refresh_due(self, character_id: int) -> bool:
        """Allow empty discoveries to retry soon without creating an ESI loop."""

        if self._pharolux_cache_is_fresh(character_id):
            return False
        cache = self.config.get("pharolux_cache", {})
        entry = (
            cache.get(str(int(character_id)), {})
            if isinstance(cache, dict)
            else {}
        )
        if not isinstance(entry, dict):
            return True
        try:
            last_attempt = float(entry.get("last_attempt_at", 0.0) or 0.0)
        except (TypeError, ValueError):
            last_attempt = 0.0
        # A zero-result search is not held for the full two-hour structure TTL,
        # but it is also not repeated every few hundred milliseconds while the
        # background warmer advances through the connected characters.
        return last_attempt <= 0.0 or (time.time() - last_attempt) >= 300.0

    def run_pharolux_task(
        self,
        function: Callable[[], object],
        on_success: Callable[[object], None],
        *,
        interactive: bool,
    ) -> bool:
        if self.background_tasks.is_active("pharolux"):
            if interactive:
                self.navigation_status_label.setText(self.tr("navigation_busy"))
            return False
        self._pharolux_interactive_search = bool(interactive)
        self.pharolux_success_callback = on_success
        return self.background_tasks.start(
            "pharolux",
            function,
            on_success=self.on_pharolux_task_succeeded,
            on_error=self.on_pharolux_task_failed,
            on_done=self.on_pharolux_thread_finished,
            group="esi_structures",
            queue_if_group_busy=True,
        )

    def on_pharolux_task_succeeded(self, result: object) -> None:
        callback = self.pharolux_success_callback
        if callback is not None:
            callback(result)

    def on_pharolux_task_failed(self, error: str) -> None:
        if self._pharolux_interactive_search:
            self.navigation_status_label.setText(
                self.tr("navigation_operation_failed", error=error)
            )
        else:
            LOGGER.warning("Automatic Pharolux discovery failed: %s", error)

    def on_pharolux_thread_finished(self) -> None:
        self.pharolux_success_callback = None
        self._pharolux_interactive_search = False
        if hasattr(self, "find_pharolux_button"):
            self.find_pharolux_button.setEnabled(True)

    def _active_pharolux_route_result(self) -> dict[str, object] | None:
        for value in (self.current_jump_route_result, self.recommended_route_result):
            if (
                isinstance(value, dict)
                and str(value.get("jump_profile", "") or "") not in {"", "gates"}
            ):
                return dict(value)
        return None

    def _route_aware_pharolux_choices(
        self, character_id: int, rows: list[dict[str, object]]
    ) -> list[dict[str, object]]:
        result = self._active_pharolux_route_result()
        if result is None:
            return []
        steps = self._black_ops_steps_for_result(result)
        if not steps:
            return []
        profile_key = str(result.get("jump_profile", "black_ops") or "black_ops")
        jdc_level = int(result.get("jdc_level", 5) or 5)
        maximum_range = float(
            result.get("maximum_range_ly", 0.0)
            or jump_profile_range_ly(profile_key, jdc_level)
        )
        source = str(result.get("source", "") or "")
        use_ansiblex = (
            self.escalation_jump_ansiblex_checkbox.isChecked()
            if source == "recommended_escalation_plan"
            else self.route_jump_ansiblex_checkbox.isChecked()
        )
        nearby_limit = self._pharolux_waypoint_distance_for_result(result)
        choices = pharolux_support_options(
            self.universe.system_details,
            self.universe.stargates,
            self._ansiblex_links(),
            steps,
            rows,
            maximum_range,
            character_id,
            use_ansiblex,
            nearby_limit,
        )
        enriched: list[dict[str, object]] = []
        cyno_origin = str(result.get("cyno_origin", "") or "").strip().upper()
        jump_leg_indexes = [
            index
            for index, step in enumerate(steps, start=1)
            if step.kind == "jump"
        ]
        first_jump_leg = jump_leg_indexes[0] if jump_leg_indexes else 0
        links = self._ansiblex_links()
        for option in choices:
            jump_from = str(option.get("jump_from", "") or "").strip().upper()
            waypoint = str(option.get("waypoint", "") or "").strip().upper()
            leg_index = int(option.get("leg_index", 0) or 0)
            staging_origin = cyno_origin if leg_index == first_jump_leg and cyno_origin else jump_from
            normal = plan_gate_route_with_ansiblex(
                self.universe.stargates,
                links,
                staging_origin,
                waypoint,
                character_id,
                use_ansiblex,
            )
            staging = plan_gate_route_with_ansiblex(
                self.universe.stargates,
                links,
                staging_origin,
                jump_from,
                character_id,
                use_ansiblex,
            )
            normal_steps = normal.total_steps if normal is not None else 999
            staging_steps = staging.total_steps if staging is not None else 999
            tail_steps = int(option.get("distance", 0) or 0)
            candidate_steps = (
                staging_steps + 1 + tail_steps
                if staging_steps < 999
                else 999
            )
            row = dict(option)
            row["normal_cyno_steps"] = normal_steps
            row["pharolux_cyno_steps"] = candidate_steps
            row["saved_steps"] = (
                max(0, normal_steps - candidate_steps)
                if normal_steps < 999 and candidate_steps < 999
                else 0
            )
            enriched.append(row)
        return sorted(
            enriched,
            key=lambda item: (
                -int(item.get("saved_steps", 0) or 0),
                int(item.get("distance", 999) or 999),
                -int(item.get("ansiblex_count", 0) or 0),
                float(item.get("bridge_distance_ly", 999.0) or 999.0),
                str(item.get("system", "")),
            ),
        )

    def _present_pharolux_choices(
        self,
        character: dict[str, object],
        rows: list[dict[str, object]],
    ) -> None:
        character_id = int(character.get("character_id", 0) or 0)
        route_choices = self._route_aware_pharolux_choices(character_id, rows)
        choices = route_choices if route_choices else rows
        if not choices:
            self.navigation_status_label.setText(self.tr("pharolux_none_found"))
            return
        labels: list[str] = []
        for item in choices:
            if route_choices:
                labels.append(self.tr(
                    "pharolux_choice_route",
                    system=str(item.get("system", "") or "—"),
                    name=str(item.get("name", "") or "Pharolux"),
                    waypoint=str(item.get("waypoint", "") or "—"),
                    steps=int(item.get("distance", 0) or 0),
                    ansiblex=int(item.get("ansiblex_count", 0) or 0),
                    saved=int(item.get("saved_steps", 0) or 0),
                ))
            else:
                labels.append(self.tr(
                    "pharolux_choice_plain",
                    system=str(item.get("system", "") or "—"),
                    name=str(item.get("name", "") or "Pharolux"),
                ))
        selected, ok = QInputDialog.getItem(
            self,
            self.tr("pharolux_choose_title"),
            self.tr("pharolux_choose_route_label" if route_choices else "pharolux_choose_label"),
            labels,
            0,
            False,
        )
        if not ok or selected not in labels:
            return
        item = choices[labels.index(selected)]
        system_id = int(item.get("system_id", 0) or 0)
        system = str(item.get("system", "") or "")
        structure_id = int(item.get("structure_id", 0) or 0)
        destination_id = structure_id if structure_id > 0 else system_id
        if destination_id <= 0:
            self.navigation_status_label.setText(self.tr("pharolux_none_found"))
            return

        destination_ids = [destination_id]
        final_system = system
        route_systems = item.get("cyno_route", [])
        if isinstance(route_systems, list):
            # The first waypoint is the structure itself. Append the short
            # gate/Ansiblex tail after the bridge so the cyno pilot receives
            # the complete staging route to the real jump waypoint.
            for route_system in route_systems[1:]:
                normalized = str(route_system or "").strip().upper()
                route_system_id = self.universe.system_id(normalized)
                if route_system_id is None or int(route_system_id) in destination_ids:
                    continue
                destination_ids.append(int(route_system_id))
                final_system = normalized

        self.navigation_status_label.setText(self.tr("navigation_sending_destination"))
        record = dict(character)

        def send_task() -> object:
            self.esi_client.set_destinations(
                record,
                DEFAULT_ESI_CLIENT_ID,
                destination_ids,
                clear_other_waypoints=True,
            )
            return {
                "character": record,
                "system": system,
                "final_system": final_system,
                "count": len(destination_ids),
            }

        self.run_navigation_task(send_task, self.on_pharolux_destination_sent)

    def find_accessible_pharolux(self) -> None:
        character = self._character_by_id(
            self.navigation_destination_character_combo.currentData()
        )
        if character is None:
            self.navigation_status_label.setText(self.tr("esi_configuration_required"))
            return
        if not EsiClient.record_has_scopes(character, OPTIONAL_STRUCTURE_ESI_SCOPES):
            self.navigation_status_label.setText(self.tr("pharolux_scope_required"))
            return
        character_id = int(character.get("character_id", 0) or 0)
        cached = self._cached_pharolux_rows(character_id)
        if cached:
            self.navigation_status_label.setText(
                self.tr("pharolux_cached_ready", count=len(cached))
            )
            self._present_pharolux_choices(dict(character), cached)
            if not self._pharolux_cache_is_fresh(character_id):
                QTimer.singleShot(0, self.refresh_cached_pharolux_background)
            return
        record = dict(character)
        search_terms = self._pharolux_search_terms(record, self._active_pharolux_route_result())
        self.find_pharolux_button.setEnabled(False)
        self.navigation_status_label.setText(self.tr("pharolux_searching"))
        started = self.run_pharolux_task(
            lambda: self._fetch_accessible_pharolux_rows(record, search_terms),
            self.on_pharolux_found,
            interactive=True,
        )
        if not started:
            self.find_pharolux_button.setEnabled(True)

    def on_pharolux_found(self, result: object) -> None:
        payload = result if isinstance(result, dict) else {}
        rows = payload.get("rows", [])
        rows = [dict(item) for item in rows if isinstance(item, dict)] if isinstance(rows, list) else []
        character_id = int(payload.get("character_id", 0) or 0)
        self._store_pharolux_cache(character_id, rows)
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
        character = payload.get("character")
        if not isinstance(character, dict):
            character = self._character_by_id(character_id)
        if not isinstance(character, dict):
            return
        effective_rows = self._cached_pharolux_rows(character_id)
        self._present_pharolux_choices(dict(character), effective_rows)

    def _refresh_pharolux_for_route(self, result: dict[str, object]) -> None:
        if (
            str(result.get("jump_profile", "") or "") in {"", "gates"}
            or not self._pharolux_enabled_for_result(result)
        ):
            return
        character = self._pharolux_character_for_result(result)
        if character is None or not EsiClient.record_has_scopes(
            character, OPTIONAL_STRUCTURE_ESI_SCOPES
        ):
            return
        character_id = int(character.get("character_id", 0) or 0)
        if self._pharolux_cache_is_fresh(character_id):
            self._announce_pharolux_route_options()
            if hasattr(self, "map_tool"):
                QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
            return
        record = dict(character)
        search_terms = self._pharolux_search_terms(record, result)
        self.run_pharolux_task(
            lambda: self._fetch_accessible_pharolux_rows(record, search_terms),
            self.on_pharolux_cache_refreshed,
            interactive=False,
        )

    def on_pharolux_cache_refreshed(self, result: object) -> None:
        payload = result if isinstance(result, dict) else {}
        rows = payload.get("rows", [])
        rows = [dict(item) for item in rows if isinstance(item, dict)] if isinstance(rows, list) else []
        self._store_pharolux_cache(int(payload.get("character_id", 0) or 0), rows)
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
        self._announce_pharolux_route_options()
        # If the user pressed Atualizar while this worker was active, honour
        # that request immediately instead of silently accepting the stale pass.
        if bool(getattr(self, "_pharolux_force_refresh_pending", False)):
            self._pharolux_force_refresh_pending = False
            QTimer.singleShot(80, lambda: self.refresh_cached_pharolux_background(force=True))
        else:
            # Warm the next stale scoped character without waiting for the next
            # two-hour timer. Only one structure worker runs at a time.
            QTimer.singleShot(350, self.refresh_cached_pharolux_background)

    def _normalize_planner_route_payload(
        self, result: dict[str, object], *, context: str = "route"
    ) -> dict[str, object]:
        normalized, report = normalize_route_payload(result)
        if report.issues:
            LOGGER.warning(
                "Route integrity repaired (%s): %s",
                context,
                ", ".join(report.issues),
            )
        return normalized

    @staticmethod
    def _black_ops_steps_for_result(
        result: dict[str, object]
    ) -> list[HybridStep]:
        raw_steps = result.get("black_ops_steps", result.get("steps", []))
        if not isinstance(raw_steps, list):
            return []
        steps: list[HybridStep] = []
        for raw in raw_steps:
            if not isinstance(raw, dict):
                continue
            start = str(raw.get("from", "") or "").strip().upper()
            end = str(raw.get("to", "") or "").strip().upper()
            if not start or not end:
                continue
            try:
                distance = float(raw.get("distance_ly", 0.0) or 0.0)
            except (TypeError, ValueError):
                distance = 0.0
            steps.append(
                HybridStep(
                    start,
                    end,
                    str(raw.get("kind", "jump") or "jump").casefold(),
                    distance,
                    str(raw.get("ansiblex_id", "") or ""),
                )
            )
        return steps

    def _route_cyno_waypoints(self, result: dict[str, object]) -> list[str]:
        """Compatibility helper returning Black Ops jump destinations."""
        return [
            step.to_system
            for step in self._black_ops_steps_for_result(result)
            if step.kind == "jump"
        ]

    def _game_cyno_waypoint_systems(
        self,
        result: dict[str, object],
        primary_route: object | None = None,
    ) -> object:
        """Send the cyno pilot the same jump waypoints as the jump ship.

        The detailed cyno logistics route remains available on the map, but EVE
        should receive only the systems where the cyno must actually be lit.
        """

        report = audit_route_payload(result)
        jump_waypoints = list(report.cyno_light_waypoints)
        if jump_waypoints:
            # _send_waypoint_route(s) receives a full route and deliberately
            # removes element zero as the current/origin system.  Prefix the
            # cyno pilot's real origin so the first actual cyno destination is
            # never discarded (single-jump routes included).
            origin = str(
                result.get("cyno_origin", result.get("jump_origin", "")) or ""
            ).strip().upper()
            return ([origin] if origin else [jump_waypoints[0]]) + jump_waypoints
        # Legacy/fallback payloads without step metadata may still provide a
        # pre-filtered primary route. Modern hybrid routes always use steps.
        if primary_route is not None:
            return primary_route
        return result.get("black_ops_route", result.get("jump_route", []))

    def _pharolux_route_suggestions(self) -> list[dict[str, object]]:
        recommended = (
            self._current_recommended_route_payload(self.recommended_route_result)
            if isinstance(self.recommended_route_result, dict)
            else None
        )
        results = [
            value for value in (self.current_jump_route_result, recommended)
            if isinstance(value, dict)
            and str(value.get("jump_profile", "") or "") not in {"", "gates"}
            and self._pharolux_enabled_for_result(value)
        ]
        best: dict[tuple[int, int, str, str], dict[str, object]] = {}
        links = self._ansiblex_links()
        for result in results:
            raw_cyno_steps = result.get("cyno_steps", [])
            bridge_pairs = {
                (
                    str(step.get("from", "") or "").strip().upper(),
                    str(step.get("to", "") or "").strip().upper(),
                )
                for step in raw_cyno_steps
                if isinstance(step, dict)
                and str(step.get("kind", "") or "").casefold() == "bridge"
            } if isinstance(raw_cyno_steps, list) else set()
            if not bridge_pairs and int(result.get("cyno_bridge_count", 0) or 0) <= 0:
                continue
            character = self._pharolux_character_for_result(result)
            if character is None:
                continue
            character_id = int(character.get("character_id", 0) or 0)
            beacons = self._cached_pharolux_rows(character_id)
            steps = self._black_ops_steps_for_result(result)
            if not beacons or not steps:
                continue
            profile_key = str(result.get("jump_profile", "black_ops") or "black_ops")
            jdc_level = int(result.get("jdc_level", 5) or 5)
            maximum_range = float(
                result.get("maximum_range_ly", 0.0)
                or jump_profile_range_ly(profile_key, jdc_level)
            )
            nearby_limit = self._pharolux_waypoint_distance_for_result(result)
            for candidate in pharolux_support_options(
                self.universe.system_details,
                self.universe.stargates,
                links,
                steps,
                beacons,
                maximum_range,
                character_id,
                True,
                nearby_limit,
            ):
                candidate_pair = (
                    str(candidate.get("jump_from", "") or "").strip().upper(),
                    str(candidate.get("system", "") or "").strip().upper(),
                )
                if bridge_pairs and candidate_pair not in bridge_pairs:
                    continue
                candidate["route_source"] = str(result.get("source", "") or "")
                key = (
                    character_id,
                    int(candidate.get("structure_id", 0) or 0),
                    str(candidate.get("jump_from", "") or ""),
                    str(candidate.get("waypoint", "") or ""),
                )
                previous = best.get(key)
                if previous is None or (
                    int(candidate.get("distance", 999) or 999),
                    float(candidate.get("bridge_distance_ly", 999.0) or 999.0),
                ) < (
                    int(previous.get("distance", 999) or 999),
                    float(previous.get("bridge_distance_ly", 999.0) or 999.0),
                ):
                    best[key] = candidate
        return sorted(
            best.values(),
            key=lambda item: (
                str(item.get("route_source", "")),
                int(item.get("leg_index", 999) or 999),
                int(item.get("distance", 999) or 999),
                str(item.get("system", "")),
            ),
        )

    def _map_pharolux_character_id(self) -> int:
        """Return the character whose structure access controls the map layer."""

        for result in (self.current_jump_route_result, self.recommended_route_result):
            if not isinstance(result, dict):
                continue
            character = self._pharolux_character_for_result(result)
            if character is not None:
                character_id = int(character.get("character_id", 0) or 0)
                if character_id > 0:
                    return character_id
        for character in (
            self._route_cyno_character(),
            self._escalation_cyno_character(),
            self._active_esi_character(),
        ):
            if character is None:
                continue
            character_id = int(character.get("character_id", 0) or 0)
            if character_id > 0:
                return character_id
        return 0

    def _cached_pharolux_map_rows(self) -> list[dict[str, object]]:
        """Expose only Pharolux accessible to the character used by the map route."""

        character_id = self._map_pharolux_character_id()
        if character_id <= 0:
            return []
        result: list[dict[str, object]] = []
        seen: set[tuple[int, str]] = set()
        cached_rows = self._cached_pharolux_rows(character_id)
        if not cached_rows:
            cached_rows = self._cached_global_pharolux_rows(character_id)
        for raw in cached_rows:
            structure_id = int(raw.get("structure_id", 0) or 0)
            system = str(raw.get("system", "") or "").strip().upper()
            if not system:
                continue
            key = (structure_id, system)
            if key in seen:
                continue
            seen.add(key)
            row = dict(raw)
            row["character_id"] = character_id
            row["active"] = True
            result.append(row)
        return result

    def refresh_cached_pharolux_background(self, force: bool = False) -> None:
        if self.background_tasks.is_active("pharolux"):
            # A manual map refresh must never be swallowed by an older
            # background request. Queue one forced pass after the active job.
            if force:
                self._pharolux_force_refresh_pending = True
            return
        if force:
            self._pharolux_force_refresh_pending = False
        candidates: list[dict[str, object]] = []
        for result in (self.current_jump_route_result, self.recommended_route_result):
            if not isinstance(result, dict) or not self._pharolux_enabled_for_result(result):
                continue
            character = self._pharolux_character_for_result(result)
            if character is not None:
                candidates.append(character)
        # Keep the accessible-beacon cache warm even when route usage is off.
        # The map layer can therefore display cached Pharolux immediately, while
        # enabling the route option remains an explicit, warning-gated choice.
        if hasattr(self, "navigation_destination_character_combo"):
            for character in (self._route_cyno_character(), self._escalation_cyno_character()):
                if character is not None:
                    candidates.append(character)
        # The map layer must not depend on a route checkbox or a selected cyno
        # combo. Any connected character with the optional structure scopes can
        # warm the shared visible-beacon cache for the active map region.
        active_character = self._active_esi_character()
        if active_character is not None:
            candidates.append(active_character)
        candidates.extend(self._esi_characters())
        unique_candidates: list[dict[str, object]] = []
        seen_ids: set[int] = set()
        for item in candidates:
            character_id = int(item.get("character_id", 0) or 0)
            if character_id <= 0 or character_id in seen_ids:
                continue
            seen_ids.add(character_id)
            unique_candidates.append(item)
        character = next(
            (
                item
                for item in unique_candidates
                if EsiClient.record_has_scopes(item, OPTIONAL_STRUCTURE_ESI_SCOPES)
                and (
                    force
                    or self._pharolux_cache_refresh_due(
                        int(item.get("character_id", 0) or 0)
                    )
                )
            ),
            None,
        )
        if character is None:
            return
        character_id = int(character.get("character_id", 0) or 0)
        record = dict(character)
        search_terms = self._pharolux_search_terms(record)
        self.run_pharolux_task(
            lambda: self._fetch_accessible_pharolux_rows(record, search_terms),
            self.on_pharolux_cache_refreshed,
            interactive=False,
        )

    def refresh_structure_caches(self) -> None:
        # Static structure data is cached locally and refreshed infrequently.
        self.auto_discover_ansiblex_esi(force=True)
        self.refresh_cached_pharolux_background()

    def refresh_all_map_data(self) -> None:
        """Manual map refresh: live locations plus cached/static structure layers."""
        if hasattr(self, "map_tool"):
            self.map_tool.sync_dynamic_state(force=True)
        self.refresh_map_route_context()

        # Character location is the only map datum that needs near-real-time ESI.
        self.refresh_esi_locations(automatic=False)

        # Structures change rarely, so force them only on explicit refresh (or the
        # low-frequency background timer) and continue displaying the last cache
        # while ESI works in the background.
        self.auto_discover_ansiblex_esi(force=True)
        self.refresh_cached_pharolux_background(force=True)
        self.refresh_live_map_data(force=True)
        self.refresh_wormhole_connections(force=True)

    def _build_map_live_controls(self) -> QWidget:
        panel = QWidget(self)
        panel.setObjectName("mapLiveControls")
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(3)
        specs = (
            ("", "○", "map_metric_none_tooltip"),
            ("npc_kills", "🐀", "map_metric_npc_tooltip_button"),
            ("ship_jumps", "↔", "map_metric_jumps_tooltip_button"),
            ("ship_kills", "💥", "map_metric_ship_kills_tooltip_button"),
            ("pod_kills", "☠", "map_metric_pod_kills_tooltip_button"),
            ("adm", "🛡", "map_metric_adm_tooltip_button"),
            ("skyhooks", "🪝", "map_metric_skyhooks_tooltip_button"),
        )
        self.map_metric_buttons: dict[str, QToolButton] = {}
        active = str(self.config.get("map_live_metric", "") or "")
        if active not in METRIC_KEYS:
            active = ""
        for key, icon, tooltip_key in specs:
            button = QToolButton(panel)
            button.setText(icon)
            button.setCheckable(True)
            button.setAutoRaise(False)
            button.setFixedSize(30, 26)
            button.setToolTip(self.tr(tooltip_key))
            button.setChecked(key == active)
            button.clicked.connect(lambda _checked=False, metric=key: self.set_map_live_metric(metric))
            self.map_metric_buttons[key] = button
            layout.addWidget(button)
        layout.addSpacing(5)
        self.map_favorites_button = QPushButton(panel)
        self.map_favorites_button.setText(self.tr("map_favorites_button"))
        self.map_favorites_button.setToolTip(self.tr("map_favorites_tooltip"))
        self.map_favorites_button.setFixedHeight(26)
        self.map_favorites_button.clicked.connect(self.show_navigation_favorites_dialog)
        layout.addWidget(self.map_favorites_button)
        self.map_metric_scale_icon = QLabel("◯")
        self.map_metric_scale_icon.setToolTip(self.tr("map_metric_scale_tooltip"))
        layout.addWidget(self.map_metric_scale_icon)
        self.map_metric_scale_slider = QSlider(Qt.Orientation.Horizontal)
        self.map_metric_scale_slider.setRange(25, 250)
        self.map_metric_scale_slider.setSingleStep(5)
        self.map_metric_scale_slider.setPageStep(25)
        self.map_metric_scale_slider.setFixedWidth(135)
        self.map_metric_scale_slider.setValue(
            max(25, min(250, int(self.config.get("map_live_metric_scale", 100) or 100)))
        )
        self.map_metric_scale_slider.setToolTip(self.tr("map_metric_scale_tooltip"))
        self.map_metric_scale_slider.valueChanged.connect(self.on_map_metric_scale_changed)
        layout.addWidget(self.map_metric_scale_slider)
        self.map_metric_scale_value = QLabel(f"{self.map_metric_scale_slider.value()}%")
        self.map_metric_scale_value.setMinimumWidth(38)
        layout.addWidget(self.map_metric_scale_value)
        layout.addStretch()
        self.map_live_status_label = QLabel()
        self.map_live_status_label.setObjectName("performanceLabel")
        self.map_live_status_label.setToolTip(self.tr("map_live_source_tooltip"))
        self.map_live_status_label.hide()
        self._update_map_live_status()
        return panel

    def _restore_live_map_state(self) -> None:
<<<<<<< HEAD
        raw_incursions = self.config.get("map_incursions_cache", [])
        if isinstance(raw_incursions, list):
            self._live_incursions = [dict(row) for row in raw_incursions if isinstance(row, dict)]
        raw_storms = self.config.get("map_storms_cache", [])
        if isinstance(raw_storms, list):
            self._metaliminal_storms = [dict(row) for row in raw_storms if isinstance(row, dict)]
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        raw_connections = self.config.get("wormhole_connections_cache", [])
        if isinstance(raw_connections, list):
            self._wormhole_connections = [dict(row) for row in raw_connections if isinstance(row, dict)]
        raw_pathfinder = self.config.get("pathfinder_connections_cache", [])
        if isinstance(raw_pathfinder, list):
            self._pathfinder_connections = [dict(row) for row in raw_pathfinder if isinstance(row, dict)]
        if hasattr(self, "map_tool"):
<<<<<<< HEAD
            self.map_tool.set_environmental_overlays(
                self._live_incursions, self._metaliminal_storms
            )
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            self.map_tool.set_wormhole_connections(self._wormhole_connections)
            self.map_tool.set_pathfinder_connections(self._pathfinder_connections)

    def _on_pathfinder_snapshot(self, payload: object) -> None:
        snapshot = dict(payload) if isinstance(payload, dict) else {}
        self._pathfinder_snapshot = snapshot
        normalized = normalize_pathfinder_connections(snapshot)
        if normalized != self._pathfinder_connections:
            self._pathfinder_connections = normalized
            self.config.data["pathfinder_connections_cache"] = normalized[-500:]
            self.config.data["pathfinder_snapshot_updated_at"] = time.time()
            self.config.save()
            if hasattr(self, "map_tool"):
                self.map_tool.set_pathfinder_connections(normalized)
            runtime_marker(
                "pathfinder_snapshot",
                connections=len(normalized),
                maps=len(snapshot.get("maps", [])) if isinstance(snapshot.get("maps"), list) else 0,
            )
        self._update_detached_pathfinder_surface()

    def _pathfinder_should_own_detached_map(self) -> bool:
        if not hasattr(self, "pathfinder_tool"):
            return False
        if not self.pathfinder_tool.integration_enabled() or not self.pathfinder_tool.auto_detached_enabled():
            return False
        location = self._pathfinder_snapshot.get("location", {})
        location_name = str(location.get("name", "") or "").strip().upper() if isinstance(location, dict) else ""
        if not is_wormhole_system(location_name):
            return False
        try:
            pathfinder_character_id = int(self._pathfinder_snapshot.get("characterId", 0) or 0)
        except (TypeError, ValueError):
            pathfinder_character_id = 0
        selected_character_id = self._navigation_origin_character_id()
        # If a PEARL route character is explicitly selected, only its matching
        # Pathfinder session may replace the detached K-space map.
        return bool(location_name and (selected_character_id is None or selected_character_id == pathfinder_character_id))

    def _update_detached_pathfinder_surface(self) -> None:
        if self._map_attached:
            return
        window = self._detached_map_window
        if window is None:
            return
        use_pathfinder = self._pathfinder_should_own_detached_map()
        if use_pathfinder:
            if self._detached_pathfinder_view is None:
                self._detached_pathfinder_view = self.pathfinder_tool.create_companion_view(window)
                window.set_pathfinder_widget(self._detached_pathfinder_view)
            if self._detached_pathfinder_view is not None:
                window.show_surface("pathfinder")
                runtime_marker("detached_map_surface", surface="pathfinder")
                return
        window.show_surface("map")
        runtime_marker("detached_map_surface", surface="map")
        QTimer.singleShot(0, self.map_tool.fit_map)

    def _update_map_live_status(self) -> None:
        if not hasattr(self, "map_live_status_label"):
            return
        metric = str(self.config.get("map_live_metric", "") or "")
        if not metric:
            self.map_live_status_label.setText("")
            return
        updated = float(self.config.get("map_live_metric_updated_at", 0.0) or 0.0)
        if updated:
            stamp = datetime.fromtimestamp(updated).strftime("%H:%M")
            self.map_live_status_label.setText(self.tr("map_live_updated", time=stamp))
        else:
            self.map_live_status_label.setText(self.tr("map_live_loading"))

    def set_map_live_metric(self, metric: str) -> None:
        key = str(metric or "")
        if key not in METRIC_KEYS:
            key = ""
        self.config.set("map_live_metric", key)
        for button_key, button in getattr(self, "map_metric_buttons", {}).items():
            button.blockSignals(True)
            button.setChecked(button_key == key)
            button.blockSignals(False)
        self._apply_live_map_overlay()
        self._update_map_live_status()
        if key and not self._live_map_metrics:
            self.refresh_live_map_data(force=True)

    def on_map_metric_scale_changed(self, value: int) -> None:
        value = max(25, min(250, int(value)))
        if hasattr(self, "map_metric_scale_value"):
            self.map_metric_scale_value.setText(f"{value}%")
        if not self._restoring_settings:
            self.config.set("map_live_metric_scale", value)
        self._apply_live_map_overlay()

    def _apply_live_map_overlay(self) -> None:
        if not hasattr(self, "map_tool"):
            return
        key = str(self.config.get("map_live_metric", "") or "")
        scale = (
            self.map_metric_scale_slider.value()
            if hasattr(self, "map_metric_scale_slider")
            else int(self.config.get("map_live_metric_scale", 100) or 100)
        )
        values = self._live_map_metrics.get(key, {}) if key else {}
        self.map_tool.set_live_metric_overlay(key, values, scale)
        self.map_tool.set_adm_details(self._live_map_metrics.get("adm", {}))

    def _apply_sovereignty_map_layer(self) -> None:
        if not hasattr(self, "map_tool"):
            return
        sovereignty = self._live_map_metrics.get("sovereignty", {})
        _blue_characters, _blue_corporations, blue_alliances = self._blue_affiliations()
        self.map_tool.set_sovereignty_overlay(sovereignty, blue_alliances)

    def refresh_live_map_data(self, *_args: object, force: bool = False) -> None:
        if self.background_tasks.is_active("live_map_metrics"):
            return
        updated = float(self.config.get("map_live_metric_updated_at", 0.0) or 0.0)
        if not force and self._live_map_metrics and time.time() - updated < 10 * 60:
            return
        system_names = dict(self.universe.system_id_to_name)
        if not system_names:
            return
        self._update_map_live_status()
        self.background_tasks.start(
            "live_map_metrics",
            lambda names=system_names: self.live_map_client.fetch_metrics(names),
            on_success=self._on_live_map_data_refreshed,
            on_error=lambda error: runtime_marker("live_map_refresh_failed", error=error),
        )

    def _on_live_map_data_refreshed(self, result: object) -> None:
        metrics = getattr(result, "metrics", None)
        fetched_at = float(getattr(result, "fetched_at", time.time()) or time.time())
        if not isinstance(metrics, dict):
            return
        self._live_map_metrics = {
            str(key): {
                str(system).upper(): dict(row)
                for system, row in value.items()
                if isinstance(row, dict)
            }
            for key, value in metrics.items()
            if isinstance(value, dict)
        }
<<<<<<< HEAD
        raw_incursions = getattr(result, "incursions", [])
        raw_storms = getattr(result, "storms", [])
        if isinstance(raw_incursions, list):
            self._live_incursions = [dict(row) for row in raw_incursions if isinstance(row, dict)]
        if isinstance(raw_storms, list):
            self._metaliminal_storms = [dict(row) for row in raw_storms if isinstance(row, dict)]
        self.config.data["map_live_metric_updated_at"] = fetched_at
        self.config.data["map_incursions_cache"] = self._live_incursions[-40:]
        self.config.data["map_storms_cache"] = self._metaliminal_storms[-40:]
        self.config.save()
        self._apply_live_map_overlay()
        self._apply_sovereignty_map_layer()
        if hasattr(self, "map_tool"):
            self.map_tool.set_environmental_overlays(
                self._live_incursions, self._metaliminal_storms
            )
=======
        self.config.set("map_live_metric_updated_at", fetched_at)
        self._apply_live_map_overlay()
        self._apply_sovereignty_map_layer()
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        self._update_map_live_status()

    def _character_regions_for_wormhole_alerts(self) -> set[str]:
        regions: set[str] = set()
        for character in self._esi_characters():
            system = str(character.get("current_system_name", "") or "").strip().upper()
            region = self.universe.system_to_region.get(system, "")
            if region:
                regions.add(str(region))
        return regions

    def wormhole_alert_volume(self) -> float:
        # Thera/Turnur belongs to Intel & Danger, so it intentionally shares
        # the same master volume instead of maintaining another slider.
        return self.intel_alert_volume()

    def refresh_wormhole_connections(self, *_args: object, force: bool = False) -> None:
        if self.background_tasks.is_active("wormholes"):
            return
        updated = float(self.config.get("wormhole_connections_updated_at", 0.0) or 0.0)
        if not force and self._wormhole_connections and time.time() - updated < 4 * 60:
            return
        known_systems = tuple(self.map_tool.data.systems) if hasattr(self, "map_tool") else tuple(self.universe.system_to_region)
        if not known_systems:
            return
        self.background_tasks.start(
            "wormholes",
            lambda systems=known_systems: self.live_map_client.fetch_wormholes(systems),
            on_success=self._on_wormhole_connections_refreshed,
            on_error=lambda error: runtime_marker("wormhole_refresh_failed", error=error),
        )

    def _on_wormhole_connections_refreshed(self, result: object) -> None:
        now = time.time()
        rows = [dict(item) for item in result if isinstance(item, dict)] if isinstance(result, list) else []
        active_rows: list[dict[str, object]] = []
        for row in rows:
            try:
                expires = float(row.get("expires")) if row.get("expires") is not None else None
            except (TypeError, ValueError):
                expires = None
            if expires is not None and expires < now - 300:
                continue
            active_rows.append(row)
        self._wormhole_connections = active_rows
        self.config.data["wormhole_connections_cache"] = active_rows[-250:]
        self.config.data["wormhole_connections_updated_at"] = now

        seen_raw = self.config.get("wormhole_seen_keys", [])
        seen = {str(value) for value in seen_raw if str(value)} if isinstance(seen_raw, list) else set()
        relevant_regions = self._character_regions_for_wormhole_alerts()
        new_relevant: list[dict[str, object]] = []
        for row in active_rows:
            key = str(row.get("key", "") or "")
            system = str(row.get("system", "") or "").strip().upper()
            region = self.universe.system_to_region.get(system, "")
            if key and key not in seen and region in relevant_regions:
                new_relevant.append(row)

        # Persist only connections that have actually qualified for an alert.
        # A connection discovered while no configured character is in that
        # region must still be allowed to alert later if a character moves
        # there before the wormhole expires.
        alerted_keys = [str(row.get("key", "") or "") for row in new_relevant]
        merged_seen = list(dict.fromkeys([*list(seen)[-700:], *alerted_keys]))[-800:]
        self.config.data["wormhole_seen_keys"] = merged_seen
        self.config.save()

        if hasattr(self, "map_tool"):
            self.map_tool.set_wormhole_connections(active_rows)

        if new_relevant:
            for row in new_relevant:
                hub = str(row.get("hub", "") or "").strip().title()
                system = str(row.get("system", "") or "").strip().upper()
                event = {
                    "timestamp": now,
                    "channel": "EVE-Scout",
                    "author": "PEARL",
                    "systems": [system],
                    "state": "wormhole",
                    "map_state": "wormhole",
                    "message": self.tr("wormhole_chat_message", hub=hub, system=system),
                }
                self._append_intel_history_row(event)
            if bool(self.config.get("wormhole_alert_enabled", True)):
                preset = str(self.config.get("wormhole_alert_sound_preset", "siren") or "siren")
                custom = str(self.config.get("wormhole_alert_custom_path", "") or "")
                self.sound_manager.play(preset, custom, volume=self.wormhole_alert_volume())

    def _announce_pharolux_route_options(self) -> None:
        suggestions = self._pharolux_route_suggestions()
        signature = tuple(
            (
                int(item.get("character_id", 0) or 0),
                int(item.get("structure_id", 0) or 0),
                str(item.get("waypoint", "")),
                int(item.get("distance", 0) or 0),
            )
            for item in suggestions
        )
        if not signature or signature == self._last_pharolux_notice_signature:
            return
        self._last_pharolux_notice_signature = signature
        self.show_toast(
            self.tr("pharolux_route_options_found", count=len(suggestions)),
            5500,
        )

    def on_pharolux_destination_sent(self, result: object) -> None:
        payload = result if isinstance(result, dict) else {}
        updated_record = payload.get("character")
        system = str(payload.get("system", "") or "")
        if isinstance(updated_record, dict):
            characters = self._esi_characters()
            character_id = int(updated_record.get("character_id", 0) or 0)
            for index, stored in enumerate(characters):
                if int(stored.get("character_id", 0) or 0) == character_id:
                    characters[index] = dict(updated_record)
                    break
            self._save_esi_characters(characters)
        if system:
            self.map_tool.select_system(system, center=True)
        self.navigation_status_label.setText(
            self.tr(
                "pharolux_sent",
                character=str(updated_record.get("name", "")) if isinstance(updated_record, dict) else "",
                system=system,
            )
        )

    def _sync_route_jump_ansiblex(self, checked: bool) -> None:
        if self._restoring_settings:
            return
        self.config.set("route_jump_hybrid_use_ansiblex", bool(checked))
        self._update_route_send_button_labels()
        self._update_navigation_send_button_state()

    def _sync_escalation_jump_ansiblex(self, checked: bool) -> None:
        if self._restoring_settings:
            return
        self.config.set("escalation_jump_hybrid_use_ansiblex", bool(checked))
        self._update_route_send_button_labels()
        self._update_navigation_send_button_state()

    def _set_hybrid_warning_enabled(self, enabled: bool) -> None:
        if self._restoring_settings:
            return
        self.config.set("hybrid_route_warning_enabled", bool(enabled))
        for checkbox in (
            self.route_hybrid_warning_checkbox,
            self.escalation_hybrid_warning_checkbox,
        ):
            checkbox.blockSignals(True)
            checkbox.setChecked(bool(enabled))
            checkbox.blockSignals(False)

    def _set_route_mode_tip_enabled(self, enabled: bool) -> None:
        if self._restoring_settings:
            return
        previous = bool(self.config.get("route_mode_tip_enabled", True))
        self.config.set("route_mode_tip_enabled", bool(enabled))
        if bool(enabled) and not previous:
            # Re-enabling the tutorial in settings makes it available once more.
            self.config.set("route_mode_tip_seen", False)
        for checkbox in (
            self.route_mode_tip_checkbox,
            self.escalation_route_mode_tip_checkbox,
        ):
            checkbox.blockSignals(True)
            checkbox.setChecked(bool(enabled))
            checkbox.blockSignals(False)

    def _maybe_show_route_mode_tip(self) -> None:
        if not bool(self.config.get("route_mode_tip_enabled", True)):
            return
        if bool(self.config.get("route_mode_tip_seen", False)):
            return
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Information)
        box.setWindowTitle(self.tr("navigation_route_mode_tip_title"))
        box.setText(self.tr("navigation_route_mode_tip_body"))
        box.setStandardButtons(QMessageBox.StandardButton.Ok)
        dont_show = box.addButton(
            self.tr("navigation_route_mode_tip_dont_show"),
            QMessageBox.ButtonRole.ActionRole,
        )
        box.exec()
        self.config.set("route_mode_tip_seen", True)
        if box.clickedButton() is dont_show:
            self.config.set("route_mode_tip_enabled", False)
            for checkbox in (
                self.route_mode_tip_checkbox,
                self.escalation_route_mode_tip_checkbox,
            ):
                checkbox.blockSignals(True)
                checkbox.setChecked(False)
                checkbox.blockSignals(False)

    def _maybe_warn_hybrid_route_result(self, result: dict[str, object]) -> None:
        if not bool(self.config.get("hybrid_route_warning_enabled", True)):
            return
        if str(result.get("jump_profile", "") or "") == "gates":
            return
        gates = int(result.get("normal_gate_count", 0) or 0)
        ansiblex = int(result.get("ansiblex_count", 0) or 0)
        cyno_gates = int(result.get("cyno_gate_count", 0) or 0)
        cyno_ansiblex = int(result.get("cyno_ansiblex_count", 0) or 0)
        if gates + ansiblex + cyno_gates + cyno_ansiblex <= 0:
            return
        self.show_toast(
            self.tr(
                "navigation_hybrid_enabled_warning",
                gates=gates + cyno_gates,
                ansiblex=ansiblex + cyno_ansiblex,
            )
        )

    def show_route_jump_settings(self) -> None:
        if self._navigation_profile_key() == "gates":
            return
        self._update_route_ship_fields()
        self.route_jump_settings_dialog.show()
        self.route_jump_settings_dialog.raise_()
        self.route_jump_settings_dialog.activateWindow()

    def show_escalation_jump_settings(self) -> None:
        if self._escalation_profile_key() == "gates":
            return
        self._update_escalation_ship_fields()
        self.escalation_jump_settings_dialog.show()
        self.escalation_jump_settings_dialog.raise_()
        self.escalation_jump_settings_dialog.activateWindow()

    def _update_route_ship_fields(self, *_args: object) -> None:
        ship = self._selected_jump_ship(self.fuel_ship_combo)
        self._update_fuel_price_edit()
        value = self._fuel_consumption_overrides().get(str(ship.type_id)) if ship else None
        if value is None and ship is not None and ship.consumption_per_ly > 0:
            value = ship.consumption_per_ly
        self.fuel_consumption_edit.blockSignals(True)
        self.fuel_consumption_edit.setText(self._format_money_value(value) if value else "")
        self.fuel_consumption_edit.blockSignals(False)
        is_jf = is_jump_freighter(ship)
        self.fuel_jump_freighters_label.setVisible(is_jf)
        self.fuel_jump_freighters_combo.setVisible(is_jf)
        self.fuel_conduit_checkbox.setEnabled(bool(ship and ship.conduit_capable))
        self._update_route_send_button_labels()
        self.on_fuel_settings_changed()

    def _update_escalation_ship_fields(self, *_args: object) -> None:
        ship = self._selected_jump_ship(self.escalation_ship_combo)
        price = self._price_for_ship(ship)
        self.escalation_price_edit.blockSignals(True)
        self.escalation_price_edit.setText(self._format_money_value(price) if price is not None else "")
        self.escalation_price_edit.blockSignals(False)
        value = self._fuel_consumption_overrides().get(str(ship.type_id)) if ship else None
        if value is None and ship is not None and ship.consumption_per_ly > 0:
            value = ship.consumption_per_ly
        self.escalation_consumption_edit.blockSignals(True)
        self.escalation_consumption_edit.setText(self._format_money_value(value) if value else "")
        self.escalation_consumption_edit.blockSignals(False)
        self.escalation_conduit_checkbox.setEnabled(bool(ship and ship.conduit_capable))
        self._update_route_send_button_labels()
        if not self._restoring_settings:
            self.save_settings()

    def _price_for_ship(self, ship: JumpShip | None) -> float | None:
        if ship is None or ship.isotope_type_id <= 0:
            return None
        return self._isotope_prices().get(
            str(ship.isotope_type_id),
            DEFAULT_ISOTOPE_PRICES.get(ship.isotope_type_id, 0.0),
        )

    def _save_escalation_fuel_price(self) -> None:
        ship = self._selected_jump_ship(self.escalation_ship_combo)
        value = self._parse_money_value(self.escalation_price_edit.text())
        if ship is None or value is None or value < 0:
            self._update_escalation_ship_fields()
            return
        prices = self._isotope_prices()
        prices[str(ship.isotope_type_id)] = value
        self.config.set("navigation_isotope_prices", prices)
        self.save_settings()

    def on_escalation_profile_changed(self, *_args: object) -> None:
        profile_key = self._escalation_profile_key()
        selected = str(self.config.get("escalation_jump_ship", "") or "")
        self._populate_jump_ship_combo(self.escalation_ship_combo, profile_key, selected)
        self.config.set("escalation_jump_profile", profile_key)
        self._update_navigation_destination_character_visibility()
        self._update_escalation_ship_fields()

    def _escalation_profile_key(self) -> str:
        combo = getattr(self, "escalation_jump_profile_combo", None)
        if combo is not None:
            return str(combo.currentData() or "gates")
        return str(self.config.get("escalation_jump_profile", "gates") or "gates")

    def _set_collapsible_group(
        self,
        button: QToolButton,
        group: QGroupBox,
        expanded: bool,
    ) -> None:
        group.setVisible(bool(expanded))
        button.setArrowType(
            Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow
        )
        if not expanded:
            return

        def reveal_group() -> None:
            parent = group.parentWidget()
            scroll: QScrollArea | None = None
            while parent is not None:
                if isinstance(parent, QScrollArea):
                    scroll = parent
                    break
                parent = parent.parentWidget()
            if scroll is None:
                return
            scroll.ensureWidgetVisible(group, 0, 72)
            bar = scroll.verticalScrollBar()
            extra = min(96, max(28, group.height() // 5))
            bar.setValue(min(bar.maximum(), bar.value() + extra))

        QTimer.singleShot(0, reveal_group)

    def _apply_ui_demo_placeholders(self) -> None:
        """Fill empty controls with non-persistent calibration text."""
        if not self._demo_ui:
            return
        for edit in self.findChildren(QLineEdit):
            if edit.placeholderText().strip():
                continue
            edit.setPlaceholderText(self.tr("ui_demo_line_placeholder"))
        for editor in self.findChildren(QTextEdit):
            if editor.placeholderText().strip():
                continue
            editor.setPlaceholderText(
                self.tr("ui_demo_multiline_placeholder")
            )
        for combo in self.findChildren(QComboBox):
            if combo.isEditable() and combo.lineEdit() is not None:
                line_edit = combo.lineEdit()
                if line_edit is not None and not line_edit.placeholderText().strip():
                    line_edit.setPlaceholderText(self.tr("ui_demo_short_placeholder"))
        # Refresh visual-only rows after all translated headers exist.
        self.populate_intel_history()
        self._render_killfeed_cache()
        self.populate_my_escalations()

    def _demo_intel_history(self) -> list[dict[str, object]]:
        now = time.time()
        return [
            {
                "timestamp": now - 18,
                "channel": "east.imperium",
                "systems": ["3L3N-X"],
                "author": self.tr("ui_demo_intel_author"),
                "state": "trigger",
                "map_state": "danger",
                "message": self.tr("ui_demo_intel_neutrals"),
                "demo": True,
            },
            {
                "timestamp": now - 54,
                "channel": "east.imperium",
                "systems": ["6X7-JO"],
                "author": "Scout Example",
                "state": "clear",
                "map_state": "clear",
                "message": self.tr("ui_demo_intel_clear"),
                "demo": True,
            },
            {
                "timestamp": now - 96,
                "channel": "tenerifis.intel",
                "systems": ["UALX-3", "ABE-M2"],
                "author": "Intel Tester",
                "state": "always",
                "map_state": "danger",
                "message": self.tr("ui_demo_intel_fleet"),
                "demo": True,
            },
            {
                "timestamp": now - 143,
                "channel": "tenerifis.intel",
                "systems": ["IL-YTR"],
                "author": "Status Bot",
                "state": "ignore",
                "map_state": "",
                "message": self.tr("ui_demo_intel_ignored"),
                "demo": True,
            },
            {
                "timestamp": now - 220,
                "channel": "east.imperium",
                "systems": ["G1-0UI"],
                "author": "Eveie S'sylistha",
                "state": "trigger",
                "map_state": "danger",
                "message": self.tr("ui_demo_intel_long"),
                "demo": True,
            },
        ]

    def _apply_style(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow, QWidget { background: #101713; color: #e7eee9; }
            QScrollArea, QScrollArea > QWidget > QWidget { background: #101713; }
            QGroupBox { background: #142019; border: 1px solid #2d5a43; border-radius: 7px; margin-top: 12px; padding: 12px 10px 10px 10px; font-weight: 600; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #d8b65a; }
            QLabel#appTitle { font-size: 18px; font-weight: 800; color: #e4bc55; }
            QLabel#appSubtitle { font-size: 11px; color: #82948a; }
            QLabel#mapRouteContext { background: #17251e; border: 1px solid #315a45; border-radius: 5px; color: #b8d9c6; padding: 6px 9px; }
            QLabel#performanceLabel { font-size: 9px; color: #70857a; padding: 0 4px; }
            QLabel#versionLabel { font-size: 9px; color: #66776d; padding: 0 2px; }
            QGroupBox#monitorStatusGroup { background: #18271f; border: 2px solid #547c63; }
            QPushButton#monitorToggle { background: #9d691a; border-color: #d09632; color: white; font-weight: 800; }
            QPushButton#monitorToggle[monitoring="true"] { background: #1f633f; border-color: #5cba7d; color: #d9ffe6; }
            QLabel#statusStopped { background: #48282f; color: #ffc0c9; padding: 8px; border-radius: 6px; font-weight: 700; }
            QLabel#statusRunning { background: #1f5039; color: #b5f5cd; padding: 8px; border-radius: 6px; font-weight: 700; }
            QLabel#investmentCard { background: #28191c; border: 1px solid #8f4650; border-radius: 7px; color: #ef7777; font-weight: 700; }
            QLabel#lootCard { background: #15271c; border: 1px solid #3f8a5c; border-radius: 7px; color: #78d99b; font-weight: 700; }
            QLabel#profitCard { background: #15212d; border: 1px solid #477da8; border-radius: 7px; color: #78b9eb; font-weight: 700; }
            QLabel#profitCard[jackpot="true"] { background: #3b2b0f; border: 2px solid #d3a52f; color: #ffd76a; }
            QLabel#profitCard[jackpot="true"][pulse="true"] { background: #695018; border: 3px solid #ffe08a; color: #fff1ad; }
            QLabel#toastBalloon { background: #25372d; border: 1px solid #6e9d7d; border-radius: 8px; color: #e9f5ed; font-weight: 600; }
            QPushButton { background: #22342a; border: 1px solid #3e684f; border-radius: 5px; padding: 7px 12px; }
            QPushButton:hover { background: #2d4939; border-color: #5c8b6d; }
            QPushButton:disabled { color: #718078; background: #19221d; border-color: #29372f; }
            QPushButton#primaryButton { background: #9d691a; border-color: #d09632; color: white; font-weight: 700; }
            QPushButton#primaryButton:hover { background: #b67a1f; }
            QPushButton#primaryButton[attention="true"] { background: #d58b19; border: 3px solid #ffe08a; color: #151006; }
            QPushButton[escalationState="ready"] { background: #76551b; border-color: #c28a2c; color: #fff4d1; font-weight: 700; }
            QPushButton[escalationState="ready"][outsideMonitoring="true"] { background: #39413d; border-color: #6d7a73; color: #e2e8e4; font-weight: 700; }
            QPushButton[escalationState="unavailable"] { background: #562c31; border-color: #b75f6a; color: #ffd2d7; font-weight: 700; }
            QPushButton[escalationState="outdated"] { background: #29312d; border-color: #526058; color: #9eaaa3; font-weight: 700; }
            QPushButton[escalationState="in_progress"] { background: #805b19; border-color: #d6a23e; color: #ffe8a5; font-weight: 700; }
            QPushButton[escalationState="completed"] { background: #1f633f; border-color: #5cba7d; color: #c8f7d8; font-weight: 700; }
            QPushButton[escalationState="failed"] { background: #612d35; border-color: #b85a68; color: #ffd1d7; font-weight: 700; }
            QPushButton#secondaryButton { padding: 6px 10px; }
            QPushButton#mapUpdateButton { background: #28523c; border-color: #5a9871; font-weight: 700; }
            QPushButton#mapUpdateButton[attention="true"] { background: #7a5c19; border: 2px solid #e0b74f; color: #fff5ce; }
            QPushButton#dangerButton { background: #49262d; border-color: #8f4650; color: #ffd1d7; }
            QLineEdit, QTextEdit, QComboBox, QListWidget, QTableWidget { background: #0b120e; border: 1px solid #31513f; border-radius: 4px; padding: 5px; selection-background-color: #76551b; }
            QTableWidget QPushButton { font-size: 10px; padding: 5px 6px; }
            QTableWidget QToolButton { font-size: 10px; padding: 3px; min-width: 24px; max-width: 24px; }
            QSplitter::handle { background: #243d31; }
            QSplitter::handle:hover { background: #b98225; }
            QSplitter::handle:horizontal { width: 5px; margin: 0 1px; }
            QSplitter::handle:vertical { height: 5px; margin: 1px 0; }
            QTabWidget::pane { border: 1px solid #2d5a43; border-radius: 6px; }
            QTabBar::tab { background: #1a2921; min-width: 96px; padding: 7px 9px; margin-right: 1px; }
            QTabBar::tab:selected { background: #294637; color: #f0c864; }
            QTabBar#mainTabBar::tab { background: #19271f; color: #c8d5ce; border: 1px solid #2b4738; min-width: 138px; min-height: 19px; padding: 8px 13px; margin-right: 2px; font-size: 10px; font-weight: 700; }
            QTabBar#mainTabBar::tab:hover { background: #263d31; color: #ffffff; border-color: #4d745b; }
            QTabBar#mainTabBar::tab:selected { background: #31533f; color: #ffe08a; border-color: #648c70; }
            QTabBar#plannerTabBar::tab { min-width: 142px; padding: 7px 11px; font-weight: 650; }
            QTabBar#marketRulesTabBar::tab { min-width: 112px; padding: 7px 10px; font-weight: 650; }
            QHeaderView::section { background: #1d3026; padding: 4px; border: 0; border-right: 1px solid #365846; }
            QProgressBar { border: 1px solid #3c654d; border-radius: 4px; text-align: center; }
            QProgressBar::chunk { background: #a97824; }
            QScrollBar:vertical { background: #0b120e; width: 6px; margin: 0; border: 0; }
            QScrollBar::handle:vertical { background: #3b5d4a; min-height: 18px; border-radius: 3px; }
            QScrollBar::handle:vertical:hover { background: #b98225; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; background: transparent; border: 0; }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
            QScrollBar:horizontal { background: #0b120e; height: 6px; margin: 0; border: 0; }
            QScrollBar::handle:horizontal { background: #3b5d4a; min-width: 18px; border-radius: 3px; }
            QScrollBar::handle:horizontal:hover { background: #b98225; }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; background: transparent; border: 0; }
            QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: transparent; }
            QLabel#compactFeedTitle { color: #d8b65a; font-size: 11px; font-weight: 700; padding: 1px 2px; }
            QLabel#compactFeedStatus { color: #8fa197; font-size: 9px; padding: 2px 1px; }
            QGroupBox#compactFeedBox { margin-top: 0; padding: 2px; border-radius: 4px; }
            QGroupBox#mapKillfeedCompactBox { margin-top: 0; padding: 1px; border-radius: 4px; }
            QWidget#compactFeedPage { background: transparent; }
            QToolButton#compactGearButton { background: transparent; border: 1px solid #31513f; border-radius: 2px; padding: 0; font-size: 8px; min-width: 12px; max-width: 14px; min-height: 12px; max-height: 14px; }
            QToolButton#compactGearButton:hover { background: #2d4939; border-color: #b98225; }
            QToolButton#mapFollowActiveButton { border: 1px solid #3e684f; border-radius: 5px; padding: 5px 8px; }
            QToolButton#mapFollowActiveButton:checked, QToolButton#mapFollowActiveButton[following="true"] { background: #235b3c; border: 2px solid #68c78a; color: #d9ffe6; font-weight: 700; }
            QToolButton#mapFollowActiveButton[pulse="true"] { background: #367e55; border: 2px solid #a9f2bf; color: #ffffff; }
            QLabel#donateLabel { color: #74877c; font-size: 9px; }
            QPushButton#donateButton { background: transparent; border-color: #46564c; color: #9eaa9f; font-size: 9px; padding: 3px 7px; }
            QPushButton#donateButton:hover { background: #a9711f; }
            """
        )

    def _build_tray(self) -> None:
        from PySide6.QtWidgets import QMenu

        self.tray = QSystemTrayIcon(self.windowIcon(), self)
        self.tray.setToolTip(APP_TITLE)
        tray_menu = QMenu()
        self.tray.setContextMenu(tray_menu)
        self.tray_show_action = QAction(self)
        self.tray_show_action.triggered.connect(self.show_normal)
        self.tray_start_action = QAction(self)
        self.tray_start_action.triggered.connect(self.start_monitoring)
        self.tray_stop_action = QAction(self)
        self.tray_stop_action.setEnabled(False)
        self.tray_stop_action.triggered.connect(self.stop_monitoring)
        self.tray_quit_action = QAction(self)
        self.tray_quit_action.triggered.connect(self.quit_application)
        tray_menu.addAction(self.tray_show_action)
        tray_menu.addSeparator()
        tray_menu.addAction(self.tray_start_action)
        tray_menu.addAction(self.tray_stop_action)
        tray_menu.addSeparator()
        tray_menu.addAction(self.tray_quit_action)
        self.tray.activated.connect(self.on_tray_activated)
        self.tray.show()

    # ---------------------------- Language ----------------------------
    def retranslate_ui(self) -> None:
        self.language_label.setText(self.tr("app_language"))
        self.tabs.setTabText(0, self.tr("tab_escalation_planner"))
        self.tabs.setTabText(1, self.tr("tab_intel_monitoring"))
        self.tabs.setTabText(2, self.tr("tab_map_routes"))
        self.map_detach_button.setText(self.tr("map_detach" if self._map_attached else "map_attach"))
        self.map_display_settings_button.setToolTip(
            self.tr("map_display_settings_tooltip")
        )
        self.map_display_settings_dialog.setWindowTitle(
            self.tr("map_display_settings_title")
        )
        self.map_opacity_label.setText(self.tr("map_opacity"))
        self.map_always_top_checkbox.setText(self.tr("map_window_top"))
        self.map_handles_checkbox.setText(self.tr("map_show_handles"))
        self.map_follow_zoom_checkbox.setText(self.tr("map_follow_force_zoom"))
        self.map_reset_detached_button.setText(self.tr("map_detached_reset"))
        self.map_return_attached_button.setText(self.tr("map_attach"))
        if self._detached_map_window is not None:
            self._detached_map_window.apply_translations(self.tr)
        self.map_display_settings_close_button.setText(self.tr("close"))
        self.map_feeds_toggle_button.setText(self.tr("map_compact_feeds"))
        self.map_panels_toggle_button.setText(self.tr("map_compact_panels"))
        self.map_follow_active_button.setText(self.tr("map_follow_active_client"))
        self.map_follow_active_button.setToolTip(self.tr("map_follow_active_client_tip"))
        if hasattr(self, "find_pharolux_button"):
            self.find_pharolux_button.setText(self.tr("pharolux_find"))
        self.intel_history_group.setTitle("")
        self.map_killfeed_box.setTitle("")
        self.killfeed_title_label.setText(self.tr("map_kill_log"))
        self.killfeed_settings_button.setToolTip(self.tr("map_kill_settings_tooltip"))
        self.killfeed_settings_dialog.setWindowTitle(self.tr("map_kill_settings_title"))
        self.killfeed_region_label.setText(self.tr("map_kill_region"))
        self.killfeed_current_button.setText(self.tr("map_kill_current_region"))
        self.killfeed_refresh_button.setText(self.tr("map_kill_refresh"))
        self.killfeed_options_group.setTitle(self.tr("map_kill_options"))
        self.killfeed_reference_label.setText(self.tr("map_kill_reference"))
        self.killfeed_sync_blues_button.setText(self.tr("map_kill_sync_blues"))
        self.killfeed_manual_corporations_label.setText(self.tr("map_kill_manual_corporations"))
        self.killfeed_manual_alliances_label.setText(self.tr("map_kill_manual_alliances"))
        self.killfeed_table.setHorizontalHeaderLabels([
            self.tr("map_kill_system"), self.tr("map_kill_ship"),
            self.tr("map_kill_alliance"),
        ])
        self.tabs.setTabText(3, self.tr("tab_timers"))
        self.tabs.setTabText(4, self.tr("tab_preview_multibox"))
        self.tabs.setTabText(5, self.tr("tab_pathfinder"))
        self.tabs.setTabText(6, self.tr("tab_industrial_works"))
        self.industrial_tabs.setTabText(0, self.tr("industrial_mining"))
        self.industrial_tabs.setTabText(1, self.tr("industrial_production"))
        self.industrial_production_page.retranslate_ui()
        self.industrial_mining_page.retranslate_ui()
        self.timers_widget.apply_translations()
        self.teamwork_tool.retranslate_ui()
        self.pathfinder_tool.retranslate_ui()
        self.planner_tabs.setTabText(0, self.tr("planner_market_monitor"))
        self.planner_tabs.setTabText(1, self.tr("planner_active_escalations"))
        self.planner_tabs.setTabText(2, self.tr("tab_teamwork_fc"))
        self.planner_tabs.setTabText(3, self.tr("planner_regions_filters"))
        self.market_rules_tabs.setTabText(0, self.tr("tab_regions"))
        self.market_rules_tabs.setTabText(1, self.tr("tab_filters"))
        for tab_widget in (self.tabs, self.planner_tabs, self.market_rules_tabs):
            for tab_index in range(tab_widget.count()):
                # Keep the complete label available even when a narrow window
                # requires the tab bar to scroll.
                tab_widget.setTabToolTip(tab_index, tab_widget.tabText(tab_index))
        self.map_tool.apply_translations()
        self.preview_tool.retranslate_ui()
        self.refresh_map_route_context()
        self.start_windows_checkbox.setText(self.tr("start_windows"))
        self.auto_update_checkbox.setText(self.tr("update_auto_check"))
        self.update_current_version_label.setText(
            self.tr("update_installed_version", version=__version__)
        )
        cached_latest = str(self.config.get("update_latest_version", "") or "").strip()
        self.update_latest_version_label.setText(
            self.tr("update_latest_version", version=cached_latest or "—")
        )
        self.update_check_button.setText(self.tr("update_check_now"))
        self.update_check_button.setToolTip(self.tr("update_check_tooltip"))
        self.minimize_tray_checkbox.setText(self.tr("minimize_tray"))
        self.monitor_start_checkbox.setText(self.tr("monitor_start"))
        self.preview_top_checkbox.setText(self.tr("preview_keep_pea_on_top"))
        self.disable_windows_notifications_checkbox.setText(
            self.tr("disable_windows_alert_balloons")
        )
        self.disable_windows_notifications_checkbox.setToolTip(
            self.tr("disable_windows_alert_balloons")
        )
        self.lite_mode_checkbox.setText(self.tr("lite_mode_label"))
        # Long settings keep their complete wording available on hover even
        # when Windows DPI/scaling leaves less horizontal space than expected.
        for setting_checkbox in (
            self.start_windows_checkbox,
            self.minimize_tray_checkbox,
            self.monitor_start_checkbox,
            self.preview_top_checkbox,
            self.disable_windows_notifications_checkbox,
            self.lite_mode_checkbox,
        ):
            setting_checkbox.setToolTip(setting_checkbox.text())
        self.market_volume_label.setText(self.tr("market_volume"))
        self.intel_volume_label.setText(self.tr("intel_volume"))
        self.app_settings_toggle.setText(self.tr("settings_group"))
        self.donate_label.setText(self.tr("donate_label"))
        self.donate_button.setText(self.tr("donate_button"))
        self.esi_toggle_button.setText(self.tr("esi_top_button"))
        self.layout_export_button.setText(self.tr("ui_export_measurements"))
        self.layout_export_button.setToolTip(self.tr("ui_export_measurements_tooltip"))
        self.app_subtitle_label.setText(self.tr("app_subtitle"))

        self.monitor_help_button.setText(self.tr("help_button"))
        self.monitor_settings_button.setToolTip(self.tr("monitor_settings_tooltip"))
        self.monitor_settings_dialog.setWindowTitle(self.tr("planner_monitored_chats"))
        self.monitor_compact_hint.setText(self.tr("monitor_compact_hint"))
        self.regions_help_button.setText(self.tr("help_button"))
        self.filters_help_button.setText(self.tr("help_button"))
        self.history_help_button.setText(self.tr("help_button"))

        self.intel_info_label.setText(self.tr("intel_info"))
        self.intel_channels_group.setTitle(self.tr("intel_channels_group"))
        self.intel_channel_patterns_label.setText(self.tr("intel_channel_patterns"))
        self.intel_channel_patterns_edit.setPlaceholderText(self.tr("intel_channel_patterns_placeholder"))
        self.intel_refresh_channels_button.setText(self.tr("refresh_channels"))
        self.intel_danger_group.setTitle(self.tr("intel_danger_group"))
        self.intel_danger_jumps_label.setText(self.tr("intel_danger_jumps"))
        self.intel_jump_profile_label.setText(self.tr("jump_profile"))
        self.intel_jump_jdc_label.setText(self.tr("navigation_jdc"))
        self.intel_jump_character_label.setText(self.tr("intel_jump_range_character"))
        maximum = jump_profile_range_ly(
            str(self.intel_jump_profile_combo.currentData() or "black_ops"),
            int(self.intel_jump_jdc_combo.currentData() or 5),
        )
        self.intel_jump_range_value_label.setText(
            self.tr("intel_jump_range_value", range=f"{maximum:.2f}")
        )
        self.intel_characters_hint.setText(self.tr("intel_characters_hint"))
        self.intel_rules_group.setTitle(self.tr("intel_rules_group"))
        self.intel_triggers_label.setText(self.tr("intel_triggers"))
        self.intel_clear_label.setText(self.tr("intel_clear_markers"))
        self.intel_ignore_label.setText(self.tr("intel_ignore_markers"))
        self.intel_always_label.setText(self.tr("intel_always_triggers"))
        self.intel_sound_label.setText(self.tr("intel_sound"))
        self.intel_custom_sound_button.setText(self.tr("choose_audio"))
        self.intel_test_sound_button.setText(self.tr("play"))
        self.intel_extras_button.setToolTip(self.tr("intel_extras_tooltip"))
        self.intel_extras_dialog.setWindowTitle(self.tr("intel_extras_title"))
        self.fleet_spike_enabled_checkbox.setText(self.tr("fleet_spike_enabled"))
        self.fleet_spike_minimum_label.setText(self.tr("fleet_spike_minimum"))
        self.fleet_spike_region_mode_label.setText(self.tr("fleet_spike_region_mode"))
        current_index = self.fleet_spike_region_mode_combo.findData("current")
        manual_index = self.fleet_spike_region_mode_combo.findData("manual")
        if current_index >= 0:
            self.fleet_spike_region_mode_combo.setItemText(current_index, self.tr("fleet_spike_region_current"))
        if manual_index >= 0:
            self.fleet_spike_region_mode_combo.setItemText(manual_index, self.tr("fleet_spike_region_manual"))
        self.fleet_spike_manual_region_label.setText(self.tr("fleet_spike_manual_region"))
        self.fleet_spike_sound_label.setText(self.tr("column_sound"))
        self.fleet_spike_custom_button.setText(self.tr("choose_audio"))
        self.fleet_spike_test_button.setText(self.tr("play"))
        self.wormhole_alert_enabled_checkbox.setText(self.tr("wormhole_alert_enabled"))
        self.wormhole_sound_label.setText(self.tr("wormhole_alert_sound"))
        self.wormhole_custom_button.setText(self.tr("choose_audio"))
        self.wormhole_test_button.setText(self.tr("play"))
        self.wormhole_volume_hint.setText(self.tr("wormhole_alert_volume_uses_danger"))
        self.wormhole_volume_hint.setToolTip(self.tr("wormhole_alert_volume_uses_danger"))
        self.update_wormhole_custom_button()
        self.update_fleet_spike_region_controls()
        self.intel_history_group.setTitle("")
        self.intel_history_title_label.setText(self.tr("intel_history"))
        self.intel_history_settings_button.setToolTip(self.tr("intel_feed_settings_tooltip"))
        self.intel_history_config_dialog.setWindowTitle(self.tr("intel_feed_settings_title"))
        self.intel_history_channel_filter_label.setText(self.tr("intel_filter_channel"))
        self.intel_history_type_filter_label.setText(self.tr("intel_filter_type"))
        for index, key in enumerate(("all", "trigger", "clear", "ignore", "always", "wormhole")):
            self.intel_history_type_filter.setItemText(index, self.tr(f"intel_filter_{key}"))
        self.intel_open_monitor_settings_button.setText(self.tr("intel_open_monitor_settings"))
        self.intel_clear_history_button.setText(self.tr("intel_clear_display"))
        self.intel_history_table.setHorizontalHeaderLabels([
            self.tr("intel_history_systems"),
            self.tr("intel_history_message"),
        ])
        self.populate_intel_history()
        self.update_intel_custom_sound_button()

        metric_tooltips = {
            "": "map_metric_none_tooltip",
            "npc_kills": "map_metric_npc_tooltip_button",
            "ship_jumps": "map_metric_jumps_tooltip_button",
            "ship_kills": "map_metric_ship_kills_tooltip_button",
            "pod_kills": "map_metric_pod_kills_tooltip_button",
            "adm": "map_metric_adm_tooltip_button",
            "skyhooks": "map_metric_skyhooks_tooltip_button",
        }
        for metric_key, button in getattr(self, "map_metric_buttons", {}).items():
            tooltip_key = metric_tooltips.get(metric_key)
            if tooltip_key:
                button.setToolTip(self.tr(tooltip_key))
        if hasattr(self, "map_metric_scale_slider"):
            self.map_metric_scale_slider.setToolTip(self.tr("map_metric_scale_tooltip"))
            self.map_metric_scale_icon.setToolTip(self.tr("map_metric_scale_tooltip"))
            self.map_live_status_label.setToolTip(self.tr("map_live_source_tooltip"))
            if hasattr(self, "map_favorites_button"):
                self.map_favorites_button.setText(self.tr("map_favorites_button"))
                self.map_favorites_button.setToolTip(self.tr("map_favorites_tooltip"))
            self._update_map_live_status()

        self.source_group.setTitle(self.tr("source_group"))
        self.chatlogs_folder_label.setText(self.tr("chatlogs_folder"))
        self.chatlogs_path_edit.setPlaceholderText(self.tr("detecting_chatlogs"))
        self.choose_folder_button.setText(self.tr("choose_folder"))
        self.refresh_channels_button.setText(self.tr("refresh_channels"))
        self.channels_group.setTitle(self.tr("channels_group"))
        self.channels_info_label.setText(self.tr("channels_info"))
        self.show_private_channels_checkbox.setText(self.tr("show_private_channels"))
        self.clear_private_channels_button.setText(self.tr("clear_private_channels"))
        self.channel_table.setHorizontalHeaderLabels([
            self.tr("column_monitor"), self.tr("column_channel"), self.tr("column_sound"),
            self.tr("column_custom"), self.tr("column_test"),
        ])
        self.advanced_button.setText(self.tr("advanced_show"))
        self.universe_dialog.setWindowTitle(self.tr("advanced_data_title"))
        self.universe_group.setTitle(self.tr("universe_group"))
        self.universe_info_label.setText(self.tr("universe_info"))
        self.update_universe_button.setText(self.tr("update_universe"))
        self.summary_group.setTitle("")
        self.summary_toggle_button.setText(self.tr("rule_group"))
        self.toggle_rule_summary(self.summary_toggle_button.isChecked())
        self.start_button.setText(
            self.tr("status_monitoring") if self.monitoring else self.tr("start_monitoring_attention")
        )

        self.regions_info_label.setText(self.tr("regions_info"))
        self.search_region_label.setText(self.tr("search_region"))
        self.region_search.setPlaceholderText(self.tr("region_placeholder"))
        self.select_visible_button.setText(self.tr("select_visible"))
        self.clear_visible_button.setText(self.tr("clear_visible"))
        self.show_special_regions_checkbox.setText(self.tr("show_special_regions"))

        self.systems_group.setTitle(self.tr("systems_group"))
        self.extra_systems_label.setText(self.tr("extra_systems"))
        self.ignored_systems_label.setText(self.tr("ignored_systems"))
        self.extra_systems_edit.setPlaceholderText(self.tr("extra_placeholder"))
        self.ignored_systems_edit.setPlaceholderText(self.tr("ignored_placeholder"))
        self.faction_group.setTitle(self.tr("faction_group"))
        self.faction_selector_label.setText(self.tr("faction_selector"))
        self.faction_enabled_checkbox.setText(self.tr("faction_enabled"))
        self.faction_aliases_label.setText(self.tr("faction_aliases"))
        self.allow_unknown_faction_checkbox.setText(self.tr("allow_unknown_faction"))
        current_faction = str(
            self.faction_combo.currentData()
            or self._active_faction_code
            or next(iter(DEFAULT_FACTION_FILTERS))
        )
        self._store_active_faction_editor()
        self._loading_faction_profile = True
        self.faction_combo.blockSignals(True)
        self.faction_combo.clear()
        for code in DEFAULT_FACTION_FILTERS:
            self.faction_combo.addItem(self.tr(f"faction_{code}"), code)
        faction_index = self.faction_combo.findData(current_faction)
        self.faction_combo.setCurrentIndex(max(0, faction_index))
        self.faction_combo.blockSignals(False)
        self._loading_faction_profile = False
        self._load_active_faction_editor()
        self.buyer_characters_group.setTitle(self.tr("buyer_characters_group"))
        self.buyer_characters_label.setText(self.tr("buyer_characters_label"))
        self.buyer_characters_edit.setPlaceholderText(
            self.tr("buyer_characters_placeholder")
        )
        self.buyer_characters_hint.setText(self.tr("buyer_characters_hint"))
        self.buyer_characters_load_button.setText(
            self.tr("buyer_characters_load")
        )
        self.keyword_group.setTitle(self.tr("keywords_group"))
        self.keyword_hint_label.setText(self.tr("keywords_hint"))
        self.one_per_line_label.setText(self.tr("one_per_line"))
        self.keyword_rule_label.setText(self.tr("keyword_rule"))
        current_mode = self.keyword_mode_combo.currentData() or self.config.get("keyword_mode", "any")
        self.keyword_mode_combo.blockSignals(True)
        self.keyword_mode_combo.clear()
        self.keyword_mode_combo.addItem(self.tr("keyword_any"), "any")
        self.keyword_mode_combo.addItem(self.tr("keyword_all"), "all")
        mode_index = self.keyword_mode_combo.findData(current_mode)
        self.keyword_mode_combo.setCurrentIndex(max(0, mode_index))
        self.keyword_mode_combo.blockSignals(False)
        self.exact_system_checkbox.setText(self.tr("exact_system_match"))
        self.prefix_hint_label.setText(self.tr("prefix_match_hint"))
        self.test_group.setTitle(self.tr("test_message_group"))
        self.test_rule_button.setText(self.tr("test_rule"))
        self.save_filters_button.setText(self.tr("save_filters"))

        self.history_table.setHorizontalHeaderLabels([
            self.tr("history_offer"), self.tr("history_message"),
            self.tr("history_fuel"), self.tr("history_actions"),
        ])
        for column in range(self.history_table.columnCount()):
            item = self.history_table.horizontalHeaderItem(column)
            if item is not None:
                item.setText(self._compact_table_header(item.text()))
        self.clear_history_button.setText(self.tr("clear_history"))
        self.import_escalations_button.setText(self.tr("import_escalations"))
        self.export_escalations_button.setText(self.tr("export_escalations"))
        self.mail_sync_group.setTitle(self.tr("mail_sync_group"))
        self.mail_sync_sender_label.setText(self.tr("mail_sync_sender"))
        self.mail_sync_target_label.setText(self.tr("mail_sync_target"))
        self.mail_sync_target_edit.setPlaceholderText(
            self.tr("mail_sync_target_placeholder")
        )
        self.mail_sync_info_button.setToolTip(self.tr("mail_sync_self_explanation"))
        self.mail_sync_send_button.setText(self.tr("mail_sync_send"))
        self.mail_sync_load_button.setText(self.tr("mail_sync_load"))
        if not self.background_tasks.is_active("mail_sync"):
            self.mail_sync_status_label.setText(self.tr("mail_sync_hint"))
        self.reset_fuel_investment_button.setText(self.tr("reset_fuel_investments"))
        self.remove_selected_escalations_button.setText(
            self.tr("remove_selected_escalations")
        )
        self.complete_all_escalations_button.setText(self.tr("complete_all_escalations"))
        self.remove_all_escalations_button.setText(self.tr("remove_all_escalations"))
        self.my_escalations_settings_group.setTitle(self.tr("purchase_settings"))
        self.manual_escalation_settings_dialog.setWindowTitle(
            self.tr("manual_settings_title")
        )
        self.manual_escalation_settings_button.setToolTip(
            self.tr("manual_settings_tooltip")
        )
        self.default_purchase_price_label.setText(self.tr("default_purchase_price"))
        self.manual_escalation_group.setTitle(self.tr("manual_add_group"))
        self.manual_escalation_type_label.setText(self.tr("manual_type"))
        self.manual_escalation_value_label.setText(self.tr("manual_value"))
        self.manual_escalation_duration_label.setText(self.tr("manual_duration"))
        self.manual_escalation_locations_label.setText(self.tr("manual_locations"))
        self.manual_escalation_value_edit.setPlaceholderText(self.tr("manual_value_placeholder"))
        self.manual_escalation_duration_edit.setPlaceholderText(self.tr("manual_duration_placeholder"))
        self.manual_escalation_locations_edit.setPlaceholderText(
            self.tr("manual_locations_placeholder")
        )
        self.manual_escalation_button.setText(self.tr("manual_add_button"))
        self.locations_import_button.setText(self.tr("locations_import_button"))
        self.locations_import_dialog.setWindowTitle(self.tr("locations_import_title"))
        self.locations_import_hint.setText(self.tr("locations_import_hint"))
        self.locations_import_edit.setPlaceholderText(self.tr("locations_import_placeholder"))
        self.locations_import_preview.setHorizontalHeaderLabels([
            self.tr("locations_import_col_label"),
            self.tr("locations_import_col_type"),
            self.tr("locations_import_col_jumps"),
            self.tr("locations_import_col_system"),
            self.tr("locations_import_col_constellation"),
            self.tr("locations_import_col_region"),
            self.tr("locations_import_col_date"),
            self.tr("locations_import_col_expiry"),
            self.tr("locations_import_col_creator"),
        ])
        self.locations_import_paste_button.setText(self.tr("locations_import_paste"))
        self.locations_import_add_button.setText(self.tr("locations_import_add"))
        self.locations_import_close_button.setText(self.tr("close"))
        self.escalation_alarm_group.setTitle(self.tr("escalation_alarm_group"))
        self.escalation_alarm_enabled_checkbox.setText(self.tr("escalation_alarm_enabled"))
        self.escalation_alarm_warning_label.setText(self.tr("escalation_alarm_warning"))
        self.escalation_alarm_urgent_label.setText(self.tr("escalation_alarm_urgent"))
        self.escalation_alarm_warning_minutes.setSuffix(self.tr("minutes_suffix"))
        self.escalation_alarm_urgent_minutes.setSuffix(self.tr("minutes_suffix"))
        self.escalation_alarm_warning_muted.setText(self.tr("mute"))
        self.escalation_alarm_urgent_muted.setText(self.tr("mute"))
        self.escalation_alarm_warning_test_button.setText(self.tr("play"))
        self.escalation_alarm_urgent_test_button.setText(self.tr("play"))
        self.my_escalations_table.setHorizontalHeaderLabels([
            self.tr("my_status"), self.tr("history_system"), self.tr("history_region"),
            self.tr("my_seller"), self.tr("my_purchased_at"), self.tr("my_remaining"),
            self.tr("my_expires_at"), self.tr("my_paid"), self.tr("my_loot"),
            self.tr("my_profit"), self.tr("history_actions"),
        ])
        for column in (4, 5, 6, 7, 8):
            item = self.my_escalations_table.horizontalHeaderItem(column)
            if item is not None:
                item.setText(self._compact_table_header(item.text()))
        self.esi_group.setTitle(self.tr("esi_group"))
        self.esi_login_explanation.setText(self.tr("esi_login_explanation"))
        self.esi_characters_label.setText(self.tr("esi_characters"))
        self.esi_add_character_button.setText(self.tr("esi_add_character"))
        self.esi_reconnect_button.setText(self.tr("esi_reconnect_character"))
        self.esi_remove_character_button.setText(self.tr("esi_remove_character"))
        self.fuel_group.setTitle(self.tr("jump_fuel_group"))
        self.fuel_toggle_button.setText(self.tr("navigation_advanced_fuel"))
        self.navigation_favorites_toggle_button.setText(
            self.tr("navigation_saved_locations")
        )
        self.fuel_ship_label.setText(self.tr("jump_ship_label"))
        self.fuel_jfc_label.setText(self.tr("fuel_jfc"))
        self.fuel_jump_freighters_label.setText(self.tr("fuel_jump_freighters_skill"))
        self.fuel_conduit_checkbox.setText(self.tr("fuel_use_conduit"))
        self.fuel_price_label.setText(self.tr("fuel_unit_price"))
        self.fuel_consumption_label.setText(self.tr("fuel_consumption"))
        self.fuel_consumption_edit.setToolTip(self.tr("fuel_consumption_hint"))
        self.fuel_reset_consumption_button.setText(
            self.tr("reset_fuel_consumption")
        )
        self.escalation_reset_consumption_button.setText(
            self.tr("reset_fuel_consumption")
        )
        self.fuel_note_label.setText(self.tr("jump_fuel_note"))
        self.navigation_jump_settings_button.setToolTip(self.tr("navigation_jump_settings_tooltip"))
        self.escalation_jump_settings_button.setToolTip(self.tr("navigation_jump_settings_tooltip"))
        self.route_jump_settings_close_button.setText(self.tr("close"))
        self.escalation_jump_settings_close_button.setText(self.tr("close"))
        self.route_jump_ansiblex_checkbox.setText(
            self.tr("navigation_jump_hybrid_option")
        )
        self.escalation_jump_ansiblex_checkbox.setText(
            self.tr("navigation_jump_hybrid_option")
        )
        self.route_regional_gates_checkbox.setText(self.tr("navigation_regional_gates_option"))
        self.escalation_regional_gates_checkbox.setText(self.tr("navigation_regional_gates_option"))
        self.route_jump_ansiblex_checkbox.setToolTip(self.route_jump_ansiblex_checkbox.text())
        self.escalation_jump_ansiblex_checkbox.setToolTip(self.escalation_jump_ansiblex_checkbox.text())
        self.route_regional_gates_checkbox.setToolTip(self.tr("navigation_regional_gates_tooltip"))
        self.escalation_regional_gates_checkbox.setToolTip(self.tr("navigation_regional_gates_tooltip"))
        self.route_hybrid_warning_checkbox.setText(
            self.tr("navigation_hybrid_warning_option")
        )
        self.route_hybrid_warning_checkbox.setToolTip(self.route_hybrid_warning_checkbox.text())
        self.escalation_hybrid_warning_checkbox.setText(
            self.tr("navigation_hybrid_warning_option")
        )
        self.escalation_hybrid_warning_checkbox.setToolTip(self.escalation_hybrid_warning_checkbox.text())
        self.route_mode_tip_checkbox.setText(self.tr("navigation_route_mode_tip_option"))
        self.route_mode_tip_checkbox.setToolTip(self.tr("navigation_route_mode_tip_option_tooltip"))
        self.escalation_route_mode_tip_checkbox.setText(self.tr("navigation_route_mode_tip_option"))
        self.escalation_route_mode_tip_checkbox.setToolTip(self.tr("navigation_route_mode_tip_option_tooltip"))
        self.escalation_ship_label.setText(self.tr("jump_ship_label"))
        self.escalation_origin_character_label.setText(self.tr("navigation_escalation_origin_character"))
        self.escalation_destination_character_label.setText(self.tr("navigation_destination_character"))
        self.escalation_jdc_label.setText(self.tr("navigation_jdc"))
        self.escalation_jfc_label.setText(self.tr("fuel_jfc"))
        self.escalation_price_label.setText(self.tr("fuel_unit_price"))
        self.escalation_consumption_label.setText(self.tr("fuel_consumption"))
        self.escalation_consumption_edit.setToolTip(self.tr("fuel_consumption_hint"))
        self.escalation_conduit_checkbox.setText(self.tr("fuel_use_conduit"))
        self.escalation_note_label.setText(self.tr("jump_fuel_note"))
        self.fuel_queue_current_button.setText(self.tr("fuel_queue_current"))
        self.fuel_commit_pending_button.setText(self.tr("fuel_commit_pending"))
        self.fuel_clear_pending_button.setText(self.tr("fuel_clear_pending"))
        self.navigation_favorites_group.setTitle(self.tr("navigation_favorites_group"))
        self.ansiblex_group.setTitle(self.tr("ansiblex_group"))
        self.ansiblex_panel_toggle_button.setText(self.tr("ansiblex_group"))
        self.ansiblex_use_checkbox.setText(self.tr("ansiblex_use_suggestions"))
        self.ansiblex_use_checkbox.setToolTip(self.ansiblex_use_checkbox.text())
        self.ansiblex_max_gates_label.setText(self.tr("ansiblex_max_normal_gates"))
        self.route_ansiblex_use_checkbox.setText(self.tr("navigation_use_ansiblex_gates"))
        self.route_wormhole_use_checkbox.setText(self.tr("navigation_use_thera_turnur"))
        self.route_pathfinder_use_checkbox.setText(self.tr("navigation_use_pathfinder_wormholes"))
        self.route_ansiblex_use_checkbox.setToolTip(self.tr("navigation_use_ansiblex_gates_tooltip"))
        self.route_wormhole_use_checkbox.setToolTip(self.tr("navigation_use_thera_turnur_tooltip"))
        self.route_pathfinder_use_checkbox.setToolTip(self.tr("navigation_use_pathfinder_wormholes_tooltip"))
        self.route_persist_checkbox.setText(self.tr("navigation_keep_routes_on_close"))
        self.route_persist_checkbox.setToolTip(self.tr("navigation_keep_routes_on_close_tooltip"))
        self.route_max_gates_label.setText(self.tr("ansiblex_max_normal_gates"))
        self.ansiblex_import_button.setText(self.tr("ansiblex_import"))
        self.ansiblex_discover_button.setText(self.tr("ansiblex_discover"))
        self.ansiblex_toggle_button.setText(self.tr("ansiblex_toggle_state"))
        self.ansiblex_remove_button.setText(self.tr("ansiblex_remove"))
        self.refresh_ansiblex_list()
        self.navigation_favorite_edit.setPlaceholderText(self.tr("navigation_favorite_placeholder"))
        self.navigation_favorite_add_button.setText(self.tr("navigation_favorite_add"))
        self.navigation_favorite_remove_button.setText(self.tr("navigation_favorite_remove"))
        self.navigation_favorite_origin_button.setText(self.tr("navigation_favorite_origin"))
        self.navigation_favorite_destination_button.setText(self.tr("navigation_favorite_destination"))
        self.navigation_temporary_label.setText(self.tr("navigation_point_b_compact"))
        self.navigation_temporary_destination_edit.setPlaceholderText(self.tr("navigation_temporary_placeholder"))
        self.navigation_calculate_temporary_button.setText(self.tr("navigation_calculate_temporary"))
        self.navigation_clear_temporary_button.setText(self.tr("navigation_clear_temporary"))
        self._set_compact_long_button(
            self.navigation_temporary_add_fuel_button,
            self.tr("temporary_fuel_add_expenses"),
            split=False,
        )
        if isinstance(self.temporary_route_result, dict):
            self._show_temporary_fuel_result(self.temporary_route_result)
        self.refresh_pending_fuel_panel()
        self.navigation_group.setTitle(self.tr("navigation_ab_group"))
        self.escalation_route_group.setTitle(self.tr("navigation_escalation_group"))
        self.navigation_destination_escalation_button.setText(
            self.tr("navigation_quick_escalation")
        )
        self.navigation_jump_profile_label.setText(self.tr("navigation_route_mode_compact"))
        self.escalation_jump_profile_label.setText(self.tr("navigation_escalation_mode"))
        self.escalation_jump_profile_combo.setItemText(0, self.tr("navigation_route_mode_gates"))
        self.navigation_jump_profile_combo.setItemText(0, self.tr("navigation_route_mode_gates"))
        gates_index = self.navigation_jump_profile_combo.findData("gates")
        if gates_index >= 0:
            self.navigation_jump_profile_combo.setItemText(
                gates_index, self.tr("navigation_route_mode_gates")
            )
        self.navigation_target_label.setText(self.tr("navigation_target"))
        self.navigation_origin_label.setText(self.tr("navigation_point_a_compact"))
        self.navigation_manual_label.setText(self.tr("navigation_manual_origin"))
        self._fit_navigation_route_label_column()
        self.navigation_jdc_label.setText(self.tr("navigation_jdc"))
        self.navigation_destination_character_label.setText(
            self.tr("navigation_destination_character")
        )
        self.navigation_clear_route_checkbox.setText(self.tr("navigation_clear_route"))
        self._set_compact_long_button(
            self.navigation_calculate_button,
            self._compact_table_header(self.tr("navigation_calculate"), maximum_line=8),
            split=False,
        )
        self._set_compact_long_button(
            self.navigation_set_destination_button,
            self._compact_table_header(self.tr("navigation_send_black_ops"), maximum_line=8),
            split=False,
        )
        self._set_compact_long_button(
            self.navigation_send_cyno_route_button,
            self._compact_table_header(self.tr("navigation_send_cyno"), maximum_line=8),
            split=False,
        )
        self._set_compact_long_button(
            self.navigation_clear_current_button,
            self._compact_table_header(self.tr("navigation_clear_current"), maximum_line=8),
            split=False,
        )
        self._set_compact_long_button(
            self.navigation_recommend_button, self.tr("navigation_recommend_route")
        )
        self._set_compact_long_button(
            self.navigation_send_route_button, self.tr("navigation_send_black_ops")
        )
        self._set_compact_long_button(
            self.navigation_send_cyno_plan_button, self.tr("navigation_send_cyno")
        )
        self._set_compact_long_button(
            self.navigation_clear_recommended_button, self.tr("navigation_clear_recommended")
        )
        self.navigation_black_ops_route_label.setText(self.tr("navigation_black_ops_route"))
        self.navigation_cyno_route_label.setText(self.tr("navigation_cyno_route"))
        self.navigation_multi_black_ops_label.setText(self.tr("navigation_black_ops_route"))
        self.navigation_multi_cyno_label.setText(self.tr("navigation_cyno_route"))
        self.navigation_clear_all_button.setText(self.tr("map_clear_routes"))
        self.navigation_final_escalation_label.setText(self.tr("navigation_final_escalation"))
        self.navigation_hybrid_hint_label.setText(self.tr("navigation_hybrid_hint"))
        self.prioritize_expiring_escalations_checkbox.setText(
            self.tr("prioritize_expiring_escalations")
        )
        self.show_full_escalation_route_checkbox.setText(
            self.tr("show_full_escalation_route")
        )
        self.show_full_escalation_route_help.setToolTip(
            self.tr("show_full_escalation_route_help_open")
        )
        self._update_navigation_destination_character_visibility()
        self._update_navigation_send_button_state()
        self.refresh_escalation_route_controls()
        if not self.navigation_status_label.text():
            self.navigation_status_label.setText(self.tr("esi_setup_hint"))
        self.refresh_esi_character_widgets()
        self.refresh_navigation_targets()
        self.populate_my_escalations()
        status_by_id = {
            str(entry.get("id", "")): str(entry.get("status", "purchased"))
            for entry in self._my_escalations()
        }
        for entry_id, button in self.history_escalation_buttons.items():
            self.set_history_button_state(button, status_by_id.get(entry_id, "purchased"))
        for button in self.history_offer_buttons:
            if button not in self.history_escalation_buttons.values():
                self.set_history_button_state(button, "ready")
        self.tray_show_action.setText(self.tr("tray_open"))
        self.tray_start_action.setText(self.tr("tray_start"))
        self.tray_stop_action.setText(self.tr("tray_stop"))
        self.tray_quit_action.setText(self.tr("tray_quit"))

        for channel in list(self.channel_sound_widgets):
            widgets = self.channel_sound_widgets[channel]
            combo = widgets.get("combo")
            test_button = widgets.get("test")
            if isinstance(combo, QComboBox):
                self._populate_sound_combo(combo, str(combo.currentData() or "coin_insert"))
            if isinstance(test_button, QPushButton):
                test_button.setText(self.tr("play"))
            self._update_custom_button(channel)
        for combo in (
            self.intel_sound_combo,
            self.escalation_alarm_warning_sound,
            self.escalation_alarm_urgent_sound,
        ):
            selected_sound = str(combo.currentData() or "default")
            self._populate_sound_combo(combo, selected_sound)
        selected_spike_sound = str(self.fleet_spike_sound_combo.currentData() or "stay_calm")
        self._populate_fleet_spike_sound_combo(self.fleet_spike_sound_combo, selected_spike_sound)
        self.update_intel_custom_sound_button()
        self._update_escalation_alarm_custom_buttons()
        self.update_fleet_spike_custom_button()

        self.update_region_count()
        self.refresh_universe_status()
        self.update_rule_summary()
        if self._demo_ui:
            QTimer.singleShot(0, self._apply_ui_demo_placeholders)
        if not self.monitoring:
            self.statusBar().showMessage(self.tr("ready"))

    def on_language_changed(self, _index: int) -> None:
        code = str(self.language_combo.currentData() or "en")
        if code == self.language:
            return
        self.language = code
        self.config.set("language", code)
        self.retranslate_ui()

    # ---------------------------- Application updates ----------------------------
    def on_auto_update_toggled(self, enabled: bool) -> None:
        self.config.set("check_updates_automatically", bool(enabled))
        if enabled:
            QTimer.singleShot(0, self.check_for_app_update)

    def _cached_app_update_info(self) -> ReleaseInfo | None:
        version = str(self.config.get("update_latest_version", "") or "").strip()
        url = str(self.config.get("update_latest_release_url", "") or "").strip()
        if not version or not url:
            return None
        raw_highlights = self.config.get("update_latest_highlights", [])
        highlights = tuple(
            str(item).strip() for item in raw_highlights if str(item).strip()
        ) if isinstance(raw_highlights, list) else ()
        return ReleaseInfo(
            version=version,
            tag=f"v{version}",
            url=url,
            name=str(self.config.get("update_latest_release_name", "") or "").strip(),
            highlights=highlights,
        )

    def _set_app_update_latest_label(self, version: str = "") -> None:
        if not hasattr(self, "update_latest_version_label"):
            return
        self.update_latest_version_label.setText(
            self.tr("update_latest_version", version=version or "—")
        )

    def check_for_app_update(self, manual: bool = False) -> None:
        """Check public GitHub Releases without blocking the Qt UI thread."""
        if not manual and not bool(self.config.get("check_updates_automatically", True)):
            return
        if self.background_tasks.is_active("app_update"):
            return

        now = time.time()
        try:
            last_check = float(self.config.get("update_last_check_at", 0.0) or 0.0)
        except (TypeError, ValueError):
            last_check = 0.0
        if not manual and last_check > 0 and now - last_check < APP_UPDATE_CACHE_SECONDS:
            cached = self._cached_app_update_info()
            if cached is not None:
                self._set_app_update_latest_label(cached.version)
                if is_newer_version(cached.version, __version__):
                    self._show_app_update_notice(cached)
            return

        self._app_update_manual_check = bool(manual)
        if hasattr(self, "update_check_button"):
            self.update_check_button.setEnabled(False)
        self.statusBar().showMessage(self.tr("update_checking"), 5000)
        self.background_tasks.start(
            "app_update",
            fetch_latest_stable_release,
            on_success=self._on_app_update_finished,
            on_error=self._on_app_update_failed,
            on_done=self._on_app_update_thread_finished,
        )

    def _on_app_update_thread_finished(self) -> None:
        if hasattr(self, "update_check_button"):
            self.update_check_button.setEnabled(True)

    def _on_app_update_finished(self, payload: object) -> None:
        manual = self._app_update_manual_check
        self._app_update_manual_check = False
        info = payload if isinstance(payload, ReleaseInfo) else None
        self.config.data["update_last_check_at"] = time.time()
        if info is not None:
            self.config.data["update_latest_version"] = info.version
            self.config.data["update_latest_release_url"] = info.url
            self.config.data["update_latest_release_name"] = info.name
            self.config.data["update_latest_highlights"] = list(info.highlights)
            self._set_app_update_latest_label(info.version)
        else:
            self.config.data["update_latest_version"] = ""
            self.config.data["update_latest_release_url"] = ""
            self.config.data["update_latest_release_name"] = ""
            self.config.data["update_latest_highlights"] = []
            self._set_app_update_latest_label("")
        self.config.save()

        if info is not None and is_newer_version(info.version, __version__):
            self.statusBar().showMessage(
                self.tr("update_available_status", version=info.version), 12000
            )
            if manual:
                self._app_update_notified_version = ""
            self._show_app_update_notice(info, force=manual)
            return
        if manual:
            if info is None:
                QMessageBox.information(
                    self,
                    self.tr("update_title"),
                    self.tr("update_no_standard_release"),
                )
            else:
                QMessageBox.information(
                    self,
                    self.tr("update_title"),
                    self.tr("update_current", version=__version__),
                )
        else:
            self.statusBar().showMessage(self.tr("update_current", version=__version__), 3500)

    def _on_app_update_failed(self, error: str) -> None:
        manual = self._app_update_manual_check
        self._app_update_manual_check = False
        logging.getLogger(__name__).info("GitHub update check failed: %s", error)
        self.statusBar().showMessage(self.tr("update_failed_short"), 5000)
        if manual and not self.quitting:
            QMessageBox.warning(
                self,
                self.tr("update_title"),
                self.tr("update_failed", error=error),
            )

    def _show_app_update_notice(self, info: ReleaseInfo, *, force: bool = False) -> None:
        dismissed = str(self.config.get("update_dismissed_version", "") or "").strip()
        if not force and dismissed == info.version:
            return
        if self._app_update_notified_version == info.version and not force:
            return
        self._app_update_notified_version = info.version
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Information)
        box.setWindowTitle(self.tr("update_available_title"))
        box.setText(
            self.tr(
                "update_available_body",
                current=__version__,
                latest=info.version,
            )
        )
        if info.highlights:
            compact = "\n".join(f"• {item}" for item in info.highlights)
            box.setInformativeText(
                f"{self.tr('update_highlights_title')}\n{compact}"
            )
        dont_show = QCheckBox(self.tr("update_dont_show_this_version"), box)
        dont_show.setChecked(dismissed == info.version)
        box.setCheckBox(dont_show)
        download_button = box.addButton(
            self.tr("update_open_release"), QMessageBox.ButtonRole.AcceptRole
        )
        box.addButton(self.tr("not_now"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(download_button)

        def on_clicked(button: object) -> None:
            if button is download_button:
                self.open_app_update_release(info.url)

        def on_finished(_result: int) -> None:
            if dont_show.isChecked():
                self.config.set("update_dismissed_version", info.version)
            elif str(self.config.get("update_dismissed_version", "") or "") == info.version:
                self.config.set("update_dismissed_version", "")
            self._app_update_notice_box = None

        box.buttonClicked.connect(on_clicked)
        box.finished.connect(on_finished)
        self._app_update_notice_box = box
        box.setModal(False)
        box.show()
        box.raise_()
        try:
            self.tray.showMessage(
                self.tr("update_available_title"),
                self.tr("update_available_status", version=info.version),
                QSystemTrayIcon.MessageIcon.Information,
                6000,
            )
        except (AttributeError, RuntimeError):
            pass

    def open_app_update_release(self, url: str = "") -> None:
        target = str(url or "").strip()
        if not target.startswith("https://github.com/"):
            target = GITHUB_RELEASES_URL
        QDesktopServices.openUrl(QUrl(target))

    # ---------------------------- Settings ----------------------------
    def _restore_settings(self) -> None:
        self.language_combo.blockSignals(True)
        language_index = self.language_combo.findData(self.language)
        self.language_combo.setCurrentIndex(max(0, language_index))
        self.language_combo.blockSignals(False)

        for checkbox, key, default in (
            (self.start_windows_checkbox, "start_with_windows", False),
            (self.auto_update_checkbox, "check_updates_automatically", True),
            (self.minimize_tray_checkbox, "minimize_to_tray", True),
            (self.monitor_start_checkbox, "monitor_on_start", False),
            (self.preview_top_checkbox, "preview_keep_pea_on_top", True),
            (self.disable_windows_notifications_checkbox, "disable_windows_alert_balloons", True),
            (self.show_private_channels_checkbox, "show_private_channels", False),
            (self.show_special_regions_checkbox, "show_special_regions", False),
        ):
            checkbox.blockSignals(True)
            checkbox.setChecked(bool(self.config.get(key, default)))
            checkbox.blockSignals(False)

        self.extra_systems_edit.setPlainText("\n".join(self.config.get("extra_systems", [])))
        self.ignored_systems_edit.setPlainText("\n".join(self.config.get("ignored_systems", [])))
        stored_buyer_characters = self.config.get("buyer_characters", [])
        if not isinstance(stored_buyer_characters, list):
            stored_buyer_characters = []
        self.buyer_characters_edit.setText(
            "; ".join(
                str(name).strip()
                for name in stored_buyer_characters
                if str(name).strip()
            )
        )
        stored_keywords = self.config.get(
            "required_keywords",
            ["10/10", "10-10", "10.10", "10 10", "1010"],
        )
        self.keywords_edit.setPlainText(
            "\n".join(
                value
                for value in stored_keywords
                if str(value).casefold() not in {"motd", "wtb"}
            )
        )
        stored_factions = self.config.get("faction_filters", DEFAULT_FACTION_FILTERS)
        self.faction_profiles = deepcopy(
            stored_factions if isinstance(stored_factions, dict) else DEFAULT_FACTION_FILTERS
        )
        self.allow_unknown_faction_checkbox.blockSignals(True)
        self.allow_unknown_faction_checkbox.setChecked(
            bool(self.config.get("allow_unknown_faction", True))
        )
        self.allow_unknown_faction_checkbox.blockSignals(False)
        self._active_faction_code = ""
        selected_faction = str(self.config.get("selected_faction", "angel") or "angel")
        selected_index = self.faction_combo.findData(selected_faction)
        self.faction_combo.blockSignals(True)
        self.faction_combo.setCurrentIndex(max(0, selected_index))
        self.faction_combo.blockSignals(False)
        self._load_active_faction_editor()
        self.default_purchase_price_edit.blockSignals(True)
        self.default_purchase_price_edit.setText(
            self._format_money_value(
                float(self.config.get("default_purchase_price_millions", 150.0) or 150.0)
            )
        )
        self.default_purchase_price_edit.blockSignals(False)
        manual_type = str(self.config.get("manual_escalation_type", "10-10") or "10-10")
        self.manual_escalation_type_combo.blockSignals(True)
        self.manual_escalation_type_combo.setCurrentText(manual_type)
        self.manual_escalation_type_combo.blockSignals(False)
        self.manual_escalation_value_edit.setText(
            str(self.config.get("manual_escalation_value", "150mi") or "150mi")
        )
        self.manual_escalation_duration_edit.setText(
            str(self.config.get("manual_escalation_duration", "19hrs") or "19hrs")
        )
        self.mail_sync_target_edit.setText(
            str(self.config.get("mail_sync_target_character", "") or "")
        )
        self.refresh_navigation_favorites()
        self.navigation_manual_edit.setText(
            str(self.config.get("navigation_manual_system", "") or "")
        )
        self.navigation_temporary_destination_edit.setText(
            str(self.config.get("navigation_temporary_destination", "") or "")
        )
        jdc_level = int(self.config.get("navigation_jdc_level", 5) or 5)
        jdc_index = self.navigation_jdc_combo.findData(max(1, min(5, jdc_level)))
        self.navigation_jdc_combo.blockSignals(True)
        self.navigation_jdc_combo.setCurrentIndex(max(0, jdc_index))
        self.navigation_jdc_combo.blockSignals(False)
        jump_profile = str(self.config.get("navigation_jump_profile", "gates") or "gates")
        self.navigation_jump_profile_combo.blockSignals(True)
        self.navigation_jump_profile_combo.setCurrentIndex(
            max(0, self.navigation_jump_profile_combo.findData(jump_profile))
        )
        self.navigation_jump_profile_combo.blockSignals(False)
        escalation_profile = str(self.config.get("escalation_jump_profile", "gates") or "gates")
        self.escalation_jump_profile_combo.blockSignals(True)
        self.escalation_jump_profile_combo.setCurrentIndex(
            max(0, self.escalation_jump_profile_combo.findData(escalation_profile))
        )
        self.escalation_jump_profile_combo.blockSignals(False)
        self._populate_jump_ship_combo(
            self.fuel_ship_combo,
            jump_profile,
            str(self.config.get("navigation_jump_ship", self.config.get("navigation_black_ops_ship", "Redeemer")) or "Redeemer"),
        )
        self._populate_jump_ship_combo(
            self.escalation_ship_combo,
            escalation_profile,
            str(self.config.get("escalation_jump_ship", "") or ""),
        )
        self._update_navigation_destination_character_visibility()
        self._update_navigation_send_button_state()
        escalation_gate_use_ansiblex = bool(
            self.config.get("escalation_gate_use_ansiblex", False)
        )
        escalation_jump_use_ansiblex = bool(
            self.config.get("escalation_jump_hybrid_use_ansiblex", False)
        )
        escalation_use_regional_gates = bool(
            self.config.get("escalation_jump_hybrid_use_regional_gates", False)
        )
        escalation_max_gates = int(
            self.config.get("escalation_jump_hybrid_max_normal_gates", 0) or 0
        )
        self.ansiblex_use_checkbox.blockSignals(True)
        self.ansiblex_use_checkbox.setChecked(escalation_gate_use_ansiblex)
        self.ansiblex_use_checkbox.blockSignals(False)
        self.ansiblex_max_gates_combo.blockSignals(True)
        self.ansiblex_max_gates_combo.setCurrentIndex(
            max(0, self.ansiblex_max_gates_combo.findData(max(0, min(10, escalation_max_gates))))
        )
        self.ansiblex_max_gates_combo.blockSignals(False)

        route_gate_use_ansiblex = bool(
            self.config.get("route_gate_use_ansiblex", False)
        )
        route_jump_use_ansiblex = bool(
            self.config.get("route_jump_hybrid_use_ansiblex", False)
        )
        route_use_regional_gates = bool(
            self.config.get("route_jump_hybrid_use_regional_gates", False)
        )
        route_max_gates = int(
            self.config.get("route_jump_hybrid_max_normal_gates", 0) or 0
        )
        self.route_ansiblex_use_checkbox.blockSignals(True)
        self.route_ansiblex_use_checkbox.setChecked(route_gate_use_ansiblex)
        self.route_ansiblex_use_checkbox.blockSignals(False)
        self.route_wormhole_use_checkbox.blockSignals(True)
        self.route_wormhole_use_checkbox.setChecked(bool(self.config.get("route_use_thera_turnur", False)))
        self.route_wormhole_use_checkbox.blockSignals(False)
        self.route_pathfinder_use_checkbox.blockSignals(True)
        self.route_pathfinder_use_checkbox.setChecked(bool(self.config.get("route_use_pathfinder_wormholes", False)))
        self.route_pathfinder_use_checkbox.blockSignals(False)
        self.route_persist_checkbox.blockSignals(True)
        self.route_persist_checkbox.setChecked(bool(self.config.get("route_persist_on_close", False)))
        self.route_persist_checkbox.blockSignals(False)
        self.route_max_gates_combo.blockSignals(True)
        self.route_max_gates_combo.setCurrentIndex(
            max(0, self.route_max_gates_combo.findData(max(0, min(10, route_max_gates))))
        )
        self.route_max_gates_combo.blockSignals(False)
        legacy_pharolux_distance = int(
            self.config.get("pharolux_nearby_gate_limit", 2) or 2
        )
        route_pharolux_distance = int(
            self.config.get("route_pharolux_waypoint_distance", legacy_pharolux_distance) or 0
        )
        escalation_pharolux_distance = int(
            self.config.get("escalation_pharolux_waypoint_distance", legacy_pharolux_distance) or 0
        )
        self.route_pharolux_distance_combo.blockSignals(True)
        self.route_pharolux_distance_combo.setCurrentIndex(
            max(0, self.route_pharolux_distance_combo.findData(max(0, min(20, route_pharolux_distance))))
        )
        self.route_pharolux_distance_combo.blockSignals(False)
        self.escalation_pharolux_distance_combo.blockSignals(True)
        self.escalation_pharolux_distance_combo.setCurrentIndex(
            max(0, self.escalation_pharolux_distance_combo.findData(max(0, min(20, escalation_pharolux_distance))))
        )
        self.escalation_pharolux_distance_combo.blockSignals(False)
        self.route_jump_ansiblex_checkbox.blockSignals(True)
        self.route_jump_ansiblex_checkbox.setChecked(route_jump_use_ansiblex)
        self.route_jump_ansiblex_checkbox.blockSignals(False)
        self.route_regional_gates_checkbox.blockSignals(True)
        self.route_regional_gates_checkbox.setChecked(route_use_regional_gates)
        self.route_regional_gates_checkbox.blockSignals(False)
        self.escalation_jump_ansiblex_checkbox.blockSignals(True)
        self.escalation_jump_ansiblex_checkbox.setChecked(escalation_jump_use_ansiblex)
        self.escalation_jump_ansiblex_checkbox.blockSignals(False)
        self.escalation_regional_gates_checkbox.blockSignals(True)
        self.escalation_regional_gates_checkbox.setChecked(escalation_use_regional_gates)
        self.escalation_regional_gates_checkbox.blockSignals(False)
        self.route_use_pharolux_checkbox.blockSignals(True)
        self.route_use_pharolux_checkbox.setChecked(
            bool(self.config.get("route_use_pharolux", False))
        )
        self.route_use_pharolux_checkbox.blockSignals(False)
        self.escalation_use_pharolux_checkbox.blockSignals(True)
        self.escalation_use_pharolux_checkbox.setChecked(
            bool(self.config.get("escalation_use_pharolux", False))
        )
        self.escalation_use_pharolux_checkbox.blockSignals(False)
        warning_enabled = bool(self.config.get("hybrid_route_warning_enabled", True))
        for checkbox in (
            self.route_hybrid_warning_checkbox,
            self.escalation_hybrid_warning_checkbox,
        ):
            checkbox.blockSignals(True)
            checkbox.setChecked(warning_enabled)
            checkbox.blockSignals(False)
        route_mode_tip_enabled = bool(self.config.get("route_mode_tip_enabled", True))
        for checkbox in (
            self.route_mode_tip_checkbox,
            self.escalation_route_mode_tip_checkbox,
        ):
            checkbox.blockSignals(True)
            checkbox.setChecked(route_mode_tip_enabled)
            checkbox.blockSignals(False)
        self.refresh_ansiblex_list()
        for combo, value in (
            (
                self.fuel_jfc_combo,
                int(self.config.get("navigation_jump_fuel_conservation_level", 5) or 0),
            ),
            (
                self.fuel_jump_freighters_combo,
                int(self.config.get("navigation_jump_freighters_level", 5) or 0),
            ),
            (
                self.escalation_jdc_combo,
                int(self.config.get("escalation_jdc_level", 5) or 5),
            ),
            (
                self.escalation_jfc_combo,
                int(self.config.get("escalation_jump_fuel_conservation_level", 5) or 5),
            ),
        ):
            combo.blockSignals(True)
            combo.setCurrentIndex(max(0, combo.findData(value)))
            combo.blockSignals(False)
        self.fuel_conduit_checkbox.blockSignals(True)
        self.fuel_conduit_checkbox.setChecked(
            bool(self.config.get("navigation_use_conduit", False))
        )
        self.fuel_conduit_checkbox.blockSignals(False)
        self.escalation_conduit_checkbox.blockSignals(True)
        self.escalation_conduit_checkbox.setChecked(
            bool(self.config.get("escalation_use_conduit", False))
        )
        self.escalation_conduit_checkbox.blockSignals(False)
        self._populate_character_combo(
            self.escalation_destination_character_combo,
            self.config.get("escalation_destination_character_id"),
        )
        self._update_route_ship_fields()
        self._update_escalation_ship_fields()
        self.refresh_pending_fuel_panel()
        self.navigation_clear_route_checkbox.setChecked(True)
        self.exact_system_checkbox.blockSignals(True)
        self.exact_system_checkbox.setChecked(bool(self.config.get("exact_system_match", True)))
        self.exact_system_checkbox.blockSignals(False)
        self.intel_channel_patterns_edit.setPlainText(
            "\n".join(str(value) for value in self.config.get("intel_channel_patterns", ["int", "intel"]))
        )
        self.intel_triggers_edit.setPlainText(
            "\n".join(str(value) for value in self.config.get("intel_triggers", []))
        )
        self.intel_clear_edit.setPlainText(
            "\n".join(str(value) for value in self.config.get("intel_clear_markers", ["clear", "clr"]))
        )
        self.intel_ignore_edit.setPlainText(
            "\n".join(str(value) for value in self.config.get("intel_ignore_markers", ["status"]))
        )
        self.intel_always_edit.setPlainText(
            "\n".join(str(value) for value in self.config.get("intel_always_triggers", []))
        )
        danger_jumps = int(self.config.get("intel_danger_jumps", 4) or 4)
        danger_index = self.intel_danger_jumps_combo.findData(danger_jumps)
        self.intel_danger_jumps_combo.setCurrentIndex(max(0, danger_index))
        profile_key = str(self.config.get("intel_jump_profile", "black_ops") or "black_ops")
        self.intel_jump_profile_combo.setCurrentIndex(
            max(0, self.intel_jump_profile_combo.findData(profile_key))
        )
        jump_jdc = int(self.config.get("intel_jump_jdc", 5) or 5)
        self.intel_jump_jdc_combo.setCurrentIndex(
            max(0, self.intel_jump_jdc_combo.findData(max(0, min(5, jump_jdc))))
        )
        intel_sound = str(self.config.get("intel_sound_preset", "siren") or "siren")
        intel_sound_index = self.intel_sound_combo.findData(intel_sound)
        self.intel_sound_combo.setCurrentIndex(max(0, intel_sound_index))
        self.update_intel_custom_sound_button()
        self.refresh_intel_character_options()
        self.populate_intel_history()
        expanded = bool(self.config.get("rule_summary_expanded", False))
        self.summary_toggle_button.blockSignals(True)
        self.summary_toggle_button.setChecked(expanded)
        self.summary_toggle_button.blockSignals(False)
        self.toggle_rule_summary(expanded)
        esi_expanded = bool(self.config.get("esi_panel_expanded", False))
        settings_expanded = bool(self.config.get("settings_panel_expanded", False))
        self.esi_toggle_button.blockSignals(True)
        self.esi_toggle_button.setChecked(esi_expanded)
        self.esi_toggle_button.blockSignals(False)
        self.toggle_esi_panel(esi_expanded)
        self.app_settings_toggle.blockSignals(True)
        self.app_settings_toggle.setChecked(settings_expanded)
        self.app_settings_toggle.blockSignals(False)
        self.toggle_settings_panel(settings_expanded)
        self.refresh_esi_character_widgets()

        geometry = str(self.config.get("window_geometry", "") or "")
        if geometry:
            try:
                raw = QByteArray.fromBase64(geometry.encode("ascii"))
                if not self.restoreGeometry(raw):
                    nested = QByteArray.fromBase64(bytes(raw))
                    self.restoreGeometry(nested)
            except Exception:  # noqa: BLE001
                pass

    def collect_channel_profiles(self) -> dict[str, dict[str, object]]:
        existing = self.config.get("channel_profiles", {})
        profiles: dict[str, dict[str, object]] = {
            str(name): dict(value) for name, value in existing.items()
            if isinstance(name, str) and isinstance(value, dict)
        } if isinstance(existing, dict) else {}

        for row in range(self.channel_table.rowCount()):
            monitor_item = self.channel_table.item(row, 0)
            name_item = self.channel_table.item(row, 1)
            if monitor_item is None or name_item is None:
                continue
            channel = name_item.text()
            widgets = self.channel_sound_widgets.get(channel, {})
            combo = widgets.get("combo")
            preset = str(combo.currentData() or "coin_insert") if isinstance(combo, QComboBox) else "coin_insert"
            profiles[channel] = {
                "enabled": monitor_item.checkState() == Qt.CheckState.Checked,
                "sound_preset": preset if preset in SOUND_PRESETS else "coin_insert",
                "custom_sound_path": self.channel_custom_paths.get(channel, ""),
            }
        return profiles

    def save_settings(self, *_args: object) -> None:
        profiles = self.collect_channel_profiles()
        selected = self.selected_channels()
        first_profile = profiles.get(selected[0], {}) if selected else {}
        geometry = bytes(self.saveGeometry().toBase64()).decode("ascii")
        self.config.data.update({
            "language": self.language,
            "channel_profiles": profiles,
            "selected_channel": selected[0] if selected else "",
            "sound_path": str(first_profile.get("custom_sound_path", "")) if first_profile.get("sound_preset") == "custom" else "",
            "selected_regions": self.selected_regions(),
            "extra_systems": split_lines(self.extra_systems_edit.toPlainText()),
            "ignored_systems": split_lines(self.ignored_systems_edit.toPlainText()),
            "buyer_characters": split_lines(self.buyer_characters_edit.text()),
            "required_keywords": alert_keywords(self.keywords_edit.toPlainText()),
            "faction_filters": self.collect_faction_profiles(),
            "selected_faction": str(self.faction_combo.currentData() or "angel"),
            "allow_unknown_faction": self.allow_unknown_faction_checkbox.isChecked(),
            "keyword_mode": self.keyword_mode_combo.currentData() or "any",
            "exact_system_match": self.exact_system_checkbox.isChecked(),
            "monitor_on_start": self.monitor_start_checkbox.isChecked(),
            "minimize_to_tray": self.minimize_tray_checkbox.isChecked(),
            "start_with_windows": self.start_windows_checkbox.isChecked(),
            "check_updates_automatically": self.auto_update_checkbox.isChecked(),
            "preview_keep_pea_on_top": self.preview_top_checkbox.isChecked(),
            "disable_windows_alert_balloons": self.disable_windows_notifications_checkbox.isChecked(),
            "chatlogs_path": str(self.chatlogs_dir or ""),
            "show_private_channels": self.show_private_channels_checkbox.isChecked(),
            "show_special_regions": self.show_special_regions_checkbox.isChecked(),
            "intel_channel_patterns": list(normalize_terms(self.intel_channel_patterns_edit.toPlainText())),
            "intel_selected_channels": self.selected_intel_channels(),
            "intel_triggers": list(normalize_terms(self.intel_triggers_edit.toPlainText())),
            "intel_clear_markers": list(normalize_terms(self.intel_clear_edit.toPlainText())),
            "intel_ignore_markers": list(normalize_terms(self.intel_ignore_edit.toPlainText())),
            "intel_always_triggers": list(normalize_terms(self.intel_always_edit.toPlainText())),
            "intel_danger_character_ids": sorted(self.selected_intel_character_ids()),
            "intel_danger_jumps": int(self.intel_danger_jumps_combo.currentData() or 4),
            "intel_jump_profile": str(self.intel_jump_profile_combo.currentData() or "black_ops"),
            "intel_jump_jdc": int(self.intel_jump_jdc_combo.currentData() or 5),
            "intel_jump_range_character_id": int(self.intel_jump_character_combo.currentData() or 0),
            "intel_sound_preset": str(self.intel_sound_combo.currentData() or "siren"),
            "intel_custom_sound_path": str(self.config.get("intel_custom_sound_path", "") or ""),
            "market_alert_volume": self.market_volume_slider.value(),
            "intel_alert_volume": self.intel_volume_slider.value(),
            "default_purchase_price_millions": self.default_purchase_price_millions(),
            "manual_escalation_type": self.manual_escalation_type_combo.currentText().strip() or "10-10",
            "manual_escalation_value": self.manual_escalation_value_edit.text().strip() or "150mi",
            "manual_escalation_duration": self.manual_escalation_duration_edit.text().strip() or "19hrs",
            "navigation_favorite_systems": self.navigation_favorite_systems(),
            "esi_client_id": DEFAULT_ESI_CLIENT_ID,
            "esi_redirect_uri": DEFAULT_REDIRECT_URI,
            "mail_sync_sender_character_id": self.mail_sync_sender_combo.currentData(),
            "mail_sync_target_character": self.mail_sync_target_edit.text().strip(),
            "navigation_destination_character_id": (
                self.navigation_destination_character_combo.currentData()
            ),
            "navigation_origin": str(self.navigation_origin_combo.currentData() or "manual"),
            "navigation_manual_system": self.navigation_manual_edit.text().strip().upper(),
            "navigation_temporary_destination": self.navigation_temporary_destination_edit.text().strip().upper(),
            "navigation_jdc_level": int(self.navigation_jdc_combo.currentData() or 5),
            "navigation_jump_profile": str(self.navigation_jump_profile_combo.currentData() or "gates"),
            "navigation_jump_ship": str(self.fuel_ship_combo.currentData() or ""),
            "escalation_jump_profile": str(self.escalation_jump_profile_combo.currentData() or "gates"),
            "escalation_jump_ship": str(self.escalation_ship_combo.currentData() or ""),
            "escalation_jdc_level": int(self.escalation_jdc_combo.currentData() or 5),
            "escalation_jump_fuel_conservation_level": int(self.escalation_jfc_combo.currentData() or 5),
            "escalation_use_conduit": self.escalation_conduit_checkbox.isChecked(),
            "escalation_origin_character_id": self.escalation_origin_character_combo.currentData(),
            "escalation_destination_character_id": self.escalation_destination_character_combo.currentData(),
            "escalation_gate_use_ansiblex": self.ansiblex_use_checkbox.isChecked(),
            "escalation_jump_hybrid_use_ansiblex": self.escalation_jump_ansiblex_checkbox.isChecked(),
            "escalation_jump_hybrid_use_regional_gates": self.escalation_regional_gates_checkbox.isChecked(),
            "escalation_jump_hybrid_max_normal_gates": int(self.ansiblex_max_gates_combo.currentData() or 0),
            "escalation_pharolux_waypoint_distance": int(self.escalation_pharolux_distance_combo.currentData() or 0),
            "route_gate_use_ansiblex": self.route_ansiblex_use_checkbox.isChecked(),
            "route_use_thera_turnur": self.route_wormhole_use_checkbox.isChecked(),
            "route_use_pathfinder_wormholes": self.route_pathfinder_use_checkbox.isChecked(),
            "route_persist_on_close": self.route_persist_checkbox.isChecked(),
            "route_jump_hybrid_use_ansiblex": self.route_jump_ansiblex_checkbox.isChecked(),
            "route_jump_hybrid_use_regional_gates": self.route_regional_gates_checkbox.isChecked(),
            "route_jump_hybrid_max_normal_gates": int(self.route_max_gates_combo.currentData() or 0),
            "route_pharolux_waypoint_distance": int(self.route_pharolux_distance_combo.currentData() or 0),
            "route_use_pharolux": self.route_use_pharolux_checkbox.isChecked(),
            "escalation_use_pharolux": self.escalation_use_pharolux_checkbox.isChecked(),
            # Compatibility aliases for older portable exports.
            "escalation_navigation_use_ansiblex": self.ansiblex_use_checkbox.isChecked(),
            "escalation_navigation_max_normal_gates": int(self.ansiblex_max_gates_combo.currentData() or 0),
            "route_navigation_use_ansiblex": self.route_ansiblex_use_checkbox.isChecked(),
            "route_navigation_max_normal_gates": int(self.route_max_gates_combo.currentData() or 0),
            "navigation_black_ops_ship": str(
                self.fuel_ship_combo.currentData() or "Redeemer"
            ),
            "navigation_fuel_consumption_overrides": self._fuel_consumption_overrides(),
            "navigation_jump_fuel_conservation_level": int(
                self.fuel_jfc_combo.currentData() or 0
            ),
            "navigation_jump_freighters_level": int(
                self.fuel_jump_freighters_combo.currentData() or 0
            ),
            "navigation_conduit_passengers": 1 if self.fuel_conduit_checkbox.isChecked() else 0,
            "navigation_use_conduit": self.fuel_conduit_checkbox.isChecked(),
            "navigation_isotope_prices": self._isotope_prices(),
            "rule_summary_expanded": self.summary_toggle_button.isChecked(),
            "esi_panel_expanded": self.esi_toggle_button.isChecked(),
            "settings_panel_expanded": self.app_settings_toggle.isChecked(),
            "detached_map_handles_visible": self.map_handles_checkbox.isChecked(),
            "hybrid_route_warning_enabled": self.route_hybrid_warning_checkbox.isChecked(),
            "route_mode_tip_enabled": self.route_mode_tip_checkbox.isChecked(),
            "ui_splitter_sizes": {
                name: splitter.sizes()
                for name, splitter in self._named_splitters().items()
            },
            "ui_responsive_scale": round(self._last_responsive_scale, 4),
            "window_geometry": geometry,
        })
        self.config.save()

    def save_and_rebuild(self) -> None:
        self.save_settings()
        self.rebuild_matcher()
        self.statusBar().showMessage(self.tr("filters_saved"), 3000)
        if self.monitoring:
            self.restart_monitoring()
        else:
            self._try_finish_market_setup()

    def toggle_rule_summary(self, expanded: bool) -> None:
        self.summary_group.setVisible(bool(expanded))
        self.summary_toggle_button.setArrowType(
            Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow
        )
        if not self._restoring_settings:
            self.config.set("rule_summary_expanded", bool(expanded))

    def toggle_esi_panel(self, expanded: bool) -> None:
        self.esi_toggle_button.setArrowType(
            Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow
        )
        if expanded:
            self.esi_settings_dialog.setWindowTitle(self.tr("esi_group"))
            self.esi_settings_dialog.show(); self.esi_settings_dialog.raise_(); self.esi_settings_dialog.activateWindow()
        else:
            self.esi_settings_dialog.hide()
        if not self._restoring_settings:
            self.config.set("esi_panel_expanded", bool(expanded))

    def toggle_settings_panel(self, expanded: bool) -> None:
        self.app_settings_toggle.setArrowType(
            Qt.ArrowType.DownArrow if expanded else Qt.ArrowType.RightArrow
        )
        if expanded:
            self.global_settings_dialog.setWindowTitle(self.tr("settings_group"))
            self.global_settings_dialog.show(); self.global_settings_dialog.raise_(); self.global_settings_dialog.activateWindow()
        else:
            self.global_settings_dialog.hide()
        if not self._restoring_settings:
            self.config.set("settings_panel_expanded", bool(expanded))

    def toggle_monitoring(self) -> None:
        if self.monitoring:
            self.stop_monitoring()
            return

        market_channels = self.selected_channels()
        intel_channels = self.selected_intel_channels()
        if not market_channels and not intel_channels:
            # Clicking Start with no configured source should lead the user to
            # the missing setting instead of silently staying stopped.
            self._market_setup_channel_dialog_pending = True
            self._market_setup_waiting_for_target = False
            self.statusBar().showMessage(self.tr("market_setup_choose_channel"), 8000)
            self.show_monitor_settings()
            return

        if market_channels:
            self.save_settings()
            self.rebuild_matcher()
            if not self.matcher.targets:
                self._market_setup_waiting_for_target = True
                self._show_market_setup_rules()
                return

        self.start_monitoring()

    def _show_market_setup_rules(self) -> None:
        """Take a channel-configured user directly to the missing market target."""
        self.tabs.setCurrentIndex(self.planner_tab_index)
        self.planner_tabs.setCurrentIndex(self.regions_filters_planner_tab_index)
        self.market_rules_tabs.setCurrentIndex(0)
        message = self.tr("market_setup_choose_region")
        self.statusBar().showMessage(message, 10_000)
        self.show_toast(message, 6500)

    def _on_monitor_settings_closed(self, _result: int) -> None:
        if not self._market_setup_channel_dialog_pending:
            return
        self._market_setup_channel_dialog_pending = False
        if not self.selected_channels():
            self.statusBar().showMessage(self.tr("market_setup_choose_channel"), 8000)
            return

        self.save_settings()
        self.rebuild_matcher()
        self._market_setup_waiting_for_target = True
        # Always show where the region/filter lives after the guided channel
        # selection. If a valid target was already saved, monitoring starts
        # immediately after the tab switch instead of asking twice.
        self._show_market_setup_rules()
        self._try_finish_market_setup()

    def _try_finish_market_setup(self) -> None:
        if not self._market_setup_waiting_for_target or self.monitoring:
            return
        if not self.selected_channels() or not self.matcher.targets:
            return
        self._market_setup_waiting_for_target = False
        QTimer.singleShot(0, self.start_monitoring)

    def on_start_windows_toggled(self, enabled: bool) -> None:
        success, error = set_start_with_windows(enabled)
        if not success:
            self.start_windows_checkbox.blockSignals(True)
            self.start_windows_checkbox.setChecked(not enabled)
            self.start_windows_checkbox.blockSignals(False)
            message = self.tr("autostart_windows_only") if error == "unsupported_platform" else error
            QMessageBox.warning(self, self.tr("autostart_title"), message)
        self.save_settings()

    def open_donate_link(self) -> None:
        QDesktopServices.openUrl(QUrl(DONATE_URL))

    # ---------------------------- Help ----------------------------
    def show_help(self, topic: str) -> None:
        title_key = f"help_{topic}_title"
        body_key = f"help_{topic}_body"
        QMessageBox.information(self, self.tr(title_key), self.tr(body_key))

    def show_toast(self, text: str, duration_ms: int = 4200) -> None:
        self.toast_label.setText(text)
        self.toast_label.adjustSize()
        central = self.centralWidget()
        x = max(18, central.width() - self.toast_label.width() - 22)
        y = max(18, central.height() - self.toast_label.height() - 22)
        self.toast_label.move(x, y)
        self.toast_label.show()
        self.toast_label.raise_()
        self.toast_timer.start(duration_ms)

    def toggle_advanced_panel(self) -> None:
        if self.universe_dialog.isVisible():
            self.universe_dialog.hide()
            return
        self.universe_dialog.show()
        self.universe_dialog.raise_()
        self.universe_dialog.activateWindow()

    # ---------------------------- Channels ----------------------------
    def choose_chatlogs_folder(self) -> None:
        initial = str(self.chatlogs_dir or Path.home())
        selected = QFileDialog.getExistingDirectory(self, self.tr("choose_chatlogs_title"), initial)
        if selected:
            self.config.set("chatlogs_path", selected)
            self.refresh_channels()

    def refresh_channels(self) -> None:
        if self.channel_table.rowCount():
            self.save_settings()
        preferred = self.config.get("chatlogs_path", "")
        self.chatlogs_dir = find_chatlogs_directory(preferred)
        if self.chatlogs_dir is None:
            self.channels = {}
            self.chatlogs_path_edit.clear()
            self.populate_channel_table()
            self.populate_intel_channels()
            self.refresh_buyer_character_options()
            self.statusBar().showMessage(self.tr("chatlogs_not_found"))
            return

        self.chatlogs_path_edit.setText(str(self.chatlogs_dir))
        self.channels = discover_channels(self.chatlogs_dir)
        self.populate_channel_table()
        self.populate_intel_channels()
        if self.channels:
            self.statusBar().showMessage(self.tr("channels_detected", count=len(self.channels)), 3000)
        else:
            self.statusBar().showMessage(self.tr("no_channels"))
        self.update_rule_summary()
        self.refresh_buyer_character_options()
        if self.monitoring:
            self.restart_monitoring()

    def populate_channel_table(self) -> None:
        profiles = self.config.get("channel_profiles", {})
        if not isinstance(profiles, dict):
            profiles = {}
        self._loading_channels = True
        self.channel_table.blockSignals(True)
        self.channel_table.setRowCount(0)
        self.channel_sound_widgets.clear()
        self.channel_custom_paths.clear()

        visible_channels = [
            channel
            for channel, path in self.channels.items()
            if self.show_private_channels_checkbox.isChecked() or not is_private_chat_log(path)
        ]
        for row, channel in enumerate(visible_channels):
            profile = profiles.get(channel, {}) if isinstance(profiles.get(channel, {}), dict) else {}
            self.channel_table.insertRow(row)
            monitor_item = QTableWidgetItem()
            monitor_item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsUserCheckable)
            monitor_item.setCheckState(Qt.CheckState.Checked if profile.get("enabled", False) else Qt.CheckState.Unchecked)
            monitor_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.channel_table.setItem(row, 0, monitor_item)
            self.channel_table.setItem(row, 1, QTableWidgetItem(channel))

            preset = str(profile.get("sound_preset", self.config.get("market_default_sound_preset", "coin_insert")) or "coin_insert")
            if preset not in SOUND_PRESETS:
                preset = "coin_insert"
            custom_path = str(profile.get("custom_sound_path", "") or "")
            self.channel_custom_paths[channel] = custom_path

            combo = ClickOnlyComboBox()
            self._populate_sound_combo(combo, preset)
            combo.currentIndexChanged.connect(lambda _index, name=channel: self.on_channel_sound_changed(name))
            self.channel_table.setCellWidget(row, 2, combo)

            custom_button = QPushButton()
            custom_button.clicked.connect(lambda _checked=False, name=channel: self.choose_custom_sound(name))
            self.channel_table.setCellWidget(row, 3, custom_button)

            test_button = QPushButton(self.tr("play"))
            test_button.clicked.connect(lambda _checked=False, name=channel: self.test_channel_sound(name))
            self.channel_table.setCellWidget(row, 4, test_button)

            self.channel_sound_widgets[channel] = {"combo": combo, "custom": custom_button, "test": test_button}
            self._update_custom_button(channel)

        self.channel_table.blockSignals(False)
        self._loading_channels = False
        self.update_rule_summary()

    def on_show_private_channels_toggled(self, enabled: bool) -> None:
        self.config.set("show_private_channels", bool(enabled))
        self.populate_channel_table()

    def clear_private_channel_profiles(self) -> None:
        private_channels = {
            channel for channel, path in self.channels.items() if is_private_chat_log(path)
        }
        profiles = self.config.get("channel_profiles", {})
        if isinstance(profiles, dict):
            self.config.data["channel_profiles"] = {
                name: profile for name, profile in profiles.items() if name not in private_channels
            }
        self.show_private_channels_checkbox.setChecked(False)
        self.config.save()
        self.populate_channel_table()
        self.statusBar().showMessage(
            self.tr("private_channels_cleared", count=len(private_channels)),
            5000,
        )

    def _populate_sound_combo(self, combo: QComboBox, selected: str = "default") -> None:
        combo.blockSignals(True)
        combo.clear()
        combo.addItem(self.tr("sound_default"), "default")
        combo.addItem(self.tr("sound_money"), "money")
        combo.addItem(self.tr("sound_coin_insert"), "coin_insert")
        combo.addItem(self.tr("sound_siren"), "siren")
        combo.addItem(self.tr("sound_fart"), "fart")
        combo.addItem(self.tr("sound_quick_adventure"), "quick_adventure")
        combo.addItem(self.tr("sound_twenty_minutes"), "twenty_minutes")
        combo.addItem(self.tr("sound_custom"), "custom")
        index = combo.findData(selected)
        combo.setCurrentIndex(max(0, index))
        combo.blockSignals(False)

    def _populate_fleet_spike_sound_combo(
        self, combo: QComboBox, selected: str = "stay_calm"
    ) -> None:
        self._populate_sound_combo(combo, selected)
        custom_index = combo.findData("custom")
        combo.insertItem(max(0, custom_index), self.tr("sound_stay_calm"), "stay_calm")
        index = combo.findData(selected)
        combo.setCurrentIndex(max(0, index))

    def selected_channels(self) -> list[str]:
        selected: list[str] = []
        for row in range(self.channel_table.rowCount()):
            monitor_item = self.channel_table.item(row, 0)
            name_item = self.channel_table.item(row, 1)
            if monitor_item and name_item and monitor_item.checkState() == Qt.CheckState.Checked:
                selected.append(name_item.text())
        return selected

    @staticmethod
    def _intel_channel_matches_pattern(channel: str, pattern: str) -> bool:
        name = str(channel or "").strip().casefold()
        term = str(pattern or "").strip().casefold()
        if not name or not term:
            return False
        if name == term:
            return True
        # Channel filters are name prefixes, not arbitrary substrings. Thus
        # "east" matches "east.imperium", but never unrelated names that only
        # happen to contain those letters in the middle.
        return any(
            name.startswith(term + separator)
            for separator in (".", "-", "_", " ")
        )

    def _on_intel_channel_patterns_changed(self) -> None:
        if self._restoring_settings:
            return
        values = list(normalize_terms(self.intel_channel_patterns_edit.toPlainText()))
        self.config.set("intel_channel_patterns", values)
        self.populate_intel_channels()

    def populate_intel_channels(self, *_args: object) -> None:
        if not hasattr(self, "intel_channel_list"):
            return
        configured = self.config.get("intel_selected_channels", [])
        selected = {
            str(value) for value in configured if str(value).strip()
        } if isinstance(configured, list) else set()
        # Preserve unsaved check changes while a filter is being typed.
        for index in range(self.intel_channel_list.count()):
            item = self.intel_channel_list.item(index)
            if item.checkState() == Qt.CheckState.Checked:
                selected.add(str(item.data(Qt.ItemDataRole.UserRole) or item.text()))

        patterns = normalize_terms(
            self.intel_channel_patterns_edit.toPlainText()
            if hasattr(self, "intel_channel_patterns_edit")
            else self.config.get("intel_channel_patterns", ["int", "intel"])
        )
        matching = [
            channel for channel in self.channels
            if not patterns or any(
                self._intel_channel_matches_pattern(channel, pattern)
                for pattern in patterns
            )
        ]
        visible = sorted(set(matching) | selected, key=str.casefold)
        first_setup = False
        self._loading_intel_channels = True
        self.intel_channel_list.blockSignals(True)
        self.intel_channel_list.clear()
        for channel in visible:
            item = QListWidgetItem(channel)
            item.setData(Qt.ItemDataRole.UserRole, channel)
            item.setFlags(
                item.flags()
                | Qt.ItemFlag.ItemIsUserCheckable
                | Qt.ItemFlag.ItemIsEnabled
                | Qt.ItemFlag.ItemIsSelectable
            )
            checked = channel in selected
            item.setCheckState(
                Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
            )
            self.intel_channel_list.addItem(item)
        self.intel_channel_list.blockSignals(False)
        self._loading_intel_channels = False
        self._intel_channels_populated = True
        if first_setup and visible:
            initial = self.selected_intel_channels()
            self.config.set("intel_selected_channels", initial)
            self.config.set("intel_channels_initialized", True)

    def selected_intel_channels(self) -> list[str]:
        if (
            not hasattr(self, "intel_channel_list")
            or not bool(getattr(self, "_intel_channels_populated", False))
        ):
            raw = self.config.get("intel_selected_channels", [])
            return [str(value) for value in raw] if isinstance(raw, list) else []
        selected: list[str] = []
        for index in range(self.intel_channel_list.count()):
            item = self.intel_channel_list.item(index)
            if item.checkState() == Qt.CheckState.Checked:
                selected.append(str(item.data(Qt.ItemDataRole.UserRole) or item.text()))
        return selected

    def on_intel_channel_selection_changed(self, _item: QListWidgetItem) -> None:
        if self._loading_intel_channels:
            return
        self.config.set("intel_selected_channels", self.selected_intel_channels())
        self.config.set("intel_channels_initialized", True)
        if self.monitoring:
            self.restart_monitoring()

    def refresh_intel_character_options(self) -> None:
        if not hasattr(self, "intel_character_list"):
            return
        characters = self._esi_characters()
        configured = self.config.get("intel_danger_character_ids", [])
        selected: set[int] = set()
        if isinstance(configured, list):
            for value in configured:
                try:
                    selected.add(int(value))
                except (TypeError, ValueError):
                    continue
        first_setup = (
            not selected
            and bool(characters)
            and not bool(self.config.get("intel_characters_initialized", False))
        )
        if first_setup:
            selected = {
                int(item.get("character_id", 0) or 0)
                for item in characters
                if int(item.get("character_id", 0) or 0)
            }
            self.config.set("intel_danger_character_ids", sorted(selected))
            self.config.set("intel_characters_initialized", True)

        self._loading_intel_characters = True
        self.intel_character_list.blockSignals(True)
        self.intel_character_list.clear()
        for character in characters:
            character_id = int(character.get("character_id", 0) or 0)
            name = str(character.get("name", "") or character_id)
            system = str(character.get("current_system_name", "") or "").upper()
            label = f"{name} · {system}" if system else name
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, character_id)
            item.setFlags(
                item.flags()
                | Qt.ItemFlag.ItemIsUserCheckable
                | Qt.ItemFlag.ItemIsEnabled
                | Qt.ItemFlag.ItemIsSelectable
            )
            item.setCheckState(
                Qt.CheckState.Checked
                if character_id in selected
                else Qt.CheckState.Unchecked
            )
            self.intel_character_list.addItem(item)
        self.intel_character_list.blockSignals(False)
        if hasattr(self, "intel_jump_character_combo"):
            selected_range = (
                self.intel_jump_character_combo.currentData()
                or self.config.get("intel_jump_range_character_id", 0)
            )
            self.intel_jump_character_combo.blockSignals(True)
            self.intel_jump_character_combo.clear()
            self.intel_jump_character_combo.addItem(self.tr("map_no_character"), 0)
            for character in characters:
                character_id = int(character.get("character_id", 0) or 0)
                if character_id:
                    self.intel_jump_character_combo.addItem(
                        str(character.get("name", "") or character_id), character_id
                    )
            index = self.intel_jump_character_combo.findData(selected_range)
            self.intel_jump_character_combo.setCurrentIndex(max(0, index))
            self.intel_jump_character_combo.blockSignals(False)
            profile_key = str(self.intel_jump_profile_combo.currentData() or "black_ops")
            jdc_level = int(self.intel_jump_jdc_combo.currentData() or 5)
            maximum = jump_profile_range_ly(profile_key, jdc_level)
            self.intel_jump_range_value_label.setText(
                self.tr("intel_jump_range_value", range=f"{maximum:.2f}")
            )
        self._loading_intel_characters = False

    def selected_intel_character_ids(self) -> set[int]:
        result: set[int] = set()
        if not hasattr(self, "intel_character_list"):
            raw = self.config.get("intel_danger_character_ids", [])
            if isinstance(raw, list):
                for value in raw:
                    try:
                        result.add(int(value))
                    except (TypeError, ValueError):
                        continue
            return result
        for index in range(self.intel_character_list.count()):
            item = self.intel_character_list.item(index)
            if item.checkState() != Qt.CheckState.Checked:
                continue
            try:
                result.add(int(item.data(Qt.ItemDataRole.UserRole)))
            except (TypeError, ValueError):
                continue
        return result

    def on_intel_character_selection_changed(self, _item: QListWidgetItem) -> None:
        if self._loading_intel_characters:
            return
        self.config.set(
            "intel_danger_character_ids",
            sorted(self.selected_intel_character_ids()),
        )
        self.config.set("intel_characters_initialized", True)
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

    def on_intel_settings_changed(self, *_args: object) -> None:
        if self._restoring_settings:
            return
        profile_key = str(self.intel_jump_profile_combo.currentData() or "black_ops")
        jdc_level = int(self.intel_jump_jdc_combo.currentData() or 5)
        self.config.data.update({
            "intel_danger_jumps": int(self.intel_danger_jumps_combo.currentData() or 4),
            "intel_jump_profile": profile_key,
            "intel_jump_jdc": jdc_level,
            "intel_jump_range_character_id": int(self.intel_jump_character_combo.currentData() or 0),
        })
        self.config.save()
        maximum = jump_profile_range_ly(profile_key, jdc_level)
        self.intel_jump_range_value_label.setText(
            self.tr("intel_jump_range_value", range=f"{maximum:.2f}")
        )
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

    def _queue_intel_settings_autosave(self, *_args: object) -> None:
        if self._restoring_settings:
            return
        if hasattr(self, "_intel_autosave_timer"):
            self._intel_autosave_timer.start()

    def _save_intel_settings_automatic(self) -> None:
        if self._restoring_settings:
            return
        self.config.data.update({
            "intel_channel_patterns": list(normalize_terms(self.intel_channel_patterns_edit.toPlainText())),
            "intel_selected_channels": self.selected_intel_channels(),
            "intel_triggers": list(normalize_terms(self.intel_triggers_edit.toPlainText())),
            "intel_clear_markers": list(normalize_terms(self.intel_clear_edit.toPlainText())),
            "intel_ignore_markers": list(normalize_terms(self.intel_ignore_edit.toPlainText())),
            "intel_always_triggers": list(normalize_terms(self.intel_always_edit.toPlainText())),
            "intel_danger_character_ids": sorted(self.selected_intel_character_ids()),
            "intel_danger_jumps": int(self.intel_danger_jumps_combo.currentData() or 4),
            "intel_sound_preset": str(self.intel_sound_combo.currentData() or "siren"),
            "intel_custom_sound_path": str(self.config.get("intel_custom_sound_path", "") or ""),
        })
        self.config.save()

    def update_intel_custom_sound_button(self) -> None:
        if not hasattr(self, "intel_custom_sound_button"):
            return
        custom_path = str(self.config.get("intel_custom_sound_path", "") or "")
        self.intel_custom_sound_button.setEnabled(True)
        self.intel_custom_sound_button.setText(
            self.tr("change_audio") if custom_path else self.tr("choose_audio")
        )
        self.intel_custom_sound_button.setToolTip(
            custom_path or self.tr("custom_not_selected")
        )

    def choose_intel_custom_sound(self) -> None:
        current = str(self.config.get("intel_custom_sound_path", "") or "")
        selected, _filter = QFileDialog.getOpenFileName(
            self,
            self.tr("choose_sound_title"),
            str(Path(current).parent if current else Path.home()),
            self.tr("audio_filter"),
        )
        if not selected:
            return
        self.config.set("intel_custom_sound_path", selected)
        index = self.intel_sound_combo.findData("custom")
        self.intel_sound_combo.setCurrentIndex(max(0, index))
        self.update_intel_custom_sound_button()

    def test_intel_sound(self) -> None:
        preset = str(self.intel_sound_combo.currentData() or "siren")
        custom = str(self.config.get("intel_custom_sound_path", "") or "")
        self.sound_manager.play(
            preset, custom, volume=self.intel_alert_volume()
        )

    def update_wormhole_custom_button(self, *_args: object) -> None:
        if not hasattr(self, "wormhole_custom_button"):
            return
        path = str(self.config.get("wormhole_alert_custom_path", "") or "")
        is_custom = str(self.wormhole_sound_combo.currentData() or "") == "custom"
        self.wormhole_custom_button.setEnabled(is_custom)
        self.wormhole_custom_button.setText(
            self.tr("change_audio") if path else self.tr("choose_audio")
        )
        self.wormhole_custom_button.setToolTip(path or self.tr("custom_not_selected"))

    def save_wormhole_alert_settings(self, *_args: object) -> None:
        if not hasattr(self, "wormhole_sound_combo"):
            return
        self.config.data.update({
            "wormhole_alert_enabled": self.wormhole_alert_enabled_checkbox.isChecked(),
            "wormhole_alert_sound_preset": str(self.wormhole_sound_combo.currentData() or "siren"),
        })
        self.config.save()
        self.update_wormhole_custom_button()

    def choose_wormhole_custom_sound(self) -> None:
        current = str(self.config.get("wormhole_alert_custom_path", "") or "")
        selected, _filter = QFileDialog.getOpenFileName(
            self,
            self.tr("choose_sound_title"),
            str(Path(current).parent if current else Path.home()),
            self.tr("audio_filter"),
        )
        if not selected:
            return
        self.config.set("wormhole_alert_custom_path", selected)
        self.wormhole_sound_combo.setCurrentIndex(
            max(0, self.wormhole_sound_combo.findData("custom"))
        )
        self.update_wormhole_custom_button()

    def test_wormhole_sound(self) -> None:
        preset = str(self.wormhole_sound_combo.currentData() or "siren")
        custom = str(self.config.get("wormhole_alert_custom_path", "") or "")
        self.sound_manager.play(
            preset, custom, volume=self.wormhole_alert_volume()
        )

    def show_intel_extras(self) -> None:
        self.update_fleet_spike_region_controls()
        self.intel_extras_dialog.show()
        self.intel_extras_dialog.raise_()
        self.intel_extras_dialog.activateWindow()

    def _fleet_spike_region(self) -> str:
        mode = (
            str(self.fleet_spike_region_mode_combo.currentData() or "current")
            if hasattr(self, "fleet_spike_region_mode_combo")
            else str(self.config.get("fleet_spike_region_mode", "current") or "current")
        )
        if mode == "manual":
            region = (
                str(self.fleet_spike_manual_region_combo.currentData() or "")
                if hasattr(self, "fleet_spike_manual_region_combo")
                else str(self.config.get("fleet_spike_manual_region", "") or "")
            )
            if region:
                return region

        # This method is called while the Intel tab is being built, before
        # MapToolWidget exists. Resolve the active character through the ESI
        # cache and the universe database first, both of which are initialized
        # before _build_ui().
        character = self._active_esi_character()
        system = str((character or {}).get("current_system_name", "") or "").strip().upper()
        region = self.universe.system_to_region.get(system, "") if system else ""
        if region:
            return region

        # Once the map exists, its current region remains a useful fallback.
        # getattr keeps startup safe when this method is called during tab build.
        map_tool = getattr(self, "map_tool", None)
        if map_tool is not None:
            map_data = getattr(map_tool, "data", None)
            if system and map_data is not None:
                region = str(map_data.system_region(system) or "")
                if region:
                    return region
            region_combo = getattr(map_tool, "region_combo", None)
            map_region = str(region_combo.currentData() or "") if region_combo is not None else ""
            if map_region and map_region != "__universe__":
                return map_region

        return next(iter(sorted(self._selected_region_names, key=str.casefold)), "")

    def update_fleet_spike_region_controls(self, *_args: object) -> None:
        if not hasattr(self, "fleet_spike_region_mode_combo"):
            return
        manual = str(self.fleet_spike_region_mode_combo.currentData() or "current") == "manual"
        self.fleet_spike_manual_region_label.setVisible(manual)
        self.fleet_spike_manual_region_combo.setVisible(manual)
        region = self._fleet_spike_region() or self.tr("fleet_spike_region_unavailable")
        self.fleet_spike_hint_label.setText(
            self.tr("fleet_spike_hint", region=region)
        )

    def save_fleet_spike_settings(self, *_args: object) -> None:
        if not hasattr(self, "fleet_spike_enabled_checkbox"):
            return
        self.config.data.update({
            "fleet_spike_trigger_enabled": self.fleet_spike_enabled_checkbox.isChecked(),
            "fleet_spike_minimum": self.fleet_spike_minimum_spin.value(),
            "fleet_spike_sound": str(self.fleet_spike_sound_combo.currentData() or "stay_calm"),
            "fleet_spike_region_mode": str(self.fleet_spike_region_mode_combo.currentData() or "current"),
            "fleet_spike_manual_region": str(self.fleet_spike_manual_region_combo.currentData() or ""),
        })
        self.config.save()
        self.update_fleet_spike_custom_button()
        self.update_fleet_spike_region_controls()

    def update_fleet_spike_custom_button(self, *_args: object) -> None:
        if not hasattr(self, "fleet_spike_custom_button"):
            return
        path = str(self.config.get("fleet_spike_custom_sound_path", "") or "")
        is_custom = str(self.fleet_spike_sound_combo.currentData() or "") == "custom"
        self.fleet_spike_custom_button.setEnabled(is_custom)
        self.fleet_spike_custom_button.setText(
            self.tr("change_audio") if path else self.tr("choose_audio")
        )
        self.fleet_spike_custom_button.setToolTip(path or self.tr("custom_not_selected"))

    def choose_fleet_spike_custom_sound(self) -> None:
        current = str(self.config.get("fleet_spike_custom_sound_path", "") or "")
        selected, _filter = QFileDialog.getOpenFileName(
            self,
            self.tr("choose_sound_title"),
            str(Path(current).parent if current else Path.home()),
            self.tr("audio_filter"),
        )
        if not selected:
            return
        self.config.set("fleet_spike_custom_sound_path", selected)
        self.fleet_spike_sound_combo.setCurrentIndex(
            max(0, self.fleet_spike_sound_combo.findData("custom"))
        )
        self.update_fleet_spike_custom_button()

    def test_fleet_spike_sound(self) -> None:
        preset = str(self.fleet_spike_sound_combo.currentData() or "stay_calm")
        custom = str(self.config.get("fleet_spike_custom_sound_path", "") or "")
        self.sound_manager.play(preset, custom, volume=self.intel_alert_volume())

    def _maybe_trigger_fleet_spike(self, message: ChatMessage) -> None:
        if not bool(self.config.get("fleet_spike_trigger_enabled", True)):
            return
        cooldown = max(300, int(self.config.get("fleet_spike_cooldown_seconds", 300) or 300))
        now = time.monotonic()
        if now - self._fleet_spike_last_alert_monotonic < cooldown:
            return
        region = self._fleet_spike_region()
        if not region:
            return
        match = detect_regional_fleet_spike(
            message.text,
            self.universe.system_to_region,
            region=region,
            minimum_count=int(self.config.get("fleet_spike_minimum", 60) or 60),
        )
        if match is None or not self._claim_alert_cooldown("intel"):
            return
        preset = str(self.config.get("fleet_spike_sound", "stay_calm") or "stay_calm")
        custom = str(self.config.get("fleet_spike_custom_sound_path", "") or "")
        self.sound_manager.play(preset, custom, volume=self.intel_alert_volume())
        self._fleet_spike_last_alert_monotonic = now
        self.statusBar().showMessage(
            self.tr("fleet_spike_alert", system=match.system, count=match.count),
            10_000,
        )

    def _on_escalation_alarm_settings_changed(self, *_args: object) -> None:
        if not hasattr(self, "escalation_alarm_enabled_checkbox"):
            return
        warning = self.escalation_alarm_warning_minutes.value()
        urgent = self.escalation_alarm_urgent_minutes.value()
        if urgent > warning:
            self.escalation_alarm_urgent_minutes.blockSignals(True)
            self.escalation_alarm_urgent_minutes.setValue(warning)
            self.escalation_alarm_urgent_minutes.blockSignals(False)
            urgent = warning
        self.config.data.update({
            "escalation_alarm_enabled": self.escalation_alarm_enabled_checkbox.isChecked(),
            "escalation_alarm_warning_minutes": warning,
            "escalation_alarm_urgent_minutes": urgent,
            "escalation_alarm_warning_muted": self.escalation_alarm_warning_muted.isChecked(),
            "escalation_alarm_urgent_muted": self.escalation_alarm_urgent_muted.isChecked(),
            "escalation_alarm_warning_sound": str(
                self.escalation_alarm_warning_sound.currentData() or "quick_adventure"
            ),
            "escalation_alarm_urgent_sound": str(
                self.escalation_alarm_urgent_sound.currentData() or "twenty_minutes"
            ),
        })
        self.config.save()
        self._update_escalation_alarm_custom_buttons()

    def _update_escalation_alarm_custom_buttons(self, *_args: object) -> None:
        for level in ("warning", "urgent"):
            combo = getattr(self, f"escalation_alarm_{level}_sound", None)
            button = getattr(self, f"escalation_alarm_{level}_custom_button", None)
            if not isinstance(combo, QComboBox) or not isinstance(button, QPushButton):
                continue
            path = str(self.config.get(f"escalation_alarm_{level}_custom_path", "") or "")
            button.setEnabled(str(combo.currentData() or "") == "custom")
            button.setText(self.tr("change_audio") if path else self.tr("choose_audio"))
            button.setToolTip(path or self.tr("custom_not_selected"))

    def choose_escalation_alarm_custom_sound(self, level: str) -> None:
        key = "urgent" if level == "urgent" else "warning"
        current = str(self.config.get(f"escalation_alarm_{key}_custom_path", "") or "")
        selected, _filter = QFileDialog.getOpenFileName(
            self,
            self.tr("choose_sound_title"),
            str(Path(current).parent if current else Path.home()),
            self.tr("audio_filter"),
        )
        if not selected:
            return
        self.config.set(f"escalation_alarm_{key}_custom_path", selected)
        combo = getattr(self, f"escalation_alarm_{key}_sound")
        combo.setCurrentIndex(max(0, combo.findData("custom")))
        self._update_escalation_alarm_custom_buttons()

    def test_escalation_alarm_sound(self, level: str) -> None:
        key = "urgent" if level == "urgent" else "warning"
        combo = getattr(self, f"escalation_alarm_{key}_sound")
        preset = str(combo.currentData() or (
            "twenty_minutes" if key == "urgent" else "quick_adventure"
        ))
        custom = str(self.config.get(f"escalation_alarm_{key}_custom_path", "") or "")
        self.sound_manager.play(preset, custom, volume=self.market_alert_volume())

    def _check_escalation_expiry_alarms(self) -> None:
        if not bool(self.config.get("escalation_alarm_enabled", True)):
            return
        raw_notified = self.config.get("escalation_alarm_notified", {})
        notified = dict(raw_notified) if isinstance(raw_notified, dict) else {}
        entries = self._my_escalations()
        due = due_escalation_alarm(
            entries,
            notified,
            now=datetime.now(),
            warning_minutes=int(self.config.get("escalation_alarm_warning_minutes", 60) or 60),
            urgent_minutes=int(self.config.get("escalation_alarm_urgent_minutes", 30) or 30),
        )
        if due is None:
            return
        identifier, level, seconds = due
        if bool(self.config.get(f"escalation_alarm_{level}_muted", False)):
            return
        entry = next(
            (item for item in entries if str(item.get("id", "") or "") == identifier),
            {},
        )
        default_preset = "twenty_minutes" if level == "urgent" else "quick_adventure"
        preset = str(self.config.get(f"escalation_alarm_{level}_sound", default_preset) or default_preset)
        custom = str(self.config.get(f"escalation_alarm_{level}_custom_path", "") or "")
        self.sound_manager.play(preset, custom, volume=self.market_alert_volume())
        previous = notified.get(identifier, {})
        state = dict(previous) if isinstance(previous, dict) else {}
        state[level] = True
        if level == "urgent":
            state["warning"] = True
        notified[identifier] = state
        active_ids = {
            str(item.get("id", "") or "") for item in entries if str(item.get("id", "") or "")
        }
        notified = {key: value for key, value in notified.items() if key in active_ids}
        self.config.set("escalation_alarm_notified", notified)
        self.statusBar().showMessage(
            self.tr(
                "escalation_alarm_status",
                system=str(entry.get("system", "") or "—"),
                minutes=max(1, (seconds + 59) // 60),
            ),
            10_000,
        )

    def on_channel_item_changed(self, item: QTableWidgetItem) -> None:
        if self._loading_channels or item.column() != 0:
            return
        self.save_settings()
        self.update_rule_summary()
        if self.monitoring:
            self.restart_monitoring()

    def on_channel_sound_changed(self, channel: str) -> None:
        self._update_custom_button(channel)
        self.save_settings()

    def _update_custom_button(self, channel: str) -> None:
        widgets = self.channel_sound_widgets.get(channel, {})
        combo = widgets.get("combo")
        button = widgets.get("custom")
        if not isinstance(combo, QComboBox) or not isinstance(button, QPushButton):
            return
        custom_path = self.channel_custom_paths.get(channel, "")
        is_custom = combo.currentData() == "custom"
        button.setEnabled(is_custom)
        button.setText(self.tr("change_audio") if custom_path else self.tr("choose_audio"))
        button.setToolTip(custom_path or self.tr("custom_not_selected"))

    def choose_custom_sound(self, channel: str) -> None:
        current = self.channel_custom_paths.get(channel, "")
        selected, _ = QFileDialog.getOpenFileName(
            self,
            self.tr("choose_sound_title"),
            str(Path(current).parent if current else Path.home()),
            self.tr("audio_filter"),
        )
        if not selected:
            return
        self.channel_custom_paths[channel] = selected
        widgets = self.channel_sound_widgets.get(channel, {})
        combo = widgets.get("combo")
        if isinstance(combo, QComboBox):
            index = combo.findData("custom")
            combo.setCurrentIndex(index)
        self._update_custom_button(channel)
        self.save_settings()

    def profile_for_channel(self, channel: str) -> tuple[str, str]:
        widgets = self.channel_sound_widgets.get(channel, {})
        combo = widgets.get("combo")
        if isinstance(combo, QComboBox):
            return str(combo.currentData() or "coin_insert"), self.channel_custom_paths.get(channel, "")
        profiles = self.config.get("channel_profiles", {})
        profile = profiles.get(channel, {}) if isinstance(profiles, dict) else {}
        return str(profile.get("sound_preset", self.config.get("market_default_sound_preset", "coin_insert"))), str(profile.get("custom_sound_path", ""))

    def test_channel_sound(self, channel: str) -> None:
        preset, custom = self.profile_for_channel(channel)
        self.sound_manager.play(
            preset, custom, volume=self.market_alert_volume()
        )

    def test_selected_sound(self) -> None:
        channels = self.selected_channels()
        if channels:
            self.test_channel_sound(channels[0])
        else:
            self.sound_manager.play(
                "coin_insert", volume=self.market_alert_volume()
            )

    # ---------------------------- Universe ----------------------------
    def finish_startup(self) -> None:
        start_monitor = bool(self.config.get("monitor_on_start", False))
        if not self.selected_regions():
            self.tabs.setCurrentIndex(self.planner_tab_index)
            self.planner_tabs.setCurrentIndex(3)
            self.market_rules_tabs.setCurrentIndex(0)
        if self._universe_update_due():
            self._start_monitor_after_map_update = start_monitor
            if hasattr(self, "navigation_status_label"):
                self.navigation_status_label.setText(
                    self.tr("navigation_map_updating_automatically")
                )
            self.update_universe()
        elif start_monitor:
            QTimer.singleShot(0, self.start_monitoring)

    def _universe_update_due(self, maximum_age_days: int = 7) -> bool:
        if not self.universe.navigation_ready:
            return True
        updated_text = str(self.universe.metadata.get("updated_at", "") or "")
        if not updated_text:
            return True
        try:
            updated = datetime.fromisoformat(updated_text.replace("Z", "+00:00"))
            if updated.tzinfo is None:
                updated = updated.replace(tzinfo=timezone.utc)
        except ValueError:
            return True
        return datetime.now(timezone.utc) - updated > timedelta(days=maximum_age_days)

    def stop_map_attention(self) -> None:
        self.map_attention_timer.stop()
        self._map_attention_state = False
        self.update_universe_button.setProperty("attention", False)
        self.update_universe_button.style().unpolish(self.update_universe_button)
        self.update_universe_button.style().polish(self.update_universe_button)

    def toggle_map_attention(self) -> None:
        self._map_attention_state = not self._map_attention_state
        self.update_universe_button.setProperty("attention", self._map_attention_state)
        self.update_universe_button.style().unpolish(self.update_universe_button)
        self.update_universe_button.style().polish(self.update_universe_button)

    def refresh_universe_status(self) -> None:
        if self.universe.ready:
            self.universe_status_label.setText(
                self.tr(
                    "universe_ready",
                    regions=len(self.universe.regions),
                    systems=len(self.universe.system_to_region),
                    updated=str(self.universe.metadata.get("updated_at", "?")),
                )
            )
        else:
            self.universe_status_label.setText(self.tr("universe_missing"))

    def update_universe(self) -> None:
        if self.background_tasks.is_active("universe_update"):
            return
        self.stop_map_attention()
        self.update_universe_button.setEnabled(False)
        self.update_progress.setVisible(True)
        self.update_progress.setValue(0)
        language = str(self.language)

        def task() -> object:
            return download_and_build_universe(
                universe_data_path(),
                progress=lambda value, text: self.background_tasks.post(
                    self.on_update_progress, int(value), str(text)
                ),
                language=language,
                cancelled=lambda: bool(self.quitting),
            )

        self.background_tasks.start(
            "universe_update",
            task,
            on_success=self.on_update_finished,
            on_error=self.on_update_failed,
        )

    def on_update_progress(self, value: int, text: str) -> None:
        self.update_progress.setValue(value)
        self.universe_status_label.setText(text)
        if hasattr(self, "navigation_status_label"):
            self.navigation_status_label.setText(text)

    def on_update_finished(self, _payload: dict) -> None:
        self.universe.load()
        self.stop_map_attention()
        self.update_progress.setValue(100)
        self.update_progress.setVisible(False)
        self.update_universe_button.setEnabled(True)
        self.populate_regions()
        self.rebuild_matcher()
        self.refresh_universe_status()
        if hasattr(self, "navigation_status_label"):
            self.navigation_status_label.setText(self.tr("navigation_map_updated"))
        self.statusBar().showMessage(self.tr("universe_updated"), 5000)
        if self._start_monitor_after_map_update:
            self._start_monitor_after_map_update = False
            QTimer.singleShot(0, self.start_monitoring)
        elif self.monitoring:
            self.restart_monitoring()

    def on_update_failed(self, error: str) -> None:
        self.update_progress.setVisible(False)
        self.update_universe_button.setEnabled(True)
        self.refresh_universe_status()
        if self.quitting:
            return
        if hasattr(self, "navigation_status_label"):
            self.navigation_status_label.setText(
                self.tr("navigation_map_auto_failed", error=error)
            )
        QMessageBox.critical(self, self.tr("universe_error_title"), self.tr("universe_update_failed", error=error))
        if self._start_monitor_after_map_update and self.universe.ready:
            self._start_monitor_after_map_update = False
            QTimer.singleShot(0, self.start_monitoring)

    def _sync_region_selection_cache(self) -> None:
        if self._loading_regions or not hasattr(self, "region_list"):
            return
        cached = {name.casefold(): name for name in self._selected_region_names}
        for index in range(self.region_list.count()):
            item = self.region_list.item(index)
            key = item.text().casefold()
            cached.pop(key, None)
            if item.checkState() == Qt.CheckState.Checked:
                cached[key] = item.text()
        self._selected_region_names = set(cached.values())

    def populate_regions(self) -> None:
        self._sync_region_selection_cache()
        selected = {item.casefold() for item in self._selected_region_names}
        self._loading_regions = True
        self.region_list.clear()
        show_special = self.show_special_regions_checkbox.isChecked()
        for region in self.universe.regions:
            if not show_special and not is_primary_region(region):
                continue
            item = QListWidgetItem(region)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(
                Qt.CheckState.Checked
                if region.casefold() in selected
                else Qt.CheckState.Unchecked
            )
            self.region_list.addItem(item)
        self._loading_regions = False
        self.filter_regions(self.region_search.text())
        self.update_region_count()

    def on_show_special_regions_toggled(self, enabled: bool) -> None:
        self._sync_region_selection_cache()
        self.config.data["selected_regions"] = self.selected_regions()
        self.config.data["show_special_regions"] = bool(enabled)
        self.config.save()
        self.populate_regions()

    def selected_regions(self) -> list[str]:
        self._sync_region_selection_cache()
        return sorted(self._selected_region_names, key=str.casefold)

    def filter_regions(self, text: str) -> None:
        query = text.strip().casefold()
        for index in range(self.region_list.count()):
            item = self.region_list.item(index)
            item.setHidden(bool(query and query not in item.text().casefold()))

    def set_visible_regions_checked(self, checked: bool) -> None:
        self._loading_regions = True
        state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
        for index in range(self.region_list.count()):
            item = self.region_list.item(index)
            if not item.isHidden():
                item.setCheckState(state)
        self._loading_regions = False
        self.on_regions_changed()

    def on_regions_changed(self, _item: QListWidgetItem | None = None) -> None:
        if self._loading_regions:
            return
        self.update_region_count()
        self.save_settings()
        self.rebuild_matcher()
        if self.monitoring:
            self.restart_monitoring()
        else:
            # During the guided setup this is the final required action: as
            # soon as the chosen region creates a valid market target, start.
            self._try_finish_market_setup()

    def update_region_count(self) -> None:
        self.region_count_label.setText(self.tr("regions_selected", count=len(self.selected_regions())))

    # ---------------------------- Filters ----------------------------
    def _store_active_faction_editor(self) -> None:
        if self._loading_faction_profile or not self._active_faction_code:
            return
        self.faction_profiles[self._active_faction_code] = {
            "enabled": self.faction_enabled_checkbox.isChecked(),
            "aliases": split_lines(self.faction_aliases_edit.toPlainText()),
        }

    def _load_active_faction_editor(self) -> None:
        code = str(self.faction_combo.currentData() or "")
        self._active_faction_code = code
        profile = self.faction_profiles.get(
            code,
            deepcopy(DEFAULT_FACTION_FILTERS.get(code, {"enabled": True, "aliases": []})),
        )
        self._loading_faction_profile = True
        self.faction_enabled_checkbox.setChecked(bool(profile.get("enabled", True)))
        aliases = profile.get("aliases", [])
        self.faction_aliases_edit.setPlainText(
            "\n".join(str(alias) for alias in aliases)
            if isinstance(aliases, list) else ""
        )
        self._loading_faction_profile = False

    def on_faction_selector_changed(self, _index: int) -> None:
        self._store_active_faction_editor()
        self._load_active_faction_editor()

    def collect_faction_profiles(self) -> dict[str, dict[str, object]]:
        self._store_active_faction_editor()
        return deepcopy(self.faction_profiles)

    def on_match_mode_changed(self, _checked: bool) -> None:
        self.save_settings()
        self.rebuild_matcher()
        if self.monitoring:
            self.restart_monitoring()

    def rebuild_matcher(self) -> None:
        self.matcher = AlertMatcher(
            self.universe.system_to_region,
            self.selected_regions(),
            split_lines(self.extra_systems_edit.toPlainText()),
            split_lines(self.ignored_systems_edit.toPlainText()),
            alert_keywords(self.keywords_edit.toPlainText()),
            str(self.keyword_mode_combo.currentData() or "any"),
            exact_system_match=self.exact_system_checkbox.isChecked(),
            faction_filters=self.collect_faction_profiles(),
            allow_unknown_faction=self.allow_unknown_faction_checkbox.isChecked(),
            selected_faction=str(self.faction_combo.currentData() or ""),
        )
        if hasattr(self, "map_tool"):
            self.map_tool.set_escalation_monitoring_systems(self.matcher.targets)
        self.update_rule_summary()

    def display_region(self, region: str) -> str:
        return self.tr("manual_system") if region == MANUAL_REGION else region

    def update_rule_summary(self) -> None:
        regions = self.selected_regions()
        extras = split_lines(self.extra_systems_edit.toPlainText())
        ignored = split_lines(self.ignored_systems_edit.toPlainText())
        keywords = alert_keywords(self.keywords_edit.toPlainText())
        faction_profiles = self.collect_faction_profiles()
        selected_faction = str(self.faction_combo.currentData() or "")
        selected_profile = faction_profiles.get(selected_faction, {})
        faction_text = (
            self.tr(f"faction_{selected_faction}")
            if selected_faction and bool(selected_profile.get("enabled", True))
            else self.tr("none")
        )
        if self.allow_unknown_faction_checkbox.isChecked():
            faction_text += f" + {self.tr('faction_unknown')}"
        channels = self.selected_channels()
        channel_text = ", ".join(channels[:3]) if channels else self.tr("none")
        if len(channels) > 3:
            channel_text += f" +{len(channels) - 3}"
        keyword_text = ", ".join(keywords[:6]) if keywords else self.tr("none")
        if len(keywords) > 6:
            keyword_text += f" +{len(keywords) - 6}"
        match_mode = self.tr("match_mode_exact") if self.exact_system_checkbox.isChecked() else self.tr("match_mode_prefix")
        self.rule_summary_label.setText(
            self.tr("summary_channels", channels=channel_text)
            + self.tr("summary_regions", regions=len(regions), extras=len(extras), ignored=len(ignored))
            + self.tr("summary_keywords", keywords=keyword_text)
            + self.tr("summary_factions", factions=faction_text)
            + self.tr("summary_match_mode", mode=match_mode)
            + self.tr("summary_targets", targets=len(self.matcher.targets))
        )

    def test_rule(self) -> None:
        self.save_and_rebuild()
        result = self.matcher.evaluate(self.test_message_edit.text())
        if result.matched:
            self.test_selected_sound()
            QMessageBox.information(
                self,
                self.tr("rule_found_title"),
                self.tr(
                    "rule_found_body",
                    system=result.system,
                    region=self.display_region(result.region),
                    keyword=result.keyword or self.tr("not_required"),
                ),
            )
        else:
            QMessageBox.warning(self, self.tr("no_alert_title"), self.tr(result.reason))

    # ---------------------------- My escalations ----------------------------
    @staticmethod
    def _price_to_millions(text: str) -> float | None:
        match = re.search(r"(\d+(?:[.,]\d+)?)\s*(m|mi|mil|kk|b|bil)\b", text, re.IGNORECASE)
        if not match:
            return None
        value = float(match.group(1).replace(",", "."))
        unit = match.group(2).casefold()
        return value * 1000.0 if unit in {"b", "bil"} else value

    @staticmethod
    def _parse_money_value(text: str) -> float | None:
        cleaned = re.sub(r"(?i)\b(?:isk|milhões|milhoes|million|millions|mi|m)\b", "", text)
        cleaned = cleaned.strip().replace(" ", "")
        cleaned = re.sub(r"[^0-9,.\-]", "", cleaned)
        if not cleaned:
            return None
        if "," in cleaned and "." in cleaned:
            if cleaned.rfind(",") > cleaned.rfind("."):
                cleaned = cleaned.replace(".", "").replace(",", ".")
            else:
                cleaned = cleaned.replace(",", "")
        elif "," in cleaned:
            cleaned = cleaned.replace(",", ".")
        elif cleaned.count(".") > 1:
            parts = cleaned.split(".")
            cleaned = "".join(parts[:-1]) + "." + parts[-1]
        try:
            value = float(cleaned)
        except ValueError:
            return None
        return value if value >= 0 else None

    def _format_money_value(self, value: float) -> str:
        text = f"{value:.2f}".rstrip("0").rstrip(".")
        return text.replace(".", ",") if self.language == "pt-BR" else text

    def default_purchase_price_millions(self) -> float:
        value = self._parse_money_value(self.default_purchase_price_edit.text())
        if value is not None:
            return value
        return float(self.config.get("default_purchase_price_millions", 150.0) or 150.0)

    @staticmethod
    def _duration_hours(text: str) -> float | None:
        match = re.search(
            r"(\d+(?:[.,]\d+)?)\s*(?:hours|hour|hrs|hr|horas|hora|h)\+?",
            text,
            re.IGNORECASE,
        )
        if not match:
            return None
        return float(match.group(1).replace(",", "."))

    @staticmethod
    def _elapsed_since_offer(offer_timestamp: datetime, acquired_local: datetime) -> timedelta:
        """Compare against local and EVE/UTC clocks, then use the closest basis."""
        local_offset = datetime.now().astimezone().utcoffset() or timedelta()
        acquired_utc = acquired_local - local_offset
        candidates = (
            acquired_local - offer_timestamp,
            acquired_utc - offer_timestamp,
        )
        elapsed = min(candidates, key=lambda value: abs(value.total_seconds()))
        return max(elapsed, timedelta())

    def _offer_based_expiration(
        self,
        offer_timestamp: datetime,
        acquired_local: datetime,
        duration_hours: float,
    ) -> datetime:
        elapsed = self._elapsed_since_offer(offer_timestamp, acquired_local)
        return acquired_local + timedelta(hours=duration_hours) - elapsed

    def _migrate_offer_based_timers(
        self,
        entries: list[dict[str, object]],
    ) -> tuple[list[dict[str, object]], bool]:
        changed = False
        for entry in entries:
            if str(entry.get("timer_basis", "") or "").strip():
                continue
            duration = entry.get("duration_hours")
            offer_text = str(entry.get("offer_timestamp", "") or "")
            acquired_text = str(entry.get("purchased_at", "") or "")
            if duration is None or not offer_text or not acquired_text:
                continue
            try:
                offer_timestamp = datetime.fromisoformat(offer_text)
                acquired_local = datetime.fromisoformat(acquired_text)
                duration_hours = float(duration)
            except (TypeError, ValueError):
                continue
            expiration = self._offer_based_expiration(
                offer_timestamp,
                acquired_local,
                duration_hours,
            )
            entry["expires_at"] = expiration.isoformat(timespec="seconds")
            entry["timer_basis"] = "offer_timestamp"
            entry["remaining_seconds_at_acquisition"] = max(
                0,
                int((expiration - acquired_local).total_seconds()),
            )
            changed = True
        return entries, changed

    def _my_escalations(self) -> list[dict[str, object]]:
        values = self.config.get("my_escalations", [])
        if not isinstance(values, list):
            return []
        return [dict(item) for item in values if isinstance(item, dict)]

    def _esi_characters(self) -> list[dict[str, object]]:
        values = self.config.get("esi_characters", [])
        if not isinstance(values, list):
            return []
        return [dict(item) for item in values if isinstance(item, dict)]

    def _save_esi_characters(self, characters: list[dict[str, object]]) -> None:
        self.config.set("esi_characters", characters)

    def _character_by_id(self, character_id: object) -> dict[str, object] | None:
        try:
            target_id = int(character_id)
        except (TypeError, ValueError):
            return None
        for character in self._esi_characters():
            if int(character.get("character_id", 0) or 0) == target_id:
                return character
        return None

    def refresh_esi_character_widgets(
        self,
        *,
        preserve_navigation_display: bool = False,
    ) -> None:
        if hasattr(self, "teamwork_tool"):
            self.teamwork_tool.refresh_esi_characters()
        if hasattr(self, "industrial_production_page"):
            self.industrial_production_page.refresh_esi_characters()
        if not hasattr(self, "navigation_origin_combo"):
            return
        characters = self._esi_characters()
        selected_destination = (
            self.navigation_destination_character_combo.currentData()
            or self.config.get("navigation_destination_character_id")
        )
        selected_escalation_destination = (
            self.escalation_destination_character_combo.currentData()
            or self.config.get("escalation_destination_character_id")
        )
        selected_escalation_origin = (
            self.escalation_origin_character_combo.currentData()
            or self.config.get("escalation_origin_character_id")
            or self._navigation_origin_character_id()
        )
        selected_origin = (
            self.navigation_origin_combo.currentData()
            or self.config.get("navigation_origin", "manual")
        )
        selected_managed = self.esi_manage_character_combo.currentData()
        selected_mail_sender = (
            self.mail_sync_sender_combo.currentData()
            or self.config.get("mail_sync_sender_character_id")
        )
        self._loading_navigation_ui = True
        for combo in (
            self.navigation_destination_character_combo,
            self.escalation_origin_character_combo,
            self.escalation_destination_character_combo,
            self.navigation_origin_combo,
            self.mail_sync_sender_combo,
        ):
            combo.blockSignals(True)
        self.navigation_destination_character_combo.clear()
        self.escalation_origin_character_combo.clear()
        self.escalation_destination_character_combo.clear()
        self.navigation_origin_combo.clear()
        self.esi_manage_character_combo.clear()
        self.mail_sync_sender_combo.clear()
        self.navigation_origin_combo.addItem(self.tr("navigation_manual"), "manual")
        summary: list[str] = []
        for character in characters:
            character_id = int(character.get("character_id", 0) or 0)
            name = str(character.get("name", character_id))
            location = str(character.get("current_system_name", "") or "")
            label = f"{name} — {location or self.tr('location_not_refreshed')}"
            self.navigation_destination_character_combo.addItem(label, character_id)
            self.escalation_origin_character_combo.addItem(label, character_id)
            self.escalation_destination_character_combo.addItem(label, character_id)
            self.navigation_origin_combo.addItem(label, f"character:{character_id}")
            self.esi_manage_character_combo.addItem(label, character_id)
            mail_label = name
            if not EsiClient.record_has_scopes(
                character,
                ("esi-mail.read_mail.v1", "esi-mail.send_mail.v1"),
            ):
                mail_label = f"{name} — {self.tr('mail_sync_reconnect_short')}"
            self.mail_sync_sender_combo.addItem(mail_label, character_id)
            connected = bool(
                character.get(
                    "esi_connected",
                    bool(str(character.get("refresh_token", "") or "")),
                )
            )
            status_text = self.tr(
                "esi_status_connected" if connected else "esi_status_disconnected"
            )
            status_color = "#69d58b" if connected else "#ef7777"
            summary.append(
                f"{html.escape(name)} — {html.escape(location or self.tr('location_not_refreshed'))} — "
                f'<span style="color:{status_color};font-weight:700">'
                f"{html.escape(status_text)}</span>"
            )
        destination_index = self.navigation_destination_character_combo.findData(
            selected_destination
        )
        self.navigation_destination_character_combo.setCurrentIndex(
            max(0, destination_index)
        )
        escalation_destination_index = self.escalation_destination_character_combo.findData(
            selected_escalation_destination
        )
        self.escalation_destination_character_combo.setCurrentIndex(
            max(0, escalation_destination_index)
        )
        escalation_origin_index = self.escalation_origin_character_combo.findData(
            selected_escalation_origin
        )
        self.escalation_origin_character_combo.setCurrentIndex(
            max(0, escalation_origin_index)
        )
        origin_index = self.navigation_origin_combo.findData(str(selected_origin))
        self.navigation_origin_combo.setCurrentIndex(max(0, origin_index))
        managed_index = self.esi_manage_character_combo.findData(selected_managed)
        self.esi_manage_character_combo.setCurrentIndex(max(0, managed_index))
        sender_index = self.mail_sync_sender_combo.findData(selected_mail_sender)
        self.mail_sync_sender_combo.setCurrentIndex(max(0, sender_index))
        for combo in (
            self.navigation_destination_character_combo,
            self.escalation_origin_character_combo,
            self.escalation_destination_character_combo,
            self.navigation_origin_combo,
            self.mail_sync_sender_combo,
        ):
            combo.blockSignals(False)
        self.esi_characters_summary.setText(
            "<br>".join(summary) if summary else self.tr("esi_no_characters")
        )
        self.esi_remove_character_button.setEnabled(bool(characters))
        self.esi_reconnect_button.setEnabled(bool(characters))
        self._update_esi_connection_status()
        self._update_navigation_send_button_state()
        self.mail_sync_send_button.setEnabled(bool(characters))
        self.mail_sync_load_button.setEnabled(bool(characters))
        self._loading_navigation_ui = False
        if preserve_navigation_display:
            # Periodic ESI location refreshes rebuild the character combos, but
            # they must not tear down and immediately rebuild the A -> B result.
            # Keep navigation-loading suppression enabled while repopulating the
            # fuel controls: _update_route_ship_fields() normally calls
            # on_fuel_settings_changed(), which would otherwise redisplay the
            # route and force a map render every poll even when nothing changed.
            self._loading_navigation_ui = True
            try:
                self._load_fuel_settings_for_origin()
            finally:
                self._loading_navigation_ui = False
            self._update_navigation_send_button_state()
        else:
            self.on_navigation_origin_changed()
        self.refresh_buyer_character_options()
        self.refresh_intel_character_options()
        self.refresh_killfeed_reference_characters()
        if hasattr(self, "map_tool") and not preserve_navigation_display:
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=False))

    def refresh_esi_location_labels(self) -> None:
        """Update location-dependent labels without rebuilding every ESI consumer.

        The 10-second location poll used to repopulate Teamwork, Industry, buyer,
        intel, killfeed and six combo boxes. That work is unrelated to a system
        name change and caused visible 0.5-0.8 s GUI stalls on the user's setup.
        """
        if not hasattr(self, "navigation_origin_combo"):
            return
        characters = self._esi_characters()
        by_id = {int(item.get("character_id", 0) or 0): item for item in characters}
        combos = (
            self.navigation_destination_character_combo,
            self.escalation_origin_character_combo,
            self.escalation_destination_character_combo,
            self.esi_manage_character_combo,
        )
        for combo in combos:
            combo.blockSignals(True)
            try:
                for index in range(combo.count()):
                    try:
                        character_id = int(combo.itemData(index) or 0)
                    except (TypeError, ValueError):
                        continue
                    character = by_id.get(character_id)
                    if character is None:
                        continue
                    name = str(character.get("name", character_id))
                    location = str(character.get("current_system_name", "") or "")
                    combo.setItemText(index, f"{name} — {location or self.tr('location_not_refreshed')}")
            finally:
                combo.blockSignals(False)

        self.navigation_origin_combo.blockSignals(True)
        try:
            for index in range(self.navigation_origin_combo.count()):
                data = str(self.navigation_origin_combo.itemData(index) or "")
                if not data.startswith("character:"):
                    continue
                try:
                    character_id = int(data.split(":", 1)[1])
                except (TypeError, ValueError):
                    continue
                character = by_id.get(character_id)
                if character is None:
                    continue
                name = str(character.get("name", character_id))
                location = str(character.get("current_system_name", "") or "")
                self.navigation_origin_combo.setItemText(
                    index, f"{name} — {location or self.tr('location_not_refreshed')}"
                )
        finally:
            self.navigation_origin_combo.blockSignals(False)

        summary: list[str] = []
        for character in characters:
            character_id = int(character.get("character_id", 0) or 0)
            name = str(character.get("name", character_id))
            location = str(character.get("current_system_name", "") or "")
            connected = bool(character.get("esi_connected", bool(str(character.get("refresh_token", "") or ""))))
            status_text = self.tr("esi_status_connected" if connected else "esi_status_disconnected")
            status_color = "#69d58b" if connected else "#ef7777"
            summary.append(
                f"{html.escape(name)} — {html.escape(location or self.tr('location_not_refreshed'))} — "
                f'<span style="color:{status_color};font-weight:700">{html.escape(status_text)}</span>'
            )
        self.esi_characters_summary.setText("<br>".join(summary) if summary else self.tr("esi_no_characters"))
        self._update_navigation_send_button_state()

    def _navigation_target_text(self, entry: dict[str, object]) -> str:
        system = str(entry.get("system", ""))
        expiration = self._expiration_from_entry(entry)
        remaining = self._remaining_text_for_entry(entry)
        if expiration is not None and expiration > datetime.now():
            remaining = self.tr(
                "navigation_target_remaining",
                remaining=remaining,
            )
        jumps = entry.get("distance_jumps")
        light_years = entry.get("distance_light_years")
        jump_text = (
            self.tr("navigation_target_jumps", jumps=int(jumps))
            if jumps is not None else self.tr("navigation_target_jumps_unknown")
        )
        ly_text = f"{float(light_years):.2f} LY" if light_years is not None else "— LY"
        return self.tr(
            "navigation_target_option",
            system=system,
            remaining=remaining,
            jumps=jump_text,
            light_years=ly_text,
        )

    def show_navigation_favorites_dialog(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr("navigation_favorites_dialog_title"))
        dialog.resize(430, 420)
        layout = QVBoxLayout(dialog)
        edit_row = QHBoxLayout()
        edit = QLineEdit(dialog)
        edit.setPlaceholderText(self.tr("navigation_favorite_placeholder"))
        self._install_system_completer(edit)
        add_button = QPushButton(self.tr("navigation_favorite_add"), dialog)
        edit_row.addWidget(edit, 1)
        edit_row.addWidget(add_button)
        layout.addLayout(edit_row)
        favorites = QListWidget(dialog)
        layout.addWidget(favorites, 1)
        action_row = QHBoxLayout()
        focus_button = QPushButton(self.tr("navigation_favorite_focus"), dialog)
        origin_button = QPushButton(self.tr("navigation_favorite_origin"), dialog)
        destination_button = QPushButton(self.tr("navigation_favorite_destination"), dialog)
        route_button = QPushButton(self.tr("navigation_favorite_set_route"), dialog)
        route_menu = QMenu(route_button)
        route_all = route_menu.addAction(self.tr("map_destination_all"))
        route_targets: dict[object, object] = {route_all: "all"}
        characters = self._esi_characters()
        if characters:
            route_menu.addSeparator()
        for character in characters:
            character_id = int(character.get("character_id", 0) or 0)
            if not character_id:
                continue
            action = route_menu.addAction(str(character.get("name", "") or character_id))
            route_targets[action] = character_id
        route_button.setMenu(route_menu)
        remove_button = QPushButton(self.tr("navigation_favorite_remove"), dialog)
        remove_button.setObjectName("dangerButton")
        close_button = QPushButton(self.tr("close"), dialog)
        action_row.addWidget(focus_button)
        action_row.addWidget(origin_button)
        action_row.addWidget(destination_button)
        action_row.addWidget(route_button)
        action_row.addWidget(remove_button)
        action_row.addStretch()
        action_row.addWidget(close_button)
        layout.addLayout(action_row)

        def reload_items(select_name: str = "") -> None:
            favorites.clear()
            for value in self.navigation_favorite_systems():
                favorites.addItem(value)
            if select_name:
                matches = favorites.findItems(select_name, Qt.MatchFlag.MatchExactly)
                if matches:
                    favorites.setCurrentItem(matches[0])

        def add_item() -> None:
            system = edit.text().strip().upper()
            if not system:
                return
            values = self.navigation_favorite_systems()
            if system not in values:
                values.append(system)
                self.config.set("navigation_favorite_systems", values)
            edit.clear()
            self.refresh_navigation_favorites()
            self.refresh_navigation_targets()
            reload_items(system)

        def remove_item() -> None:
            item = favorites.currentItem()
            if item is None:
                return
            system = item.text().strip().upper()
            values = [value for value in self.navigation_favorite_systems() if value != system]
            self.config.set("navigation_favorite_systems", values)
            self.refresh_navigation_favorites()
            self.refresh_navigation_targets()
            reload_items()

        def focus_item() -> None:
            item = favorites.currentItem()
            if item is None:
                return
            system = item.text().strip().upper()
            self.map_tool.select_system(system, center=True)
            if bool(getattr(self, "_map_attached", True)):
                self.tabs.setCurrentIndex(self.map_tool_tab_index)

        def send_route(target: object) -> None:
            item = favorites.currentItem()
            if item is None:
                return
            self.map_set_destination_for_character(item.text().strip().upper(), target)

        def use_origin() -> None:
            item = favorites.currentItem()
            if item is None:
                return
            self.navigation_origin_combo.setCurrentIndex(max(0, self.navigation_origin_combo.findData("manual")))
            self.navigation_manual_edit.setText(item.text().strip().upper())
            self.save_settings()
            self.show_cached_navigation()

        def use_destination() -> None:
            item = favorites.currentItem()
            if item is None:
                return
            self.navigation_temporary_destination_edit.setText(item.text().strip().upper())
            self.save_settings()
            self.navigation_temporary_destination_edit.setFocus()

        add_button.clicked.connect(add_item)
        edit.returnPressed.connect(add_item)
        remove_button.clicked.connect(remove_item)
        focus_button.clicked.connect(focus_item)
        origin_button.clicked.connect(use_origin)
        destination_button.clicked.connect(use_destination)
        for action, target in route_targets.items():
            action.triggered.connect(lambda _checked=False, value=target: send_route(value))
        close_button.clicked.connect(dialog.accept)
        favorites.itemDoubleClicked.connect(lambda _item: use_destination())
        reload_items()
        dialog.exec()

    def navigation_favorite_systems(self) -> list[str]:
        if hasattr(self, "navigation_favorites_list"):
            return [
                self.navigation_favorites_list.item(index).text().strip().upper()
                for index in range(self.navigation_favorites_list.count())
                if self.navigation_favorites_list.item(index).text().strip()
            ]
        stored = self.config.get("navigation_favorite_systems", [])
        return [str(value).strip().upper() for value in stored if str(value).strip()] if isinstance(stored, list) else []

    def refresh_navigation_favorites(self) -> None:
        if not hasattr(self, "navigation_favorites_list"):
            return
        selected = self.navigation_favorites_list.currentItem()
        selected_name = selected.text() if selected is not None else ""
        stored = self.config.get("navigation_favorite_systems", [])
        systems = []
        if isinstance(stored, list):
            systems = list(dict.fromkeys(str(value).strip().upper() for value in stored if str(value).strip()))
        self.navigation_favorites_list.clear()
        for system in systems:
            self.navigation_favorites_list.addItem(system)
        matches = self.navigation_favorites_list.findItems(selected_name, Qt.MatchFlag.MatchExactly)
        if matches:
            self.navigation_favorites_list.setCurrentItem(matches[0])

    def add_navigation_favorite(self) -> None:
        system = self.navigation_favorite_edit.text().strip().upper()
        if not system:
            return
        systems = self.navigation_favorite_systems()
        if system not in systems:
            systems.append(system)
        self.config.set("navigation_favorite_systems", systems)
        self.navigation_favorite_edit.clear()
        self.refresh_navigation_favorites()
        self.refresh_navigation_targets()

    def remove_navigation_favorite(self) -> None:
        item = self.navigation_favorites_list.currentItem()
        if item is None:
            return
        system = item.text().strip().upper()
        systems = [value for value in self.navigation_favorite_systems() if value != system]
        self.config.set("navigation_favorite_systems", systems)
        self.refresh_navigation_favorites()
        self.refresh_navigation_targets()

    def use_favorite_as_origin(self) -> None:
        item = self.navigation_favorites_list.currentItem()
        if item is None:
            return
        self.navigation_origin_combo.setCurrentIndex(
            max(0, self.navigation_origin_combo.findData("manual"))
        )
        self.navigation_manual_edit.setText(item.text().strip().upper())
        self.save_settings()
        self.show_cached_navigation()

    def use_favorite_as_destination(self) -> None:
        item = self.navigation_favorites_list.currentItem()
        if item is None:
            return
        self.navigation_temporary_destination_edit.setText(item.text().strip().upper())
        self.save_settings()
        self.navigation_temporary_destination_edit.setFocus()

    def refresh_navigation_targets(self, show_cached: bool = True) -> None:
        if not hasattr(self, "navigation_target_combo"):
            return
        selected_id = self.navigation_target_combo.currentData()
        self.navigation_target_combo.blockSignals(True)
        self.navigation_target_combo.clear()
        for entry in reversed(self._my_escalations()):
            entry_id = str(entry.get("id", ""))
            self.navigation_target_combo.addItem(
                self._navigation_target_text(entry),
                entry_id,
            )
        target_index = self.navigation_target_combo.findData(selected_id)
        self.navigation_target_combo.setCurrentIndex(max(0, target_index))
        self.navigation_target_combo.blockSignals(False)
        if hasattr(self, "navigation_final_escalation_combo"):
            selected_final = self.navigation_final_escalation_combo.currentData()
            self.navigation_final_escalation_combo.blockSignals(True)
            self.navigation_final_escalation_combo.clear()
            self.navigation_final_escalation_combo.addItem(self.tr("navigation_shortest_route"), "")
            for entry in self._active_route_entries():
                self.navigation_final_escalation_combo.addItem(
                    self._navigation_target_text(entry), str(entry.get("id", ""))
                )
            final_index = self.navigation_final_escalation_combo.findData(selected_final)
            self.navigation_final_escalation_combo.setCurrentIndex(max(0, final_index))
            self.navigation_final_escalation_combo.blockSignals(False)
        self.navigation_calculate_button.setEnabled(True)
        self.refresh_escalation_route_controls()
        self._update_navigation_destination_character_visibility()
        self._update_navigation_send_button_state()
        self.refresh_escalation_route_controls()
        if show_cached:
            self.show_cached_navigation()

    def refresh_navigation_target_labels(self) -> None:
        if not hasattr(self, "navigation_target_combo"):
            return
        entries = {
            str(entry.get("id", "")): entry for entry in self._my_escalations()
        }
        for index in range(self.navigation_target_combo.count()):
            entry = entries.get(str(self.navigation_target_combo.itemData(index) or ""))
            if entry is not None:
                self.navigation_target_combo.setItemText(
                    index,
                    self._navigation_target_text(entry),
                )

    def _selected_escalation(self) -> dict[str, object] | None:
        entry_id = str(self.navigation_target_combo.currentData() or "")
        return next(
            (
                entry for entry in self._my_escalations()
                if str(entry.get("id", "")) == entry_id
            ),
            None,
        )

    def on_navigation_origin_changed(self, *_args: object) -> None:
        if self._loading_navigation_ui:
            return
        origin = str(self.navigation_origin_combo.currentData() or "manual")
        manual = origin == "manual"
        self.navigation_manual_label.hide()
        self.navigation_manual_edit.setVisible(manual)
        if origin.startswith("character:"):
            character = self._character_by_id(origin.split(":", 1)[1])
            if character is not None:
                level = int(character.get("jdc_level", 5) or 5)
                self.navigation_jdc_combo.blockSignals(True)
                self.navigation_jdc_combo.setCurrentIndex(
                    max(0, self.navigation_jdc_combo.findData(level))
                )
                self.navigation_jdc_combo.blockSignals(False)
        self._load_fuel_settings_for_origin()
        self._update_navigation_send_button_state()
        if not self._restoring_settings:
            self.save_settings()
        self.show_cached_navigation()

    def _load_fuel_settings_for_origin(self) -> None:
        origin = str(self.navigation_origin_combo.currentData() or "manual")
        character = (
            self._character_by_id(origin.split(":", 1)[1])
            if origin.startswith("character:") else None
        )
        ship_name = str(
            character.get("jump_ship", character.get("black_ops_ship", ""))
            if character is not None
            else self.config.get("navigation_jump_ship", self.config.get("navigation_black_ops_ship", "Redeemer"))
        )
        profile = self._navigation_profile_key()
        self._populate_jump_ship_combo(self.fuel_ship_combo, profile, ship_name)
        jfc_level = int(
            character.get("jump_fuel_conservation_level", 5)
            if character is not None
            else self.config.get("navigation_jump_fuel_conservation_level", 5)
        )
        self.fuel_jfc_combo.blockSignals(True)
        self.fuel_jfc_combo.setCurrentIndex(
            max(0, self.fuel_jfc_combo.findData(max(0, min(5, jfc_level))))
        )
        self.fuel_jfc_combo.blockSignals(False)
        jf_level = int(
            character.get("jump_freighters_level", 5)
            if character is not None
            else self.config.get("navigation_jump_freighters_level", 5)
        )
        self.fuel_jump_freighters_combo.blockSignals(True)
        self.fuel_jump_freighters_combo.setCurrentIndex(
            max(0, self.fuel_jump_freighters_combo.findData(max(0, min(5, jf_level))))
        )
        self.fuel_jump_freighters_combo.blockSignals(False)
        self.fuel_conduit_checkbox.blockSignals(True)
        self.fuel_conduit_checkbox.setChecked(
            bool(self.config.get("navigation_use_conduit", False))
        )
        self.fuel_conduit_checkbox.blockSignals(False)
        self._update_route_ship_fields()

    def _isotope_prices(self) -> dict[str, float]:
        stored = self.config.get("navigation_isotope_prices", {})
        values = dict(stored) if isinstance(stored, dict) else {}
        prices: dict[str, float] = {}
        for type_id, default in DEFAULT_ISOTOPE_PRICES.items():
            try:
                value = float(values.get(str(type_id), default))
            except (TypeError, ValueError):
                value = default
            prices[str(type_id)] = value if value >= 0 else default
        return prices

    def _update_fuel_price_edit(self) -> None:
        ship = self._selected_jump_ship(self.fuel_ship_combo)
        price = self._price_for_ship(ship)
        self.fuel_price_edit.blockSignals(True)
        self.fuel_price_edit.setText(self._format_money_value(price) if price is not None else "")
        self.fuel_price_edit.blockSignals(False)

    def on_fuel_price_changed(self) -> None:
        price = self._parse_money_value(self.fuel_price_edit.text())
        ship = self._selected_jump_ship(self.fuel_ship_combo)
        if price is None or ship is None or ship.isotope_type_id <= 0:
            self._update_fuel_price_edit()
            return
        prices = self._isotope_prices()
        prices[str(ship.isotope_type_id)] = price
        self.config.set("navigation_isotope_prices", prices)
        self.fuel_price_edit.setText(self._format_money_value(price))
        self.show_cached_navigation()

    def _current_fuel_price(self) -> float:
        value = self._parse_money_value(self.fuel_price_edit.text())
        if value is not None:
            return value
        return float(self._price_for_ship(self._selected_jump_ship(self.fuel_ship_combo)) or 0.0)

    def _current_escalation_fuel_price(self) -> float:
        value = self._parse_money_value(self.escalation_price_edit.text())
        if value is not None:
            return value
        return float(self._price_for_ship(self._selected_jump_ship(self.escalation_ship_combo)) or 0.0)

    def on_fuel_settings_changed(self, *_args: object) -> None:
        if self._loading_navigation_ui or self._restoring_settings:
            return
        ship_name = str(self.fuel_ship_combo.currentData() or "")
        jfc_level = int(self.fuel_jfc_combo.currentData() or 0)
        jf_level = int(self.fuel_jump_freighters_combo.currentData() or 0)
        origin = str(self.navigation_origin_combo.currentData() or "manual")
        if origin.startswith("character:"):
            character_id = int(origin.split(":", 1)[1])
            characters = self._esi_characters()
            for character in characters:
                if int(character.get("character_id", 0) or 0) == character_id:
                    character["jump_ship"] = ship_name
                    if self._navigation_profile_key() == "black_ops":
                        character["black_ops_ship"] = ship_name
                    character["jump_fuel_conservation_level"] = jfc_level
                    character["jump_freighters_level"] = jf_level
                    break
            self._save_esi_characters(characters)
        self.save_settings()
        self.show_cached_navigation()

    def on_main_tab_changed(self, index: int) -> None:
        runtime_marker(
            "main_tab_changed",
            index=index,
            title=self.tabs.tabText(index) if 0 <= index < self.tabs.count() else "?",
            map_detached=not bool(getattr(self, "_map_attached", True)),
        )
        self._update_preview_host_topmost()
        if index == self.intel_monitoring_tab_index:
            QTimer.singleShot(0, self.auto_refresh_esi_locations)
            QTimer.singleShot(0, self.refresh_intel_character_options)
        elif index == self.map_tool_tab_index:
            QTimer.singleShot(0, self._apply_initial_map_splitter_defaults)
            QTimer.singleShot(0, self.auto_refresh_esi_locations)
            # Opening the tab should not force a full scene rebuild if the map
            # signature is already current. This avoids stacking a map render on
            # top of the location-refresh render during rapid tab switching.
            QTimer.singleShot(120, lambda: self.map_tool.sync_dynamic_state(force=False))
            QTimer.singleShot(180, self.refresh_map_route_context)
        elif index == self.preview_tool_tab_index:
            QTimer.singleShot(0, self.auto_refresh_esi_locations)
        elif index == self.pathfinder_tab_index:
            self.pathfinder_tool.ensure_loaded()
            QTimer.singleShot(0, self.pathfinder_tool.poll_snapshot)
        elif index == self.industrial_works_tab_index:
            # One ESI refresh per entry keeps assets/locations/industrial skills
            # current without adding a permanent Industrial Works polling loop.
            QTimer.singleShot(0, self.industrial_production_page.on_industrial_works_activated)
            QTimer.singleShot(180, self.industrial_mining_page.refresh_from_production)

    def on_planner_tab_changed(self, index: int) -> None:
        if index == getattr(self, "teamwork_planner_tab_index", 2):
            QTimer.singleShot(0, self.teamwork_tool.refresh_all)

    def _apply_lite_mode_runtime(self, enabled: bool) -> None:
        self._lite_mode = bool(enabled)
        self.escalation_timer.setInterval(60_000 if self._lite_mode else 30_000)
        self.location_refresh_timer.setInterval(45_000 if self._lite_mode else 10_000)
        self.live_map_refresh_timer.setInterval((30 if self._lite_mode else 15) * 60 * 1000)
        self.wormhole_refresh_timer.setInterval((15 if self._lite_mode else 5) * 60 * 1000)
        self.background_task_timer.setInterval(100 if self._lite_mode else 40)
        self._ui_heartbeat_interval_ms = 500 if self._lite_mode else 250
        self.ui_heartbeat_timer.setInterval(self._ui_heartbeat_interval_ms)
        killfeed_timer = getattr(self, "killfeed_timer", None)
        if isinstance(killfeed_timer, QTimer):
            killfeed_timer.setInterval((20 if self._lite_mode else 10) * 60 * 1000)
        if hasattr(self, "map_tool"):
            self.map_tool.set_lite_mode(self._lite_mode)
        if hasattr(self, "preview_tool"):
            self.preview_tool.set_lite_mode(self._lite_mode)
        if hasattr(self, "pathfinder_tool"):
            self.pathfinder_tool.set_lite_mode(self._lite_mode)
        if self._lite_mode:
            for timer in (
                self.map_attention_timer,
                self.start_attention_timer,
                self.profit_pulse_timer,
                getattr(self, "_map_follow_pulse_timer", None),
            ):
                if isinstance(timer, QTimer):
                    timer.stop()
            self._map_attention_state = False
            self._start_attention_state = False
            self._profit_pulse_state = False
            if hasattr(self, "update_universe_button"):
                self.update_universe_button.setProperty("attention", False)
            if hasattr(self, "start_button"):
                self.start_button.setProperty("attention", False)
            if hasattr(self, "profit_card"):
                self.profit_card.setProperty("pulse", False)
            if hasattr(self, "map_follow_active_button"):
                self.map_follow_active_button.setProperty("pulse", False)

    def on_lite_mode_toggled(self, checked: bool) -> None:
        if self._restoring_settings:
            return
        if checked:
            answer = QMessageBox.question(
                self,
                self.tr("lite_mode_title"),
                self.tr("lite_mode_warning"),
                QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel,
            )
            if answer != QMessageBox.StandardButton.Ok:
                self.lite_mode_checkbox.blockSignals(True)
                self.lite_mode_checkbox.setChecked(False)
                self.lite_mode_checkbox.blockSignals(False)
                return
            self.config.set("lite_mode", True)
            self._apply_lite_mode_runtime(True)
            # Apply the lower chatlog polling rate through the worker's existing
            # safe stop/restart lifecycle instead of touching its QTimer across threads.
            if self.monitor_thread is not None and self.monitor_thread.isRunning():
                self.start_monitoring()
            return
        self.config.set("lite_mode", False)
        QMessageBox.information(
            self,
            self.tr("lite_mode_title"),
            self.tr("lite_mode_restart_notice"),
        )
        app = QApplication.instance()
        if app is not None:
            app.exit(72)

    def on_preview_top_setting_changed(self, _checked: bool) -> None:
        self.save_settings()
        self._update_preview_host_topmost()

    def _update_preview_host_topmost(self) -> None:
        enabled = bool(
            self.preview_top_checkbox.isChecked()
            and self.tabs.currentIndex() == self.preview_tool_tab_index
            and self.isVisible()
        )
        # SetWindowPos is native Windows work. Reapplying HWND_NOTOPMOST/TOPMOST
        # on every tab click is unnecessary and can feed back into WinEvent/DWM
        # callbacks. Only touch the native z-order when the desired state changes.
        if self._preview_host_topmost_state is enabled:
            return
        runtime_marker("main_topmost_change", enabled=enabled)
        WindowsApi.set_topmost(int(self.winId()), enabled)
        self._preview_host_topmost_state = enabled

    def _is_map_surface_visible(self) -> bool:
        """Return True when the live map is actually visible to the user.

        The map can live either inside the main Map tab or in the independent
        detached-map window.  Background refresh throttling must treat the
        detached window as visible even while another PEARL tab is selected.
        """
        if not hasattr(self, "map_tool"):
            return False
        try:
            if (
                self.tabs.currentIndex() == self.map_tool_tab_index
                and self.isVisible()
            ):
                return True
        except RuntimeError:
            return False
        if bool(getattr(self, "_map_attached", True)):
            return False
        window = getattr(self, "_detached_map_window", None)
        if window is None:
            return False
        try:
            return bool(window.isVisible())
        except RuntimeError:
            return False

    def auto_refresh_esi_locations(self) -> None:
        preview_active = self.tabs.currentIndex() == self.preview_tool_tab_index
        map_active = self.tabs.currentIndex() == self.map_tool_tab_index
        map_surface_visible = self._is_map_surface_visible()
        intel_active = self.tabs.currentIndex() == self.intel_monitoring_tab_index
        navigation_active = map_active
        preview_displays_active = bool(
            hasattr(self, "preview_tool")
            and self.preview_tool.has_enabled_eve_previews()
        )
        if (
            not self._esi_characters()
            or self.background_tasks.is_active("location")
            or not (preview_active or map_surface_visible or intel_active or navigation_active or preview_displays_active)
        ):
            return
        self.refresh_esi_locations(automatic=True)

    def on_navigation_jdc_changed(self, *_args: object) -> None:
        if self._loading_navigation_ui:
            return
        level = int(self.navigation_jdc_combo.currentData() or 5)
        origin = str(self.navigation_origin_combo.currentData() or "manual")
        if origin.startswith("character:"):
            character_id = int(origin.split(":", 1)[1])
            characters = self._esi_characters()
            for character in characters:
                if int(character.get("character_id", 0) or 0) == character_id:
                    character["jdc_level"] = level
                    break
            self._save_esi_characters(characters)
        self.save_settings()

    def _update_esi_connection_status(self, *_args: object) -> None:
        if not hasattr(self, "esi_connection_status_label"):
            return
        character = self._character_by_id(self.esi_manage_character_combo.currentData())
        if character is None:
            self.esi_connection_status_label.setText(self.tr("esi_status_none"))
            self.esi_connection_status_label.setStyleSheet("color:#9aa9a0;")
            if hasattr(self, "esi_reconnect_button"):
                self.esi_reconnect_button.setEnabled(False)
            return
        connected = bool(
            character.get(
                "esi_connected",
                bool(str(character.get("refresh_token", "") or "")),
            )
        )
        complete = EsiClient.record_has_scopes(character, ESI_SCOPES)
        error = str(character.get("esi_last_error", "") or "").strip()
        if connected and complete:
            text = self.tr("esi_status_complete")
            color = "#69d58b"
        elif connected:
            text = self.tr("esi_status_reauthorization_required")
            color = "#e8c24f"
        else:
            text = self.tr("esi_status_disconnected_detail", error=error or "—")
            color = "#ef7777"
        self.esi_connection_status_label.setText(text)
        self.esi_connection_status_label.setStyleSheet(
            f"color:{color};font-weight:700;"
        )
        self.esi_reconnect_button.setEnabled(True)

    def reconnect_selected_esi_character(self) -> None:
        character = self._character_by_id(self.esi_manage_character_combo.currentData())
        if character is None:
            return
        try:
            authorization_url = self.esi_auth.begin_login(
                DEFAULT_ESI_CLIENT_ID,
                DEFAULT_REDIRECT_URI,
                requested_scopes=ESI_SCOPES,
            )
        except Exception as exc:  # noqa: BLE001
            self.navigation_status_label.setText(str(exc))
            return
        self.save_settings()
        self.navigation_status_label.setText(
            self.tr("esi_reconnecting", name=str(character.get("name", "")))
        )
        self.esi_reconnect_button.setEnabled(False)
        if not QDesktopServices.openUrl(QUrl(authorization_url)):
            self.esi_reconnect_button.setEnabled(True)
            self.navigation_status_label.setText(self.tr("esi_browser_failed"))

    def add_esi_character(self) -> None:
        try:
            authorization_url = self.esi_auth.begin_login(
                DEFAULT_ESI_CLIENT_ID,
                DEFAULT_REDIRECT_URI,
            )
        except Exception as exc:  # noqa: BLE001
            self.navigation_status_label.setText(str(exc))
            return
        self.save_settings()
        self.navigation_status_label.setText(self.tr("esi_waiting_login"))
        self.esi_add_character_button.setEnabled(False)
        if not QDesktopServices.openUrl(QUrl(authorization_url)):
            self.esi_add_character_button.setEnabled(True)
            self.navigation_status_label.setText(self.tr("esi_browser_failed"))

    def on_esi_login_succeeded(self, record: object) -> None:
        self.esi_add_character_button.setEnabled(True)
        if hasattr(self, "esi_reconnect_button"):
            self.esi_reconnect_button.setEnabled(True)
        if not isinstance(record, dict):
            return
        record["esi_connected"] = True
        record["esi_last_error"] = ""
        self.esi_client.remember_access_token(record)
        characters = self._esi_characters()
        character_id = int(record.get("character_id", 0) or 0)
        replaced = False
        for index, existing in enumerate(characters):
            if int(existing.get("character_id", 0) or 0) == character_id:
                # Reauthorization returns an authentication record, not a full
                # application record. Merge it over the previous cached state so
                # the map keeps the last known location while the fresh ESI
                # location request runs in the background.
                merged_record = dict(existing)
                merged_record.update(record)
                record = merged_record
                record["jdc_level"] = int(existing.get("jdc_level", 5) or 5)
                record["black_ops_ship"] = str(
                    existing.get("black_ops_ship", "Redeemer") or "Redeemer"
                )
                record["jump_ship"] = str(
                    existing.get("jump_ship", record["black_ops_ship"]) or record["black_ops_ship"]
                )
                record["jump_fuel_conservation_level"] = int(
                    existing.get("jump_fuel_conservation_level", 5) or 0
                )
                characters[index] = record
                replaced = True
                break
        if not replaced:
            record["black_ops_ship"] = str(
                self.config.get("navigation_black_ops_ship", "Redeemer") or "Redeemer"
            )
            record["jump_ship"] = str(
                self.config.get("navigation_jump_ship", record["black_ops_ship"]) or record["black_ops_ship"]
            )
            record["jump_fuel_conservation_level"] = int(
                self.config.get("navigation_jump_fuel_conservation_level", 5) or 0
            )
            characters.append(record)
        self._save_esi_characters(characters)
        self.refresh_esi_character_widgets()
        self.navigation_status_label.setText(
            self.tr("esi_character_added", name=str(record.get("name", "")))
        )
        QTimer.singleShot(0, self.refresh_esi_locations)
        if EsiClient.record_has_scopes(record, OPTIONAL_STRUCTURE_ESI_SCOPES):
            # Cached structures are already visible; refresh them quietly after
            # reauthorization so the cache catches up without blocking the map.
            QTimer.singleShot(120, lambda: self.refresh_cached_pharolux_background(force=True))
            QTimer.singleShot(240, lambda: self.auto_discover_ansiblex_esi(force=True))
        if self._ansiblex_authorization_pending:
            self._ansiblex_authorization_pending = False
            QTimer.singleShot(250, self.discover_ansiblex_esi)
        if self._contacts_authorization_pending:
            self._contacts_authorization_pending = False
            self._contacts_authorization_character_id = character_id
            QTimer.singleShot(250, self.refresh_blue_contacts)
        elif EsiClient.record_has_scopes(record, CONTACT_ESI_SCOPES):
            self._contacts_authorization_character_id = character_id
            QTimer.singleShot(350, self.refresh_blue_contacts)

    def on_esi_login_failed(self, error: str) -> None:
        self.esi_add_character_button.setEnabled(True)
        if hasattr(self, "esi_reconnect_button"):
            self.esi_reconnect_button.setEnabled(True)
        self._contacts_authorization_pending = False
        self.navigation_status_label.setText(self.tr("esi_login_failed", error=error))

    def remove_esi_character(self) -> None:
        character_id = self.esi_manage_character_combo.currentData()
        character = self._character_by_id(character_id)
        if character is None:
            return
        answer = QMessageBox.question(
            self,
            self.tr("esi_remove_title"),
            self.tr("esi_remove_body", name=str(character.get("name", ""))),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        characters = [
            item for item in self._esi_characters()
            if int(item.get("character_id", 0) or 0) != int(character_id)
        ]
        self._save_esi_characters(characters)
        self.refresh_esi_character_widgets()

    # ---------------------------- PEARL interactive map ----------------------------
    def _active_preview_character(self) -> str:
        if not hasattr(self, "preview_tool"):
            return ""
        provider = getattr(self.preview_tool, "active_or_last_eve_character", None)
        if callable(provider):
            return str(provider() or "")
        return self.preview_tool.active_eve_character()

    def _show_full_escalation_route(self) -> bool:
        checkbox = getattr(self, "show_full_escalation_route_checkbox", None)
        if checkbox is not None:
            return bool(checkbox.isChecked())
        return bool(self.config.get("show_full_escalation_route", False))

    def _current_recommended_route_payload(
        self,
        result: dict[str, object] | None = None,
        *,
        for_delivery: bool = False,
    ) -> dict[str, object]:
        source = dict(result or self.recommended_route_result or {})
        if source:
            source = self._normalize_planner_route_payload(
                source, context="recommended payload"
            )
        # “Show full route” is visual only. EVE delivery remains sequential so
        # later escalation waypoints are not sent until the conduit arrives.
        if not source or (self._show_full_escalation_route() and not for_delivery):
            return source
        route_systems = [
            str(value).strip().upper()
            for value in source.get("route_systems", [])
            if str(value).strip()
        ] if isinstance(source.get("route_systems", []), list) else []
        targets = [
            str(value).strip().upper()
            for value in source.get("targets", [])
            if str(value).strip()
        ] if isinstance(source.get("targets", []), list) else []
        raw_indexes = source.get("target_route_indexes", [])
        indexes = [int(value) for value in raw_indexes] if isinstance(raw_indexes, list) else []
        if len(route_systems) < 2 or not targets:
            return source
        if len(indexes) != len(targets):
            indexes = []
            cursor = 0
            for target in targets:
                try:
                    cursor = route_systems.index(target, cursor)
                except ValueError:
                    continue
                indexes.append(cursor)
        if not indexes:
            return source

        conduit = self._escalation_black_ops_character()
        current_system = (
            str(conduit.get("current_system_name", "") or "").strip().upper()
            if conduit is not None else ""
        )
        start_index = 0
        if current_system in route_systems:
            start_index = max(
                index for index, system in enumerate(route_systems)
                if system == current_system
            )
        target_position = next(
            (position for position, index in enumerate(indexes) if index > start_index),
            len(indexes) - 1,
        )
        end_index = indexes[target_position]
        if end_index <= start_index:
            start_index = max(0, indexes[target_position - 1] if target_position else 0)
        leg_systems = route_systems[start_index:end_index + 1]
        if len(leg_systems) < 2:
            return source

        raw_steps = source.get("steps", [])
        all_steps = [dict(step) for step in raw_steps if isinstance(step, dict)] if isinstance(raw_steps, list) else []
        if len(all_steps) == len(route_systems) - 1:
            leg_steps = all_steps[start_index:end_index]
        else:
            pairs = set(zip(leg_systems, leg_systems[1:]))
            leg_steps = [
                step for step in all_steps
                if (
                    str(step.get("from", "") or "").strip().upper(),
                    str(step.get("to", "") or "").strip().upper(),
                ) in pairs
            ]
        selected_pairs = {
            (
                str(step.get("from", "") or "").strip().upper(),
                str(step.get("to", "") or "").strip().upper(),
            )
            for step in leg_steps
        }
        raw_segments = source.get("cyno_segments", [])
        segments = [
            dict(segment) for segment in raw_segments
            if isinstance(segment, dict)
            and (
                str(segment.get("black_ops_from", "") or "").strip().upper(),
                str(segment.get("black_ops_to", "") or "").strip().upper(),
            ) in selected_pairs
        ] if isinstance(raw_segments, list) else []
        cyno_steps: list[dict[str, object]] = []
        cyno_systems: list[str] = []
        for segment in segments:
            systems = [
                str(value).strip().upper()
                for value in segment.get("systems", [])
                if str(value).strip()
            ] if isinstance(segment.get("systems", []), list) else []
            if systems:
                if not cyno_systems:
                    cyno_systems.extend(systems)
                elif cyno_systems[-1] == systems[0]:
                    cyno_systems.extend(systems[1:])
                else:
                    cyno_systems.extend(systems)
            raw_segment_steps = segment.get("steps", [])
            if isinstance(raw_segment_steps, list):
                cyno_steps.extend(dict(step) for step in raw_segment_steps if isinstance(step, dict))

        payload = dict(source)
        next_target = targets[target_position]
        # A target that is already the conduit/cyno starting system is a real
        # escalation stop even though it creates no travel edge.  Keep that stop
        # attached to the sequential slice for display/accounting instead of
        # silently making the following system look like stop #1.  ESI delivery
        # still starts with the next travelled leg, so no pointless waypoint is
        # sent back to the system the pilots are already in.
        current_start_target = next((
            target
            for target, index in zip(targets, indexes)
            if index == start_index and target == current_system
        ), "")
        payload.update({
            "targets": [next_target],
            "current_start_target": current_start_target,
            "route_systems": leg_systems,
            "black_ops_route": leg_systems,
            "steps": leg_steps,
            "black_ops_steps": leg_steps,
            "target_route_indexes": [len(leg_systems) - 1],
            "route_legs": [
                float(step.get("distance_ly", 0.0) or 0.0)
                for step in leg_steps
                if str(step.get("kind", "") or "").casefold() == "jump"
            ],
            "jump_count": sum(1 for step in leg_steps if str(step.get("kind", "") or "").casefold() == "jump"),
            "normal_gate_count": sum(1 for step in leg_steps if str(step.get("kind", "") or "").casefold() == "gate"),
            "ansiblex_count": sum(1 for step in leg_steps if str(step.get("kind", "") or "").casefold() == "ansiblex"),
            "cyno_segments": segments,
            "cyno_steps": cyno_steps,
            "cyno_route": cyno_systems,
            "cyno_gate_count": sum(1 for step in cyno_steps if str(step.get("kind", "") or "").casefold() == "gate"),
            "cyno_ansiblex_count": sum(1 for step in cyno_steps if str(step.get("kind", "") or "").casefold() == "ansiblex"),
            "cyno_bridge_count": sum(1 for step in cyno_steps if str(step.get("kind", "") or "").casefold() == "bridge"),
            "sequential": True,
            "sequential_target": next_target,
        })
        if not cyno_steps and str(source.get("jump_profile", "") or "") == "gates":
            payload["cyno_steps"] = leg_steps
            payload["cyno_route"] = leg_systems
        return self._normalize_planner_route_payload(
            payload, context="recommended sequential slice"
        )

    def _sequential_route_characters_at_target(self, target: str) -> bool:
        target = str(target or "").strip().upper()
        if not target:
            return False
        conduit = self._escalation_black_ops_character()
        conduit_system = (
            str(conduit.get("current_system_name", "") or "").strip().upper()
            if conduit is not None else ""
        )
        if conduit_system != target:
            return False
        if self._escalation_profile_key() == "gates":
            return True
        cyno = self._escalation_cyno_character()
        cyno_system = (
            str(cyno.get("current_system_name", "") or "").strip().upper()
            if cyno is not None else ""
        )
        return bool(cyno_system and cyno_system == target)

    def _commit_sequential_route_advance(
        self,
        signature: str,
        expected_target: str,
        generation: int,
    ) -> None:
        if generation != int(getattr(self, "_sequential_route_generation", 0) or 0):
            return
        if signature != str(getattr(self, "_sequential_route_pending_signature", "") or ""):
            return
        self._sequential_route_pending_signature = ""
        if not isinstance(self.recommended_route_result, dict):
            return
        active_target = str(
            self.config.get("sequential_route_last_target", "") or ""
        ).strip().upper()
        if active_target != expected_target:
            return
        if not self._sequential_route_characters_at_target(expected_target):
            return
        payload = self._current_recommended_route_payload(for_delivery=True)
        next_target = str(payload.get("sequential_target", "") or "").strip().upper()
        if not next_target or next_target == expected_target:
            return
        self.config.set("sequential_route_last_target", next_target)
        # Full-route mode changes only the visual payload. Delivery remains the
        # current sequential leg, so refreshing the display here is safe.
        self.display_recommended_route(self.recommended_route_result)
        if hasattr(self, "map_tool"):
            self.map_tool.sync_dynamic_state(force=True)
        self.navigation_status_label.setText(
            self.tr("sequential_route_auto_sending", target=next_target)
        )
        self.send_combined_recommended_routes()

    def _maybe_advance_sequential_route(self) -> None:
        if not isinstance(self.recommended_route_result, dict):
            return
        last_target = str(
            self.config.get("sequential_route_last_target", "") or ""
        ).strip().upper()
        if not last_target or not self._sequential_route_characters_at_target(last_target):
            self._sequential_route_pending_signature = ""
            self._sequential_route_generation = int(
                getattr(self, "_sequential_route_generation", 0) or 0
            ) + 1
            return
        payload = self._current_recommended_route_payload(for_delivery=True)
        next_target = str(payload.get("sequential_target", "") or "").strip().upper()
        if not next_target or next_target == last_target:
            return
        conduit = self._escalation_black_ops_character() or {}
        cyno = self._escalation_cyno_character() or {}
        signature = ":".join((
            last_target,
            next_target,
            str(conduit.get("character_id", 0) or 0),
            str(cyno.get("character_id", 0) or 0),
        ))
        if signature == str(getattr(self, "_sequential_route_pending_signature", "") or ""):
            return
        generation = int(getattr(self, "_sequential_route_generation", 0) or 0) + 1
        self._sequential_route_generation = generation
        self._sequential_route_pending_signature = signature
        self.navigation_status_label.setText(
            self.tr("sequential_route_auto_waiting", target=next_target, seconds=6)
        )
        QTimer.singleShot(
            6_000,
            lambda sig=signature, target=last_target, serial=generation:
                self._commit_sequential_route_advance(sig, target, serial),
        )

    def _map_route_payload(self) -> dict[str, object]:
        escalation_plan: dict[str, object] = {}
        if isinstance(self.recommended_route_result, dict):
            escalation_plan = self._current_recommended_route_payload(
                self.recommended_route_result
            )
        current_jump: dict[str, object] = {}
        if isinstance(self.current_jump_route_result, dict):
            current_jump = self._normalize_planner_route_payload(
                dict(self.current_jump_route_result), context="map current route"
            )
        # A route explicitly calculated by the user owns the cyan current-route
        # layer until another route is calculated or it is cleared. Periodic ESI
        # location refreshes may update cached client routes, but must not draw
        # them over the selected A→B/temporary route.
        allow_cached_esi_routes = (
            self._explicit_map_route_source in {"", "esi"}
            and not current_jump
            and not escalation_plan
        )
        gate_routes = (
            {name: dict(route) for name, route in self.character_gate_routes.items()}
            if allow_cached_esi_routes
            else {}
        )
        has_active_route = bool(current_jump or escalation_plan or gate_routes)
        return {
            "escalation_plan": escalation_plan,
            "current_jump": current_jump,
            "gate_routes": gate_routes,
            "ansiblex_links": serialize_ansiblex_links(self._ansiblex_links()),
            "pharolux_suggestions": self._pharolux_route_suggestions() if has_active_route else [],
            "pharolux_beacons": self._cached_pharolux_map_rows(),
        }

    def _save_character_gate_routes(self) -> None:
        if not bool(getattr(self, "_route_persist_on_close", False)):
            self.config.set("map_character_gate_routes", {})
            return
        self.config.set(
            "map_character_gate_routes",
            {name: dict(route) for name, route in self.character_gate_routes.items()},
        )

    def _ansiblex_links(self) -> list[AnsiblexLink]:
        links = load_ansiblex_links(self.config.get("ansiblex_links", []))
        promoted: list[AnsiblexLink] = []
        changed = False
        for link in links:
            # Older PEARL builds persisted ESI/imported links as ``unknown`` and
            # rendered a question mark. A recognized endpoint pair is useful
            # immediately, so load every enabled cached pair as active. Players
            # can still disable or correct a bad pair from the Ansiblex panel.
            if link.enabled and link.state == "unknown":
                link = AnsiblexLink(
                    id=link.id, from_system=link.from_system, to_system=link.to_system,
                    name=link.name, enabled=True, reason=link.reason, source=link.source,
                    structure_ids=link.structure_ids, character_ids=link.character_ids,
                    state="active",
                    disabled_until=link.disabled_until,
                )
                changed = True
            promoted.append(link)
        normalized = merge_ansiblex_links([], promoted)
        if len(normalized) != len(promoted):
            changed = True
        if changed:
            self.config.data["ansiblex_links"] = serialize_ansiblex_links(normalized)
            self.config.save()
        return normalized

    def _save_ansiblex_links(self, links: Iterable[AnsiblexLink]) -> None:
        normalized = merge_ansiblex_links([], list(links))
        self.config.set("ansiblex_links", serialize_ansiblex_links(normalized))
        self.refresh_ansiblex_list()
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

    def refresh_ansiblex_list(self) -> None:
        if not hasattr(self, "ansiblex_list"):
            return
        selected_id = ""
        current = self.ansiblex_list.currentItem()
        if current is not None:
            selected_id = str(current.data(Qt.ItemDataRole.UserRole) or "")
        self.ansiblex_list.clear()
        for link in self._ansiblex_links():
            marker = "●" if link.available_for() else "×"
            label = f"{marker} {link.from_system} ↔ {link.to_system}"
            if link.reason:
                label += f" · {link.reason}"
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, link.id)
            if not link.available_for():
                item.setForeground(Qt.GlobalColor.red)
            self.ansiblex_list.addItem(item)
            if link.id == selected_id:
                self.ansiblex_list.setCurrentItem(item)

    def on_ansiblex_settings_changed(self, *_args: object) -> None:
        if self._restoring_settings:
            return
        self.config.data.update({
            "escalation_gate_use_ansiblex": self.ansiblex_use_checkbox.isChecked(),
            "escalation_navigation_use_ansiblex": self.ansiblex_use_checkbox.isChecked(),
            "escalation_jump_hybrid_use_regional_gates": self.escalation_regional_gates_checkbox.isChecked(),
            "escalation_jump_hybrid_max_normal_gates": int(self.ansiblex_max_gates_combo.currentData() or 0),
            "escalation_pharolux_waypoint_distance": int(self.escalation_pharolux_distance_combo.currentData() or 0),
        })
        self.config.save()

    def on_route_persistence_toggled(self, checked: bool) -> None:
        if self._restoring_settings:
            return
        self._route_persist_on_close = bool(checked)
        self.config.data["route_persist_on_close"] = self._route_persist_on_close
        if self._route_persist_on_close:
            if isinstance(self.temporary_route_result, dict):
                self.config.data["map_current_route"] = dict(self.temporary_route_result)
            if isinstance(self.recommended_route_result, dict):
                self.config.data["map_escalation_plan"] = dict(self.recommended_route_result)
            self.config.data["map_character_gate_routes"] = dict(self.character_gate_routes)
        else:
            self.config.data["map_current_route"] = {}
            self.config.data["map_escalation_plan"] = {}
            self.config.data["map_character_gate_routes"] = {}
        self.config.save()

    def on_route_hybrid_settings_changed(self, *_args: object) -> None:
        if self._restoring_settings:
            return
        self.config.data.update({
            "route_gate_use_ansiblex": self.route_ansiblex_use_checkbox.isChecked(),
            "route_navigation_use_ansiblex": self.route_ansiblex_use_checkbox.isChecked(),
            "route_use_thera_turnur": self.route_wormhole_use_checkbox.isChecked(),
            "route_use_pathfinder_wormholes": self.route_pathfinder_use_checkbox.isChecked(),
            "route_persist_on_close": self.route_persist_checkbox.isChecked(),
            "route_jump_hybrid_use_regional_gates": self.route_regional_gates_checkbox.isChecked(),
            "route_jump_hybrid_max_normal_gates": int(self.route_max_gates_combo.currentData() or 0),
            "route_pharolux_waypoint_distance": int(self.route_pharolux_distance_combo.currentData() or 0),
        })
        self.config.save()

    def _ensure_navigation_mode_selected(self) -> bool:
        if self._navigation_profile_key():
            return True
        self.navigation_jump_profile_combo.setFocus()
        self.navigation_status_label.setText(self.tr("navigation_route_mode_required"))
        self.navigation_jump_profile_combo.setToolTip(
            self.tr("navigation_route_mode_required")
        )
        return False

    def _escalation_origin_character_id(self) -> int | None:
        combo = getattr(self, "escalation_origin_character_combo", None)
        raw = (
            combo.currentData()
            if combo is not None
            else self.config.get("escalation_origin_character_id")
        )
        if raw in (None, ""):
            # One-time compatibility fallback for configurations created before
            # 0.8.10, when both planners silently shared the A -> B origin.
            return self._navigation_origin_character_id()
        try:
            return int(raw)
        except (TypeError, ValueError):
            return None

    def _escalation_origin_system(self) -> str:
        character = self._character_by_id(self._escalation_origin_character_id())
        if character is None:
            return ""
        return str(character.get("current_system_name", "") or "").strip().upper()

    def _on_escalation_origin_character_changed(self, *_args: object) -> None:
        if self._loading_navigation_ui or self._restoring_settings:
            return
        self.save_settings()
        self._update_navigation_send_button_state()
        # A route calculated from another pilot's location must never be sent to
        # the newly selected pilot. Recalculate in place while preserving the
        # visible result until the replacement is ready.
        if isinstance(self.recommended_route_result, dict) and len(self._active_route_entries()) >= 2:
            QTimer.singleShot(0, lambda: self.calculate_recommended_route(preserve_existing=True))

    def _route_black_ops_character(self) -> dict[str, object] | None:
        character_id = self._navigation_origin_character_id()
        return self._character_by_id(character_id) if character_id else None

    def _route_cyno_character(self) -> dict[str, object] | None:
        if self._navigation_profile_key() == "gates":
            return None
        combo = getattr(self, "navigation_destination_character_combo", None)
        character_id = (
            combo.currentData()
            if combo is not None
            else self.config.get("navigation_destination_character_id")
        )
        return self._character_by_id(character_id)

    def _escalation_black_ops_character(self) -> dict[str, object] | None:
        character_id = self._escalation_origin_character_id()
        return self._character_by_id(character_id) if character_id else None

    def _escalation_cyno_character(self) -> dict[str, object] | None:
        if self._escalation_profile_key() == "gates":
            return None
        combo = getattr(self, "escalation_destination_character_combo", None)
        character_id = (
            combo.currentData()
            if combo is not None
            else self.config.get("escalation_destination_character_id")
        )
        return self._character_by_id(character_id)

    def _route_send_character(self) -> dict[str, object] | None:
        """Compatibility alias for actions that target the primary pilot."""
        return self._route_black_ops_character()

    def _escalation_send_character(self) -> dict[str, object] | None:
        """Compatibility alias for the primary multi-stop pilot."""
        return self._escalation_black_ops_character()

    def _update_navigation_destination_character_visibility(self) -> None:
        route_profile = self._navigation_profile_key() or "gates"
        route_gates = route_profile == "gates"
        escalation_profile = self._escalation_profile_key() if hasattr(self, "escalation_jump_profile_combo") else "gates"
        escalation_gates = escalation_profile == "gates"

        self.navigation_jump_settings_button.setVisible(not route_gates)
        self.route_ansiblex_use_checkbox.setVisible(route_gates)
        self.route_wormhole_use_checkbox.setVisible(route_gates)
        self.route_pathfinder_use_checkbox.setVisible(route_gates)
        self.route_ansiblex_use_checkbox.setText(self.tr("navigation_use_ansiblex_gates"))
        self.route_wormhole_use_checkbox.setText(self.tr("navigation_use_thera_turnur"))
        self.route_pathfinder_use_checkbox.setText(self.tr("navigation_use_pathfinder_wormholes"))
        self.route_ansiblex_use_checkbox.setToolTip(self.tr("navigation_use_ansiblex_gates_tooltip"))
        self.route_wormhole_use_checkbox.setToolTip(self.tr("navigation_use_thera_turnur_tooltip"))
        self.route_pathfinder_use_checkbox.setToolTip(self.tr("navigation_use_pathfinder_wormholes_tooltip"))
        self.route_jump_ansiblex_checkbox.setText(self.tr("navigation_jump_hybrid_option"))
        self.route_jump_ansiblex_checkbox.setToolTip(self.route_jump_ansiblex_checkbox.text())
        self.route_regional_gates_checkbox.setVisible(not route_gates)
        self.route_regional_gates_checkbox.setText(self.tr("navigation_regional_gates_option"))
        self.route_regional_gates_checkbox.setToolTip(self.tr("navigation_regional_gates_tooltip"))
        self.route_max_gates_label.setVisible(not route_gates)
        self.route_max_gates_combo.setVisible(not route_gates)
        self.route_pharolux_distance_label.setVisible(not route_gates)
        self.route_pharolux_distance_combo.setVisible(not route_gates)
        self.route_pharolux_distance_label.setText(self.tr("pharolux_waypoint_distance"))
        self.route_pharolux_distance_combo.setEnabled(
            not route_gates and self.route_use_pharolux_checkbox.isChecked()
        )

        self.escalation_jump_settings_button.setVisible(not escalation_gates)
        self.ansiblex_use_checkbox.setVisible(escalation_gates)
        self.navigation_hybrid_hint_label.setVisible(escalation_gates)
        self.navigation_hybrid_hint_label.setText(self.tr("navigation_gate_ansiblex_hint"))
        self.ansiblex_use_checkbox.setText(self.tr("navigation_use_ansiblex_gates"))
        self.ansiblex_use_checkbox.setToolTip(self.ansiblex_use_checkbox.text())
        self.escalation_jump_ansiblex_checkbox.setText(self.tr("navigation_jump_hybrid_option"))
        self.escalation_jump_ansiblex_checkbox.setToolTip(self.escalation_jump_ansiblex_checkbox.text())
        self.escalation_regional_gates_checkbox.setVisible(not escalation_gates)
        self.escalation_regional_gates_checkbox.setText(self.tr("navigation_regional_gates_option"))
        self.escalation_regional_gates_checkbox.setToolTip(self.tr("navigation_regional_gates_tooltip"))
        self.ansiblex_max_gates_label.setVisible(not escalation_gates)
        self.ansiblex_max_gates_combo.setVisible(not escalation_gates)
        self.escalation_pharolux_distance_label.setVisible(not escalation_gates)
        self.escalation_pharolux_distance_combo.setVisible(not escalation_gates)
        self.escalation_pharolux_distance_label.setText(self.tr("pharolux_waypoint_distance"))
        self.escalation_pharolux_distance_combo.setEnabled(
            not escalation_gates and self.escalation_use_pharolux_checkbox.isChecked()
        )

        self.navigation_destination_character_label.setVisible(not route_gates)
        self.navigation_destination_character_combo.setVisible(not route_gates)
        self.fuel_ship_label.setVisible(not route_gates)
        self.fuel_ship_combo.setVisible(not route_gates)
        self.fuel_group.setVisible(not route_gates)
        self.navigation_send_cyno_route_button.setVisible(False)
        self.route_use_pharolux_checkbox.setVisible(not route_gates)
        self.route_use_pharolux_checkbox.setText(self.tr("navigation_use_pharolux"))
        self.route_use_pharolux_checkbox.setToolTip(self.route_use_pharolux_checkbox.text())
        self.navigation_cyno_route_label.setVisible(not route_gates)
        self.navigation_cyno_route_text.setVisible(not route_gates)
        self.navigation_black_ops_route_label.setVisible(not route_gates)
        self.navigation_multi_cyno_label.setVisible(not escalation_gates)
        self.navigation_multi_cyno_route_text.setVisible(not escalation_gates)
        self.navigation_multi_black_ops_label.setVisible(not escalation_gates)
        self.navigation_send_cyno_plan_button.setVisible(False)
        self.escalation_use_pharolux_checkbox.setVisible(not escalation_gates)
        self.escalation_use_pharolux_checkbox.setText(self.tr("navigation_use_pharolux"))
        self.escalation_use_pharolux_checkbox.setToolTip(self.escalation_use_pharolux_checkbox.text())
        self._update_route_send_button_labels()
        self._update_navigation_send_button_state()
        self.quick_route_auto_show_map_checkbox.setText(
            self.tr("quick_route_auto_show_map")
        )
        self.quick_route_auto_show_map_checkbox.setToolTip(
            self.tr("quick_route_auto_show_map_help")
        )
        self.route_jump_settings_dialog.setWindowTitle(self.tr("navigation_route_settings_title"))
        self.escalation_jump_settings_dialog.setWindowTitle(self.tr("navigation_escalation_settings_title"))

    def _update_route_send_button_labels(self) -> None:
        if not hasattr(self, "navigation_set_destination_button"):
            return
        route_profile = self._navigation_profile_key()
        route_ship = str(self.fuel_ship_combo.currentData() or "")
        if route_profile == "gates":
            route_text = self.tr("navigation_send_route")
        elif self._route_black_ops_character() is None:
            route_text = self.tr("navigation_send_cyno_only")
        else:
            route_text = self.tr("navigation_send_ship_and_cyno", ship=route_ship or JUMP_PROFILES.get(route_profile, JUMP_PROFILES["black_ops"]).label)
        escalation_profile = self._escalation_profile_key()
        escalation_ship = str(self.escalation_ship_combo.currentData() or "")
        if escalation_profile == "gates":
            escalation_text = self.tr("navigation_send_route")
        else:
            escalation_text = self.tr("navigation_send_ship_and_cyno", ship=escalation_ship or JUMP_PROFILES.get(escalation_profile, JUMP_PROFILES["black_ops"]).label)
        self._set_compact_long_button(
            self.navigation_set_destination_button,
            self._compact_table_header(route_text, maximum_line=12),
            split=False,
        )
        self._set_compact_long_button(
            self.navigation_send_route_button,
            self._compact_table_header(escalation_text, maximum_line=12),
            split=False,
        )

    def _update_navigation_send_button_state(self) -> None:
        route_ready = isinstance(self.temporary_route_result, dict)
        route_needs_cyno = self._navigation_profile_key() != "gates"
        route_cyno_ready = (
            not route_needs_cyno
            or (
                self._route_cyno_character() is not None
                and bool((self.temporary_route_result or {}).get("cyno_route", []))
                and bool((self.temporary_route_result or {}).get("cyno_route_available", True))
            )
        )
        route_uses_wormholes = bool((self.temporary_route_result or {}).get("uses_wormholes", False))
        route_primary_ready = self._route_black_ops_character() is not None
        route_manual_cyno_only = route_needs_cyno and not route_primary_ready
        self.navigation_set_destination_button.setEnabled(
            route_ready
            and (route_primary_ready or route_manual_cyno_only)
            and route_cyno_ready
            and not route_uses_wormholes
        )
        self.navigation_set_destination_button.setToolTip(
            self.tr("navigation_wormhole_route_manual") if route_uses_wormholes else ""
        )
        self.navigation_send_cyno_route_button.setEnabled(False)

        plan_ready = isinstance(self.recommended_route_result, dict)
        plan_needs_cyno = self._escalation_profile_key() != "gates"
        plan_cyno_ready = (
            not plan_needs_cyno
            or (
                self._escalation_cyno_character() is not None
                and bool((self.recommended_route_result or {}).get("cyno_route", []))
                and bool((self.recommended_route_result or {}).get("cyno_route_available", True))
            )
        )
        self.navigation_send_route_button.setEnabled(
            plan_ready
            and self._escalation_black_ops_character() is not None
            and plan_cyno_ready
        )
        self.navigation_send_cyno_plan_button.setEnabled(False)

    def refresh_escalation_route_controls(self) -> None:
        if not hasattr(self, "navigation_recommend_button"):
            return
        count = len(self._active_route_entries())
        enabled = count >= 2 and not self.background_tasks.is_active("navigation")
        self.navigation_recommend_button.setVisible(True)
        self.navigation_recommend_button.setMinimumHeight(30)
        self.navigation_recommend_button.setEnabled(enabled)
        self.navigation_recommend_button.setToolTip(
            "" if count >= 2 else self.tr("navigation_need_two_escalations")
        )

    def on_jump_profile_changed(self, *_args: object) -> None:
        profile_key = self._navigation_profile_key()
        selected = str(self.config.get("navigation_jump_ship", self.config.get("navigation_black_ops_ship", "Redeemer")) or "")
        self._populate_jump_ship_combo(self.fuel_ship_combo, profile_key, selected)
        if not self._restoring_settings and not self._loading_navigation_ui:
            self.config.set("navigation_jump_profile", profile_key)
            if profile_key != "gates":
                self.config.set("navigation_last_jump_profile", profile_key)
        self.navigation_jump_profile_combo.setToolTip("")
        self._update_navigation_destination_character_visibility()
        self._update_navigation_send_button_state()
        self._update_route_ship_fields()
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))


    def map_set_ansiblex_endpoint(self, system: str, endpoint: int) -> None:
        normalized = system.strip().upper()
        if endpoint == 1:
            self.ansiblex_pending_first = normalized
            self.statusBar().showMessage(
                self.tr("ansiblex_first_selected", system=normalized), 5000
            )
            return
        first = self.ansiblex_pending_first
        if not first:
            self.statusBar().showMessage(self.tr("ansiblex_select_first"), 5000)
            return
        if first == normalized:
            self.statusBar().showMessage(self.tr("ansiblex_same_system"), 5000)
            return
        link = AnsiblexLink(
            id=f"ansiblex:{uuid.uuid4().hex}",
            from_system=first,
            to_system=normalized,
            name=f"{first} ↔ {normalized}",
            source="manual",
        )
        # A system may belong to only one bidirectional Ansiblex pair. A new
        # manual correction replaces any cached/discovered connection touching
        # either endpoint before the pair is merged and deduplicated.
        current_links = remove_links_for_system(self._ansiblex_links(), first)
        current_links = remove_links_for_system(current_links, normalized)
        self._save_ansiblex_links(merge_ansiblex_links(current_links, [link]))
        self.ansiblex_pending_first = ""
        self.statusBar().showMessage(
            self.tr("ansiblex_created", start=first, end=normalized), 5000
        )

    def map_remove_ansiblex(self, system: str) -> None:
        normalized = str(system or "").strip().upper()
        links = self._ansiblex_links()
        updated = remove_links_for_system(links, normalized)
        removed = len(links) - len(updated)
        if removed <= 0:
            self.statusBar().showMessage(self.tr("ansiblex_none_here", system=normalized), 4500)
            return
        self._save_ansiblex_links(updated)
        self.statusBar().showMessage(
            self.tr("ansiblex_removed_here", system=normalized, count=removed), 5000
        )

    def map_disable_ansiblex(self, system: str) -> None:
        normalized = str(system or "").strip().upper()
        links = self._ansiblex_links()
        touching = [
            link for link in links
            if normalized in {link.from_system, link.to_system}
        ]
        if not touching:
            self.statusBar().showMessage(self.tr("ansiblex_none_here", system=normalized), 4500)
            return
        self._save_ansiblex_links(
            temporarily_disable_links_for_system(links, normalized)
        )
        self.statusBar().showMessage(
            self.tr("ansiblex_disabled_24h", system=normalized), 5000
        )

    def import_ansiblex_text(self) -> None:
        text, accepted = QInputDialog.getMultiLineText(
            self, self.tr("ansiblex_import_title"), self.tr("ansiblex_import_prompt")
        )
        if not accepted or not text.strip():
            return
        discovered = parse_ansiblex_text(text, self.universe.system_to_region)
        if not discovered:
            self.navigation_status_label.setText(self.tr("ansiblex_import_none"))
            return
        merged = merge_ansiblex_links(self._ansiblex_links(), discovered)
        self._save_ansiblex_links(merged)
        self.navigation_status_label.setText(
            self.tr("ansiblex_imported", count=len(discovered))
        )

    def _selected_ansiblex_id(self) -> str:
        item = self.ansiblex_list.currentItem() if hasattr(self, "ansiblex_list") else None
        return str(item.data(Qt.ItemDataRole.UserRole) or "") if item is not None else ""

    def toggle_selected_ansiblex(self) -> None:
        selected = self._selected_ansiblex_id()
        if not selected:
            return
        updated: list[AnsiblexLink] = []
        for link in self._ansiblex_links():
            if link.id != selected:
                updated.append(link)
                continue
            disabled = link.available_for()
            reason = self.tr("ansiblex_disabled_reason") if disabled else ""
            updated.append(AnsiblexLink(
                id=link.id, from_system=link.from_system, to_system=link.to_system,
                name=link.name, enabled=not disabled, reason=reason, source=link.source,
                structure_ids=link.structure_ids, character_ids=link.character_ids,
                state="disabled" if disabled else "active",
            ))
        self._save_ansiblex_links(updated)

    def remove_selected_ansiblex(self) -> None:
        selected = self._selected_ansiblex_id()
        if not selected:
            return
        self._save_ansiblex_links(
            link for link in self._ansiblex_links() if link.id != selected
        )

    def _ansiblex_cache_is_fresh(self) -> bool:
        try:
            updated_at = float(self.config.get("ansiblex_cache_updated_at", 0.0) or 0.0)
        except (TypeError, ValueError):
            return False
        refresh_seconds = max(300, int(self.config.get("structure_cache_refresh_seconds", 7200) or 7200))
        return bool(self._ansiblex_links()) and updated_at > 0 and (time.time() - updated_at) < refresh_seconds

    def run_ansiblex_task(
        self,
        function: Callable[[], object],
        on_success: Callable[[object], None],
        *,
        interactive: bool,
    ) -> bool:
        """Refresh structures without creating Qt worker objects."""
        if self.background_tasks.is_active("ansiblex"):
            if interactive:
                self.navigation_status_label.setText(self.tr("ansiblex_refresh_running"))
            return False
        self._ansiblex_interactive_search = bool(interactive)
        self.ansiblex_success_callback = on_success
        return self.background_tasks.start(
            "ansiblex",
            function,
            on_success=self.on_ansiblex_task_succeeded,
            on_error=self.on_ansiblex_task_failed,
            on_done=self.on_ansiblex_thread_finished,
            group="esi_structures",
            queue_if_group_busy=True,
        )

    def on_ansiblex_task_succeeded(self, result: object) -> None:
        callback = self.ansiblex_success_callback
        if callback is not None:
            callback(result)

    def on_ansiblex_task_failed(self, error: str) -> None:
        if self._ansiblex_interactive_search:
            self.navigation_status_label.setText(
                self.tr("navigation_operation_failed", error=error)
            )
        else:
            LOGGER.warning("Automatic Ansiblex discovery failed: %s", error)

    def on_ansiblex_thread_finished(self) -> None:
        self.ansiblex_success_callback = None
        self._ansiblex_interactive_search = False
        self._ansiblex_auto_discovery_started = False

    def auto_discover_ansiblex_esi(self, force: bool = False) -> None:
        """Load cached links immediately and refresh ESI at most every two hours."""
        if self._ansiblex_auto_discovery_started:
            return
        if not bool(self.config.get("ansiblex_auto_discovery", True)):
            return
        if not force and self._ansiblex_cache_is_fresh():
            return
        required = set(OPTIONAL_STRUCTURE_ESI_SCOPES)
        characters = self._esi_characters()
        active = self._active_esi_character()
        ordered = ([active] if active is not None else []) + [
            item for item in characters
            if active is None or int(item.get("character_id", 0) or 0) != int(active.get("character_id", 0) or 0)
        ]
        for character in ordered:
            raw_scopes = character.get("scopes", [])
            scopes = {str(value) for value in raw_scopes} if isinstance(raw_scopes, (list, tuple, set)) else set()
            if not required.issubset(scopes):
                continue
            self._ansiblex_auto_discovery_started = True
            self.discover_ansiblex_esi(automatic=True, character=character)
            return

    def discover_ansiblex_esi(
        self,
        automatic: bool = False,
        character: dict[str, object] | None = None,
    ) -> None:
        selected_character = character or self._character_by_id(
            self.esi_manage_character_combo.currentData()
        )
        if selected_character is None:
            if not automatic:
                self.navigation_status_label.setText(self.tr("esi_configuration_required"))
            self._ansiblex_auto_discovery_started = False
            return
        raw_scopes = selected_character.get("scopes", [])
        existing_scopes = (
            tuple(str(value) for value in raw_scopes if str(value).strip())
            if isinstance(raw_scopes, (list, tuple, set)) else ()
        )
        scopes = set(existing_scopes)
        if not set(OPTIONAL_STRUCTURE_ESI_SCOPES).issubset(scopes):
            self._ansiblex_auto_discovery_started = False
            if automatic:
                return
            self._ansiblex_authorization_pending = True
            try:
                url = self.esi_auth.begin_login(
                    DEFAULT_ESI_CLIENT_ID, DEFAULT_REDIRECT_URI,
                    requested_scopes=tuple(dict.fromkeys((*existing_scopes, *OPTIONAL_STRUCTURE_ESI_SCOPES))),
                )
            except Exception as exc:  # noqa: BLE001
                self.navigation_status_label.setText(str(exc))
                return
            self.navigation_status_label.setText(self.tr("ansiblex_authorize_structure_search"))
            QDesktopServices.openUrl(QUrl(url))
            return
        character_record = dict(selected_character)

        # Active-character regions are scanned first. Generic name searches are
        # retained as a compact fallback, but no route button is disabled while
        # this background refresh runs.
        region_names: list[str] = []
        ordered_characters = [character_record, *self._esi_characters()]
        for record in ordered_characters:
            system = str(record.get("current_system_name", "") or "").strip().upper()
            region = self.universe.system_to_region.get(system, "")
            if region and region not in region_names:
                region_names.append(region)
        map_region = str(self.map_tool.region_combo.currentData() or "") if hasattr(self, "map_tool") else ""
        if map_region and map_region != "__universe__" and map_region not in region_names:
            region_names.append(map_region)

        search_terms: list[str] = []
        candidate_systems = [
            str(character_record.get("current_system_name", "") or "").strip().upper(),
            self._navigation_origin_system(),
            self._cyno_origin_system(),
            *self.navigation_favorite_systems()[:5],
        ]
        for system in candidate_systems:
            if system and system not in search_terms:
                search_terms.append(system)
        for region_name in region_names:
            for system_name in self.map_tool.data.region_systems(region_name):
                if system_name not in search_terms:
                    search_terms.append(system_name)
        for generic in ("ansiblex", "jump gate", "jump"):
            if generic not in search_terms:
                search_terms.append(generic)
        search_terms = search_terms[:90 if automatic else 140]
        if not automatic:
            self.navigation_status_label.setText(self.tr("ansiblex_discovering"))

        def task() -> object:
            ids: list[int] = []
            for query in search_terms:
                for structure_id in self.esi_client.search_accessible_structures(
                    character_record, DEFAULT_ESI_CLIENT_ID, query
                ):
                    if structure_id not in ids:
                        ids.append(structure_id)
            found: list[AnsiblexLink] = []
            for structure_id in ids[:600]:
                try:
                    info = self.esi_client.accessible_structure_info(
                        character_record, DEFAULT_ESI_CLIENT_ID, structure_id
                    )
                except Exception:  # noqa: BLE001
                    continue
                if int(info.get("type_id", 0) or 0) != ANSIBLEX_TYPE_ID:
                    continue
                origin = self.universe.system_name(int(info.get("solar_system_id", 0) or 0))
                link = infer_ansiblex_from_structure(
                    str(info.get("name", "") or ""), origin,
                    self.universe.system_to_region, structure_id,
                )
                if link is not None:
                    found.append(link)
            return {
                "links": [item.to_dict() for item in found],
                "character": character_record,
                "structure_count": len(ids),
                "search_count": len(search_terms),
                "automatic": automatic,
            }

        started = self.run_ansiblex_task(
            task, self.on_ansiblex_discovered, interactive=not automatic
        )
        if not started:
            self._ansiblex_auto_discovery_started = False

    def on_ansiblex_discovered(self, result: object) -> None:
        payload = result if isinstance(result, dict) else {}
        raw_links = payload.get("links", [])
        discovered = load_ansiblex_links(raw_links)
        updated_character = payload.get("character")
        if isinstance(updated_character, dict):
            characters = self._esi_characters()
            cid = int(updated_character.get("character_id", 0) or 0)
            for index, value in enumerate(characters):
                if int(value.get("character_id", 0) or 0) == cid:
                    characters[index] = dict(updated_character)
                    break
            self._save_esi_characters(characters)
        self._save_ansiblex_links(merge_ansiblex_links(self._ansiblex_links(), discovered))
        self.config.set("ansiblex_cache_updated_at", time.time())
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
        if not bool(payload.get("automatic", False)):
            self.navigation_status_label.setText(
                self.tr("ansiblex_discovered", count=len(discovered))
            )

    def _invalidate_pending_navigation_result(self) -> None:
        """Prevent any delayed worker/ESI continuation from restoring an old route."""
        self._navigation_generation += 1
        self.navigation_success_callback = None
        # A route request can pause while ESI refreshes locations and then resume
        # from on_location_thread_finished(). Clearing/replacing the route must
        # cancel those continuations too, otherwise a deleted route can return a
        # few seconds later after the location worker finishes.
        self._calculate_after_location_refresh = False
        self._calculate_temporary_after_location_refresh = False
        self._recommend_after_location_refresh = False
        self._last_pharolux_notice_signature = ()

    def _after_route_clear(self, message_key: str) -> None:
        self.refresh_map_route_context()
        if hasattr(self, "map_tool"):
            self.map_tool.clear_route_visuals()
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
        self.statusBar().showMessage(self.tr(message_key), 4000)

    def clear_temporary_route(self) -> None:
        self._invalidate_pending_navigation_result()
        current_source = str((self.current_jump_route_result or {}).get("source", ""))
        self.temporary_route_result = None
        self._show_temporary_fuel_result(None)
        self.navigation_temporary_destination_edit.clear()
        if current_source == "temporary_route":
            self.current_jump_route_result = None
            self.config.set("map_current_route", {})
            self._explicit_map_route_source = "cleared"
            self.current_fuel_result = None
            self.navigation_result_label.clear()
            self.navigation_route_text.clear()
            self.navigation_cyno_route_text.clear()
            self.fuel_queue_current_button.setEnabled(False)
            self.fuel_result_label.setText(self.tr("fuel_not_calculated"))
        # Pending/confirmed fuel expense records are intentionally untouched.
        self._after_route_clear("navigation_temporary_cleared")

    def clear_current_navigation_route(self) -> None:
        self._invalidate_pending_navigation_result()
        self.current_jump_route_result = None
        # The A→B planner stores the same calculated route in both fields.  The
        # older clear action only removed current_jump_route_result, leaving
        # temporary_route_result available to show_cached_navigation().  A later
        # UI/fuel refresh could therefore flash the deleted route back on screen.
        self.temporary_route_result = None
        self._explicit_map_route_source = "cleared"
        self.current_fuel_result = None
        self.config.set("map_current_route", {})
        self.navigation_result_label.clear()
        self.navigation_route_text.clear()
        self.navigation_cyno_route_text.clear()
        self._show_temporary_fuel_result(None)
        self.fuel_queue_current_button.setEnabled(False)
        self.fuel_result_label.setText(self.tr("fuel_not_calculated"))
        character = self._route_cyno_character()
        if character is not None:
            self.character_gate_routes.pop(str(character.get("name", "") or ""), None)
            self._save_character_gate_routes()
        # Clearing presentation state never commits, removes, or recalculates fuel.
        self._after_route_clear("navigation_current_cleared")

    def clear_recommended_route(self) -> None:
        self._invalidate_pending_navigation_result()
        previous = self.recommended_route_result or {}
        previous_event_id = str(previous.get("fuel_event_id", "") or "")
        current_event_id = str((self.current_fuel_result or {}).get("fuel_event_id", "") or "")
        self.recommended_route_result = None
        if not self.current_jump_route_result:
            self._explicit_map_route_source = "cleared"
        self.config.set("map_escalation_plan", {})
        self.navigation_multi_summary_label.clear()
        self.navigation_multi_route_text.clear()
        self.navigation_multi_cyno_route_text.clear()
        self.navigation_send_route_button.setEnabled(False)
        self.navigation_send_cyno_plan_button.setEnabled(False)
        if previous_event_id and previous_event_id == current_event_id:
            self.current_fuel_result = None
            self.fuel_queue_current_button.setEnabled(False)
            self.fuel_result_label.setText(self.tr("fuel_not_calculated"))
        # Existing pending and confirmed expenses remain exactly as recorded.
        self._after_route_clear("navigation_recommended_cleared")

    def clear_map_routes(self) -> None:
        self._invalidate_pending_navigation_result()
        self.recommended_route_result = None
        self.config.set("map_escalation_plan", {})
        self.temporary_route_result = None
        self.current_jump_route_result = None
        self.config.set("map_current_route", {})
        self._explicit_map_route_source = "cleared"
        self.current_fuel_result = None
        self.character_gate_routes.clear()
        self._save_character_gate_routes()
        self.navigation_temporary_destination_edit.clear()
        self._show_temporary_fuel_result(None)
        self.navigation_multi_route_text.clear()
        self.navigation_multi_cyno_route_text.clear()
        self.navigation_multi_summary_label.clear()
        self.navigation_route_text.clear()
        self.navigation_cyno_route_text.clear()
        self.navigation_result_label.clear()
        self.navigation_send_route_button.setEnabled(False)
        self.navigation_send_cyno_plan_button.setEnabled(False)
        self.navigation_send_cyno_route_button.setEnabled(False)
        self.fuel_queue_current_button.setEnabled(False)
        self.fuel_result_label.setText(self.tr("fuel_not_calculated"))
        self._after_route_clear("map_routes_cleared")

    def map_set_destination_for_character(self, system: str, target: object) -> None:
        normalized = system.strip().upper()
        system_id = self.universe.system_id(normalized)
        if system_id is None:
            self.statusBar().showMessage(self.tr("navigation_unknown_system", system=normalized), 5000)
            return
        if target == "all":
            characters = self._esi_characters()
        else:
            character = self._character_by_id(target)
            characters = [character] if character is not None else []
        if not characters:
            self.statusBar().showMessage(self.tr("esi_configuration_required"), 5000)
            return
        clear_route = self.navigation_clear_route_checkbox.isChecked()
        records = [dict(item) for item in characters]
        links = self._ansiblex_links()
        use_ansiblex = self.route_ansiblex_use_checkbox.isChecked()

        def task() -> object:
            successes: list[str] = []
            failures: list[str] = []
            updated: list[dict[str, object]] = []
            gate_routes: dict[str, dict[str, object]] = {}
            for record in records:
                name = str(record.get("name", "") or "")
                try:
                    self.esi_client.set_destination(
                        record, DEFAULT_ESI_CLIENT_ID, int(system_id),
                        clear_other_waypoints=clear_route,
                    )
                    successes.append(name)
                    updated.append(record)
                    origin = str(record.get("current_system_name", "") or "").upper()
                    route = (
                        plan_gate_route_with_ansiblex(
                            self.universe.stargates, links, origin, normalized,
                            int(record.get("character_id", 0) or 0), use_ansiblex,
                        )
                        if origin else None
                    )
                    if route is not None:
                        gate_routes[name] = {
                            "systems": list(route.systems),
                            "steps": [step.to_dict() for step in route.steps],
                            "gate_count": route.gate_count,
                            "ansiblex_count": route.ansiblex_count,
                        }
                except Exception:  # noqa: BLE001
                    failures.append(name)
            return {
                "system": normalized, "successes": successes, "failures": failures,
                "records": updated, "gate_routes": gate_routes,
            }

        self.run_navigation_task(task, self.on_multi_destination_sent)

    def on_multi_destination_sent(self, result: object) -> None:
        payload = result if isinstance(result, dict) else {}
        records = payload.get("records", [])
        if isinstance(records, list):
            characters = self._esi_characters()
            by_id = {int(item.get("character_id", 0) or 0): dict(item) for item in records if isinstance(item, dict)}
            characters = [by_id.get(int(item.get("character_id", 0) or 0), item) for item in characters]
            self._save_esi_characters(characters)
        gate_routes = payload.get("gate_routes", {})
        if isinstance(gate_routes, dict):
            for name, route in gate_routes.items():
                if isinstance(route, dict):
                    self.character_gate_routes[str(name)] = dict(route)
            self._save_character_gate_routes()
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
        successes = ", ".join(str(value) for value in payload.get("successes", []))
        failures = ", ".join(str(value) for value in payload.get("failures", []))
        self.navigation_status_label.setText(
            self.tr("map_destination_result", successes=successes or "—", failures=failures or "—")
        )

    @staticmethod
    def _market_offer_event_id(offer_id: str, system: str, ordinal: int) -> str:
        return f"{offer_id}:{system.strip().upper()}:{int(ordinal)}"

    def _map_market_events(self) -> list[dict[str, object]]:
        raw = self.config.get("map_market_events", [])
        if not isinstance(raw, list):
            return []
        cutoff = time.time() - MARKET_TTL_SECONDS
        result: list[dict[str, object]] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            try:
                timestamp = float(item.get("timestamp", 0) or 0)
            except (TypeError, ValueError):
                continue
            if timestamp >= cutoff:
                result.append(dict(item))
        return result[-500:]

    def _record_market_offer_events(
        self,
        offer_id: str,
        channel: str,
        message: ChatMessage,
        result: MatchResult,
        systems: Iterable[SystemMatch],
    ) -> dict[tuple[str, int], str]:
        events = self._map_market_events()
        known = {str(item.get("id", "") or "") for item in events}
        ordinals: Counter[str] = Counter()
        identifiers: dict[tuple[str, int], str] = {}
        timestamp = time.time()
        ignored_systems = {str(value).strip().upper() for value in getattr(self.matcher, "ignored", set())}
        for matched in systems:
            system = matched.system.strip().upper()
            if not system or system in ignored_systems:
                continue
            ordinal = ordinals[system]
            ordinals[system] += 1
            event_id = self._market_offer_event_id(offer_id, system, ordinal)
            identifiers[(system, ordinal)] = event_id
            if event_id in known:
                continue
            events.append({
                "id": event_id,
                "offer_id": offer_id,
                "system": system,
                "region": matched.region,
                "channel": channel,
                "seller": message.author,
                "message": message.text,
                "offer_timestamp": message.timestamp.isoformat(),
                "price": result.price,
                "remaining_time": matched.remaining_time or result.remaining_time,
                "faction": result.faction,
                "timestamp": timestamp,
                "state": "available",
                "monitored": bool(matched.accepted),
            })
            known.add(event_id)
        self.config.set("map_market_events", events[-500:])
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
        return identifiers

    def _set_market_offer_state(self, event_id: str, state: str) -> None:
        if not event_id:
            return
        events = self._map_market_events()
        changed = False
        for event in events:
            if str(event.get("id", "") or "") != event_id:
                continue
            event["state"] = state
            if state == "available":
                event["timestamp"] = time.time()
            changed = True
            break
        if not changed:
            return
        self.config.set("map_market_events", events[-500:])
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

    def handle_map_market_offer_action(
        self, system: str, event_id: str, action: str
    ) -> None:
        event = next(
            (
                item
                for item in self._map_market_events()
                if str(item.get("id", "") or "") == str(event_id)
            ),
            None,
        )
        if event is None:
            self.show_toast(self.tr("map_market_offer_missing"))
            return
        normalized_action = str(action or "").casefold()
        if normalized_action == "unavailable":
            self._set_market_offer_state(event_id, "unavailable")
            self.show_toast(
                self.tr("map_market_marked_unavailable", system=system.upper())
            )
            return
        if normalized_action != "acquire":
            return
        try:
            offer_timestamp = datetime.fromisoformat(
                str(event.get("offer_timestamp", "") or "")
            )
        except ValueError:
            offer_timestamp = datetime.now()
        message = ChatMessage(
            timestamp=offer_timestamp,
            author=str(event.get("seller", "") or self.tr("manual_entry_author")),
            text=str(event.get("message", "") or f"{system} 10/10"),
            raw=str(event.get("message", "") or f"{system} 10/10"),
        )
        matched = SystemMatch(
            system=str(system).strip().upper(),
            region=str(event.get("region", "") or self.universe.system_to_region.get(str(system).strip().upper(), "")),
            accepted=True,
            remaining_time=str(event.get("remaining_time", "") or ""),
        )
        entry_id = self.add_my_escalation(
            str(event.get("channel", "") or ""),
            message,
            matched,
            str(event.get("price", "") or ""),
            str(event.get("remaining_time", "") or ""),
        )
        if entry_id:
            self._set_market_offer_state(event_id, "purchased")

    def _map_intel_events(self) -> list[dict[str, object]]:
        raw = self.config.get("map_intel_events", [])
        if not isinstance(raw, list):
            return []
        cutoff = time.time() - INTEL_TTL_SECONDS
        events: list[dict[str, object]] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            try:
                timestamp = float(item.get("timestamp", 0) or 0)
            except (TypeError, ValueError):
                continue
            if timestamp >= cutoff:
                events.append(dict(item))
        return events

    def _intel_history(self) -> list[dict[str, object]]:
        raw = self.config.get("intel_history", [])
        if not isinstance(raw, list):
            return []
        return [dict(item) for item in raw if isinstance(item, dict)][-250:]

    def populate_intel_history(self) -> None:
        if not hasattr(self, "intel_history_table"):
            return
        self.intel_history_table.setRowCount(0)
        channels: set[str] = set()
        cutoff = time.time() - 3600.0
        history = [
            event for event in self._intel_history()
            if float(event.get("timestamp", 0) or 0) >= cutoff
        ][-100:]
        if not history and self._demo_ui:
            history = self._demo_intel_history()
        for event in history:
            channel = str(event.get("channel", "") or "")
            if channel:
                channels.add(channel)
            self._append_intel_history_row(event, persist=False, apply_filters=False)
        current_channel = str(self.config.get("intel_history_channel_filter", "") or "")
        self.intel_history_channel_filter.blockSignals(True)
        self.intel_history_channel_filter.clear()
        self.intel_history_channel_filter.addItem(self.tr("intel_filter_all_channels"), "")
        for channel in sorted(channels, key=str.casefold):
            self.intel_history_channel_filter.addItem(channel, channel)
        self.intel_history_channel_filter.setCurrentIndex(
            max(0, self.intel_history_channel_filter.findData(current_channel))
        )
        self.intel_history_channel_filter.blockSignals(False)
        type_filter = str(self.config.get("intel_history_type_filter", "all") or "all")
        self.intel_history_type_filter.setCurrentIndex(
            max(0, self.intel_history_type_filter.findData(type_filter))
        )
        self.apply_intel_history_filters()
        QTimer.singleShot(0, self.intel_history_table.scrollToBottom)

    def _append_intel_history_row(
        self,
        event: dict[str, object],
        persist: bool = True,
        apply_filters: bool = True,
    ) -> None:
        if persist:
            history = self._intel_history()
            history.append(dict(event))
            self.config.set("intel_history", history[-250:])
        if not hasattr(self, "intel_history_table"):
            return
        timestamp = float(event.get("timestamp", time.time()) or time.time())
        if not bool(event.get("demo", False)) and timestamp < time.time() - 3600.0:
            return
        row = self.intel_history_table.rowCount()
        self.intel_history_table.insertRow(row)
        state = str(event.get("state", "trigger") or "trigger")
        systems_value = event.get("systems", [])
        systems = tuple(
            str(value).strip().upper() for value in systems_value if str(value).strip()
        ) if isinstance(systems_value, list) else ()
        author = str(event.get("author", "") or "").strip()
        message = str(event.get("message", "") or "").strip()
        time_text = datetime.fromtimestamp(timestamp).strftime("%H:%M")
        display_message = f"{time_text} - {message}"
        full_tooltip = "\n".join(filter(None, (
            f"{self.tr('intel_history_time')}: {datetime.fromtimestamp(timestamp).strftime('%H:%M:%S')}",
            f"{self.tr('intel_history_channel')}: {event.get('channel', '')}",
            f"{self.tr('intel_history_author')}: {author}",
            f"{self.tr('intel_history_systems')}: {', '.join(systems)}",
            message,
        )))
        values = (", ".join(systems), display_message)
        foreground = {
            "always": QColor("#ff5555"),
            "trigger": QColor("#ff6666"),
            "clear": QColor("#75d4ff"),
            "ignore": QColor("#969d99"),
            "wormhole": QColor("#ffb347"),
        }.get(state, QColor("#ffffff"))
        for column, value in enumerate(values):
            item = QTableWidgetItem(value)
            item.setData(Qt.ItemDataRole.UserRole, list(systems))
            item.setData(Qt.ItemDataRole.UserRole + 1, state)
            item.setData(Qt.ItemDataRole.UserRole + 2, str(event.get("channel", "")))
            item.setData(Qt.ItemDataRole.UserRole + 3, str(event.get("map_state", "") or ""))
            item.setData(Qt.ItemDataRole.UserRole + 4, bool(event.get("demo", False)))
            item.setToolTip(full_tooltip)
            item.setForeground(foreground)
            item.setTextAlignment(int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop))
            if bool(event.get("demo", False)):
                font = item.font(); font.setItalic(True); item.setFont(font)
            self.intel_history_table.setItem(row, column, item)
        self.intel_history_table.resizeRowToContents(row)
        self.intel_history_table.setRowHeight(
            row,
            max(28, min(76, self.intel_history_table.rowHeight(row))),
        )
        while self.intel_history_table.rowCount() > 100:
            self.intel_history_table.removeRow(0)
        channel = str(event.get("channel", "") or "")
        if channel and self.intel_history_channel_filter.findData(channel) < 0:
            self.intel_history_channel_filter.addItem(channel, channel)
        if apply_filters:
            self.apply_intel_history_filters()
        QTimer.singleShot(0, self.intel_history_table.scrollToBottom)

    def apply_intel_history_filters(self, *_args: object) -> None:
        if not hasattr(self, "intel_history_table"):
            return
        channel = str(self.intel_history_channel_filter.currentData() or "")
        state = str(self.intel_history_type_filter.currentData() or "all")
        self.config.set("intel_history_channel_filter", channel)
        self.config.set("intel_history_type_filter", state)
        for row in range(self.intel_history_table.rowCount()):
            item = self.intel_history_table.item(row, 0)
            row_state = str(item.data(Qt.ItemDataRole.UserRole + 1) or "") if item else ""
            row_channel = str(item.data(Qt.ItemDataRole.UserRole + 2) or "") if item else ""
            visible = (not channel or row_channel == channel) and (state == "all" or row_state == state)
            self.intel_history_table.setRowHidden(row, not visible)

    def clear_intel_history(self) -> None:
        """Clear only the visible table; retained intel still expires normally on the map."""
        if hasattr(self, "intel_history_table"):
            self.intel_history_table.setRowCount(0)
        self._clear_intel_hover()

    def eventFilter(self, watched: object, event: object) -> bool:
        if (
            hasattr(self, "intel_history_table")
            and watched is self.intel_history_table.viewport()
            and isinstance(event, QEvent)
            and event.type() == QEvent.Type.Leave
        ):
            self._clear_intel_hover()
        if (
            hasattr(self, "locations_import_preview")
            and watched is self.locations_import_preview
            and isinstance(event, QEvent)
            and event.type() == QEvent.Type.KeyPress
            and hasattr(event, "matches")
            and event.matches(QKeySequence.StandardKey.Paste)
        ):
            self.paste_locations_clipboard()
            return True
        return super().eventFilter(watched, event)

    def _intel_danger_coverage(
        self,
    ) -> tuple[dict[str, int], dict[str, tuple[str, ...]]]:
        selected = self.selected_intel_character_ids()
        origins: list[tuple[str, str]] = []
        for character in self._esi_characters():
            character_id = int(character.get("character_id", 0) or 0)
            if character_id not in selected:
                continue
            name = str(character.get("name", "") or "").strip()
            system = str(character.get("current_system_name", "") or "").strip().upper()
            if name and system:
                origins.append((name, system))
        jumps = int(self.intel_danger_jumps_combo.currentData() or 4)
        return self.map_tool.data.combined_danger_coverage(origins, jumps)

    def _record_intel_map_events(
        self,
        channel: str,
        message: ChatMessage,
        systems: tuple[str, ...],
        state: str,
        should_alert: bool,
        always_trigger: bool,
    ) -> None:
        events = self._map_intel_events()
        timestamp = time.time()
        replaced_systems = {system.strip().upper() for system in systems if system.strip()}
        events = [
            event for event in events
            if str(event.get("system", "") or "").upper() not in replaced_systems
        ]
        for system in systems:
            events.append(
                {
                    "system": system,
                    "region": self.map_tool.data.system_region(system),
                    "channel": channel,
                    "author": message.author,
                    "message": message.text,
                    "fingerprint": message.fingerprint,
                    "timestamp": timestamp,
                    "state": state,
                    "alert": should_alert,
                    "always_trigger": always_trigger,
                }
            )
        self.config.set("map_intel_events", events[-200:])
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

    def process_intel_message(self, channel: str, message: ChatMessage) -> None:
        self._maybe_trigger_fleet_spike(message)
        danger, owners = self._intel_danger_coverage()
        decision = evaluate_intel_message(
            message.text,
            self.map_tool.data.systems,
            danger,
            triggers=normalize_terms(self.intel_triggers_edit.toPlainText()),
            clear_markers=normalize_terms(self.intel_clear_edit.toPlainText()),
            ignore_markers=normalize_terms(self.intel_ignore_edit.toPlainText()),
            always_markers=normalize_terms(self.intel_always_edit.toPlainText()),
        )
        if decision.ignored:
            classification = "ignore"
        elif decision.clear:
            classification = "clear"
        elif decision.always_trigger:
            classification = "always"
        else:
            classification = "trigger"
        map_state = "clear" if decision.clear else (
            "alert" if decision.should_alert or decision.always_trigger else "neutral"
        )

        if decision.ignored or decision.systems or decision.always_trigger:
            event = {
                "timestamp": time.time(),
                "channel": channel,
                "author": message.author,
                "systems": list(decision.systems),
                "state": classification,
                "map_state": map_state,
                "message": message.text,
                "in_danger": decision.in_danger,
                "always_trigger": decision.always_trigger,
            }
            self._append_intel_history_row(event)

        if decision.ignored or (not decision.systems and not decision.always_trigger):
            return
        self._record_intel_map_events(
            channel,
            message,
            decision.systems,
            map_state,
            decision.should_alert,
            decision.always_trigger,
        )

        if not decision.should_alert:
            return
        if not self._claim_alert_cooldown("intel"):
            return
        preset = str(self.intel_sound_combo.currentData() or "siren")
        custom = str(self.config.get("intel_custom_sound_path", "") or "")
        self.sound_manager.play(
            preset, custom, volume=self.intel_alert_volume()
        )

        nearest_distance: int | None = None
        nearest_names: tuple[str, ...] = ()
        for system in decision.systems:
            if system not in danger:
                continue
            distance = danger[system]
            if nearest_distance is None or distance < nearest_distance:
                nearest_distance = distance
                nearest_names = owners.get(system, ())
        systems_text = ", ".join(decision.systems) or self.tr("intel_unknown_system")
        if nearest_distance is not None:
            detail = self.tr(
                "intel_alert_distance",
                systems=systems_text,
                jumps=nearest_distance,
                characters=", ".join(nearest_names),
            )
        elif decision.always_trigger:
            detail = self.tr("intel_alert_always", systems=systems_text)
        else:
            detail = systems_text
        if not bool(self.config.get("disable_windows_alert_balloons", True)):
            self.tray.showMessage(
                self.tr("intel_alert_title"),
                f"{detail}\n{channel} | {message.author}: {message.text}",
                QSystemTrayIcon.MessageIcon.Warning,
                10_000,
            )
        self.statusBar().showMessage(self.tr("intel_alert_status", detail=detail), 10_000)

    def map_set_manual_origin(self, system: str) -> None:
        normalized = system.strip().upper()
        manual_index = self.navigation_origin_combo.findData("manual")
        self.navigation_origin_combo.setCurrentIndex(max(0, manual_index))
        self.navigation_manual_edit.setText(normalized)
        self.save_settings()
        self.statusBar().showMessage(self.tr("map_origin_updated", system=normalized), 5000)

    def _active_esi_character(self) -> dict[str, object] | None:
        active_name = self._active_preview_character().strip().casefold()
        if active_name:
            for character in self._esi_characters():
                if str(character.get("name", "") or "").strip().casefold() == active_name:
                    return character
        return next(iter(self._esi_characters()), None)

    def _maybe_show_map_for_quick_route(self) -> None:
        if not bool(self.config.get("quick_route_auto_show_map", True)):
            return
        if not bool(getattr(self, "_map_attached", True)):
            return
        self.tabs.setCurrentIndex(self.map_tool_tab_index)

    def _teamwork_quick_route(self, system: str) -> None:
        self.map_calculate_quick_jump_route(system)

    def map_calculate_quick_gate_route(self, system: str) -> None:
        normalized = system.strip().upper()
        character = self._active_esi_character()
        if character is not None:
            value = f"character:{int(character.get('character_id', 0) or 0)}"
            index = self.navigation_origin_combo.findData(value)
            if index >= 0:
                self.navigation_origin_combo.setCurrentIndex(index)
        gates_index = self.navigation_jump_profile_combo.findData("gates")
        if gates_index >= 0:
            self.navigation_jump_profile_combo.setCurrentIndex(gates_index)
        self.navigation_temporary_destination_edit.setText(normalized)
        self._maybe_show_map_for_quick_route()
        QTimer.singleShot(0, self.calculate_temporary_navigation)

    def map_calculate_quick_jump_route(self, system: str) -> None:
        normalized = system.strip().upper()
        profile = str(self.config.get("navigation_last_jump_profile", "black_ops") or "black_ops")
        if profile == "gates" or profile not in JUMP_PROFILES:
            profile = "black_ops"
        index = self.navigation_jump_profile_combo.findData(profile)
        if index >= 0:
            self.navigation_jump_profile_combo.setCurrentIndex(index)
        self.navigation_temporary_destination_edit.setText(normalized)
        self._maybe_show_map_for_quick_route()
        QTimer.singleShot(0, self.calculate_temporary_navigation)

    # Compatibility alias used by older buttons and saved signal wiring.
    def map_calculate_temporary_route(self, system: str) -> None:
        self.map_calculate_quick_gate_route(system)

    def map_add_navigation_favorite(self, system: str) -> None:
        normalized = system.strip().upper()
        favorites = self.navigation_favorite_systems()
        if normalized not in favorites:
            favorites.append(normalized)
            self.config.set("navigation_favorite_systems", favorites)
            self.refresh_navigation_favorites()
        self.statusBar().showMessage(self.tr("map_favorite_added", system=normalized), 5000)

    def map_toggle_escalation_monitoring(self, system: str) -> None:
        normalized = system.strip().upper()
        if normalized not in self.universe.system_to_region:
            self.statusBar().showMessage(
                self.tr("map_system_not_found", system=normalized), 5000
            )
            return

        extras = {value.upper() for value in split_lines(self.extra_systems_edit.toPlainText())}
        ignored = {value.upper() for value in split_lines(self.ignored_systems_edit.toPlainText())}
        region = str(self.universe.system_to_region.get(normalized, "") or "")
        region_selected = region.casefold() in {value.casefold() for value in self.selected_regions()}
        currently_monitored = normalized in self.matcher.targets and normalized not in self.matcher.ignored

        if currently_monitored:
            extras.discard(normalized)
            if region_selected:
                ignored.add(normalized)
            else:
                ignored.discard(normalized)
            message_key = "map_escalation_monitor_removed"
        else:
            ignored.discard(normalized)
            if not region_selected:
                extras.add(normalized)
            message_key = "map_escalation_monitor_added"

        self.extra_systems_edit.setPlainText("\n".join(sorted(extras)))
        self.ignored_systems_edit.setPlainText("\n".join(sorted(ignored)))
        self.save_settings()
        self.rebuild_matcher()
        self.map_tool.sync_dynamic_state(force=True)
        self.statusBar().showMessage(self.tr(message_key, system=normalized), 5000)
        if self.monitoring:
            self.restart_monitoring()

    def map_select_escalation(self, system: str) -> None:
        normalized = system.strip().upper()
        entry = next(
            (
                item for item in self._my_escalations()
                if str(item.get("system", "") or "").upper() == normalized
                and str(item.get("status", "") or "").casefold() not in {"completed", "expired", "removed"}
            ),
            None,
        )
        if entry is None:
            self.statusBar().showMessage(self.tr("map_no_escalation", system=normalized), 5000)
            return
        entry_id = str(entry.get("id", ""))
        index = self.navigation_target_combo.findData(entry_id)
        if index >= 0:
            self.navigation_target_combo.setCurrentIndex(index)
        self.tabs.setCurrentIndex(self.map_tool_tab_index)
        self.refresh_map_route_context()

    def map_set_esi_destination(self, system: str) -> None:
        character = self._route_send_character()
        self.map_set_destination_for_character(
            system,
            character.get("character_id") if character is not None else None,
        )

    def _build_map_killfeed_group(self) -> QWidget:
        page = QWidget()
        page.setObjectName("compactFeedPage")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(1)

        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)
        self.killfeed_title_label = QLabel()
        self.killfeed_title_label.setObjectName("compactFeedTitle")
        self.killfeed_settings_button = QToolButton()
        self.killfeed_settings_button.setText("⚙")
        self.killfeed_settings_button.setObjectName("compactGearButton")
        self.killfeed_settings_button.setAutoRaise(True)
        self.killfeed_settings_button.clicked.connect(self.show_killfeed_settings)
        header_row.addWidget(self.killfeed_title_label)
        header_row.addStretch()
        header_row.addWidget(self.killfeed_settings_button)
        layout.addLayout(header_row)

        # Region, refresh and standings controls live in a small non-modal
        # settings window so the feed itself only spends space on useful rows.
        self.killfeed_settings_dialog = QDialog(self)
        self.killfeed_settings_dialog.setModal(False)
        self.killfeed_settings_dialog.setMinimumWidth(430)
        settings_layout = QVBoxLayout(self.killfeed_settings_dialog)
        region_controls = QGridLayout()
        self.killfeed_region_label = QLabel()
        self.killfeed_region_combo = ClickOnlyComboBox()
        for region in self.map_tool.data.region_names():
            details = self.map_tool.data.regions.get(region, {})
            self.killfeed_region_combo.addItem(region, int(details.get("id", 0) or 0))
        saved = str(self.config.get("killfeed_region", "") or "")
        index = self.killfeed_region_combo.findText(saved)
        if index >= 0:
            self.killfeed_region_combo.setCurrentIndex(index)
        self.killfeed_current_button = QPushButton()
        self.killfeed_current_button.setObjectName("primaryButton")
        self.killfeed_current_button.clicked.connect(self.use_current_killfeed_region)
        self.killfeed_refresh_button = QPushButton()
        self.killfeed_refresh_button.clicked.connect(self.refresh_regional_killfeed)
        region_controls.addWidget(self.killfeed_region_label, 0, 0)
        region_controls.addWidget(self.killfeed_region_combo, 0, 1, 1, 2)
        region_controls.addWidget(self.killfeed_current_button, 1, 1)
        region_controls.addWidget(self.killfeed_refresh_button, 1, 2)
        region_controls.setColumnStretch(1, 1)
        settings_layout.addLayout(region_controls)

        standings_group = QGroupBox()
        standings = QGridLayout(standings_group)
        standings.setContentsMargins(6, 8, 6, 6)
        self.killfeed_reference_label = QLabel()
        self.killfeed_reference_combo = ClickOnlyComboBox()
        self.killfeed_reference_combo.currentIndexChanged.connect(self.on_killfeed_reference_changed)
        self.killfeed_sync_blues_button = QPushButton()
        self.killfeed_sync_blues_button.clicked.connect(self.authorize_or_refresh_blue_contacts)
        self.killfeed_manual_corporations_label = QLabel()
        self.killfeed_manual_corporations_edit = QLineEdit()
        self.killfeed_manual_corporations_edit.editingFinished.connect(self.save_killfeed_manual_blues)
        self.killfeed_manual_alliances_label = QLabel()
        self.killfeed_manual_alliances_edit = QLineEdit()
        self.killfeed_manual_alliances_edit.editingFinished.connect(self.save_killfeed_manual_blues)
        standings.addWidget(self.killfeed_reference_label, 0, 0)
        standings.addWidget(self.killfeed_reference_combo, 0, 1)
        standings.addWidget(self.killfeed_sync_blues_button, 1, 0, 1, 2)
        standings.addWidget(self.killfeed_manual_corporations_label, 2, 0)
        standings.addWidget(self.killfeed_manual_corporations_edit, 2, 1)
        standings.addWidget(self.killfeed_manual_alliances_label, 3, 0)
        standings.addWidget(self.killfeed_manual_alliances_edit, 3, 1)
        standings.setColumnStretch(1, 1)
        self.killfeed_blues_status_label = QLabel()
        self.killfeed_blues_status_label.setWordWrap(True)
        standings.addWidget(self.killfeed_blues_status_label, 4, 0, 1, 2)
        settings_layout.addWidget(standings_group)

        # Compatibility aliases are retained for measurement exports and old
        # config names, but no longer occupy feed space.
        self.killfeed_options_toggle = QToolButton(self.killfeed_settings_dialog)
        self.killfeed_options_toggle.hide()
        self.killfeed_options_group = standings_group

        self.killfeed_table = QTableWidget(0, 3)
        self.killfeed_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.killfeed_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.killfeed_table.setAlternatingRowColors(True)
        self.killfeed_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.killfeed_table.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.killfeed_table.verticalHeader().setVisible(False)
        header = self.killfeed_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setStretchLastSection(False)
        self.killfeed_table.cellClicked.connect(self.open_killfeed_entry)
        self.killfeed_table.setMinimumSize(0, 0)
        layout.addWidget(self.killfeed_table, 1)
        self.killfeed_status_label = QLabel()
        self.killfeed_status_label.setObjectName("compactFeedStatus")
        layout.addWidget(self.killfeed_status_label)
        self.killfeed_timer = QTimer(self)
        self.killfeed_timer.setInterval(600_000)
        self.killfeed_timer.timeout.connect(self.refresh_regional_killfeed)
        self.killfeed_timer.start()
        self.killfeed_manual_corporations_edit.setText(
            ", ".join(str(value) for value in self.config.get("killfeed_manual_blue_corporation_ids", []))
        )
        self.killfeed_manual_alliances_edit.setText(
            ", ".join(str(value) for value in self.config.get("killfeed_manual_blue_alliance_ids", []))
        )
        QTimer.singleShot(4000, self.use_current_killfeed_region)
        return page

    def show_killfeed_settings(self) -> None:
        self.killfeed_settings_dialog.adjustSize()
        self.killfeed_settings_dialog.show()
        self.killfeed_settings_dialog.raise_()
        self.killfeed_settings_dialog.activateWindow()

    def on_killfeed_reference_changed(self, _index: int = -1) -> None:
        character_id = int(self.killfeed_reference_combo.currentData() or 0)
        if character_id > 0:
            self.config.set("killfeed_reference_character_id", character_id)
        self._render_killfeed_cache()
        character = self._character_by_id(character_id)
        if character is not None:
            # Do not keep the previous reference character's standings while a
            # new sync is in flight. Stored own-affiliation IDs provide an
            # immediate conservative blue fallback.
            corporation_id = int(character.get("corporation_id", 0) or 0)
            alliance_id = int(character.get("alliance_id", 0) or 0)
            self.config.data["killfeed_blue_character_ids"] = [character_id]
            self.config.data["killfeed_blue_corporation_ids"] = (
                [corporation_id] if corporation_id > 0 else []
            )
            self.config.data["killfeed_blue_alliance_ids"] = (
                [alliance_id] if alliance_id > 0 else []
            )
            self.config.save()
            self._render_killfeed_cache()
            # Public affiliation data always marks the selected character and
            # their own corporation/alliance blue. Private contact scopes add
            # the wider standings list when available.
            QTimer.singleShot(0, self.refresh_blue_contacts)

    def use_current_killfeed_region(self) -> None:
        active = self._active_preview_character().casefold()
        character = next((item for item in self._esi_characters() if str(item.get("name", "")).casefold() == active), None)
        if character is None:
            character = next(iter(self._esi_characters()), None)
        system = str((character.get("current_system_name", "") or character.get("system", "")) if character else "").upper()
        region = self.map_tool.data.system_region(system)
        index = self.killfeed_region_combo.findText(region)
        if index >= 0:
            self.killfeed_region_combo.setCurrentIndex(index)
            self.refresh_regional_killfeed()

    @staticmethod
    def _parse_positive_ids(text: str) -> list[int]:
        values: list[int] = []
        for token in re.split(r"[^0-9]+", str(text or "")):
            if not token:
                continue
            value = int(token)
            if value > 0 and value not in values:
                values.append(value)
        return values

    def save_killfeed_manual_blues(self) -> None:
        self.config.set(
            "killfeed_manual_blue_corporation_ids",
            self._parse_positive_ids(self.killfeed_manual_corporations_edit.text()),
        )
        self.config.set(
            "killfeed_manual_blue_alliance_ids",
            self._parse_positive_ids(self.killfeed_manual_alliances_edit.text()),
        )
        self._render_killfeed_cache()

    def refresh_killfeed_reference_characters(self) -> None:
        if not hasattr(self, "killfeed_reference_combo"):
            return
        selected = self.killfeed_reference_combo.currentData() or self.config.get(
            "killfeed_reference_character_id"
        )
        self.killfeed_reference_combo.blockSignals(True)
        self.killfeed_reference_combo.clear()
        for character in self._esi_characters():
            character_id = int(character.get("character_id", 0) or 0)
            self.killfeed_reference_combo.addItem(str(character.get("name", character_id)), character_id)
        selected_index = self.killfeed_reference_combo.findData(selected)
        if selected_index < 0 and self.killfeed_reference_combo.count() > 0:
            selected_index = 0
        self.killfeed_reference_combo.setCurrentIndex(max(0, selected_index))
        self.killfeed_reference_combo.blockSignals(False)
        current_id = int(self.killfeed_reference_combo.currentData() or 0)
        if current_id > 0:
            self.config.set("killfeed_reference_character_id", current_id)
        self.killfeed_sync_blues_button.setEnabled(self.killfeed_reference_combo.count() > 0)

    def _killfeed_cache_rows(self, region_id: int) -> list[dict[str, object]]:
        cache = self.config.get("killfeed_cache", {})
        if not isinstance(cache, dict):
            return []
        rows = cache.get(str(int(region_id)), [])
        return [dict(item) for item in rows if isinstance(item, dict)] if isinstance(rows, list) else []

    def refresh_regional_killfeed(self) -> None:
        if self.background_tasks.is_active("killfeed"):
            return
        region_id = int(self.killfeed_region_combo.currentData() or 0)
        region_name = self.killfeed_region_combo.currentText()
        if region_id <= 0:
            return
        self.config.set("killfeed_region", region_name)
        cached_rows = self._killfeed_cache_rows(region_id)
        seen_cache = self.config.get("killfeed_seen_ids", {})
        seen_values = (
            seen_cache.get(str(region_id), [])
            if isinstance(seen_cache, dict)
            else []
        )
        seen = {
            int(value)
            for value in seen_values
            if str(value).isdigit() and int(value) > 0
        }
        seen.update(
            int(item.get("killmail_id", 0) or 0)
            for item in cached_rows
            if int(item.get("killmail_id", 0) or 0) > 0
        )
        self.killfeed_refresh_button.setEnabled(False)
        self.killfeed_status_label.setText(self.tr("map_kill_updating"))
        self.background_tasks.start(
            "killfeed",
            lambda: {
                "region_id": region_id,
                "losses": merge_loss_cache(
                    cached_rows,
                    fetch_regional_losses(region_id, limit=150, skip_killmail_ids=seen),
                    limit=200,
                ),
            },
            on_success=self.on_killfeed_loaded,
            on_error=self.on_killfeed_failed,
            on_done=self.on_killfeed_thread_finished,
        )

    def _blue_affiliations(self) -> tuple[set[int], set[int], set[int]]:
        def ids(key: str) -> set[int]:
            raw = self.config.get(key, [])
            return {int(value) for value in raw if str(value).isdigit() and int(value) > 0} if isinstance(raw, list) else set()
        characters = ids("killfeed_blue_character_ids")
        corporations = ids("killfeed_blue_corporation_ids") | ids("killfeed_manual_blue_corporation_ids")
        alliances = ids("killfeed_blue_alliance_ids") | ids("killfeed_manual_blue_alliance_ids")
        return characters, corporations, alliances

    def on_killfeed_loaded(self, result: object) -> None:
        payload = result if isinstance(result, dict) else {}
        region_id = int(payload.get("region_id", self.killfeed_region_combo.currentData()) or 0)
        raw_losses = payload.get("losses", [])
        losses = [item for item in raw_losses if isinstance(item, RegionalLoss)] if isinstance(raw_losses, list) else []
        cache = self.config.get("killfeed_cache", {})
        cache = dict(cache) if isinstance(cache, dict) else {}
        cache[str(region_id)] = [loss.to_dict() for loss in losses[:200]]
        self.config.set("killfeed_cache", cache)
        seen_cache = self.config.get("killfeed_seen_ids", {})
        seen_cache = dict(seen_cache) if isinstance(seen_cache, dict) else {}
        previous_seen = seen_cache.get(str(region_id), [])
        ordered_seen: list[int] = []
        candidates = [
            *(loss.killmail_id for loss in losses),
            *(previous_seen if isinstance(previous_seen, list) else []),
        ]
        for value in candidates:
            try:
                killmail_id = int(value)
            except (TypeError, ValueError):
                continue
            if killmail_id > 0 and killmail_id not in ordered_seen:
                ordered_seen.append(killmail_id)
            if len(ordered_seen) >= 1000:
                break
        seen_cache[str(region_id)] = ordered_seen
        self.config.set("killfeed_seen_ids", seen_cache)
        self._render_killfeed_losses(losses)

    def _render_killfeed_cache(self) -> None:
        if not hasattr(self, "killfeed_table"):
            return
        region_id = int(self.killfeed_region_combo.currentData() or 0)
        losses = [
            loss for item in self._killfeed_cache_rows(region_id)
            if (loss := RegionalLoss.from_dict(item)) is not None
        ]
        self._render_killfeed_losses(losses)

    def _loss_is_blue(
        self,
        loss: RegionalLoss,
        blue_characters: set[int],
        blue_corporations: set[int],
        blue_alliances: set[int],
        *,
        demo: bool = False,
    ) -> bool:
        if demo:
            return loss.alliance_name == "Brave Collective"
        return (
            loss.character_id in blue_characters
            or loss.corporation_id in blue_corporations
            or (loss.alliance_id > 0 and loss.alliance_id in blue_alliances)
        )

    @staticmethod
    def _battle_affiliation_counts(losses: Iterable[RegionalLoss]) -> Counter[str]:
        return Counter(
            (loss.alliance_name or loss.corporation_name or "Unknown").strip() or "Unknown"
            for loss in losses
        )

    def _battle_affiliation_summary(
        self,
        losses: Iterable[RegionalLoss],
        *,
        maximum_groups: int = 4,
    ) -> str:
        counts = self._battle_affiliation_counts(losses)
        ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold()))
        limit = max(1, int(maximum_groups))
        visible = ranked[:limit]
        text = " · ".join(f"{name} ({count})" for name, count in visible)
        remaining = len(ranked) - len(visible)
        if remaining > 0:
            text = f"{text} · +{remaining}" if text else f"+{remaining}"
        return text

    def _battle_side_label(self, losses: Iterable[RegionalLoss]) -> str:
        counts = self._battle_affiliation_counts(losses)
        ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold()))
        if not ranked:
            return ""
        if len(ranked) == 1:
            return ranked[0][0]
        names = f"{ranked[0][0]} + {ranked[1][0]}"
        extra_groups = len(ranked) - 2
        return names if extra_groups <= 0 else f"{names} +{extra_groups}"

    def _split_battle_report_losses(
        self,
        report: MiniBattleReport,
        blue_characters: set[int],
        blue_corporations: set[int],
        blue_alliances: set[int],
    ) -> tuple[list[RegionalLoss], list[RegionalLoss]]:
        blue_losses: list[RegionalLoss] = []
        red_losses: list[RegionalLoss] = []
        for loss in report.losses:
            target = (
                blue_losses
                if self._loss_is_blue(
                    loss, blue_characters, blue_corporations, blue_alliances
                )
                else red_losses
            )
            target.append(loss)
        return blue_losses, red_losses

    def _battle_report_matchup(
        self,
        blue_losses: Iterable[RegionalLoss],
        red_losses: Iterable[RegionalLoss],
    ) -> str:
        blue_values = list(blue_losses)
        red_values = list(red_losses)
        blue_label = self._battle_side_label(blue_values)
        red_label = self._battle_side_label(red_values)
        if blue_label and red_label:
            return self.tr("battle_matchup", allies=blue_label, hostiles=red_label)
        side = blue_label or red_label
        if side:
            return self.tr("battle_report_single_side", side=side)
        return self.tr("battle_report_label")

    def _render_killfeed_losses(self, losses: list[RegionalLoss]) -> None:
        display_losses = recent_player_losses(losses, window_minutes=120)
        feed_items = compact_recent_losses(
            display_losses, battle_threshold=11, battle_window_minutes=20, display_limit=45
        )
        self._killfeed_display_items = feed_items
        system_names = {
            int(details.get("id", 0) or 0): name
            for name, details in self.map_tool.data.systems.items()
        }
        blue_characters, blue_corporations, blue_alliances = self._blue_affiliations()
        self.killfeed_table.setRowCount(len(feed_items))
        for row, value in enumerate(feed_items):
            is_report = isinstance(value, MiniBattleReport)
            if is_report:
                blue_losses, red_losses = self._split_battle_report_losses(
                    value, blue_characters, blue_corporations, blue_alliances
                )
                stamp = value.end_timestamp.replace("T", " ").replace("Z", "")[-8:-3]
                system = system_names.get(value.primary_system_id, str(value.primary_system_id))
                matchup = self._battle_report_matchup(blue_losses, red_losses)
                side_counts = self.tr(
                    "battle_feed_side_counts",
                    blue_count=len(blue_losses),
                    red_count=len(red_losses),
                )
                detail_parts = [
                    part for part in (
                        self._battle_affiliation_summary(blue_losses),
                        self._battle_affiliation_summary(red_losses),
                    ) if part
                ]
                detail_summary = " | ".join(detail_parts) or value.summary
                values = (
                    f"{stamp}-{system}",
                    f"⚔ {matchup}",
                    side_counts,
                )
                tooltip = self.tr(
                    "map_kill_battle_tooltip",
                    count=len(value.losses),
                    summary=detail_summary,
                )
                kind = "report"
                all_blue = bool(value.losses) and not red_losses
            else:
                all_blue = self._loss_is_blue(
                    value, blue_characters, blue_corporations, blue_alliances
                )
                stamp = value.timestamp.replace("T", " ").replace("Z", "")[-8:-3]
                system = system_names.get(value.solar_system_id, str(value.solar_system_id))
                values = (
                    f"{stamp}-{system}",
                    value.ship_name or "—",
                    value.alliance_name or value.corporation_name or "—",
                )
                tooltip = " · ".join(
                    part for part in (
                        value.pilot_name, value.corporation_name, value.alliance_name,
                        f"{value.total_value / 1_000_000:.1f} M" if value.total_value else "",
                    ) if part
                )
                kind = "kill"

            if is_report:
                # Battle rows contain both sides and should not inherit the
                # hostile-red row color simply because one hostile loss exists.
                foreground = QColor("#fff2bd")
                background = QColor("#44371d")
            else:
                foreground = QColor("#d9ecff") if all_blue else QColor("#fff0f1")
                background = QColor("#15334a") if all_blue else QColor("#4a2026")

            for column, text in enumerate(values):
                item = QTableWidgetItem(text)
                item.setData(Qt.ItemDataRole.UserRole, row)
                item.setData(Qt.ItemDataRole.UserRole + 1, kind)
                item.setData(Qt.ItemDataRole.UserRole + 2, False)
                item.setForeground(foreground)
                item.setBackground(background)
                item.setToolTip(tooltip)
                self.killfeed_table.setItem(row, column, item)
        self.killfeed_status_label.setText(
            self.tr("map_kill_count_status", count=len(display_losses))
        )

    def open_killfeed_entry(self, row: int, column: int) -> None:
        if row < 0 or row >= len(getattr(self, "_killfeed_display_items", [])):
            return
        value = self._killfeed_display_items[row]
        if isinstance(value, MiniBattleReport):
            self.show_mini_battle_report(value)
            return
        if column == 1:
            QDesktopServices.openUrl(QUrl(value.url))

    def show_mini_battle_report(self, report: MiniBattleReport) -> None:
        dialog = QDialog(self)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dialog.setMinimumSize(780, 500)
        screen = self.screen() or QApplication.primaryScreen()
        available = screen.availableGeometry() if screen is not None else None
        target_width = (
            max(780, min(1320, available.width() - 60))
            if available is not None else 1320
        )
        target_height = (
            max(500, min(700, available.height() - 80))
            if available is not None else 700
        )
        dialog.resize(target_width, target_height)
        dialog_layout = QVBoxLayout(dialog)
        dialog_layout.setContentsMargins(12, 10, 12, 10)
        dialog_layout.setSpacing(8)

        blue_characters, blue_corporations, blue_alliances = self._blue_affiliations()
        blue_losses, red_losses = self._split_battle_report_losses(
            report, blue_characters, blue_corporations, blue_alliances
        )
        blue_isk = sum(max(0.0, float(loss.total_value or 0.0)) for loss in blue_losses)
        red_isk = sum(max(0.0, float(loss.total_value or 0.0)) for loss in red_losses)

        system_names = {
            int(details.get("id", 0) or 0): name
            for name, details in self.map_tool.data.systems.items()
        }
        system_name = system_names.get(
            report.primary_system_id, str(report.primary_system_id or "—")
        )

        def utc_clock(value: str, *, seconds: bool = False) -> str:
            text = str(value or "").strip()
            try:
                parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
            except ValueError:
                cleaned = text.replace("T", " ").replace("Z", "")
                return cleaned[-8:] if seconds else cleaned[-8:-3]
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            parsed = parsed.astimezone(timezone.utc)
            return parsed.strftime("%H:%M:%S" if seconds else "%H:%M")

        matchup = self._battle_report_matchup(blue_losses, red_losses)
        start_clock = utc_clock(report.start_timestamp)
        end_clock = utc_clock(report.end_timestamp)
        dialog.setWindowTitle(
            self.tr("battle_report_window_title", system=system_name)
        )

        heading = QLabel(
            self.tr(
                "battle_report_heading",
                system=system_name,
                start=start_clock,
                end=end_clock,
            )
        )
        heading.setStyleSheet(
            "font-size:15px;font-weight:800;color:#f0c864;padding:2px 4px;"
        )
        dialog_layout.addWidget(heading)

        matchup_label = QLabel(matchup)
        matchup_label.setWordWrap(True)
        matchup_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        matchup_label.setStyleSheet(
            "font-size:12px;font-weight:750;color:#e7eee9;"
            "background:#17251e;border:1px solid #315a45;"
            "border-radius:5px;padding:7px 9px;"
        )
        dialog_layout.addWidget(matchup_label)

        summary = QLabel(
            self.tr(
                "battle_overall_summary",
                blue_count=len(blue_losses),
                blue_isk=self._format_isk(blue_isk),
                red_count=len(red_losses),
                red_isk=self._format_isk(red_isk),
            )
        )
        summary.setWordWrap(True)
        summary.setStyleSheet("font-weight:700;padding:2px 4px;color:#c9d5ce;")
        dialog_layout.addWidget(summary)

        tables: list[QTableWidget] = []

        def build_side(
            title: str,
            losses: list[RegionalLoss],
            isk_lost: float,
            background: str,
            foreground: str,
        ) -> QGroupBox:
            side_name = self._battle_side_label(losses)
            group_title = f"{title} · {side_name}" if side_name else title
            group = QGroupBox(group_title, dialog)
            group.setMinimumWidth(360)
            group.setStyleSheet(
                "QGroupBox {"
                f"background:{background};color:{foreground};"
                "border:1px solid rgba(255,255,255,55);border-radius:7px;"
                "margin-top:12px;font-weight:800;font-size:11pt;}"
                "QGroupBox::title {subcontrol-origin:margin;left:10px;padding:0 5px;}"
            )
            layout = QVBoxLayout(group)
            layout.setContentsMargins(8, 12, 8, 8)
            layout.setSpacing(5)

            side_summary = QLabel(
                self.tr(
                    "battle_side_summary",
                    count=len(losses),
                    isk=self._format_isk(isk_lost),
                )
            )
            side_summary.setStyleSheet(
                f"color:{foreground};font-weight:750;font-size:10pt;"
            )
            layout.addWidget(side_summary)

            affiliations = self._battle_affiliation_summary(losses, maximum_groups=5)
            if affiliations:
                affiliation_label = QLabel(affiliations)
                affiliation_label.setWordWrap(True)
                affiliation_label.setTextInteractionFlags(
                    Qt.TextInteractionFlag.TextSelectableByMouse
                )
                affiliation_label.setStyleSheet(
                    f"color:{foreground};font-size:9pt;padding:0 1px 3px 1px;"
                )
                affiliation_label.setToolTip(affiliations)
                layout.addWidget(affiliation_label)

            table = QTableWidget(len(losses), 5, group)
            table.setAlternatingRowColors(True)
            table.setTextElideMode(Qt.TextElideMode.ElideRight)
            table.setHorizontalScrollBarPolicy(
                Qt.ScrollBarPolicy.ScrollBarAsNeeded
            )
            table.setStyleSheet(
                "QTableWidget {"
                f"background:{background};color:{foreground};"
                "font-size:10pt;gridline-color:rgba(255,255,255,38);"
                "selection-background-color:rgba(255,255,255,55);}"
                "QTableWidget::item {padding:4px 5px;}"
                "QHeaderView::section {"
                f"background:{background};color:{foreground};"
                "font-size:9pt;font-weight:800;padding:5px 6px;"
                "border-color:rgba(255,255,255,45);}"
            )
            table.setHorizontalHeaderLabels([
                self.tr("map_kill_time"),
                self.tr("map_kill_ship"),
                self.tr("map_kill_pilot"),
                self.tr("map_kill_affiliation"),
                self.tr("battle_isk"),
            ])
            table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
            table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
            table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            table.verticalHeader().setVisible(False)
            table.verticalHeader().setDefaultSectionSize(29)
            header = table.horizontalHeader()
            header.setMinimumSectionSize(70)
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
            header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
            header.resizeSection(1, 165)
            header.resizeSection(2, 175)

            for row_index, loss in enumerate(losses):
                affiliation = loss.alliance_name or loss.corporation_name or "—"
                row_values = (
                    utc_clock(loss.timestamp, seconds=True),
                    loss.ship_name or "—",
                    loss.pilot_name or "—",
                    affiliation,
                    self._format_isk(float(loss.total_value or 0.0)),
                )
                tooltip = self.tr(
                    "battle_loss_tooltip",
                    isk=self._format_isk(float(loss.total_value or 0.0)),
                )
                for column_index, text in enumerate(row_values):
                    cell = QTableWidgetItem(text)
                    cell.setData(Qt.ItemDataRole.UserRole, loss.url)
                    cell.setToolTip(tooltip)
                    table.setItem(row_index, column_index, cell)
            layout.addWidget(table, 1)
            tables.append(table)
            return group

        sides_splitter = QSplitter(Qt.Orientation.Horizontal, dialog)
        sides_splitter.setChildrenCollapsible(False)
        sides_splitter.addWidget(
            build_side(
                self.tr("battle_blues"),
                blue_losses,
                blue_isk,
                "#15334a",
                "#d9ecff",
            )
        )
        sides_splitter.addWidget(
            build_side(
                self.tr("battle_reds"),
                red_losses,
                red_isk,
                "#4a2026",
                "#fff0f1",
            )
        )
        sides_splitter.setSizes([640, 640])
        dialog_layout.addWidget(sides_splitter, 1)

        actions = QHBoxLayout()
        open_kill = QPushButton(self.tr("map_kill_open_individual"))
        open_related = QPushButton(self.tr("map_kill_open_battle"))
        close_button = QPushButton(self.tr("close"))

        def open_selected() -> None:
            for table in tables:
                current = table.currentItem()
                url = str(current.data(Qt.ItemDataRole.UserRole) or "") if current else ""
                if url:
                    QDesktopServices.openUrl(QUrl(url))
                    return

        open_kill.clicked.connect(open_selected)
        for table in tables:
            table.cellClicked.connect(
                lambda _row, _column, selected=table: [
                    other.clearSelection() for other in tables if other is not selected
                ]
            )
            table.cellDoubleClicked.connect(lambda _row, _column: open_selected())
        open_related.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl(report.related_url))
        )
        close_button.clicked.connect(dialog.close)
        actions.addWidget(open_kill)
        actions.addWidget(open_related)
        actions.addStretch()
        actions.addWidget(close_button)
        dialog_layout.addLayout(actions)
        dialog.show()
        dialog.raise_()
        self._battle_report_dialog = dialog

    def on_killfeed_failed(self, error: str) -> None:
        # Keep cached entries visible when zKillboard or ESI is temporarily unavailable.
        self._render_killfeed_cache()
        self.killfeed_status_label.setText(self.tr("map_kill_failed", error=error))

    def on_killfeed_thread_finished(self) -> None:
        self.killfeed_refresh_button.setEnabled(True)

    def auto_refresh_blue_contacts(self) -> None:
        if not hasattr(self, "killfeed_reference_combo"):
            return
        self.refresh_killfeed_reference_characters()
        character = self._character_by_id(self.killfeed_reference_combo.currentData())
        if character is not None:
            self.refresh_blue_contacts()

    def authorize_or_refresh_blue_contacts(self) -> None:
        character_id = int(self.killfeed_reference_combo.currentData() or 0)
        character = self._character_by_id(character_id)
        if character is None:
            return
        self.config.set("killfeed_reference_character_id", character_id)
        if not EsiClient.record_has_scopes(character, CONTACT_ESI_SCOPES):
            raw_scopes = character.get("scopes", [])
            existing = tuple(str(value) for value in raw_scopes) if isinstance(raw_scopes, (list, tuple, set)) else ()
            self._contacts_authorization_pending = True
            self._contacts_authorization_character_id = character_id
            try:
                url = self.esi_auth.begin_login(
                    DEFAULT_ESI_CLIENT_ID,
                    DEFAULT_REDIRECT_URI,
                    requested_scopes=tuple(dict.fromkeys((*existing, *CONTACT_ESI_SCOPES))),
                )
            except Exception as error:  # noqa: BLE001
                self.killfeed_blues_status_label.setText(str(error))
                return
            self.killfeed_blues_status_label.setText(self.tr("map_kill_contacts_authorizing"))
            QDesktopServices.openUrl(QUrl(url))
            return
        self.refresh_blue_contacts()

    def refresh_blue_contacts(self) -> None:
        if self.background_tasks.is_active("blue_contacts"):
            return
        character_id = int(
            self._contacts_authorization_character_id
            or self.killfeed_reference_combo.currentData()
            or 0
        )
        character = self._character_by_id(character_id)
        if character is None:
            return
        self.killfeed_sync_blues_button.setEnabled(False)
        self.killfeed_blues_status_label.setText(self.tr("map_kill_contacts_loading"))
        threshold = float(self.config.get("killfeed_positive_standing_threshold", 0.01) or 0.01)

        def load_contacts() -> dict[str, object]:
            contacts: list[dict[str, object]] = []
            affiliations = fetch_character_affiliations([character_id])
            corporation_id, alliance_id = affiliations.get(character_id, (0, 0))
            errors: list[str] = []
            try:
                contacts.extend(self.esi_client.character_contacts(character, DEFAULT_ESI_CLIENT_ID))
            except Exception as error:  # noqa: BLE001
                errors.append(str(error))
            try:
                contacts.extend(self.esi_client.corporation_contacts(character, DEFAULT_ESI_CLIENT_ID, corporation_id))
            except Exception as error:  # noqa: BLE001
                errors.append(str(error))
            try:
                contacts.extend(self.esi_client.alliance_contacts(character, DEFAULT_ESI_CLIENT_ID, alliance_id))
            except Exception as error:  # noqa: BLE001
                errors.append(str(error))
            blue_characters, blue_corporations, blue_alliances = positive_contact_ids(contacts, threshold=threshold)
            # The reference character and its own organization are always known blue.
            blue_characters.add(character_id)
            if corporation_id > 0:
                blue_corporations.add(corporation_id)
            if alliance_id > 0:
                blue_alliances.add(alliance_id)
            return {
                "character_id": character_id,
                "characters": sorted(blue_characters),
                "corporations": sorted(blue_corporations),
                "alliances": sorted(blue_alliances),
                "own_corporation_id": corporation_id,
                "own_alliance_id": alliance_id,
                "errors": errors,
            }

        self.background_tasks.start(
            "blue_contacts",
            load_contacts,
            on_success=self.on_blue_contacts_loaded,
            on_error=self.on_blue_contacts_failed,
            on_done=self.on_blue_contacts_thread_finished,
        )

    def on_blue_contacts_loaded(self, result: object) -> None:
        payload = result if isinstance(result, dict) else {}
        loaded_character_id = int(payload.get("character_id", 0) or 0)
        self.config.set("killfeed_reference_character_id", loaded_character_id)
        self._contacts_authorization_character_id = 0
        reference_index = self.killfeed_reference_combo.findData(loaded_character_id)
        if reference_index >= 0:
            self.killfeed_reference_combo.blockSignals(True)
            self.killfeed_reference_combo.setCurrentIndex(reference_index)
            self.killfeed_reference_combo.blockSignals(False)
        self.config.set("killfeed_blue_character_ids", list(payload.get("characters", [])))
        self.config.set("killfeed_blue_corporation_ids", list(payload.get("corporations", [])))
        self.config.set("killfeed_blue_alliance_ids", list(payload.get("alliances", [])))
        characters = self._esi_characters()
        changed = False
        for character in characters:
            if int(character.get("character_id", 0) or 0) != loaded_character_id:
                continue
            own_corporation = int(payload.get("own_corporation_id", 0) or 0)
            own_alliance = int(payload.get("own_alliance_id", 0) or 0)
            if own_corporation:
                character["corporation_id"] = own_corporation
            if own_alliance:
                character["alliance_id"] = own_alliance
            changed = True
            break
        if changed:
            self._save_esi_characters(characters)
        self._apply_sovereignty_map_layer()
        errors = payload.get("errors", [])
        suffix = self.tr("map_kill_contacts_partial") if isinstance(errors, list) and errors else ""
        self.killfeed_blues_status_label.setText(
            self.tr(
                "map_kill_contacts_loaded",
                characters=len(payload.get("characters", [])),
                corporations=len(payload.get("corporations", [])),
                alliances=len(payload.get("alliances", [])),
            ) + suffix
        )
        self._render_killfeed_cache()

    def on_blue_contacts_failed(self, error: str) -> None:
        self.killfeed_blues_status_label.setText(
            self.tr("map_kill_contacts_failed", error=error)
        )

    def on_blue_contacts_thread_finished(self) -> None:
        self.killfeed_sync_blues_button.setEnabled(True)

    def _intel_row_metadata(self, row: int) -> tuple[tuple[str, ...], str, str]:
        item = self.intel_history_table.item(row, 0)
        if item is None:
            return (), "", ""
        values = item.data(Qt.ItemDataRole.UserRole)
        systems = tuple(
            str(value).strip().upper()
            for value in values
            if str(value).strip()
        ) if isinstance(values, list) else ()
        state = str(item.data(Qt.ItemDataRole.UserRole + 1) or "")
        map_state = str(item.data(Qt.ItemDataRole.UserRole + 3) or "")
        # History produced by an earlier 0.4.0 draft did not store map_state.
        if not map_state:
            map_state = "clear" if state == "clear" else (
                "alert" if state == "always" else "neutral"
            )
        return systems, state, map_state

    def on_intel_history_hovered(self, row: int, _column: int) -> None:
        systems, _state, map_state = self._intel_row_metadata(row)
        # Only neutral and CLR map events receive the requested grey hover bubble.
        hover_systems = systems if map_state in {"neutral", "clear"} else ()
        self._intel_hover_systems = hover_systems
        self.map_tool.highlight_systems(hover_systems)
        self._highlight_intel_rows(hover_systems[0] if hover_systems else "")

    def on_intel_history_clicked(self, row: int, _column: int) -> None:
        systems, _state, _map_state = self._intel_row_metadata(row)
        if systems:
            self.map_tool.select_system(systems[0], center=True)

    def on_map_system_hovered(self, system: str) -> None:
        self._highlight_intel_rows(system)

    def _highlight_intel_rows(self, system: str) -> None:
        normalized = str(system or "").upper()
        for row in range(self.intel_history_table.rowCount()):
            systems, _state, _map_state = self._intel_row_metadata(row)
            highlighted = bool(normalized and normalized in systems)
            for column in range(self.intel_history_table.columnCount()):
                cell = self.intel_history_table.item(row, column)
                if cell:
                    cell.setBackground(QColor(92, 98, 96, 125) if highlighted else QColor(0, 0, 0, 0))

    def _clear_intel_hover(self, _system: str = "") -> None:
        self._intel_hover_systems = ()
        self.map_tool.highlight_systems(())
        self._highlight_intel_rows("")

    def toggle_detached_map(self) -> None:
        if self._map_attached:
            self.detach_map()
            return
        self.attach_map()

    def show_map_display_settings(self) -> None:
        # The settings window is independent of PEARL and temporarily topmost
        # whenever the live map is detached, so an overlay can never trap the
        # user behind itself. Showing it does not alter any saved map option.
        topmost = bool(not self._map_attached)
        self.map_display_settings_dialog.setWindowFlag(Qt.WindowType.Tool, True)
        self.map_display_settings_dialog.setWindowFlag(
            Qt.WindowType.WindowStaysOnTopHint, topmost
        )
        self.map_display_settings_dialog.adjustSize()
        self.map_display_settings_dialog.show()
        self.map_display_settings_dialog.raise_()
        self.map_display_settings_dialog.activateWindow()

    def _queue_detached_map_geometry_save(self) -> None:
        if self._restoring_detached_geometry or self._destroying_detached_map:
            return
        if hasattr(self, "_detached_geometry_save_timer"):
            self._detached_geometry_save_timer.start()

    def _save_detached_map_geometry(self) -> None:
        window = self._detached_map_window
        if (
            window is None
            or self._restoring_detached_geometry
            or self._destroying_detached_map
        ):
            return
        try:
            encoded = bytes(window.saveGeometry().toBase64()).decode("ascii")
        except RuntimeError:
            return
        self.config.set("detached_map_geometry", encoded)

    def _restore_detached_map_geometry(self) -> bool:
        window = self._detached_map_window
        if window is None:
            return False
        raw = str(self.config.get("detached_map_geometry", "") or "").strip()
        if not raw:
            return False
        self._restoring_detached_geometry = True
        try:
            return bool(
                window.restoreGeometry(QByteArray.fromBase64(raw.encode("ascii")))
            )
        except (ValueError, TypeError, RuntimeError):
            return False
        finally:
            self._restoring_detached_geometry = False

    def reset_detached_map_geometry(self) -> None:
        """Explicitly reset detached-map geometry and display preferences."""

        self._restoring_detached_geometry = True
        try:
            self.config.data["detached_map_geometry"] = ""
            self.config.data["detached_map_background_opacity"] = 82
            self.config.data["detached_map_always_on_top"] = False
            self.config.data["detached_map_handles_visible"] = True
            self.config.save()
            self.map_opacity_slider.setValue(82)
            self.map_always_top_checkbox.setChecked(False)
            self.map_handles_checkbox.setChecked(True)
            window = self._detached_map_window
            if window is not None:
                window.set_always_on_top(False)
                window.set_handles_visible(True)
                screen = self.screen() or QApplication.primaryScreen()
                if screen is not None:
                    window.resize(760, 520)
                    window.relocate(screen.availableGeometry(), preserve_size=True)
                self.map_tool.set_detached_background_opacity(82)
        finally:
            self._restoring_detached_geometry = False
        self._save_detached_map_geometry()
        QTimer.singleShot(0, self.map_tool.fit_map)

    def detach_map(self) -> None:
        if not self._map_attached:
            return
        if self._detached_map_window is None:
            self._detached_map_window = DetachedMapWindow(None)
            self._detached_map_window.apply_translations(self.tr)
            self._detached_map_window.closing.connect(self.attach_map)
            self._detached_map_window.resized.connect(self.map_tool.fit_map)
            self._detached_map_window.geometryChanged.connect(
                self._queue_detached_map_geometry_save
            )
        window = self._detached_map_window
        self.map_tool.set_detached_mode(True)
        self.map_tool.view.setParent(window)
        window.set_map_widget(self.map_tool.view)
        self.map_tool.view.show()
        self._map_attached = False
        window.set_always_on_top(self.map_always_top_checkbox.isChecked())
        window.set_handles_visible(self.map_handles_checkbox.isChecked())
        self.map_tool.set_detached_background_opacity(self.map_opacity_slider.value())
        restored = self._restore_detached_map_geometry()
        if not restored:
            screen = self.screen() or QApplication.primaryScreen()
            if screen is not None:
                window.resize(760, 520)
                window.relocate(screen.availableGeometry(), preserve_size=True)
        window.show()
        self._update_detached_pathfinder_surface()
        self.map_detach_button.setText(self.tr("map_detach" if self._map_attached else "map_attach"))
        QTimer.singleShot(0, self.map_tool.fit_map)

    def attach_map(self) -> None:
        if self._map_attached or self._destroying_detached_map:
            return
        window = self._detached_map_window
        self._save_detached_map_geometry()
        if window is not None:
            window.show_surface("map")
            window.release_map_widget(self.map_tool.view)
        self.map_tool.view.setParent(self.map_tool.map_splitter)
        self.map_tool.map_splitter.insertWidget(0, self.map_tool.view)
        self.map_tool.view.show()
        self.map_tool.map_splitter.show()
        self.map_tool.map_splitter.setSizes([max(1, self.map_tool.map_splitter.width()), 0])
        self.map_tool.set_detached_mode(False)
        if window is not None:
            window.hide()
        self.map_tool.set_detached_background_opacity(100)
        self._map_attached = True
        if self.map_display_settings_dialog.isVisible():
            self.map_display_settings_dialog.setWindowFlag(
                Qt.WindowType.WindowStaysOnTopHint, False
            )
            self.map_display_settings_dialog.show()
        self.map_detach_button.setText(self.tr("map_detach" if self._map_attached else "map_attach"))

        def finish_map_attach() -> None:
            # Reparenting a QGraphicsView out of QStackedLayout can leave the
            # viewport hidden until the next native show cycle.  Force the
            # attached surface visible immediately and refresh its geometry.
            self.map_tool.view.show()
            self.map_tool.view.updateGeometry()
            self.map_tool.map_splitter.updateGeometry()
            try:
                self.map_tool.view.viewport().show()
                self.map_tool.view.viewport().update()
            except RuntimeError:
                pass
            self.map_tool.fit_map()

        QTimer.singleShot(0, finish_map_attach)

    def on_detached_map_opacity_changed(self, value: int) -> None:
        if not self._restoring_detached_geometry:
            self.config.set("detached_map_background_opacity", int(value))
        if not self._map_attached:
            self.map_tool.set_detached_background_opacity(int(value))

    def on_detached_map_top_changed(self, enabled: bool) -> None:
        if not self._restoring_detached_geometry:
            self.config.set("detached_map_always_on_top", bool(enabled))
        if self._detached_map_window is not None:
            self._detached_map_window.set_always_on_top(bool(enabled))
        if self.map_display_settings_dialog.isVisible():
            self.map_display_settings_dialog.setWindowFlag(
                Qt.WindowType.WindowStaysOnTopHint, not self._map_attached
            )
            self.map_display_settings_dialog.show()
            self.map_display_settings_dialog.raise_()

    def on_detached_map_handles_changed(self, enabled: bool) -> None:
        if not self._restoring_detached_geometry:
            self.config.set("detached_map_handles_visible", bool(enabled))
        if self._detached_map_window is not None:
            self._detached_map_window.set_handles_visible(bool(enabled))
            if not self._map_attached:
                QTimer.singleShot(0, self.map_tool.fit_map)

    def run_navigation_task(
        self,
        function: Callable[[], object],
        on_success: Callable[[object], None],
    ) -> None:
        if self.background_tasks.is_active("navigation"):
            self.navigation_status_label.setText(self.tr("navigation_busy"))
            return
        self._navigation_generation += 1
        self._navigation_task_generation = self._navigation_generation
        self.navigation_calculate_button.setEnabled(False)
        self.navigation_set_destination_button.setEnabled(False)
        self.navigation_send_cyno_route_button.setEnabled(False)
        self.navigation_recommend_button.setEnabled(False)
        self.navigation_send_route_button.setEnabled(False)
        self.navigation_send_cyno_plan_button.setEnabled(False)
        self.navigation_success_callback = on_success
        self.background_tasks.start(
            "navigation",
            function,
            on_success=self.on_navigation_task_succeeded,
            on_error=self.on_navigation_task_failed,
            on_done=self.on_navigation_thread_finished,
        )

    def on_navigation_task_succeeded(self, result: object) -> None:
        if self._navigation_task_generation != self._navigation_generation:
            return
        callback = self.navigation_success_callback
        if callback:
            callback(result)

    def on_navigation_task_failed(self, error: str) -> None:
        self._save_esi_characters(self._esi_characters())
        self.navigation_status_label.setText(
            self.tr("navigation_operation_failed", error=error)
        )

    def on_navigation_thread_finished(self) -> None:
        task_is_current = self._navigation_task_generation == self._navigation_generation
        temporary_to_restore = (
            dict(self.temporary_route_result)
            if task_is_current
            and isinstance(self.temporary_route_result, dict)
            and isinstance(self.current_fuel_result, dict)
            and str(self.current_fuel_result.get("source", "")) == "temporary_route"
            else None
        )
        self.navigation_success_callback = None
        # The callback has already displayed the new result. Rebuilding the
        # escalation selector here must not immediately overwrite a temporary
        # A → B result with the selected escalation cache.
        self.refresh_navigation_targets(show_cached=False)
        self.refresh_escalation_route_controls()
        self.refresh_esi_character_widgets()
        if hasattr(self, "find_pharolux_button"):
            self.find_pharolux_button.setEnabled(True)
        if temporary_to_restore is not None:
            self.display_navigation_result(temporary_to_restore)

    def run_location_task(self, function: Callable[[], object]) -> None:
        if self.background_tasks.is_active("location"):
            return
        self.background_tasks.start(
            "location",
            function,
            on_success=self.on_locations_refreshed,
            on_error=self.on_location_refresh_failed,
            on_done=self.on_location_thread_finished,
        )

    def on_location_refresh_failed(self, error: str) -> None:
        self.navigation_status_label.setText(
            self.tr("navigation_operation_failed", error=error)
        )

    def on_location_thread_finished(self) -> None:
        continue_calculation = self._calculate_after_location_refresh
        continue_temporary = self._calculate_temporary_after_location_refresh
        continue_recommendation = self._recommend_after_location_refresh
        self._calculate_after_location_refresh = False
        self._calculate_temporary_after_location_refresh = False
        self._recommend_after_location_refresh = False
        if continue_recommendation:
            QTimer.singleShot(
                0,
                lambda: self.calculate_recommended_route(skip_location_refresh=True),
            )
        elif continue_temporary:
            QTimer.singleShot(
                0,
                lambda: self.calculate_temporary_navigation(skip_location_refresh=True),
            )
        elif continue_calculation:
            QTimer.singleShot(
                0,
                lambda: self.calculate_navigation(skip_location_refresh=True),
            )

    def refresh_esi_locations(self, automatic: bool = False) -> None:
        client_id = DEFAULT_ESI_CLIENT_ID
        characters = self._esi_characters()
        if not client_id or not characters:
            if not automatic:
                self.navigation_status_label.setText(self.tr("esi_configuration_required"))
            return
        if self.background_tasks.is_active("location"):
            return
        self.navigation_status_label.setText(self.tr("esi_refreshing_locations"))

        def task() -> object:
            results: list[dict[str, object]] = []
            for character in characters:
                try:
                    system_id = self.esi_client.character_location(character, client_id)
                    results.append({
                        "character_id": int(character["character_id"]),
                        "system_id": system_id,
                        "error": "",
                    })
                except Exception as exc:  # noqa: BLE001
                    results.append({
                        "character_id": int(character.get("character_id", 0) or 0),
                        "system_id": 0,
                        "error": str(exc),
                    })
            return {"locations": results, "characters": characters, "automatic": bool(automatic)}

        self.run_location_task(task)

    def _fuel_expense_route(
        self,
        origin: str,
        destination: str,
    ) -> tuple[str, tuple[float, ...]] | None:
        entries = self._my_escalations()
        entry_by_id = {
            str(entry.get("id", "")): entry
            for entry in entries
            if str(entry.get("status", "purchased")) not in {"completed", "failed"}
        }
        recommended = self.recommended_route_result or {}
        segment = find_route_segment(
            recommended.get("route_systems", []),
            recommended.get("route_legs", []),
            origin,
            destination,
        )
        if segment is not None:
            _start, end, distances = segment
            route_systems = [
                str(system).upper()
                for system in recommended.get("route_systems", [])
            ]
            targets = sorted(
                int(index)
                for index in recommended.get("target_route_indexes", [])
                if isinstance(index, (int, float)) and int(index) >= end
            )
            if targets and targets[0] < len(route_systems):
                target_system = route_systems[targets[0]]
                ids_by_system = recommended.get("entry_ids_by_system", {})
                candidate_ids = (
                    ids_by_system.get(target_system, [])
                    if isinstance(ids_by_system, dict) else []
                )
                for entry_id in candidate_ids:
                    if str(entry_id) in entry_by_id:
                        return str(entry_id), distances

        selected_id = str(self.navigation_target_combo.currentData() or "")
        ordered_entries = list(entry_by_id.values())
        ordered_entries.sort(
            key=lambda entry: str(entry.get("id", "")) != selected_id
        )
        for entry in ordered_entries:
            segment = find_route_segment(
                entry.get("jump_route", []),
                entry.get("jump_legs", []),
                origin,
                destination,
            )
            if segment is not None:
                return str(entry.get("id", "")), segment[2]
        return None

    def _pending_fuel_expenses(self) -> list[dict[str, object]]:
        raw = self.config.get("navigation_pending_fuel_expenses", [])
        if not isinstance(raw, list):
            return []
        return [dict(item) for item in raw if isinstance(item, dict)]

    def _recorded_fuel_event_ids(self) -> set[str]:
        raw = self.config.get("navigation_recorded_fuel_event_ids", [])
        if not isinstance(raw, list):
            return set()
        return {str(item) for item in raw if str(item)}

    @staticmethod
    def _fuel_segment_key(origin: object, destination: object) -> str:
        return f"{str(origin).strip().upper()}>{str(destination).strip().upper()}"

    def _event_fuel_segments(self, event: dict[str, object]) -> list[dict[str, object]]:
        raw = event.get("segments", [])
        if isinstance(raw, list):
            segments = [dict(item) for item in raw if isinstance(item, dict)]
            if segments:
                return segments
        origin = str(event.get("origin", "") or "").upper()
        destination = str(event.get("destination", "") or "").upper()
        if not origin or not destination:
            return []
        return [{
            "key": self._fuel_segment_key(origin, destination),
            "origin": origin,
            "destination": destination,
            "light_years": float(event.get("light_years", 0.0) or 0.0),
            "jump_units": int(event.get("jump_units", 0) or 0),
            "conduit_units": int(event.get("conduit_units", 0) or 0),
            "total_units": int(event.get("total_units", 0) or 0),
            "cost_isk": event.get("cost_isk"),
        }]

    def _covered_fuel_segments(self) -> list[dict[str, object]]:
        raw = self.config.get("navigation_covered_fuel_segments", [])
        if not isinstance(raw, list):
            return []
        cutoff = datetime.now() - timedelta(hours=48)
        covered: list[dict[str, object]] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            try:
                created = datetime.fromisoformat(str(item.get("timestamp", "")))
            except ValueError:
                created = datetime.now()
            if created >= cutoff and str(item.get("key", "")):
                covered.append(dict(item))
        return covered

    @staticmethod
    def _pop_covered_segment(
        covered: list[dict[str, object]],
        key: str,
    ) -> dict[str, object] | None:
        for index, item in enumerate(covered):
            if str(item.get("key", "")) == key:
                return covered.pop(index)
        return None

    def _queue_fuel_expense(self, event: dict[str, object]) -> bool:
        event_id = str(event.get("id", "") or "")
        if not event_id:
            event_id = f"fuel:{uuid.uuid4().hex}"
            event["id"] = event_id
        pending = self._pending_fuel_expenses()
        recorded = self._recorded_fuel_event_ids()
        known = set(recorded)
        known.update(str(item.get("id", "")) for item in pending)
        if event_id in known:
            self.refresh_pending_fuel_panel()
            return False

        segments = self._event_fuel_segments(event)
        event["segments"] = segments
        source = str(event.get("source", ""))
        covered = self._covered_fuel_segments()

        # A confirmed estimate reserves each planned leg. When ESI later sees the
        # same leg, consume that reservation instead of charging the jump twice.
        if source == "esi_detected_jump" and segments:
            key = str(segments[0].get("key", ""))
            if self._pop_covered_segment(covered, key) is not None:
                recorded.add(event_id)
                self.config.data["navigation_covered_fuel_segments"] = covered
                self.config.data["navigation_recorded_fuel_event_ids"] = list(recorded)[-2000:]
                self.config.save()
                self.refresh_pending_fuel_panel()
                return False

        # Recalculating the same route creates a new calculation ID, but it must
        # not duplicate an identical estimate already waiting for confirmation.
        if source == "route_estimate" and segments:
            signature = tuple(str(item.get("key", "")) for item in segments)
            for pending_event in pending:
                if str(pending_event.get("source", "")) != "route_estimate":
                    continue
                pending_signature = tuple(
                    str(item.get("key", ""))
                    for item in self._event_fuel_segments(pending_event)
                )
                if signature == pending_signature:
                    self.refresh_pending_fuel_panel()
                    return False
            required = Counter(signature)
            available = Counter(str(item.get("key", "")) for item in covered)
            if required and all(available[key] >= count for key, count in required.items()):
                self.refresh_pending_fuel_panel()
                return False

        pending.append(dict(event))
        self.config.data["navigation_pending_fuel_expenses"] = pending[-200:]
        self.config.data["navigation_covered_fuel_segments"] = covered
        self.config.save()
        self.refresh_pending_fuel_panel()
        return True

    def _consume_pending_estimate_segment(self, key: str) -> bool:
        """Remove one now-confirmed leg from a still-pending route estimate."""
        pending = self._pending_fuel_expenses()
        changed = False
        rebuilt: list[dict[str, object]] = []
        consumed = False
        for event in pending:
            if consumed or str(event.get("source", "")) != "route_estimate":
                rebuilt.append(event)
                continue
            segments = self._event_fuel_segments(event)
            remaining: list[dict[str, object]] = []
            removed = False
            for segment in segments:
                if not removed and str(segment.get("key", "")) == key:
                    removed = True
                    consumed = True
                    changed = True
                    continue
                remaining.append(segment)
            if not removed:
                rebuilt.append(event)
                continue
            if remaining:
                rebuilt.append(self._adjust_fuel_event(event, segments, remaining))
        if changed:
            self.config.data["navigation_pending_fuel_expenses"] = rebuilt[-200:]
            self.config.save()
            self.refresh_pending_fuel_panel()
        return consumed

    def _evaluate_pending_fuel_expenses(
        self,
        pending: list[dict[str, object]],
    ) -> tuple[list[tuple[dict[str, object], list[dict[str, object]]]], list[dict[str, object]]]:
        """Return chargeable segments using the same rules used during commit.

        Planned routes are processed first so a matching ESI transition in the
        same batch consumes the reservation instead of charging a second time.
        Coverage that existed before one route is consumed by occurrence count;
        repeated legs inside that same route are still counted independently.
        """
        covered = self._covered_fuel_segments()
        evaluated: list[tuple[dict[str, object], list[dict[str, object]]]] = []
        ordered = sorted(
            pending,
            key=lambda item: str(item.get("source", "")) != "route_estimate",
        )
        for event in ordered:
            source = str(event.get("source", ""))
            segments = self._event_fuel_segments(event)
            counted_segments: list[dict[str, object]] = []
            if source == "route_estimate" and segments:
                preexisting = Counter(str(item.get("key", "")) for item in covered)
                for segment in segments:
                    key = str(segment.get("key", ""))
                    if preexisting[key] > 0:
                        preexisting[key] -= 1
                        continue
                    counted_segments.append(segment)
                    covered.append({
                        "key": key,
                        "timestamp": datetime.now().isoformat(timespec="seconds"),
                        "event_id": str(event.get("id", "")),
                    })
            elif source == "esi_detected_jump" and segments:
                key = str(segments[0].get("key", ""))
                if self._pop_covered_segment(covered, key) is None:
                    counted_segments = segments
            else:
                counted_segments = segments
            evaluated.append((event, counted_segments))
        return evaluated, covered

    @staticmethod
    def _adjust_fuel_event(
        event: dict[str, object],
        segments: list[dict[str, object]],
        counted_segments: list[dict[str, object]],
    ) -> dict[str, object]:
        adjusted = dict(event)
        if not segments:
            return adjusted
        adjusted["segments"] = counted_segments
        adjusted["jump_count"] = len(counted_segments)
        adjusted["light_years"] = sum(
            float(item.get("light_years", 0.0) or 0.0)
            for item in counted_segments
        )
        for field in ("jump_units", "conduit_units", "total_units"):
            adjusted[field] = sum(
                int(item.get(field, 0) or 0) for item in counted_segments
            )
        costs = [
            float(item.get("cost_isk", 0.0) or 0.0)
            for item in counted_segments
            if item.get("cost_isk") is not None
        ]
        adjusted["cost_isk"] = sum(costs) if costs else None
        return adjusted

    def refresh_pending_fuel_panel(self) -> None:
        if not hasattr(self, "fuel_pending_label"):
            return
        pending = self._pending_fuel_expenses()
        if not pending:
            self.fuel_pending_label.setText(self.tr("fuel_pending_empty"))
            self.fuel_commit_pending_button.setEnabled(False)
            self.fuel_clear_pending_button.setEnabled(False)
            return

        recorded = self._recorded_fuel_event_ids()
        eligible = [
            event for event in pending
            if str(event.get("id", "") or "") not in recorded
        ]
        effective: list[dict[str, object]] = []
        for event, counted_segments in self._evaluate_pending_fuel_expenses(eligible)[0]:
            segments = self._event_fuel_segments(event)
            if segments and not counted_segments:
                continue
            effective.append(self._adjust_fuel_event(event, segments, counted_segments))
        total_units = sum(int(item.get("total_units", 0) or 0) for item in effective)
        known_costs = [
            float(item.get("cost_isk", 0.0) or 0.0)
            for item in effective
            if item.get("cost_isk") is not None
        ]
        total_cost = sum(known_costs) if known_costs else None
        routes = len({
            (str(item.get("origin", "")), str(item.get("destination", "")))
            for item in effective
        })
        self.fuel_pending_label.setText(
            self.tr(
                "fuel_pending_summary",
                events=len(effective),
                routes=routes,
                units=self._format_integer(total_units),
                cost=self._format_isk(total_cost),
            )
        )
        self.fuel_commit_pending_button.setEnabled(bool(effective))
        self.fuel_clear_pending_button.setEnabled(True)

    def _fuel_segments_from_result(
        self,
        result: dict[str, object],
    ) -> list[dict[str, object]]:
        route = result.get("jump_route", [])
        legs = result.get("jump_legs", [])
        route_names = [str(item).upper() for item in route] if isinstance(route, (list, tuple)) else []
        distances = [float(item) for item in legs] if isinstance(legs, (list, tuple)) else []
        if len(route_names) != len(distances) + 1:
            return []
        ship_name = str(result.get("fuel_ship", "Redeemer") or "Redeemer")
        jfc_level = int(result.get("fuel_jfc_level", 0) or 0)
        jf_level = int(result.get("fuel_jump_freighters_level", 0) or 0)
        passengers = int(result.get("fuel_passengers", 0) or 0)
        raw_price = result.get("fuel_price_per_unit")
        try:
            isotope_price = float(raw_price) if raw_price is not None else None
        except (TypeError, ValueError):
            isotope_price = None
        segments: list[dict[str, object]] = []
        for index, distance in enumerate(distances):
            ship = self._jump_ship_catalog().get(ship_name)
            if ship is None:
                continue
            consumption = result.get("fuel_consumption_per_ly")
            try:
                override = float(consumption) if consumption is not None else None
            except (TypeError, ValueError):
                override = None
            try:
                estimate = estimate_jump_fuel(
                    [distance], ship, jfc_level, passengers, isotope_price, override,
                    jump_freighters_level=jf_level,
                )
            except ValueError:
                continue
            origin = route_names[index]
            destination = route_names[index + 1]
            segments.append({
                "key": self._fuel_segment_key(origin, destination),
                "origin": origin,
                "destination": destination,
                "light_years": distance,
                "jump_units": estimate.jump_units,
                "conduit_units": estimate.conduit_units,
                "total_units": estimate.total_units,
                "cost_isk": estimate.estimated_cost_isk,
            })
        return segments

    def _fuel_event_from_result(
        self,
        result: dict[str, object],
        *,
        source: str = "route_estimate",
    ) -> dict[str, object]:
        route = result.get("jump_route", [])
        route_names = [str(item).upper() for item in route] if isinstance(route, list) else []
        origin = str(
            result.get("jump_origin", "") or (route_names[0] if route_names else "")
        ).upper()
        destination = str(
            result.get("target", "") or (route_names[-1] if route_names else "")
        ).upper()
        event_id = str(result.get("fuel_event_id", "") or "")
        if not event_id:
            material = "|".join((
                str(result.get("entry_id", "")),
                source,
                origin,
                destination,
                repr(result.get("jump_legs", [])),
                str(result.get("fuel_total_units", 0)),
            ))
            event_id = f"estimate:{uuid.uuid5(uuid.NAMESPACE_URL, material).hex}"
        return {
            "id": event_id,
            "entry_id": str(result.get("entry_id", "")),
            "source": source,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "origin": origin,
            "destination": destination,
            "light_years": float(result.get("fuel_route_light_years", 0.0) or 0.0),
            "jump_count": len(result.get("jump_legs", []))
            if isinstance(result.get("jump_legs"), list) else 0,
            "jump_units": int(result.get("fuel_jump_units", 0) or 0),
            "conduit_units": int(result.get("fuel_conduit_units", 0) or 0),
            "total_units": int(result.get("fuel_total_units", 0) or 0),
            "cost_isk": result.get("fuel_cost_isk"),
            "isotope": str(result.get("fuel_isotope_name", "")),
            "fuel_ship": str(result.get("fuel_ship", "")),
            "fuel_jfc_level": int(result.get("fuel_jfc_level", 0) or 0),
            "fuel_jump_freighters_level": int(result.get("fuel_jump_freighters_level", 0) or 0),
            "fuel_passengers": int(result.get("fuel_passengers", 0) or 0),
            "fuel_price_per_unit": result.get("fuel_price_per_unit"),
            "fuel_consumption_per_ly": result.get("fuel_consumption_per_ly"),
            "segments": self._fuel_segments_from_result(result),
        }

    def queue_current_fuel_estimate(self) -> None:
        result = self.current_fuel_result
        if not isinstance(result, dict) or result.get("fuel_total_units") is None:
            self.navigation_status_label.setText(self.tr("fuel_current_unavailable"))
            return
        event = self._fuel_event_from_result(result)
        if self._queue_fuel_expense(event):
            self.navigation_status_label.setText(self.tr("fuel_queued"))
        else:
            self.navigation_status_label.setText(self.tr("fuel_already_queued"))

    def add_temporary_fuel_to_expenses(self) -> None:
        result = self.temporary_route_result
        if not isinstance(result, dict) or result.get("fuel_total_units") is None:
            self.navigation_status_label.setText(self.tr("fuel_current_unavailable"))
            return
        event = self._fuel_event_from_result(result)
        committed = self._commit_fuel_events([event], update_status=False)
        self.display_navigation_result(result)
        if committed:
            self.navigation_status_label.setText(self.tr("temporary_fuel_added"))
            self.navigation_temporary_add_fuel_button.setEnabled(False)
        else:
            self.navigation_status_label.setText(self.tr("fuel_already_queued"))

    def _commit_fuel_events(
        self,
        events: list[dict[str, object]],
        *,
        clear_pending: bool = False,
        update_status: bool = True,
    ) -> int:
        if not events:
            if clear_pending:
                self.refresh_pending_fuel_panel()
            return 0
        entries = self._my_escalations()
        entries_by_id = {str(entry.get("id", "")): entry for entry in entries}
        additional_cost = float(self.config.get("additional_expenses_millions", 0.0) or 0.0)
        additional_events = self.config.get("additional_expense_events", [])
        if not isinstance(additional_events, list):
            additional_events = []
        recorded = self._recorded_fuel_event_ids()
        committed = 0
        affected_ids: set[str] = set()
        eligible = [
            dict(event) for event in events
            if str(event.get("id", "") or "") not in recorded
        ]
        evaluated, covered = self._evaluate_pending_fuel_expenses(eligible)

        for event, counted_segments in evaluated:
            event_id = str(event.get("id", "") or "")
            if not event_id or event_id in recorded:
                continue
            segments = self._event_fuel_segments(event)
            adjusted = self._adjust_fuel_event(event, segments, counted_segments)

            recorded.add(event_id)
            if segments and not counted_segments:
                continue
            entry_id = str(adjusted.get("entry_id", "") or "")
            entry = entries_by_id.get(entry_id)
            if entry is not None:
                stored_events = entry.get("fuel_spent_events", [])
                if not isinstance(stored_events, list):
                    stored_events = []
                stored_events.append(adjusted)
                entry["fuel_spent_events"] = stored_events[-200:]
                legacy_total = int(entry.pop("fuel_spent_total_units", 0) or 0)
                if legacy_total:
                    entry["fuel_spent_units"] = (
                        int(entry.get("fuel_spent_units", 0) or 0) + legacy_total
                    )
                fuel_targets = {
                    "jump_units": "fuel_spent_jump_units",
                    "conduit_units": "fuel_spent_conduit_units",
                    "total_units": "fuel_spent_units",
                }
                for field, target in fuel_targets.items():
                    entry[target] = (
                        int(entry.get(target, 0) or 0)
                        + int(adjusted.get(field, 0) or 0)
                    )
                if adjusted.get("cost_isk") is not None:
                    entry["fuel_spent_cost_isk"] = float(entry.get("fuel_spent_cost_isk", 0.0) or 0.0) + float(adjusted.get("cost_isk", 0.0) or 0.0)
                affected_ids.add(entry_id)
            else:
                if adjusted.get("cost_isk") is not None:
                    additional_cost += float(adjusted.get("cost_isk", 0.0) or 0.0) / 1_000_000.0
                additional_events.append(adjusted)
            committed += 1

        self.config.data["my_escalations"] = entries
        self.config.data["additional_expenses_millions"] = additional_cost
        self.config.data["additional_expense_events"] = additional_events[-500:]
        self.config.data["navigation_recorded_fuel_event_ids"] = list(recorded)[-2000:]
        self.config.data["navigation_covered_fuel_segments"] = covered[-2000:]
        if clear_pending:
            self.config.data["navigation_pending_fuel_expenses"] = []
        self.config.save()
        self.populate_my_escalations()
        for entry_id in affected_ids:
            self.update_history_fuel(entry_id, {})
        if affected_ids and hasattr(self, "teamwork_tool"):
            # Fuel is part of Teamwork investment/profit. Keep the run ledger
            # synchronized without treating an accounting-only change as a
            # route-membership change.
            QTimer.singleShot(0, self.teamwork_tool.sync_from_my_escalations)
        self.refresh_pending_fuel_panel()
        if update_status:
            self.navigation_status_label.setText(self.tr("fuel_committed", count=committed))
        return committed

    def commit_pending_fuel_expenses(self) -> None:
        pending = self._pending_fuel_expenses()
        if not pending:
            self.refresh_pending_fuel_panel()
            return
        self._commit_fuel_events(pending, clear_pending=True)

    def clear_pending_fuel_expenses(self) -> None:
        self.config.data["navigation_pending_fuel_expenses"] = []
        self.config.save()
        self.refresh_pending_fuel_panel()

    def record_detected_black_ops_jump(
        self,
        character: dict[str, object],
        origin: str,
        destination: str,
        transition_id: str = "",
    ) -> str:
        route = self._fuel_expense_route(origin, destination)
        if route is None:
            return ""
        entry_id, distances = route
        entries = self._my_escalations()
        recorded_entry = next(
            (entry for entry in entries if str(entry.get("id", "")) == entry_id),
            None,
        )
        if recorded_entry is None:
            return ""
        ship_name = str(recorded_entry.get("fuel_ship", character.get("black_ops_ship", "Redeemer")))
        jfc_level = int(recorded_entry.get("fuel_jfc_level", character.get("jump_fuel_conservation_level", 5)) or 0)
        jf_level = int(recorded_entry.get("fuel_jump_freighters_level", character.get("jump_freighters_level", 5)) or 0)
        passengers = int(recorded_entry.get("fuel_passengers", 0) or 0)
        price_value = recorded_entry.get("fuel_price_per_unit")
        try:
            isotope_price = float(price_value) if price_value is not None else None
        except (TypeError, ValueError):
            isotope_price = None
        ship = self._jump_ship_catalog().get(ship_name)
        if ship is None:
            return ""
        consumption_value = recorded_entry.get("fuel_consumption_per_ly")
        try:
            consumption_override = float(consumption_value) if consumption_value is not None else None
        except (TypeError, ValueError):
            consumption_override = None
        try:
            fuel = estimate_jump_fuel(
                distances, ship, jfc_level, passengers, isotope_price, consumption_override,
                jump_freighters_level=jf_level,
            )
        except ValueError:
            return ""
        event_id = transition_id or f"esi:{int(character.get('character_id', 0) or 0)}:{origin.upper()}:{destination.upper()}:{uuid.uuid4().hex}"
        event = {
            "id": event_id,
            "entry_id": entry_id,
            "source": "esi_detected_jump",
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "character_id": int(character.get("character_id", 0) or 0),
            "character": str(character.get("name", "")),
            "origin": origin.upper(),
            "destination": destination.upper(),
            "light_years": fuel.total_light_years,
            "jump_count": len(distances),
            "jump_units": fuel.jump_units,
            "conduit_units": fuel.conduit_units,
            "total_units": fuel.total_units,
            "cost_isk": fuel.estimated_cost_isk,
            "isotope": fuel.ship.isotope_name,
            "segments": [{
                "key": self._fuel_segment_key(origin, destination),
                "origin": origin.upper(),
                "destination": destination.upper(),
                "light_years": fuel.total_light_years,
                "jump_units": fuel.jump_units,
                "conduit_units": fuel.conduit_units,
                "total_units": fuel.total_units,
                "cost_isk": fuel.estimated_cost_isk,
            }],
        }
        self._consume_pending_estimate_segment(
            self._fuel_segment_key(origin, destination)
        )
        # ESI-confirmed jumps are real expenses, not estimates. Record them
        # immediately as earlier PEARL/PEA versions did; only manually calculated
        # route estimates remain reviewable/pending.
        return entry_id if self._commit_fuel_events([event], update_status=False) else ""

    def _apply_buffered_location_ui(self) -> None:
        """Apply location changes with a small, timed GUI-only update."""
        total_started = time.perf_counter()
        stages: list[tuple[str, float]] = []

        def run_stage(name: str, callback) -> None:  # type: ignore[no-untyped-def]
            started = time.perf_counter()
            callback()
            stages.append((name, (time.perf_counter() - started) * 1000.0))

        if hasattr(self, "preview_tool"):
            try:
                run_stage("preview_locations", self.preview_tool.refresh_locations)
            except RuntimeError:
                pass

        if self._is_map_surface_visible():
            run_stage("map_sync", lambda: self.map_tool.sync_dynamic_state(force=False))
            run_stage("map_context", self.refresh_map_route_context)

        run_stage("esi_location_labels", self.refresh_esi_location_labels)
        total_ms = (time.perf_counter() - total_started) * 1000.0
        if total_ms >= 100.0 or any(elapsed >= 75.0 for _name, elapsed in stages):
            LOGGER.warning(
                "Location UI apply took %.1f ms (%s)",
                total_ms,
                ", ".join(f"{name}={elapsed:.1f}ms" for name, elapsed in stages),
            )

    def on_locations_refreshed(self, result: object) -> None:
        payload = result if isinstance(result, dict) else {}
        results = payload.get("locations", [])
        if not isinstance(results, list):
            results = []
        automatic = bool(payload.get("automatic", False))
        raw_characters = payload.get("characters", self._esi_characters())
        characters = (
            [dict(item) for item in raw_characters if isinstance(item, dict)]
            if isinstance(raw_characters, list) else self._esi_characters()
        )
        errors: list[str] = []
        detected_jumps: list[tuple[dict[str, object], str, str, str]] = []
        state_changed = False
        origin_value = str(self.navigation_origin_combo.currentData() or "manual")
        tracked_character_id = (
            int(origin_value.split(":", 1)[1])
            if origin_value.startswith("character:") else 0
        )
        for location in results:
            if not isinstance(location, dict):
                continue
            character_id = int(location.get("character_id", 0) or 0)
            for character in characters:
                if int(character.get("character_id", 0) or 0) != character_id:
                    continue
                if location.get("error"):
                    error_text = str(location["error"])
                    errors.append(f"{character.get('name', character_id)}: {error_text}")
                    if bool(character.get("esi_connected", True)) or str(character.get("esi_last_error", "") or "") != error_text:
                        character["esi_connected"] = False
                        character["esi_last_error"] = error_text
                        state_changed = True
                else:
                    system_id = int(location.get("system_id", 0) or 0)
                    previous_system_id = int(character.get("current_system_id", 0) or 0)
                    previous_system = str(character.get("current_system_name", "") or "").upper()
                    previous_updated_at = str(character.get("location_updated_at", "") or "")
                    current_system = (self.universe.system_name(system_id) or str(system_id)).upper()
                    location_changed = previous_system_id != system_id or previous_system != current_system
                    connection_changed = not bool(character.get("esi_connected", False)) or bool(character.get("esi_last_error"))
                    if (
                        location_changed
                        and character_id == tracked_character_id
                        and previous_system
                        and current_system
                        and previous_system != current_system
                    ):
                        detected_jumps.append((dict(character), previous_system, current_system, previous_updated_at))
                    if location_changed or connection_changed:
                        character["current_system_id"] = system_id
                        character["current_system_name"] = current_system
                        character["location_updated_at"] = datetime.now().isoformat(timespec="seconds")
                        character["esi_connected"] = True
                        character["esi_last_error"] = ""
                        state_changed = True
                break

        # The 0.9.9 diagnostic showed a location poll every ten seconds followed
        # by repeated UI heartbeat delays.  An unchanged ESI location must not
        # rewrite config, rebuild every character selector, refresh previews or
        # ask the detached map to synchronize again.  Real location/connection
        # changes still take the exact same path immediately.
        if state_changed:
            self._save_esi_characters(characters)
            QTimer.singleShot(0, self._maybe_advance_sequential_route)
            self.location_ui_buffer_timer.start()

        recorded_ids = {
            entry_id
            for character, origin, destination, previous_updated_at in detected_jumps
            if (entry_id := self.record_detected_black_ops_jump(
                character,
                origin,
                destination,
                transition_id=(
                    f"esi:{int(character.get('character_id', 0) or 0)}:"
                    f"{origin}:{destination}:{previous_updated_at or 'initial'}"
                ),
            ))
        }
        if recorded_ids:
            self.populate_my_escalations()
            for entry_id in recorded_ids:
                self.update_history_fuel(entry_id, {})
        if errors:
            self.navigation_status_label.setText(self.tr("esi_locations_partial", errors=" | ".join(errors)))
        elif not automatic:
            self.navigation_status_label.setText(self.tr("esi_locations_updated"))

    def _navigation_origin_system(self) -> str:
        origin = str(self.navigation_origin_combo.currentData() or "manual")
        if origin == "manual":
            return self.navigation_manual_edit.text().strip().upper()
        if origin.startswith("character:"):
            character = self._character_by_id(origin.split(":", 1)[1])
            if character:
                return str(character.get("current_system_name", "") or "").upper()
        return ""

    def _cyno_origin_system(self) -> str:
        character = self._character_by_id(
            self.navigation_destination_character_combo.currentData()
        )
        if character:
            return str(character.get("current_system_name", "") or "").upper()
        return ""

    def _escalation_cyno_origin_system(self) -> str:
        character = self._character_by_id(
            self.escalation_destination_character_combo.currentData()
        )
        if character:
            return str(character.get("current_system_name", "") or "").upper()
        return ""

    def _navigation_origin_character_id(self) -> int | None:
        combo = getattr(self, "navigation_origin_combo", None)
        value = str(
            combo.currentData()
            if combo is not None
            else self.config.get("navigation_origin", "manual")
            or "manual"
        )
        if not value.startswith("character:"):
            return None
        try:
            return int(value.split(":", 1)[1])
        except (TypeError, ValueError):
            return None

    def _navigation_profile_key(self) -> str:
        combo = getattr(self, "navigation_jump_profile_combo", None)
        if combo is not None:
            return str(combo.currentData() or "gates")
        return str(self.config.get("navigation_jump_profile", "gates") or "gates")

    def _hybrid_route_fuel_payload(
        self,
        profile_key: str,
        jump_leg_distances: Iterable[float],
        ship_name: str,
        jfc_level: int,
        passenger_count: int,
        isotope_price: float,
        consumption_override: float | None = None,
        jump_freighters_level: int = 0,
    ) -> dict[str, object]:
        distances = [float(value) for value in jump_leg_distances]
        ship = self._jump_ship_catalog().get(str(ship_name))
        if ship is None or ship.profile_key != profile_key:
            candidates = self._ships_for_profile(profile_key)
            ship = candidates[0] if candidates else None
        if ship is None:
            profile = JUMP_PROFILES.get(profile_key)
            return {
                "fuel_ship": profile.label if profile else profile_key,
                "fuel_isotope_type_id": 0, "fuel_isotope_name": "",
                "fuel_jfc_level": jfc_level, "fuel_jump_freighters_level": 0, "fuel_passengers": 0,
                "fuel_route_light_years": sum(distances),
                "fuel_jump_units": None, "fuel_conduit_units": None,
                "fuel_total_units": None, "fuel_price_per_unit": None,
                "fuel_cost_isk": None, "fuel_consumption_per_ly": None,
            }
        consumption = consumption_override
        if consumption is None:
            consumption = self._fuel_consumption_overrides().get(str(ship.type_id))
        try:
            fuel = estimate_jump_fuel(
                distances, ship, jfc_level, passenger_count, isotope_price, consumption,
                jump_freighters_level=jump_freighters_level,
            )
        except ValueError:
            return {
                "fuel_ship": ship.name,
                "fuel_isotope_type_id": ship.isotope_type_id,
                "fuel_isotope_name": ship.isotope_name,
                "fuel_jfc_level": jfc_level,
                "fuel_jump_freighters_level": max(0, min(5, int(jump_freighters_level))) if is_jump_freighter(ship) else 0,
                "fuel_passengers": passenger_count if ship.conduit_capable else 0,
                "fuel_route_light_years": sum(distances),
                "fuel_jump_units": None, "fuel_conduit_units": None,
                "fuel_total_units": None, "fuel_price_per_unit": isotope_price,
                "fuel_cost_isk": None, "fuel_consumption_per_ly": None,
            }
        return {
            "fuel_ship": fuel.ship.name,
            "fuel_isotope_type_id": fuel.ship.isotope_type_id,
            "fuel_isotope_name": fuel.ship.isotope_name,
            "fuel_jfc_level": fuel.jump_fuel_conservation_level,
            "fuel_jump_freighters_level": fuel.jump_freighters_level,
            "fuel_passengers": fuel.passenger_count,
            "fuel_route_light_years": fuel.total_light_years,
            "fuel_jump_units": fuel.jump_units,
            "fuel_conduit_units": fuel.conduit_units,
            "fuel_total_units": fuel.total_units,
            "fuel_price_per_unit": fuel.isotope_price,
            "fuel_cost_isk": fuel.estimated_cost_isk,
            "fuel_consumption_per_ly": fuel.consumption_per_ly,
        }

    def calculate_navigation(
        self,
        _checked: bool = False,
        skip_location_refresh: bool = False,
    ) -> None:
        entry = self._selected_escalation()
        if entry is None:
            return
        self._calculate_navigation_entry(entry, skip_location_refresh, temporary=False)

    def calculate_temporary_navigation(
        self,
        _checked: bool = False,
        skip_location_refresh: bool = False,
    ) -> None:
        if not self._ensure_navigation_mode_selected():
            return
        target = self.navigation_temporary_destination_edit.text().strip().upper()
        if not target:
            self.navigation_status_label.setText(self.tr("navigation_temporary_required"))
            return
        if self.universe.system_id(target) is None:
            self.navigation_status_label.setText(
                self.tr("navigation_unknown_system", system=target)
            )
            return
        self.navigation_temporary_destination_edit.setText(target)
        self.save_settings()
        # A new explicit A→B request supersedes the previous visual immediately.
        # Do not leave the old route/fuel summary alive while the worker computes
        # the replacement, otherwise periodic map refreshes can briefly redraw it.
        self.temporary_route_result = None
        self.current_jump_route_result = None
        self.current_fuel_result = None
        self._explicit_map_route_source = "calculating"
        self.navigation_result_label.clear()
        self.navigation_route_text.clear()
        self.navigation_cyno_route_text.clear()
        self.fuel_queue_current_button.setEnabled(False)
        self.fuel_result_label.setText(self.tr("fuel_not_calculated"))
        self._show_temporary_fuel_result(None)
        if hasattr(self, "map_tool"):
            self.map_tool.clear_route_visuals()
        entry = {
            "id": f"temporary:{target}",
            "system": target,
            "region": self.universe.system_to_region.get(target, MANUAL_REGION),
            "status": "temporary",
            "source": "temporary_route",
        }
        self._calculate_navigation_entry(entry, skip_location_refresh, temporary=True)

    def _calculate_navigation_entry(
        self,
        entry: dict[str, object],
        skip_location_refresh: bool,
        temporary: bool,
    ) -> None:
        if not self.universe.navigation_ready:
            self.navigation_status_label.setText(self.tr("navigation_map_required_auto"))
            return
        if not self._ensure_navigation_mode_selected():
            return
        profile_key = self._navigation_profile_key()
        if not skip_location_refresh:
            characters_to_check: list[dict[str, object]] = []
            origin_value = str(self.navigation_origin_combo.currentData() or "manual")
            if origin_value.startswith("character:"):
                origin_character = self._character_by_id(origin_value.split(":", 1)[1])
                if origin_character is not None:
                    characters_to_check.append(origin_character)
            if profile_key != "gates":
                destination_character = self._character_by_id(
                    self.navigation_destination_character_combo.currentData()
                )
                if destination_character is not None:
                    characters_to_check.append(destination_character)
            if any(not character.get("current_system_name") for character in characters_to_check):
                if temporary:
                    self._calculate_temporary_after_location_refresh = True
                else:
                    self._calculate_after_location_refresh = True
                self.refresh_esi_locations(automatic=True)
                return
        target = str(entry.get("system", "")).upper()
        jump_origin = self._navigation_origin_system()
        if not jump_origin:
            self.navigation_status_label.setText(self.tr("navigation_origin_required"))
            return
        jdc_level = int(self.navigation_jdc_combo.currentData() or 5)
        ship_name = str(self.fuel_ship_combo.currentData() or "Redeemer")
        target_is_highsec = is_highsec_system(self.universe.system_details, target)
        allow_highsec_gate_tail = bool(
            profile_key != "gates"
            and target_is_highsec
            and jump_ship_can_enter_highsec(profile_key, ship_name)
        )
        if profile_key != "gates" and target_is_highsec and not allow_highsec_gate_tail:
            QMessageBox.warning(
                self,
                self.tr("navigation_highsec_capital_title"),
                self.tr("navigation_highsec_capital_blocked"),
            )
            self.navigation_status_label.setText(self.tr("navigation_highsec_capital_blocked"))
            return
        jfc_level = int(self.fuel_jfc_combo.currentData() or 0)
        jf_level = int(self.fuel_jump_freighters_combo.currentData() or 0)
        passenger_count = 1 if self.fuel_conduit_checkbox.isChecked() else 0
        isotope_price = self._current_fuel_price()
        consumption_override = self._ship_consumption(
            self._selected_jump_ship(self.fuel_ship_combo), self.fuel_consumption_edit
        )
        origin_character_id = self._navigation_origin_character_id()
        cyno_character = self._character_by_id(
            self.navigation_destination_character_combo.currentData()
        )
        cyno_origin = (
            str(cyno_character.get("current_system_name", "") or "").upper()
            if cyno_character is not None and profile_key != "gates"
            else jump_origin
        )
        cyno_character_id = (
            int(cyno_character.get("character_id", 0) or 0)
            if cyno_character is not None and profile_key != "gates"
            else origin_character_id
        )
        links = self._ansiblex_links()
        route_use_ansiblex = (
            self.route_ansiblex_use_checkbox.isChecked()
            if profile_key == "gates"
            else self.route_jump_ansiblex_checkbox.isChecked()
        )
        route_use_thera_turnur = bool(
            profile_key == "gates" and self.route_wormhole_use_checkbox.isChecked()
        )
        route_use_pathfinder_wormholes = bool(
            profile_key == "gates" and self.route_pathfinder_use_checkbox.isChecked()
        )
        route_wormhole_rows: list[dict[str, object]] = []
        if route_use_thera_turnur:
            route_wormhole_rows.extend(dict(row) for row in self._wormhole_connections)
        if route_use_pathfinder_wormholes:
            route_wormhole_rows.extend(dict(row) for row in self._pathfinder_connections)
        route_wormhole_connections = tuple(route_wormhole_rows)
        route_use_wormholes = bool(route_use_thera_turnur or route_use_pathfinder_wormholes)
        route_maximum_gates = (
            0
            if profile_key == "gates"
            else int(self.route_max_gates_combo.currentData() or 0)
        )
        route_use_regional_gates = bool(
            profile_key != "gates" and self.route_regional_gates_checkbox.isChecked()
        )
        route_use_pharolux = (
            profile_key != "gates" and self.route_use_pharolux_checkbox.isChecked()
        )
        route_pharolux_beacons = (
            self._cached_pharolux_rows(cyno_character_id)
            if route_use_pharolux and cyno_character_id > 0
            else []
        )
        route_pharolux_limit = max(
            0, min(20, int(self.route_pharolux_distance_combo.currentData() or 0))
        )
        route_ship_record = self._selected_jump_ship(self.fuel_ship_combo)
        route_allow_pharolux_bridge = bool(
            route_ship_record is not None and route_ship_record.bridge_capable
        )
        route_pharolux_fetch_record = (
            dict(cyno_character)
            if route_use_pharolux
            and cyno_character is not None
            and not route_pharolux_beacons
            and EsiClient.record_has_scopes(cyno_character, OPTIONAL_STRUCTURE_ESI_SCOPES)
            else None
        )
        route_pharolux_search_terms = (
            self._pharolux_search_terms(
                route_pharolux_fetch_record,
                {"jump_origin": jump_origin, "cyno_origin": cyno_origin, "target": target},
            )[:36]
            if route_pharolux_fetch_record is not None
            else []
        )
        entry_id = str(entry.get("id", ""))
        fuel_event_id = f"estimate:{uuid.uuid4().hex}"
        self.navigation_status_label.setText(self.tr("navigation_calculating"))

        def task() -> object:
            if profile_key == "gates":
                route = plan_gate_route_with_ansiblex(
                    self.universe.stargates,
                    links,
                    jump_origin,
                    target,
                    origin_character_id,
                    route_use_ansiblex,
                    wormhole_connections=route_wormhole_connections,
                    use_wormholes=route_use_wormholes,
                )
                systems = list(route.systems) if route else []
                steps = [step.to_dict() for step in route.steps] if route else []
                return {
                    "entry_id": entry_id,
                    "source": "temporary_route" if temporary else "escalation_route",
                    "target": target,
                    "jump_origin": jump_origin,
                    "cyno_origin": jump_origin,
                    "cyno_character_id": cyno_character_id,
                    "gate_route": systems,
                    "gate_steps": steps,
                    "cyno_route": systems,
                    "cyno_steps": steps,
                    "cyno_segments": [],
                    "distance_jumps": route.total_steps if route else None,
                    "cyno_gate_count": route.gate_count if route else 0,
                    "cyno_ansiblex_count": route.ansiblex_count if route else 0,
                    "cyno_bridge_count": 0,
                    "cyno_route_available": True,
                    "cyno_unavailable_segments": [],
                    "distance_light_years": None,
                    "jump_route": systems,
                    "black_ops_route": systems,
                    "jump_legs": [],
                    "steps": steps,
                    "black_ops_steps": steps,
                    "jump_count": 0,
                    "normal_gate_count": route.gate_count if route else 0,
                    "ansiblex_count": route.ansiblex_count if route else 0,
                    "wormhole_count": route.wormhole_count if route else 0,
                    "uses_wormholes": bool(route and route.wormhole_count),
                    "maximum_range_ly": None,
                    "jdc_level": 0,
                    "jump_profile": "gates",
                    "fuel_event_id": fuel_event_id,
                    "fuel_ship": self.tr("navigation_route_mode_gates"),
                    "fuel_isotope_type_id": 0,
                    "fuel_isotope_name": "",
                    "fuel_jfc_level": 0,
                    "fuel_jump_freighters_level": 0,
                    "fuel_passengers": 0,
                    "fuel_route_light_years": 0.0,
                    "fuel_jump_units": 0,
                    "fuel_conduit_units": 0,
                    "fuel_total_units": None,
                    "fuel_price_per_unit": None,
                    "fuel_cost_isk": None,
                }

            pharolux_cache_refresh: dict[str, object] = {}
            active_pharolux_beacons = list(route_pharolux_beacons)
            if route_pharolux_fetch_record is not None and not active_pharolux_beacons:
                pharolux_cache_refresh = self._fetch_accessible_pharolux_rows(
                    route_pharolux_fetch_record, route_pharolux_search_terms
                )
                fetched_rows = pharolux_cache_refresh.get("rows", [])
                if isinstance(fetched_rows, list):
                    active_pharolux_beacons = [
                        dict(row) for row in fetched_rows if isinstance(row, dict)
                    ]
            direct = distance_ly(self.universe.system_details, jump_origin, target)
            route = plan_hybrid_jump_route(
                self.universe.system_details,
                self.universe.stargates,
                links,
                jump_origin,
                target,
                profile_key,
                jdc_level,
                route_maximum_gates,
                origin_character_id,
                route_use_ansiblex,
                allow_regional_gates=route_use_regional_gates,
                allow_highsec_gate_tail=allow_highsec_gate_tail,
            )
            jump_legs = list(route.jump_leg_distances_ly) if route else []
            cyno_support = plan_cyno_support_route(
                self.universe.stargates,
                links,
                cyno_origin,
                route.steps if route else (),
                cyno_character_id,
                True,
                system_details=self.universe.system_details,
                pharolux_beacons=active_pharolux_beacons,
                maximum_range_ly=route.maximum_range_ly if route else 0.0,
                use_pharolux=route_use_pharolux,
                allow_pharolux_bridge=route_allow_pharolux_bridge,
                nearby_step_limit=route_pharolux_limit,
            )
            fuel_values = self._hybrid_route_fuel_payload(
                profile_key,
                jump_legs,
                ship_name,
                jfc_level,
                passenger_count,
                isotope_price,
                consumption_override,
                jump_freighters_level=jf_level,
            )
            return {
                "entry_id": entry_id,
                "source": "temporary_route" if temporary else "escalation_route",
                "target": target,
                "jump_origin": jump_origin,
                "cyno_origin": cyno_origin,
                "cyno_character_id": cyno_character_id,
                "gate_route": list(cyno_support.systems),
                "gate_steps": [step.to_dict() for step in cyno_support.steps],
                "cyno_route": list(cyno_support.systems),
                "cyno_steps": [step.to_dict() for step in cyno_support.steps],
                "cyno_segments": [segment.to_dict() for segment in cyno_support.segments],
                "distance_jumps": cyno_support.total_steps,
                "cyno_gate_count": cyno_support.gate_count,
                "cyno_ansiblex_count": cyno_support.ansiblex_count,
                "cyno_bridge_count": cyno_support.bridge_count,
                "cyno_route_available": cyno_support.available,
                "cyno_unavailable_segments": [segment.to_dict() for segment in cyno_support.unavailable_segments],
                "distance_light_years": direct,
                "jump_route": list(route.systems) if route else [],
                "black_ops_route": list(route.systems) if route else [],
                "jump_legs": jump_legs,
                "steps": [step.to_dict() for step in route.steps] if route else [],
                "black_ops_steps": [step.to_dict() for step in route.steps] if route else [],
                "jump_count": route.jump_count if route else 0,
                "normal_gate_count": route.gate_count if route else 0,
                "ansiblex_count": route.ansiblex_count if route else 0,
                "maximum_range_ly": (
                    route.maximum_range_ly
                    if route else jump_profile_range_ly(profile_key, jdc_level)
                ),
                "jdc_level": jdc_level,
                "jump_profile": profile_key,
                "fuel_event_id": fuel_event_id,
                "_pharolux_cache_refresh": pharolux_cache_refresh,
                **fuel_values,
            }

        self.run_navigation_task(task, self.on_navigation_calculated)

    def _create_teamwork_escalation(self, system: str) -> None:
        normalized = str(system or "").strip().upper()
        region = str(self.universe.system_to_region.get(normalized, "") or "")
        if not normalized or not region:
            QMessageBox.warning(
                self,
                self.tr("teamwork_add_escalation"),
                self.tr("map_system_not_found", system=normalized or "—"),
            )
            return

        # Retroactive link: if this system is already present in Active
        # Escalations but not yet tracked by the live Teamwork run, sync that
        # source record instead of creating a duplicate escalation.
        tracked_source_ids = {
            str(item.get("source_escalation_id", "") or "")
            for item in self.config.get("teamwork_escalations", [])
            if isinstance(item, dict)
        }
        existing = next(
            (
                item
                for item in reversed(self._my_escalations())
                if str(item.get("system", "") or "").strip().upper() == normalized
                and str(item.get("status", "purchased") or "purchased").casefold() == "purchased"
                and str(item.get("id", "") or "") not in tracked_source_ids
            ),
            None,
        )
        if existing is not None and hasattr(self, "teamwork_tool"):
            self.teamwork_tool.sync_from_my_escalations()
            return

        now = datetime.now()
        match = SystemMatch(normalized, region, True, "")
        message = ChatMessage(
            timestamp=now,
            author=self.tr("manual_entry_author"),
            text=f"{normalized} 10/10",
            raw=f"{normalized} 10/10",
        )
        self.add_my_escalation(
            self.tr("manual_entry_channel"),
            message,
            match,
            self._format_money_value(self.default_purchase_price_millions()),
            "",
            manual=True,
        )

    def _on_teamwork_escalation_changed(self, teamwork_entry: object) -> None:
        if not isinstance(teamwork_entry, dict):
            return
        source_id = str(teamwork_entry.get("source_escalation_id", "") or "")
        if not source_id:
            return
        entries = self._my_escalations()
        changed = False
        for entry in entries:
            if str(entry.get("id", "") or "") != source_id:
                continue
            investment = max(0.0, float(teamwork_entry.get("investment_millions", 0.0) or 0.0))
            loot = max(0.0, float(teamwork_entry.get("loot_millions", 0.0) or 0.0))
            fuel = max(0.0, float(entry.get("fuel_spent_cost_isk", 0.0) or 0.0) / 1_000_000.0)
            entry["price_paid_millions"] = max(0.0, investment - fuel)
            entry["loot_millions"] = loot
            entry["reported_profit_millions"] = loot - investment
            teamwork_status = str(teamwork_entry.get("status", "active") or "active").casefold()
            source_status = (
                "completed" if teamwork_status == "completed"
                else "failed" if teamwork_status == "failed"
                else "purchased"
            )
            previous_status = str(entry.get("status", "purchased") or "purchased")
            entry["status"] = source_status
            if source_status == "completed":
                if previous_status != "completed":
                    expiration = self._expiration_from_entry(entry)
                    entry["timer_frozen_seconds"] = (
                        max(0, int((expiration - datetime.now()).total_seconds()))
                        if expiration is not None else None
                    )
                entry["completed_at"] = str(
                    teamwork_entry.get("completed_at", "") or datetime.now().isoformat(timespec="seconds")
                )
            elif source_status != "completed":
                entry.pop("timer_frozen_seconds", None)
                entry.pop("completed_at", None)
            changed = True
            break
        if not changed:
            return
        self.config.set("my_escalations", entries)
        self.populate_my_escalations()
        self.refresh_navigation_targets(show_cached=False)
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

<<<<<<< HEAD
    def _on_teamwork_escalations_archived(self, source_ids: object) -> None:
        ids = {
            str(value or "").strip()
            for value in source_ids
        } if isinstance(source_ids, (list, tuple, set)) else set()
        ids.discard("")
        if not ids:
            return
        entries = [
            entry for entry in self._my_escalations()
            if str(entry.get("id", "") or "") not in ids
        ]
        self.config.set("my_escalations", entries)
        for entry_id in ids:
            self.history_escalation_buttons.pop(entry_id, None)
            self.history_fuel_labels.pop(entry_id, None)
        self.populate_my_escalations()
        self.refresh_navigation_targets(show_cached=False)
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    @staticmethod
    def _suggested_route_membership(result: dict[str, object]) -> set[tuple[str, str]]:
        """Extract the escalation IDs/systems represented by a suggested plan."""
        membership: set[tuple[str, str]] = set()
        ids_by_system = result.get("entry_ids_by_system", {})
        if isinstance(ids_by_system, dict):
            for system, raw_ids in ids_by_system.items():
                normalized_system = str(system or "").strip().upper()
                if not normalized_system or not isinstance(raw_ids, (list, tuple, set)):
                    continue
                for entry_id in raw_ids:
                    normalized_id = str(entry_id or "").strip()
                    if normalized_id:
                        membership.add((normalized_id, normalized_system))
        return membership

    def _on_teamwork_run_changed(self) -> None:
        """Refresh a suggested route only when its real stop membership changed."""
        self.refresh_navigation_targets(show_cached=False)
        if not isinstance(self.recommended_route_result, dict):
            if hasattr(self, "map_tool"):
                QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
            return

        previous_membership = self._suggested_route_membership(self.recommended_route_result)
        active_entries = self._active_route_entries()
        current_membership = {
            (
                str(entry.get("id", "") or "").strip(),
                str(entry.get("system", "") or "").strip().upper(),
            )
            for entry in active_entries
            if str(entry.get("id", "") or "").strip()
            and str(entry.get("system", "") or "").strip()
        }

        # Fuel/accounting syncs can touch Teamwork without changing the route.
        # Preserve the in-memory plan in that case; clearing it here caused the
        # ~10 minute/after-waypoint route wipe reported in 0.8.8.
        if previous_membership and previous_membership == current_membership:
            LOGGER.info(
                "Suggested route preserved after Teamwork sync; membership unchanged (%d stops)",
                len(current_membership),
            )
            self.refresh_map_route_context()
            if hasattr(self, "map_tool"):
                QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
            return

        if len(active_entries) >= 2:
            LOGGER.info(
                "Suggested route membership changed (%d -> %d stops); recalculating from current location",
                len(previous_membership),
                len(current_membership),
            )
            # Keep the currently visible route until the replacement calculation
            # succeeds.  A real run change should update the plan, not blank it.
            QTimer.singleShot(
                0,
                lambda: self.calculate_recommended_route(
                    skip_location_refresh=True,
                    preserve_existing=True,
                ),
            )
            return

        LOGGER.info(
            "Suggested route cleared because fewer than two active escalations remain"
        )
        self._invalidate_pending_navigation_result()
        self.recommended_route_result = None
        self.config.set("map_escalation_plan", {})
        self.navigation_multi_summary_label.clear()
        self.navigation_multi_route_text.clear()
        self.navigation_multi_cyno_route_text.clear()
        self.navigation_send_route_button.setEnabled(False)
        self.navigation_send_cyno_plan_button.setEnabled(False)
        self.refresh_map_route_context()
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

    def _active_route_entries(self) -> list[dict[str, object]]:
        active: list[dict[str, object]] = []
        now = datetime.now()
        teamwork_closed_sources = closed_teamwork_source_ids(
            self.config.get("teamwork_escalations", [])
        )
        for entry in self._my_escalations():
            entry_id = str(entry.get("id", "") or "")
            if entry_id in teamwork_closed_sources:
                continue
            if str(entry.get("status", "purchased")) in {
                "completed", "failed", "removed", "expired"
            }:
                continue
            expiration = self._expiration_from_entry(entry)
            if expiration is not None and expiration <= now:
                continue
            active.append(entry)
        return active

    def show_escalation_route_help(self) -> None:
        QMessageBox.information(
            self,
            self.tr("show_full_escalation_route_help_title"),
            self.tr("show_full_escalation_route_help"),
        )

    def _on_escalation_route_display_options_changed(self, *_args: object) -> None:
        if self._restoring_settings:
            return
        self.config.data["show_full_escalation_route"] = bool(
            self.show_full_escalation_route_checkbox.isChecked()
        )
        self.config.data["prioritize_expiring_escalations"] = bool(
            self.prioritize_expiring_escalations_checkbox.isChecked()
        )
        self.config.save()
        if isinstance(self.recommended_route_result, dict):
            self.display_recommended_route(self.recommended_route_result)
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

    def calculate_recommended_route(
        self,
        _checked: bool = False,
        skip_location_refresh: bool = False,
        preserve_existing: bool = False,
    ) -> None:
        if not self.universe.navigation_ready:
            self.navigation_status_label.setText(self.tr("navigation_map_required_auto"))
            return
        if not self._ensure_navigation_mode_selected():
            return
        active_entries = self._active_route_entries()
        prioritize_expiring = bool(
            self.prioritize_expiring_escalations_checkbox.isChecked()
        )
        if prioritize_expiring:
            now = datetime.now()
            def urgency_key(entry: dict[str, object]) -> tuple[int, float]:
                expiration = self._expiration_from_entry(entry)
                seconds = (expiration - now).total_seconds() if expiration else float("inf")
                return (0 if seconds <= 7200 else 1, seconds)
            active_entries = sorted(active_entries, key=urgency_key)
        if len(active_entries) < 2:
            self.navigation_status_label.setText(self.tr("navigation_need_two_escalations"))
            self.refresh_escalation_route_controls()
            return
        if not skip_location_refresh:
            characters: list[dict[str, object]] = []
            character = self._escalation_black_ops_character()
            if character is not None:
                characters.append(character)
            if self._escalation_profile_key() != "gates":
                cyno = self._character_by_id(
                    self.escalation_destination_character_combo.currentData()
                )
                if cyno is not None:
                    characters.append(cyno)
            if any(not item.get("current_system_name") for item in characters):
                self._recommend_after_location_refresh = True
                self.refresh_esi_locations(automatic=True)
                return

        jump_origin = self._escalation_origin_system()
        profile_key = self._escalation_profile_key()
        cyno_origin = (
            jump_origin if profile_key == "gates"
            else self._escalation_cyno_origin_system() or jump_origin
        )
        if not jump_origin:
            self.navigation_status_label.setText(self.tr("navigation_origin_required"))
            return
        jdc_level = int(self.escalation_jdc_combo.currentData() or 5)
        ship_name = str(self.escalation_ship_combo.currentData() or "")
        jfc_level = int(self.escalation_jfc_combo.currentData() or 0)
        passenger_count = 1 if self.escalation_conduit_checkbox.isChecked() else 0
        isotope_price = self._current_escalation_fuel_price()
        consumption_override = self._ship_consumption(
            self._selected_jump_ship(self.escalation_ship_combo), self.escalation_consumption_edit
        )
        fuel_event_id = f"optimized:{uuid.uuid4().hex}"
        destinations = [str(entry.get("system", "")) for entry in active_entries]
        highsec_destinations = [
            system for system in destinations
            if is_highsec_system(self.universe.system_details, system)
        ]
        allow_highsec_gate_targets = bool(
            profile_key != "gates"
            and jump_ship_can_enter_highsec(profile_key, ship_name)
        )
        if profile_key != "gates" and highsec_destinations and not allow_highsec_gate_targets:
            QMessageBox.warning(
                self,
                self.tr("navigation_highsec_capital_title"),
                self.tr("navigation_highsec_capital_blocked"),
            )
            self.navigation_status_label.setText(self.tr("navigation_highsec_capital_blocked"))
            return
        final_entry_id = str(self.navigation_final_escalation_combo.currentData() or "") if hasattr(self, "navigation_final_escalation_combo") else ""
        final_destination = next((str(entry.get("system", "")) for entry in active_entries if str(entry.get("id", "")) == final_entry_id), "")
        if prioritize_expiring and final_destination:
            active_entries = [
                entry for entry in active_entries
                if str(entry.get("system", "")) != final_destination
            ] + [
                entry for entry in active_entries
                if str(entry.get("system", "")) == final_destination
            ]
            destinations = [str(entry.get("system", "")) for entry in active_entries]
        entry_ids_by_system: dict[str, list[str]] = {}
        for entry in active_entries:
            entry_ids_by_system.setdefault(str(entry.get("system", "")).upper(), []).append(str(entry.get("id", "")))
        use_ansiblex = (
            self.ansiblex_use_checkbox.isChecked()
            if profile_key == "gates"
            else self.escalation_jump_ansiblex_checkbox.isChecked()
        )
        maximum_gates = (
            0
            if profile_key == "gates"
            else int(self.ansiblex_max_gates_combo.currentData() or 0)
        )
        use_regional_gates = bool(
            profile_key != "gates" and self.escalation_regional_gates_checkbox.isChecked()
        )
        origin_character_id = self._escalation_origin_character_id()
        cyno_character = self._character_by_id(
            self.escalation_destination_character_combo.currentData()
        )
        cyno_character_id = (
            origin_character_id
            if profile_key == "gates"
            else (
                int(cyno_character.get("character_id", 0) or 0)
                if cyno_character is not None else None
            )
        )
        escalation_use_pharolux = (
            profile_key != "gates" and self.escalation_use_pharolux_checkbox.isChecked()
        )
        escalation_pharolux_beacons = (
            self._cached_pharolux_rows(int(cyno_character_id or 0))
            if escalation_use_pharolux and int(cyno_character_id or 0) > 0
            else []
        )
        escalation_pharolux_limit = max(
            0, min(20, int(self.escalation_pharolux_distance_combo.currentData() or 0))
        )
        escalation_ship_record = self._selected_jump_ship(self.escalation_ship_combo)
        escalation_allow_pharolux_bridge = bool(
            escalation_ship_record is not None and escalation_ship_record.bridge_capable
        )
        escalation_pharolux_fetch_record = (
            dict(cyno_character)
            if escalation_use_pharolux
            and cyno_character is not None
            and not escalation_pharolux_beacons
            and EsiClient.record_has_scopes(
                cyno_character, OPTIONAL_STRUCTURE_ESI_SCOPES
            )
            else None
        )
        escalation_pharolux_search_terms = (
            self._pharolux_search_terms(
                escalation_pharolux_fetch_record,
                {
                    "jump_origin": jump_origin,
                    "cyno_origin": cyno_origin,
                    "route_systems": destinations,
                    "target": final_destination,
                },
            )[:56]
            if escalation_pharolux_fetch_record is not None
            else []
        )
        links = self._ansiblex_links()
        self.navigation_status_label.setText(self.tr("navigation_optimizing_route"))

        def task() -> object:
            if profile_key == "gates":
                route = plan_gate_multi_stop_route(
                    self.universe.stargates,
                    links,
                    jump_origin,
                    destinations,
                    origin_character_id,
                    use_ansiblex,
                    final_destination,
                    prioritize_expiring,
                )
                if route is None:
                    return {"route_systems": [], "jump_origin": jump_origin}
                individual: dict[str, dict[str, object]] = {}
                for entry in active_entries:
                    system = str(entry.get("system", "")).upper()
                    plan = plan_gate_route_with_ansiblex(
                        self.universe.stargates,
                        links,
                        jump_origin,
                        system,
                        origin_character_id,
                        use_ansiblex,
                    )
                    if plan is None:
                        continue
                    individual[str(entry.get("id", ""))] = {
                        "jump_origin": jump_origin,
                        "cyno_origin": jump_origin,
                        "cyno_character_id": cyno_character_id,
                        "gate_route": list(plan.systems),
                        "gate_steps": [step.to_dict() for step in plan.steps],
                        "cyno_route": list(plan.systems),
                        "cyno_steps": [step.to_dict() for step in plan.steps],
                        "cyno_segments": [],
                        "distance_jumps": plan.total_steps,
                        "cyno_gate_count": plan.gate_count,
                        "cyno_ansiblex_count": plan.ansiblex_count,
                        "cyno_bridge_count": 0,
                        "cyno_route_available": True,
                        "cyno_unavailable_segments": [],
                        "distance_light_years": None,
                        "jump_route": list(plan.systems),
                        "black_ops_route": list(plan.systems),
                        "jump_legs": [],
                        "steps": [step.to_dict() for step in plan.steps],
                        "black_ops_steps": [step.to_dict() for step in plan.steps],
                        "maximum_range_ly": None,
                        "jdc_level": 0,
                        "jump_profile": "gates",
                        "fuel_total_units": None,
                        "fuel_cost_isk": None,
                    }
                return {
                    "source": "recommended_escalation_plan",
                    "jump_origin": jump_origin,
                    "cyno_origin": jump_origin,
                    "cyno_character_id": cyno_character_id,
                    "targets": list(route.targets),
                    "entry_ids_by_system": entry_ids_by_system,
                    "route_systems": list(route.systems),
                    "black_ops_route": list(route.systems),
                    "cyno_route": list(route.systems),
                    "cyno_steps": [step.to_dict() for step in route.steps],
                    "cyno_segments": [],
                    "route_legs": [],
                    "steps": [step.to_dict() for step in route.steps],
                    "black_ops_steps": [step.to_dict() for step in route.steps],
                    "target_route_indexes": list(route.target_route_indexes),
                    "jump_count": 0,
                    "normal_gate_count": route.gate_count,
                    "ansiblex_count": route.ansiblex_count,
                    "total_light_years": 0.0,
                    "maximum_range_ly": None,
                    "jdc_level": 0,
                    "jump_profile": "gates",
                    "fuel_event_id": fuel_event_id,
                    "fuel_total_units": None,
                    "fuel_cost_isk": None,
                    "individual": individual,
                }

            pharolux_cache_refresh: dict[str, object] = {}
            active_pharolux_beacons = list(escalation_pharolux_beacons)
            if (
                escalation_pharolux_fetch_record is not None
                and not active_pharolux_beacons
            ):
                pharolux_cache_refresh = self._fetch_accessible_pharolux_rows(
                    escalation_pharolux_fetch_record,
                    escalation_pharolux_search_terms,
                )
                fetched_rows = pharolux_cache_refresh.get("rows", [])
                if isinstance(fetched_rows, list):
                    active_pharolux_beacons = [
                        dict(row) for row in fetched_rows if isinstance(row, dict)
                    ]

            route = plan_hybrid_multi_stop_route(
                self.universe.system_details,
                self.universe.stargates,
                links,
                jump_origin,
                destinations,
                profile_key,
                jdc_level,
                maximum_gates,
                origin_character_id,
                use_ansiblex,
                allow_regional_gates=use_regional_gates,
                final_destination=final_destination,
                preserve_order=prioritize_expiring,
                allow_highsec_gate_targets=allow_highsec_gate_targets,
            )
            if route is None:
                return {
                    "route_systems": [],
                    "jump_origin": jump_origin,
                    "_pharolux_cache_refresh": pharolux_cache_refresh,
                }
            fuel_values = self._hybrid_route_fuel_payload(
                profile_key,
                route.jump_leg_distances_ly,
                ship_name,
                jfc_level,
                passenger_count,
                isotope_price,
                consumption_override,
            )
            overall_cyno_support = plan_cyno_support_route(
                self.universe.stargates,
                links,
                cyno_origin,
                route.steps,
                cyno_character_id,
                True,
                system_details=self.universe.system_details,
                pharolux_beacons=active_pharolux_beacons,
                maximum_range_ly=route.maximum_range_ly,
                use_pharolux=escalation_use_pharolux,
                allow_pharolux_bridge=escalation_allow_pharolux_bridge,
                nearby_step_limit=escalation_pharolux_limit,
            )
            individual: dict[str, dict[str, object]] = {}
            for entry in active_entries:
                system = str(entry.get("system", "")).upper()
                plan = plan_hybrid_jump_route(
                    self.universe.system_details,
                    self.universe.stargates,
                    links,
                    jump_origin,
                    system,
                    profile_key,
                    jdc_level,
                    maximum_gates,
                    origin_character_id,
                    use_ansiblex,
                    allow_regional_gates=use_regional_gates,
                    allow_highsec_gate_tail=(
                        allow_highsec_gate_targets
                        and is_highsec_system(self.universe.system_details, system)
                    ),
                )
                if plan is None:
                    continue
                individual_fuel = self._hybrid_route_fuel_payload(
                    profile_key,
                    plan.jump_leg_distances_ly,
                    ship_name,
                    jfc_level,
                    passenger_count,
                    isotope_price,
                    consumption_override,
                )
                cyno_support = plan_cyno_support_route(
                    self.universe.stargates,
                    links,
                    cyno_origin,
                    plan.steps,
                    cyno_character_id,
                    True,
                    system_details=self.universe.system_details,
                    pharolux_beacons=active_pharolux_beacons,
                    maximum_range_ly=plan.maximum_range_ly,
                    use_pharolux=escalation_use_pharolux,
                    allow_pharolux_bridge=escalation_allow_pharolux_bridge,
                    nearby_step_limit=escalation_pharolux_limit,
                )
                individual[str(entry.get("id", ""))] = {
                    "jump_origin": jump_origin,
                    "cyno_origin": cyno_origin,
                    "cyno_character_id": cyno_character_id,
                    "gate_route": list(cyno_support.systems),
                    "gate_steps": [step.to_dict() for step in cyno_support.steps],
                    "cyno_route": list(cyno_support.systems),
                    "cyno_steps": [step.to_dict() for step in cyno_support.steps],
                    "cyno_segments": [segment.to_dict() for segment in cyno_support.segments],
                    "distance_jumps": cyno_support.total_steps,
                    "cyno_gate_count": cyno_support.gate_count,
                    "cyno_ansiblex_count": cyno_support.ansiblex_count,
                    "cyno_bridge_count": cyno_support.bridge_count,
                    "cyno_route_available": cyno_support.available,
                    "cyno_unavailable_segments": [segment.to_dict() for segment in cyno_support.unavailable_segments],
                    "distance_light_years": distance_ly(
                        self.universe.system_details, jump_origin, system
                    ),
                    "jump_route": list(plan.systems),
                    "black_ops_route": list(plan.systems),
                    "jump_legs": list(plan.jump_leg_distances_ly),
                    "steps": [step.to_dict() for step in plan.steps],
                    "black_ops_steps": [step.to_dict() for step in plan.steps],
                    "maximum_range_ly": plan.maximum_range_ly,
                    "jdc_level": jdc_level,
                    "jump_profile": profile_key,
                    **individual_fuel,
                }
            return {
                "source": "recommended_escalation_plan",
                "jump_origin": jump_origin,
                "cyno_origin": cyno_origin,
                "cyno_character_id": cyno_character_id,
                "targets": list(route.targets),
                "entry_ids_by_system": entry_ids_by_system,
                "route_systems": list(route.systems),
                "black_ops_route": list(route.systems),
                "route_legs": list(route.jump_leg_distances_ly),
                "steps": [step.to_dict() for step in route.steps],
                "black_ops_steps": [step.to_dict() for step in route.steps],
                "cyno_route": list(overall_cyno_support.systems),
                "cyno_steps": [step.to_dict() for step in overall_cyno_support.steps],
                "cyno_segments": [segment.to_dict() for segment in overall_cyno_support.segments],
                "cyno_gate_count": overall_cyno_support.gate_count,
                "cyno_ansiblex_count": overall_cyno_support.ansiblex_count,
                "cyno_bridge_count": overall_cyno_support.bridge_count,
                "cyno_route_available": overall_cyno_support.available,
                "cyno_unavailable_segments": [segment.to_dict() for segment in overall_cyno_support.unavailable_segments],
                "target_route_indexes": list(route.target_route_indexes),
                "jump_count": route.jump_count,
                "normal_gate_count": route.gate_count,
                "ansiblex_count": route.ansiblex_count,
                "total_light_years": route.total_jump_distance_ly,
                "maximum_range_ly": route.maximum_range_ly,
                "jdc_level": jdc_level,
                "jump_profile": profile_key,
                "fuel_event_id": fuel_event_id,
                "individual": individual,
                "_pharolux_cache_refresh": pharolux_cache_refresh,
                **fuel_values,
            }

        # Manual recalculation owns the plan layer immediately, but an automatic
        # refresh caused by a real Teamwork membership change keeps the old plan
        # visible until the replacement succeeds.  This prevents a transient or
        # permanent wipe while ESI/Teamwork updates are being processed.
        if not preserve_existing:
            self.recommended_route_result = None
            self.config.set("map_escalation_plan", {})
            self.navigation_multi_summary_label.clear()
            self.navigation_multi_route_text.clear()
            self.navigation_multi_cyno_route_text.clear()
            if isinstance(self.current_fuel_result, dict) and str(self.current_fuel_result.get("source", "")) == "recommended_escalation_plan":
                self.current_fuel_result = None
                self.fuel_queue_current_button.setEnabled(False)
                self.fuel_result_label.setText(self.tr("fuel_not_calculated"))
            if hasattr(self, "map_tool"):
                self.map_tool.clear_route_visuals()
        self.run_navigation_task(task, self.on_recommended_route_calculated)

    def on_recommended_route_calculated(self, result: object) -> None:
        payload = (
            self._consume_embedded_pharolux_cache(result)
            if isinstance(result, dict)
            else {}
        )
        if payload:
            payload = self._normalize_planner_route_payload(
                payload, context="recommended calculated"
            )
        route_systems = payload.get("route_systems", [])
        if not isinstance(route_systems, list) or not route_systems:
            self.recommended_route_result = None
            self.config.set("map_escalation_plan", {})
            self.current_fuel_result = None
            self.navigation_multi_summary_label.setText(
                self.tr("navigation_recommended_unavailable")
            )
            self.navigation_multi_route_text.clear()
            self.navigation_multi_cyno_route_text.clear()
            self.navigation_send_route_button.setEnabled(False)
            self.navigation_send_cyno_plan_button.setEnabled(False)
            if hasattr(self, "map_tool"):
                QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
            return
        individual = payload.get("individual", {})
        entries = self._my_escalations()
        if isinstance(individual, dict):
            for entry in entries:
                values = individual.get(str(entry.get("id", "")))
                if not isinstance(values, dict):
                    continue
                entry.update(values)
                entry["navigation_calculated_at"] = datetime.now().isoformat(
                    timespec="seconds"
                )
        self.config.set("my_escalations", entries)
        self.recommended_route_result = dict(payload)
        if self._route_persist_on_close:
            self.config.set("map_escalation_plan", dict(payload))
        else:
            self.config.set("map_escalation_plan", {})
        self._maybe_warn_hybrid_route_result(payload)
        QTimer.singleShot(0, lambda values=dict(payload): self._refresh_pharolux_for_route(values))
        self.populate_my_escalations()
        self.display_recommended_route(payload)
        self._maybe_show_route_mode_tip()
        self.navigation_status_label.setText(
            self.tr("navigation_route_optimized")
            if bool(payload.get("cyno_route_available", True))
            else self.tr("navigation_calculated_cyno_unavailable")
        )
        self._update_navigation_send_button_state()
        self.refresh_map_route_context()
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

    def display_recommended_route(self, result: dict[str, object]) -> None:
        result = self._current_recommended_route_payload(result)
        systems_for_fuel = result.get("route_systems", [])
        route_names = [str(item).upper() for item in systems_for_fuel] if isinstance(systems_for_fuel, list) else []
        if str(result.get("jump_profile", "")) == "gates":
            self.current_fuel_result = None
            self.fuel_queue_current_button.setEnabled(False)
            self.fuel_result_label.setText(self.tr("fuel_not_calculated"))
            self.refresh_pending_fuel_panel()
            self.navigation_multi_summary_label.setText(
                self.tr(
                    "navigation_recommended_summary_gates",
                    stops=len(result.get("targets", [])),
                    gates=int(result.get("normal_gate_count", 0) or 0),
                    ansiblex=int(result.get("ansiblex_count", 0) or 0),
                    steps=len(result.get("steps", [])),
                )
            )
            self.navigation_multi_route_text.setHtml(
                self._format_hybrid_steps_html(
                    {
                        "steps": result.get("steps", []),
                        "jump_route": result.get("route_systems", []),
                    },
                    result.get("targets", []),
                    current_start_target=str(
                        result.get("current_start_target", "") or ""
                    ).strip().upper(),
                )
            )
            self.navigation_multi_cyno_route_text.clear()
            self._update_navigation_send_button_state()
            return
        self.current_fuel_result = {
            "entry_id": "",
            "fuel_event_id": str(result.get("fuel_event_id", "") or f"optimized:{uuid.uuid4().hex}"),
            "target": route_names[-1] if route_names else "",
            "jump_origin": str(result.get("jump_origin", "")),
            "jump_route": route_names,
            "jump_legs": list(result.get("route_legs", [])) if isinstance(result.get("route_legs"), list) else [],
            "steps": list(result.get("steps", [])) if isinstance(result.get("steps"), list) else [],
            "jump_profile": str(result.get("jump_profile", "black_ops") or "black_ops"),
            "fuel_route_light_years": float(result.get("total_light_years", 0.0) or 0.0),
            "fuel_jump_units": int(result.get("fuel_jump_units", 0) or 0),
            "fuel_conduit_units": int(result.get("fuel_conduit_units", 0) or 0),
            "fuel_total_units": int(result.get("fuel_total_units", 0) or 0),
            "fuel_cost_isk": result.get("fuel_cost_isk"),
            "fuel_isotope_name": str(result.get("fuel_isotope_name", "")),
            "fuel_ship": str(result.get("fuel_ship", "Redeemer") or "Redeemer"),
            "fuel_jfc_level": int(result.get("fuel_jfc_level", 0) or 0),
            "fuel_jump_freighters_level": int(result.get("fuel_jump_freighters_level", 0) or 0),
            "fuel_passengers": int(result.get("fuel_passengers", 0) or 0),
            "fuel_price_per_unit": result.get("fuel_price_per_unit"),
        }
        self.refresh_pending_fuel_panel()
        self.navigation_multi_summary_label.setText(
            self.tr(
                "navigation_recommended_summary_hybrid",
                stops=len(result.get("targets", [])),
                jumps=int(result.get("jump_count", 0) or 0),
                gates=int(result.get("normal_gate_count", 0) or 0),
                ansiblex=int(result.get("ansiblex_count", 0) or 0),
                light_years=f"{float(result.get('total_light_years', 0) or 0):.2f}",
                fuel=self._format_integer(int(result.get("fuel_total_units", 0) or 0)),
                isotope=str(result.get("fuel_isotope_name", "")) or "—",
                cost=self._format_isk(
                    float(result["fuel_cost_isk"])
                    if result.get("fuel_cost_isk") is not None else None
                ),
            )
        )
        targets = result.get("targets", []) if isinstance(result.get("targets", []), list) else []
        self.navigation_multi_route_text.setHtml(
            self._format_hybrid_steps_html(
                {
                    "steps": result.get("steps", []),
                    "jump_route": result.get("route_systems", []),
                },
                targets,
                current_start_target=str(
                    result.get("current_start_target", "") or ""
                ).strip().upper(),
            )
        )
        self.navigation_multi_cyno_route_text.setHtml(
            self._format_cyno_route_html(result, targets)
        )
        self._update_navigation_send_button_state()

    def _send_waypoint_route(
        self,
        character: dict[str, object] | None,
        systems: object,
        role: str,
    ) -> None:
        names = (
            [str(value).strip().upper() for value in systems if str(value).strip()]
            if isinstance(systems, list)
            else []
        )
        if character is None or len(names) < 2:
            self.navigation_status_label.setText(self.tr("esi_configuration_required"))
            return
        destination_names = names[1:]
        destination_ids = [self.universe.system_id(name) for name in destination_names]
        if any(value is None for value in destination_ids):
            self.navigation_status_label.setText(self.tr("navigation_map_required_auto"))
            return
        clear_route = self.navigation_clear_route_checkbox.isChecked()
        self.navigation_status_label.setText(self.tr("navigation_sending_waypoints"))
        record = dict(character)

        def task() -> object:
            self.esi_client.set_destinations(
                record,
                DEFAULT_ESI_CLIENT_ID,
                [int(value) for value in destination_ids if value is not None],
                clear_other_waypoints=clear_route,
            )
            return {
                "character": f"{record.get('name', '')} ({role})",
                "count": len(destination_names),
                "final": destination_names[-1],
                "records": [record],
            }

        self.run_navigation_task(task, self.on_quick_routes_sent)

    def _send_waypoint_routes(
        self,
        requests: list[tuple[dict[str, object] | None, object, str]],
    ) -> None:
        prepared: list[tuple[dict[str, object], list[int], list[str], str]] = []
        for character, systems, role in requests:
            names = (
                [str(value).strip().upper() for value in systems if str(value).strip()]
                if isinstance(systems, list)
                else []
            )
            if character is None or len(names) < 2:
                self.navigation_status_label.setText(self.tr("esi_configuration_required"))
                return
            destinations = names[1:]
            destination_ids = [self.universe.system_id(name) for name in destinations]
            if any(value is None for value in destination_ids):
                self.navigation_status_label.setText(self.tr("navigation_map_required_auto"))
                return
            prepared.append((
                dict(character),
                [int(value) for value in destination_ids if value is not None],
                destinations,
                role,
            ))
        if not prepared:
            self.navigation_status_label.setText(self.tr("navigation_not_calculated"))
            return
        clear_route = self.navigation_clear_route_checkbox.isChecked()
        self.navigation_status_label.setText(self.tr("navigation_sending_waypoints"))

        def task() -> object:
            records: list[dict[str, object]] = []
            labels: list[str] = []
            total = 0
            final = ""
            for record, destination_ids, destinations, role in prepared:
                self.esi_client.set_destinations(
                    record,
                    DEFAULT_ESI_CLIENT_ID,
                    destination_ids,
                    clear_other_waypoints=clear_route,
                )
                records.append(record)
                labels.append(f"{record.get('name', '')} ({role})")
                total += len(destinations)
                final = destinations[-1]
            return {
                "character": " + ".join(labels),
                "count": total,
                "final": final,
                "records": records,
            }

        self.run_navigation_task(task, self.on_quick_routes_sent)

    def send_combined_recommended_routes(self) -> None:
        result = self._current_recommended_route_payload(
            self.recommended_route_result or {}, for_delivery=True
        )
        profile = str(result.get("jump_profile", self._escalation_profile_key()) or "gates")
        if profile != "gates" and not bool(result.get("cyno_route_available", True)):
            self.navigation_status_label.setText(self.tr("navigation_cyno_route_invalid_send"))
            return
        ship_name = str(self.escalation_ship_combo.currentData() or JUMP_PROFILES.get(profile, JUMP_PROFILES["black_ops"]).label)
        primary = result.get("black_ops_route", result.get("route_systems", []))
        if profile == "gates":
            primary = result.get("route_systems", result.get("black_ops_route", []))
        requests: list[tuple[dict[str, object] | None, object, str]] = [
            (self._escalation_black_ops_character(), primary, ship_name if profile != "gates" else self.tr("navigation_route_role")),
        ]
        if profile != "gates":
            requests.append((
                self._escalation_cyno_character(),
                self._game_cyno_waypoint_systems(result, primary),
                self.tr("navigation_cyno_role"),
            ))
        sequential_target = str(result.get("sequential_target", "") or "")
        if sequential_target:
            self.config.set("sequential_route_last_target", sequential_target)
        self._send_waypoint_routes(requests)

    def send_recommended_black_ops_waypoints(self) -> None:
        result = self._current_recommended_route_payload(
            self.recommended_route_result or {}, for_delivery=True
        )
        systems = result.get("black_ops_route", result.get("route_systems", []))
        self._send_waypoint_route(
            self._escalation_black_ops_character(), systems, "Black Ops"
        )

    def send_recommended_cyno_waypoints(self) -> None:
        result = self._current_recommended_route_payload(
            self.recommended_route_result or {}, for_delivery=True
        )
        self._send_waypoint_route(
            self._escalation_cyno_character(),
            self._game_cyno_waypoint_systems(result),
            "cyno",
        )

    def send_recommended_waypoints(self) -> None:
        """Compatibility alias retained for older UI/tests."""
        self.send_recommended_black_ops_waypoints()

    def on_navigation_calculated(self, result: object) -> None:
        if not isinstance(result, dict):
            return
        result = self._consume_embedded_pharolux_cache(result)
        result = self._normalize_planner_route_payload(result, context="A-B calculated")
        self.current_jump_route_result = dict(result)
        self._maybe_warn_hybrid_route_result(result)
        QTimer.singleShot(0, lambda values=dict(result): self._refresh_pharolux_for_route(values))
        self._explicit_map_route_source = (
            "temporary"
            if str(result.get("entry_id", "")).startswith(("temporary:", "favorite:"))
            else "planner"
        )
        gate_route_value = result.get("gate_route", [])
        destination_character = self._route_cyno_character()
        if destination_character is not None and isinstance(gate_route_value, list) and len(gate_route_value) > 1:
            name = str(destination_character.get("name", "") or "")
            raw_gate_steps = result.get("gate_steps", [])
            gate_steps = (
                [dict(step) for step in raw_gate_steps if isinstance(step, dict)]
                if isinstance(raw_gate_steps, list) else []
            )
            if not gate_steps:
                gate_steps = [
                    {"from": gate_route_value[index], "to": gate_route_value[index + 1], "kind": "gate"}
                    for index in range(len(gate_route_value) - 1)
                ]
            self.character_gate_routes[name] = {
                "systems": list(gate_route_value),
                "steps": gate_steps,
                "gate_count": int(result.get("cyno_gate_count", 0) or 0),
                "ansiblex_count": int(result.get("cyno_ansiblex_count", 0) or 0),
            }
            self._save_character_gate_routes()
        if str(result.get("entry_id", "")).startswith(("temporary:", "favorite:")):
            self.temporary_route_result = dict(result)
            if self._route_persist_on_close:
                self.config.set("map_current_route", dict(result))
            self.display_navigation_result(result)
            self.navigation_status_label.setText(
                self.tr("navigation_calculated")
                if bool(result.get("cyno_route_available", True))
                else self.tr("navigation_calculated_cyno_unavailable")
            )
            return
        entries = self._my_escalations()
        for entry in entries:
            if str(entry.get("id", "")) != str(result.get("entry_id", "")):
                continue
            for key in (
                "jump_origin", "cyno_origin", "gate_route", "gate_steps", "distance_jumps",
                "cyno_route", "cyno_steps", "cyno_segments",
                "cyno_gate_count", "cyno_ansiblex_count", "cyno_bridge_count",
                "cyno_route_available", "cyno_unavailable_segments",
                "distance_light_years", "jump_route", "black_ops_route",
                "jump_legs", "steps", "black_ops_steps",
                "jump_count", "normal_gate_count", "ansiblex_count",
                "maximum_range_ly", "jdc_level", "jump_profile",
                "fuel_ship", "fuel_isotope_type_id", "fuel_isotope_name",
                "fuel_jfc_level", "fuel_jump_freighters_level", "fuel_passengers", "fuel_route_light_years",
                "fuel_jump_units", "fuel_conduit_units", "fuel_total_units",
                "fuel_price_per_unit", "fuel_cost_isk",
            ):
                entry[key] = result.get(key)
            entry["navigation_calculated_at"] = datetime.now().isoformat(timespec="seconds")
            break
        self.config.set("my_escalations", entries)
        self.populate_my_escalations()
        self.update_history_fuel(str(result.get("entry_id", "")), result)
        # A newly calculated planner route replaces an older quick/temporary
        # result and remains the displayed route until another explicit action.
        self.temporary_route_result = None
        self.display_navigation_result(result)
        self._maybe_show_route_mode_tip()
        self.navigation_status_label.setText(self.tr("navigation_calculated"))

    def _format_hybrid_steps_plain(
        self,
        result: dict[str, object],
        open_cyno_targets: Iterable[str] = (),
    ) -> str:
        open_cyno = {
            str(value).strip().upper()
            for value in open_cyno_targets
            if str(value).strip()
        }
        raw_steps = result.get("steps", [])
        if not isinstance(raw_steps, list) or not raw_steps:
            systems = result.get("jump_route", [])
            return " → ".join(str(value) for value in systems) if isinstance(systems, list) else self.tr("navigation_unavailable")
        parts: list[str] = []
        first = str(raw_steps[0].get("from", "")) if isinstance(raw_steps[0], dict) else ""
        if first:
            parts.append(first)
        labels = {
            "jump": self.tr("route_step_jump"),
            "gate": self.tr("route_step_gate"),
            "ansiblex": self.tr("route_step_ansiblex"),
            "bridge": self.tr("route_step_bridge"),
            "wormhole": self.tr("route_step_wormhole"),
        }
        for raw in raw_steps:
            if not isinstance(raw, dict):
                continue
            kind = str(raw.get("kind", "jump") or "jump")
            target = str(raw.get("to", "") or "")
            distance = float(raw.get("distance_ly", 0.0) or 0.0)
            suffix = f" {distance:.3f} LY" if kind == "jump" and distance else ""
            parts.append(f"→ [{labels.get(kind, kind)}{suffix}] {target}")
            if target.strip().upper() in open_cyno:
                parts.append(f"\n{self.tr('route_open_cyno', system=target.strip().upper())}\n")
        return " ".join(parts).replace(" \n", "\n").replace("\n ", "\n")

    def _format_hybrid_steps_html(
        self,
        result: dict[str, object],
        highlight_targets: Iterable[str] = (),
        open_cyno_targets: Iterable[str] = (),
        current_start_target: str = "",
    ) -> str:
        targets = {str(value).strip().upper() for value in highlight_targets if str(value).strip()}
        current_stop = str(current_start_target or "").strip().upper()
        if current_stop:
            targets.add(current_stop)
        open_cyno = {
            str(value).strip().upper()
            for value in open_cyno_targets
            if str(value).strip()
        }
        raw_steps = result.get("steps", [])
        steps = [dict(step) for step in raw_steps if isinstance(step, dict)] if isinstance(raw_steps, list) else []
        if not steps:
            systems = result.get("jump_route", result.get("systems", []))
            values = [str(value).strip().upper() for value in systems if str(value).strip()] if isinstance(systems, list) else []
            steps = [
                {"from": start, "to": end, "kind": "gate"}
                for start, end in zip(values, values[1:])
            ]
        if not steps:
            return html.escape(self.tr("navigation_unavailable"))

        colors = {
            "jump": ("#62c7ff", self.tr("route_step_jump")),
            "gate": ("#dbe8df", self.tr("route_step_gate")),
            "ansiblex": ("#65e89d", self.tr("route_step_ansiblex")),
            "bridge": ("#ffad52", self.tr("route_step_bridge")),
            "wormhole": ("#f4d35e", self.tr("route_step_wormhole")),
        }

        def system_markup(system: str) -> str:
            escaped = html.escape(system)
            if system in targets:
                return (
                    '<span style="color:#e4bc55;font-weight:800;">'
                    f'★★ {escaped} ★★</span>'
                )
            return f'<span style="color:#edf5f0;font-weight:700;">{escaped}</span>'

        rows: list[str] = []
        if current_stop and current_stop in targets:
            current_text = html.escape(
                self.tr("route_current_escalation_stop", system=current_stop)
            )
            rows.append(
                '<div style="margin:3px 0 7px 0;padding:5px 7px;'
                'background:#2a210d;border-left:3px solid #e4bc55;'
                'color:#e4bc55;font-weight:900;">'
                f'{current_text}</div>'
            )
        for index, step in enumerate(steps, start=1):
            start = str(step.get("from", "") or "").strip().upper()
            target = str(step.get("to", "") or "").strip().upper()
            kind = str(step.get("kind", "gate") or "gate").casefold()
            color, label = colors.get(kind, ("#dbe8df", kind.upper()))
            distance = float(step.get("distance_ly", 0.0) or 0.0)
            distance_text = f" · {distance:.3f} LY" if kind == "jump" and distance else ""
            badge_weight = "900" if kind == "bridge" else "700"
            rows.append(
                '<div style="margin:3px 0;padding:5px 7px;background:#101a14;border-left:3px solid '
                f'{color};">'
                f'<span style="color:#71857a;">{index:02d}</span>&nbsp;&nbsp;'
                f'{system_markup(start)}&nbsp;&nbsp;→&nbsp;&nbsp;'
                f'<span style="color:{color};font-weight:{badge_weight};">'
                f'[{html.escape(str(label).upper())}{distance_text}]</span>&nbsp;&nbsp;'
                f'{system_markup(target)}</div>'
            )
            if target in open_cyno:
                open_text = html.escape(self.tr("route_open_cyno", system=target))
                rows.append(
                    '<div style="margin:0 0 6px 34px;padding:3px 8px;'
                    'color:#ff4f5f;font-weight:900;border-left:3px solid #ff4f5f;'
                    'background:#241317;">'
                    f'{open_text}</div>'
                )
        return "".join(rows)

    def _format_cyno_route_html(
        self, result: dict[str, object], highlight_targets: Iterable[str] = ()
    ) -> str:
        open_cyno_targets = audit_route_payload(result).cyno_light_waypoints
        target_values = [
            str(value).strip().upper()
            for value in highlight_targets
            if str(value).strip()
        ]
        cyno_origin = str(result.get("cyno_origin", "") or "").strip().upper()
        current_start_target = str(
            result.get("current_start_target", "") or ""
        ).strip().upper()
        route_html = self._format_hybrid_steps_html(
            {
                "steps": result.get("cyno_steps", result.get("gate_steps", [])),
                "jump_route": result.get("cyno_route", result.get("gate_route", [])),
            },
            target_values,
            open_cyno_targets,
            current_start_target=(
                current_start_target
                if current_start_target and current_start_target == cyno_origin
                else (cyno_origin if target_values and target_values[0] == cyno_origin else "")
            ),
        )
        if not bool(result.get("cyno_route_available", True)):
            warning = html.escape(self.tr("navigation_cyno_route_unavailable"))
            route_html += (
                '<div style="margin-top:8px;color:#ff7d88;font-weight:700;">'
                f'{warning}</div>'
            )
        return route_html

    def display_navigation_result(self, result: dict[str, object]) -> None:
        if str(result.get("jump_profile", "")) == "gates":
            self.navigation_result_label.setText(
                self.tr(
                    "navigation_result_gates",
                    origin=str(result.get("jump_origin", "")),
                    destination=str(result.get("target", "")),
                    gates=int(result.get("normal_gate_count", 0) or 0),
                    ansiblex=int(result.get("ansiblex_count", 0) or 0),
                    steps=int(result.get("distance_jumps", 0) or 0),
                )
            )
            highlight = [str(result.get("target", "") or "")] if result.get("entry_id") else []
            self.navigation_route_text.setHtml(
                self._format_hybrid_steps_html(result, highlight)
            )
            self.navigation_cyno_route_text.clear()
            self.display_fuel_result(result)
            self._show_temporary_fuel_result(None)
            self.refresh_map_route_context()
            if hasattr(self, "map_tool"):
                QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
            self._update_navigation_send_button_state()
            return
        jumps = result.get("distance_jumps")
        direct = result.get("distance_light_years")
        jump_text = self._format_hybrid_steps_plain(result)
        self.navigation_result_label.setText(
            self.tr(
                "navigation_result_hybrid",
                cyno_origin=str(result.get("cyno_origin", "")),
                cyno_steps=str(jumps) if jumps is not None else "—",
                cyno_gates=int(result.get("cyno_gate_count", 0) or 0),
                cyno_ansiblex=int(result.get("cyno_ansiblex_count", 0) or 0),
                cyno_bridges=int(result.get("cyno_bridge_count", 0) or 0),
                jump_origin=str(result.get("jump_origin", "")),
                light_years=f"{float(direct):.3f}" if direct is not None else "—",
                jdc=int(result.get("jdc_level", 5) or 5),
                maximum=(
                    f"{float(result.get('maximum_range_ly')):.2f}"
                    if result.get("maximum_range_ly") is not None else "—"
                ),
                jumps=int(result.get("jump_count", 0) or 0),
                normal_gates=int(result.get("normal_gate_count", 0) or 0),
                ansiblex=int(result.get("ansiblex_count", 0) or 0),
            )
        )
        highlight = [str(result.get("target", "") or "")] if result.get("entry_id") else []
        self.navigation_route_text.setHtml(
            self._format_hybrid_steps_html(result, highlight)
        )
        self.navigation_cyno_route_text.setHtml(
            self._format_cyno_route_html(result, highlight)
        )
        self.display_fuel_result(result)
        if str(result.get("source", "")) == "temporary_route":
            self._show_temporary_fuel_result(result)
        else:
            self._show_temporary_fuel_result(None)
        self.refresh_map_route_context()
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
        self._update_navigation_send_button_state()

    def _show_temporary_fuel_result(
        self,
        result: dict[str, object] | None,
    ) -> None:
        if not hasattr(self, "navigation_temporary_fuel_label"):
            return
        available = isinstance(result, dict) and result.get("fuel_total_units") is not None
        self.navigation_temporary_fuel_label.setVisible(available)
        self.navigation_temporary_add_fuel_button.setVisible(available)
        self.navigation_temporary_add_fuel_button.setEnabled(available)
        if not available or result is None:
            self.navigation_temporary_fuel_label.clear()
            return
        self.navigation_temporary_fuel_label.setText(
            self.tr(
                "temporary_fuel_result",
                origin=str(result.get("jump_origin", "")),
                destination=str(result.get("target", "")),
                isotope=str(result.get("fuel_isotope_name", "")),
                units=self._format_integer(int(result.get("fuel_total_units", 0) or 0)),
                cost=self._format_isk(
                    float(result["fuel_cost_isk"])
                    if result.get("fuel_cost_isk") is not None else None
                ),
            )
        )

    def _format_integer(self, value: int) -> str:
        text = f"{int(value):,}"
        return text.replace(",", ".") if self.language == "pt-BR" else text

    def _format_isk(self, value: float | None) -> str:
        if value is None:
            return self.tr("fuel_price_unavailable")
        return f"{self._format_integer(round(float(value)))} ISK"

    def display_fuel_result(self, result: dict[str, object]) -> None:
        if result.get("fuel_total_units") is None:
            self.current_fuel_result = None
            self.fuel_queue_current_button.setEnabled(False)
            self.fuel_result_label.setText(self.tr("fuel_not_calculated"))
            self.refresh_pending_fuel_panel()
            return
        self.current_fuel_result = dict(result)
        self.fuel_queue_current_button.setEnabled(
            str(result.get("source", "")) != "temporary_route"
        )
        self.fuel_result_label.setText(
            self.tr(
                "fuel_result",
                ship=str(result.get("fuel_ship", "")),
                isotope=str(result.get("fuel_isotope_name", "")),
                jump_units=self._format_integer(
                    int(result.get("fuel_jump_units", 0) or 0)
                ),
                conduit_units=self._format_integer(
                    int(result.get("fuel_conduit_units", 0) or 0)
                ),
                total_units=self._format_integer(
                    int(result.get("fuel_total_units", 0) or 0)
                ),
                cost=self._format_isk(
                    float(result["fuel_cost_isk"])
                    if result.get("fuel_cost_isk") is not None else None
                ),
                passengers=int(result.get("fuel_passengers", 0) or 0),
            )
        )

    def show_cached_navigation(self, *_args: object) -> None:
        """Refresh only the independent A -> B display without layout flicker.

        The hidden legacy escalation selector is intentionally ignored here so
        selecting, completing or removing an escalation can never overwrite a
        quick route or clear the optimized multi-escalation plan.
        """
        current = self._current_ab_route_result()
        result = current if current else None
        if result is None:
            self._show_temporary_fuel_result(None)
            self.navigation_result_label.setText(self.tr("navigation_not_calculated"))
            self.navigation_route_text.clear()
            self.navigation_cyno_route_text.clear()
            self._update_navigation_send_button_state()
            return
        # display_navigation_result() updates the existing fuel text in place.
        # Do not hide the label first, otherwise the layout collapses for one
        # event-loop turn and visibly "jumps" on each background ESI refresh.
        self.display_navigation_result(result)

    def _current_ab_route_result(self) -> dict[str, object]:
        result = (
            dict(self.temporary_route_result)
            if isinstance(self.temporary_route_result, dict)
            else {}
        )
        return (
            self._normalize_planner_route_payload(result, context="A-B delivery")
            if result else {}
        )

    def send_combined_ab_routes(self) -> None:
        result = self._current_ab_route_result()
        profile = str(result.get("jump_profile", self._navigation_profile_key()) or "gates")
        if profile != "gates" and not bool(result.get("cyno_route_available", True)):
            self.navigation_status_label.setText(self.tr("navigation_cyno_route_invalid_send"))
            return
        ship_name = str(self.fuel_ship_combo.currentData() or JUMP_PROFILES.get(profile, JUMP_PROFILES["black_ops"]).label)
        systems = result.get("black_ops_route", result.get("jump_route", []))
        if profile == "gates":
            systems = result.get("jump_route", result.get("gate_route", []))
        requests: list[tuple[dict[str, object] | None, object, str]] = []
        primary_character = self._route_black_ops_character()
        if primary_character is not None:
            requests.append((
                primary_character,
                systems,
                ship_name if profile != "gates" else self.tr("navigation_route_role"),
            ))
        if profile != "gates":
            requests.append((
                self._route_cyno_character(),
                self._game_cyno_waypoint_systems(result, systems),
                self.tr("navigation_cyno_role"),
            ))
        self._send_waypoint_routes(requests)

    def send_black_ops_route(self) -> None:
        result = self._current_ab_route_result()
        systems = result.get("black_ops_route", result.get("jump_route", []))
        if str(result.get("jump_profile", self._navigation_profile_key()) or "gates") == "gates":
            systems = result.get("jump_route", result.get("gate_route", []))
        self._send_waypoint_route(self._route_black_ops_character(), systems, "Black Ops")

    def send_cyno_route(self) -> None:
        result = self._current_ab_route_result()
        self._send_waypoint_route(
            self._route_cyno_character(),
            self._game_cyno_waypoint_systems(result),
            "cyno",
        )

    def send_set_destination(self) -> None:
        """Compatibility alias; destination now targets only the primary pilot."""
        self.send_black_ops_route()

    def on_quick_routes_sent(self, result: object) -> None:
        payload = result if isinstance(result, dict) else {}
        records = payload.get("records", [])
        if isinstance(records, list):
            stored = self._esi_characters()
            updates = {int(item.get("character_id", 0) or 0): dict(item) for item in records if isinstance(item, dict)}
            stored = [updates.get(int(item.get("character_id", 0) or 0), item) for item in stored]
            self._save_esi_characters(stored)
        self.navigation_status_label.setText(
            self.tr(
                "navigation_waypoints_sent",
                character=str(payload.get("character", "")),
                count=int(payload.get("count", 0) or 0),
                final=str(payload.get("final", "")),
            )
        )

    def on_default_purchase_price_changed(self) -> None:
        if self._loading_my_escalations:
            return
        value = self._parse_money_value(self.default_purchase_price_edit.text())
        if value is None:
            value = float(self.config.get("default_purchase_price_millions", 150.0) or 150.0)
            self.default_purchase_price_edit.setText(self._format_money_value(value))
            QMessageBox.warning(
                self,
                self.tr("invalid_money_title"),
                self.tr("invalid_money_body"),
            )
            return
        self.default_purchase_price_edit.setText(self._format_money_value(value))
        self.config.set("default_purchase_price_millions", value)

    def _resolve_manual_system_token(self, token: str) -> str:
        normalized = str(token or "").strip().upper()
        if len(normalized) < 3:
            return ""
        if normalized in self.universe.system_to_region:
            return normalized
        candidates = sorted(
            system for system in self.universe.system_to_region
            if system.startswith(normalized)
        )
        if len(candidates) == 1:
            return candidates[0]
        if len(candidates) > 1:
            selected, accepted = QInputDialog.getItem(
                self,
                self.tr("manual_system_choice_title"),
                self.tr("manual_system_choice_label", token=normalized),
                candidates,
                0,
                False,
            )
            return str(selected) if accepted else ""
        return ""

    def _manual_system_time_pairs(
        self, text: str, default_duration: str
    ) -> list[tuple[str, str]]:
        tokens = [value for value in re.split(r"[\s,;]+", text.strip()) if value]
        pairs: list[tuple[str, str]] = []
        index = 0
        while index < len(tokens):
            system = self._resolve_manual_system_token(tokens[index])
            if not system:
                index += 1
                continue
            duration = default_duration
            if index + 1 < len(tokens) and self._duration_hours(tokens[index + 1]) is not None:
                duration = tokens[index + 1]
                index += 1
            pairs.append((system, duration))
            index += 1
        return pairs

    def _refresh_locations_import_preview(self) -> None:
        if not hasattr(self, "locations_import_preview"):
            return
        rows = location_clipboard_preview_rows(self.locations_import_edit.toPlainText())
        self.locations_import_preview.setRowCount(0)
        for row_index, values in enumerate(rows):
            self.locations_import_preview.insertRow(row_index)
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setToolTip(str(value))
                if column in {2, 3}:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.locations_import_preview.setItem(row_index, column, item)
        self.locations_import_preview.resizeRowsToContents()

    def show_locations_import_dialog(self) -> None:
        self.locations_import_status.clear()
        if not self.locations_import_edit.toPlainText().strip():
            clipboard_text = QApplication.clipboard().text().strip()
            if clipboard_text and ("\t" in clipboard_text or "Coordinate" in clipboard_text):
                self.locations_import_edit.setPlainText(clipboard_text)
        self._refresh_locations_import_preview()
        self.locations_import_dialog.show()
        self.locations_import_dialog.raise_()
        self.locations_import_dialog.activateWindow()
        self.locations_import_preview.setFocus()

    def paste_locations_clipboard(self) -> None:
        self.locations_import_edit.setPlainText(QApplication.clipboard().text())
        self.locations_import_status.clear()
        self._refresh_locations_import_preview()
        self.locations_import_preview.setFocus()

    def import_locations_clipboard(self) -> None:
        text = self.locations_import_edit.toPlainText()
        parsed_rows, issues = parse_locations_clipboard(text)
        if not parsed_rows:
            self.locations_import_status.setText(
                self.tr("locations_import_none", skipped=len(issues))
            )
            return

        existing_keys: set[tuple[str, str, str, str]] = set()
        for entry in self._my_escalations():
            if str(entry.get("source", "") or "") != "manual":
                continue
            if str(entry.get("channel", "") or "") != self.tr("manual_locations_import_channel"):
                continue
            offer_message = str(entry.get("offer_message", "") or "")
            source_label = offer_message.split("|", 1)[0].strip()
            existing_keys.add((
                str(entry.get("system", "") or "").strip().upper(),
                str(entry.get("offer_timestamp", "") or "").strip(),
                str(entry.get("seller", "") or "").strip().casefold(),
                re.sub(r"\s+", " ", source_label).casefold(),
            ))
        value = self.manual_escalation_value_edit.text().strip() or "150mi"
        imported = 0
        duplicates = 0
        invalid_systems = 0
        for row in parsed_rows:
            known_region = str(self.universe.system_to_region.get(row.system, "") or "")
            if not known_region:
                invalid_systems += 1
                continue
            duplicate_key = location_row_identity(row)
            if duplicate_key in existing_keys:
                duplicates += 1
                continue
            region = row.region or known_region
            message_text = f"{row.label} | {row.system} | {region}"
            message = ChatMessage(
                timestamp=row.ping_timestamp,
                author=row.creator or self.tr("manual_entry_author"),
                text=message_text,
                raw=message_text,
            )
            result = MatchResult(
                matched=True,
                system=row.system,
                region=region,
                keyword=row.escalation_type,
                reason="manual_locations_clipboard",
                systems=(SystemMatch(row.system, region, True, row.remaining_time),),
                price=value,
                remaining_time=row.remaining_time,
                faction="",
            )
            self.add_history(
                self.tr("manual_locations_import_channel"),
                message,
                result,
                manual=True,
            )
            existing_keys.add(duplicate_key)
            imported += 1

        skipped = len(issues) + invalid_systems
        self.locations_import_status.setText(
            self.tr(
                "locations_import_result",
                imported=imported,
                skipped=skipped,
                duplicates=duplicates,
            )
        )
        if imported:
            self.locations_import_edit.clear()
            self.config.data["manual_escalation_value"] = value
            self.config.save()
            self.populate_my_escalations()

    def add_manual_escalations_from_text(self) -> None:
        locations = self.manual_escalation_locations_edit.text().strip()
        if not locations:
            return
        escalation_type = self.manual_escalation_type_combo.currentText().strip() or "10-10"
        value = self.manual_escalation_value_edit.text().strip() or "150mi"
        default_duration = self.manual_escalation_duration_edit.text().strip() or "19hrs"
        pairs = self._manual_system_time_pairs(locations, default_duration)
        if not pairs:
            QMessageBox.warning(
                self,
                self.tr("manual_add_error_title"),
                self.tr("manual_add_error_body"),
            )
            return
        now = datetime.now()
        for system, duration in pairs:
            region = str(self.universe.system_to_region.get(system, "") or "")
            text = " ".join(
                part for part in (escalation_type, system, value, duration) if part
            )
            result = MatchResult(
                matched=True,
                system=system,
                region=region,
                keyword=escalation_type,
                reason="manual",
                systems=(SystemMatch(system, region, True, duration),),
                price=value,
                remaining_time=duration,
                faction="",
            )
            message = ChatMessage(
                timestamp=now,
                author=self.tr("manual_entry_author"),
                text=text,
                raw=text,
            )
            self.add_history(
                self.tr("manual_entry_channel"),
                message,
                result,
                manual=True,
            )
        self.config.data.update({
            "manual_escalation_type": escalation_type,
            "manual_escalation_value": value,
            "manual_escalation_duration": default_duration,
        })
        self.config.save()
        self.manual_escalation_locations_edit.clear()
        self.manual_escalation_locations_edit.setFocus()
        self.show_toast(self.tr("manual_add_success", count=len(pairs)))

    def add_my_escalation(
        self,
        channel: str,
        message: ChatMessage,
        system_match: SystemMatch,
        offered_price: str,
        offered_time: str = "",
        history_button: QPushButton | None = None,
        manual: bool = False,
    ) -> str | None:
        suggested = self._price_to_millions(offered_price)
        paid = suggested if suggested is not None else self.default_purchase_price_millions()
        acquired_at = datetime.now()
        duration_hours = self._duration_hours(offered_time)
        expires_at = (
            self._offer_based_expiration(message.timestamp, acquired_at, duration_hours)
            if duration_hours is not None
            else None
        )
        entry_id = uuid.uuid4().hex
        entries = self._my_escalations()
        entries.append({
            "id": entry_id,
            "system": system_match.system,
            "region": system_match.region,
            "seller": message.author,
            "channel": channel,
            "offer_message": message.text,
            "offer_timestamp": message.timestamp.isoformat(),
            "purchased_at": acquired_at.isoformat(timespec="seconds"),
            "duration_hours": duration_hours,
            "expires_at": expires_at.isoformat(timespec="seconds") if expires_at else "",
            "timer_basis": "offer_timestamp" if expires_at else "",
            "remaining_seconds_at_acquisition": (
                max(0, int((expires_at - acquired_at).total_seconds()))
                if expires_at else None
            ),
            "price_paid_millions": float(paid),
            "loot_millions": 0.0,
            "status": "purchased",
            "source": "manual" if manual else "chat",
            "distance_jumps": None,
            "distance_light_years": None,
            "fuel_total_units": None,
            "fuel_cost_isk": None,
            "fuel_spent_units": 0,
            "fuel_spent_cost_isk": 0.0,
            "fuel_spent_events": [],
        })
        self.config.set("my_escalations", entries)
        if history_button is not None:
            self.history_escalation_buttons[entry_id] = history_button
            fuel_label = getattr(history_button, "_history_fuel_label", None)
            if isinstance(fuel_label, QLabel):
                self.history_fuel_labels[entry_id] = fuel_label
            history_button.setProperty("manualEntry", bool(manual))
            self.set_history_button_state(
                history_button, "manual" if manual else "purchased"
            )
            self._set_market_offer_state(
                str(history_button.property("mapMarketEventId") or ""),
                "purchased",
            )
        self.populate_my_escalations()
        self.refresh_navigation_targets(show_cached=False)
        if hasattr(self, "teamwork_tool"):
            QTimer.singleShot(0, self.teamwork_tool.sync_from_my_escalations)
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))
        self.show_toast(
            self.tr(
                "local_record_toast",
                system=system_match.system,
                price=self._format_money_value(float(paid)),
            )
        )
        return entry_id

    def set_history_button_state(self, button: QPushButton, status: str) -> None:
        state = {
            "purchased": "in_progress",
            "completed": "completed",
            "failed": "failed",
            "manual": "manual",
        }.get(status, "ready")
        if bool(button.property("manualEntry")):
            state = "manual"
        availability = str(button.property("availability") or "available")
        if state == "ready" and availability in {"unavailable", "outdated"}:
            state = availability
        button.setProperty("escalationState", state)
        system = str(button.property("systemName") or "")
        button.setText(self.tr(f"history_state_{state}", system=system))
        button.setEnabled(state in {"ready", "unavailable"})
        availability_button = getattr(button, "_availability_button", None)
        if isinstance(availability_button, QToolButton):
            availability_button.setEnabled(state in {"ready", "unavailable"})
        button.style().unpolish(button)
        button.style().polish(button)

    def update_my_escalation(self, entry_id: str, key: str, value: object) -> None:
        if self._loading_my_escalations:
            return
        entries = self._my_escalations()
        for entry in entries:
            if str(entry.get("id", "")) == entry_id:
                previous_status = str(entry.get("status", "purchased"))
                entry[key] = value
                if key == "status":
                    if str(value) == "completed" and previous_status != "completed":
                        profit = self._prompt_escalation_profit(entry)
                        if profit is None:
                            QTimer.singleShot(0, self.populate_my_escalations)
                            return
                        paid = float(entry.get("price_paid_millions", 0.0) or 0.0)
                        fuel = float(entry.get("fuel_spent_cost_isk", 0.0) or 0.0) / 1_000_000.0
                        entry["reported_profit_millions"] = profit
                        entry["loot_millions"] = paid + fuel + profit
                        expiration = self._expiration_from_entry(entry)
                        entry["timer_frozen_seconds"] = (
                            max(0, int((expiration - datetime.now()).total_seconds()))
                            if expiration is not None else None
                        )
                        entry["completed_at"] = datetime.now().isoformat(
                            timespec="seconds"
                        )
                    elif str(value) != "completed":
                        entry.pop("timer_frozen_seconds", None)
                        entry.pop("completed_at", None)
                break
        self.config.set("my_escalations", entries)
        if hasattr(self, "teamwork_tool") and key in {"status", "loot_millions", "price_paid_millions"}:
            QTimer.singleShot(0, self.teamwork_tool.sync_from_my_escalations)
        if key == "status":
            button = self.history_escalation_buttons.get(entry_id)
            if button is not None:
                self.set_history_button_state(button, str(value))
            if hasattr(self, "map_tool"):
                QTimer.singleShot(
                    0, lambda: self.map_tool.sync_dynamic_state(force=True)
                )
        QTimer.singleShot(0, self.populate_my_escalations)

    def _prompt_escalation_profit(
        self, entry: dict[str, object]
    ) -> float | None:
        system = str(entry.get("system", "") or "")
        text, accepted = QInputDialog.getText(
            self,
            self.tr("escalation_profit_title"),
            self.tr("escalation_profit_prompt", system=system),
            QLineEdit.EchoMode.Normal,
            "",
        )
        if not accepted:
            return None
        value = self._parse_money_value(text.strip() or "0")
        if value is None:
            QMessageBox.warning(
                self, self.tr("invalid_money_title"), self.tr("invalid_money_body")
            )
            return None
        return float(value)

    def complete_escalation_with_profit(self, entry_id: str) -> None:
        self.update_my_escalation(entry_id, "status", "completed")
        if hasattr(self, "map_tool"):
            QTimer.singleShot(0, lambda: self.map_tool.sync_dynamic_state(force=True))

    def _entry_id_for_escalation_row(self, row: int) -> str:
        item = self.my_escalations_table.item(row, 1)
        return str(item.data(Qt.ItemDataRole.UserRole) or "") if item else ""

    def _selected_escalation_ids(self) -> list[str]:
        rows = sorted({index.row() for index in self.my_escalations_table.selectedIndexes()})
        return [
            entry_id for entry_id in (self._entry_id_for_escalation_row(row) for row in rows)
            if entry_id
        ]

    def show_my_escalations_context_menu(self, position) -> None:  # type: ignore[no-untyped-def]
        row = self.my_escalations_table.rowAt(position.y())
        if row < 0:
            return
        if row not in {index.row() for index in self.my_escalations_table.selectedIndexes()}:
            self.my_escalations_table.selectRow(row)
        entry_id = self._entry_id_for_escalation_row(row)
        entry = next((item for item in self._my_escalations() if str(item.get("id", "")) == entry_id), None)
        if entry is None:
            return
        system = str(entry.get("system", "") or "").upper()
        menu = QMenu(self.my_escalations_table)
        characters = self._esi_characters()
        active = self._active_esi_character()
        active_id = int(active.get("character_id", 0) or 0) if active else 0
        active_name = str(active.get("name", "") or "") if active else ""
        direct = None
        if active_id:
            direct = menu.addAction(
                self.tr("set_destination_active_character", character=active_name)
            )
        choose_menu = menu.addMenu(self.tr("set_destination_choose_character"))
        target_actions: dict[QAction, object] = {}
        all_action = choose_menu.addAction(self.tr("map_destination_all"))
        target_actions[all_action] = "all"
        choose_menu.addSeparator()
        for character in sorted(
            characters,
            key=lambda item: (
                int(item.get("character_id", 0) or 0) != active_id,
                str(item.get("name", "") or "").casefold(),
            ),
        ):
            action = choose_menu.addAction(str(character.get("name", "") or ""))
            target_actions[action] = int(character.get("character_id", 0) or 0)
        menu.addSeparator()
        complete = menu.addAction(self.tr("complete_escalation_action"))
        remove_selected = menu.addAction(self.tr("remove_selected_escalations"))
        chosen = menu.exec(self.my_escalations_table.viewport().mapToGlobal(position))
        if chosen is direct:
            self.map_set_destination_for_character(system, active_id)
        elif chosen in target_actions:
            self.map_set_destination_for_character(system, target_actions[chosen])
        elif chosen is complete:
            self.complete_escalation_with_profit(entry_id)
        elif chosen is remove_selected:
            self.remove_selected_escalations()

    def remove_selected_escalations(self) -> None:
        selected_ids = set(self._selected_escalation_ids())
        if not selected_ids:
            return
        answer = QMessageBox.question(
            self,
            self.tr("remove_selected_title"),
            self.tr("remove_selected_body", count=len(selected_ids)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        entries = [
            item for item in self._my_escalations()
            if str(item.get("id", "")) not in selected_ids
        ]
        self.config.set("my_escalations", entries)
        for entry_id in selected_ids:
            self.history_escalation_buttons.pop(entry_id, None)
            self.history_fuel_labels.pop(entry_id, None)
        self.populate_my_escalations()
        if hasattr(self, "map_tool"):
            self.map_tool.sync_dynamic_state(force=True)

    def reset_fuel_investments(self) -> None:
        answer = QMessageBox.question(
            self,
            self.tr("reset_fuel_investments_title"),
            self.tr("reset_fuel_investments_body"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self._reset_all_fuel_expenses(save=False)
        entries = self._my_escalations()
        for entry in entries:
            entry["fuel_spent_units"] = 0
            entry["fuel_spent_cost_isk"] = 0.0
            entry["fuel_spent_events"] = []
        self.config.data["my_escalations"] = entries
        self.config.save()
        self.populate_my_escalations()

    def commit_money_edit(self, entry_id: str, key: str, edit: QLineEdit) -> None:
        if self._loading_my_escalations:
            return
        value = self._parse_money_value(edit.text())
        if value is None:
            QMessageBox.warning(
                self,
                self.tr("invalid_money_title"),
                self.tr("invalid_money_body"),
            )
            self.populate_my_escalations()
            return
        self.update_my_escalation(entry_id, key, value)

    def commit_duration_edit(self, entry_id: str, edit: QLineEdit) -> None:
        text = edit.text().strip()
        if not text:
            return
        duration_hours = self._duration_hours(text)
        if duration_hours is None:
            QMessageBox.warning(
                self,
                self.tr("invalid_duration_title"),
                self.tr("invalid_duration_body"),
            )
            return
        entries = self._my_escalations()
        now = datetime.now()
        for entry in entries:
            if str(entry.get("id", "")) != entry_id:
                continue
            try:
                offer_timestamp = datetime.fromisoformat(
                    str(entry.get("offer_timestamp", ""))
                )
            except ValueError:
                offer_timestamp = now
            expiration = self._offer_based_expiration(
                offer_timestamp,
                now,
                duration_hours,
            )
            entry["duration_hours"] = duration_hours
            entry["expires_at"] = expiration.isoformat(timespec="seconds")
            entry["timer_basis"] = "offer_timestamp"
            entry["remaining_seconds_at_acquisition"] = max(
                0, int((expiration - now).total_seconds())
            )
            break
        self.config.set("my_escalations", entries)
        self.populate_my_escalations()

    def remove_my_escalation(self, entry_id: str) -> None:
        answer = QMessageBox.question(
            self,
            self.tr("remove_escalation_title"),
            self.tr("remove_escalation_body"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        entries = [
            entry for entry in self._my_escalations()
            if str(entry.get("id", "")) != entry_id
        ]
        self.config.set("my_escalations", entries)
        button = self.history_escalation_buttons.pop(entry_id, None)
        if button is not None:
            self.set_history_button_state(button, "ready")
        fuel_label = self.history_fuel_labels.pop(entry_id, None)
        self.refresh_history_fuel_label(fuel_label)
        self.populate_my_escalations()

    def complete_all_escalations(self) -> None:
        entries = self._my_escalations()
        if not entries:
            return
        answer = QMessageBox.question(
            self,
            self.tr("complete_all_title"),
            self.tr("complete_all_body", count=len(entries)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        for entry in entries:
            if str(entry.get("status", "")) == "completed":
                continue
            entry["status"] = "completed"
            expiration = self._expiration_from_entry(entry)
            entry["timer_frozen_seconds"] = (
                max(0, int((expiration - datetime.now()).total_seconds()))
                if expiration is not None else None
            )
            entry["completed_at"] = datetime.now().isoformat(timespec="seconds")
            button = self.history_escalation_buttons.get(str(entry.get("id", "")))
            if button is not None:
                self.set_history_button_state(button, "completed")
        self.config.set("my_escalations", entries)
        self.populate_my_escalations()

    def _reset_all_fuel_expenses(self, *, save: bool = True) -> None:
        """Clear committed/pending route fuel while preserving manual expenses."""
        raw_events = self.config.get("additional_expense_events", [])
        events = [dict(item) for item in raw_events if isinstance(item, dict)] if isinstance(raw_events, list) else []
        fuel_cost_millions = 0.0
        for item in events:
            try:
                fuel_cost_millions += max(
                    0.0, float(item.get("cost_isk", 0.0) or 0.0)
                ) / 1_000_000.0
            except (TypeError, ValueError):
                continue
        try:
            current_additional = max(
                0.0, float(self.config.get("additional_expenses_millions", 0.0) or 0.0)
            )
        except (TypeError, ValueError):
            current_additional = 0.0
        self.config.data["additional_expenses_millions"] = max(
            0.0, current_additional - fuel_cost_millions
        )
        self.config.data["additional_expense_events"] = []
        self.config.data["navigation_pending_fuel_expenses"] = []
        self.config.data["navigation_recorded_fuel_event_ids"] = []
        self.config.data["navigation_covered_fuel_segments"] = []
        if save:
            self.config.save()
        if hasattr(self, "pending_fuel_label"):
            self.refresh_pending_fuel_panel()

    def remove_all_escalations(self) -> None:
        entries = self._my_escalations()
        if not entries:
            return
        answer = QMessageBox.question(
            self,
            self.tr("remove_all_title"),
            self.tr("remove_all_body", count=len(entries)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        for button in self.history_escalation_buttons.values():
            self.set_history_button_state(button, "ready")
        self.history_escalation_buttons.clear()
        labels = set(self.history_fuel_labels.values())
        self.history_fuel_labels.clear()
        for label in labels:
            self.refresh_history_fuel_label(label)
        self.config.data["my_escalations"] = []
        self._reset_all_fuel_expenses(save=False)
        self.config.save()
        self.populate_my_escalations()
        self.refresh_pending_fuel_panel()

    @staticmethod
    def _expiration_from_entry(entry: dict[str, object]) -> datetime | None:
        value = str(entry.get("expires_at", "") or "")
        if not value:
            return None
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            return None

    def _remaining_seconds_text(self, seconds: int | None) -> str:
        if seconds is None:
            return "—"
        if seconds <= 0:
            return self.tr("timer_expired")
        total_minutes = max(1, (seconds + 59) // 60)
        hours, minutes = divmod(total_minutes, 60)
        if hours:
            return self.tr("timer_hours_minutes", hours=hours, minutes=minutes)
        return self.tr("timer_minutes", minutes=minutes)

    def _remaining_text(self, expiration: datetime | None) -> str:
        if expiration is None:
            return "—"
        return self._remaining_seconds_text(
            int((expiration - datetime.now()).total_seconds())
        )

    def _remaining_text_for_entry(self, entry: dict[str, object]) -> str:
        if str(entry.get("status", "purchased")) == "completed":
            frozen = entry.get("timer_frozen_seconds")
            if frozen is not None:
                try:
                    return self._remaining_seconds_text(int(frozen))
                except (TypeError, ValueError):
                    pass
        return self._remaining_text(self._expiration_from_entry(entry))

    def edit_active_escalation_timer(self, row: int, column: int) -> None:
        """Allow the remaining time of an active escalation to be replaced."""

        if column != 5:
            return
        item = self.my_escalations_table.item(row, column)
        if item is None:
            return
        entry_id = str(item.data(Qt.ItemDataRole.UserRole) or "")
        if not entry_id:
            return
        entries = self._my_escalations()
        entry = next(
            (value for value in entries if str(value.get("id", "")) == entry_id),
            None,
        )
        if entry is None or str(entry.get("status", "purchased")) != "purchased":
            return
        current_text = self._remaining_text_for_entry(entry)
        answer = QMessageBox.question(
            self,
            self.tr("edit_escalation_timer_title"),
            self.tr("edit_escalation_timer_confirm", remaining=current_text),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        expiration = self._expiration_from_entry(entry)
        remaining_hours = (
            max(0.0, (expiration - datetime.now()).total_seconds() / 3600.0)
            if expiration is not None else 19.0
        )
        initial = f"{remaining_hours:.2f}h".replace(".", ",") if self.language == "pt-BR" else f"{remaining_hours:.2f}h"
        value, accepted = QInputDialog.getText(
            self,
            self.tr("edit_escalation_timer_title"),
            self.tr("edit_escalation_timer_prompt"),
            QLineEdit.EchoMode.Normal,
            initial,
        )
        if not accepted:
            return
        duration_hours = self._duration_hours(value.strip())
        if duration_hours is None:
            QMessageBox.warning(
                self,
                self.tr("invalid_duration_title"),
                self.tr("invalid_duration_body"),
            )
            return
        now = datetime.now()
        for stored in entries:
            if str(stored.get("id", "")) != entry_id:
                continue
            stored["duration_hours"] = duration_hours
            stored["expires_at"] = (
                now + timedelta(hours=duration_hours)
            ).isoformat(timespec="seconds")
            stored["timer_basis"] = "manual_remaining_time"
            stored["remaining_seconds_at_acquisition"] = max(
                0, int(duration_hours * 3600)
            )
            stored.pop("timer_frozen_seconds", None)
            break
        self.config.set("my_escalations", entries)
        self.populate_my_escalations()

    def refresh_escalation_timers(self) -> None:
        entries = {
            str(entry.get("id", "")): entry for entry in self._my_escalations()
        }
        for entry_id, row in self.escalation_row_by_id.items():
            entry = entries.get(entry_id)
            if entry is None:
                continue
            expiration = self._expiration_from_entry(entry)
            item = self.my_escalations_table.item(row, 5)
            if item is not None:
                item.setText(self._remaining_text_for_entry(entry))
                item.setForeground(
                    Qt.GlobalColor.lightGray
                    if expiration is None or str(entry.get("status", "")) == "completed"
                    else (
                        Qt.GlobalColor.red
                        if expiration <= datetime.now()
                        else Qt.GlobalColor.green
                    )
                )
        self.refresh_navigation_target_labels()
        self._check_escalation_expiry_alarms()

    def toggle_profit_pulse(self) -> None:
        self._profit_pulse_state = not self._profit_pulse_state
        self.profit_card.setProperty("pulse", self._profit_pulse_state)
        self.profit_card.style().unpolish(self.profit_card)
        self.profit_card.style().polish(self.profit_card)

    def update_profit_cards(self, total_paid: float, total_loot: float) -> None:
        total_profit = total_loot - total_paid
        title_style = "color:#b8c2bc; font-size:11px;"
        value_style = "font-size:18px; font-weight:800;"
        self.investment_card.setText(
            f'<span style="{title_style}">{html.escape(self.tr("investment_label"))}</span><br>'
            f'<span style="{value_style}">{self._format_money_value(total_paid)} M ISK</span>'
        )
        self.loot_card.setText(
            f'<span style="{title_style}">{html.escape(self.tr("loot_label"))}</span><br>'
            f'<span style="{value_style}">{self._format_money_value(total_loot)} M ISK</span>'
        )
        self.profit_card.setText(
            f'<span style="{title_style}">{html.escape(self.tr("profit_label"))}</span><br>'
            f'<span style="{value_style}">{self._format_money_value(total_profit)} M ISK</span>'
        )
        jackpot = total_paid > 0 and total_profit >= total_paid * 3
        self.profit_card.setProperty("jackpot", jackpot)
        if jackpot and not self._lite_mode:
            if not self.profit_pulse_timer.isActive():
                self.profit_pulse_timer.start()
                self.toggle_profit_pulse()
        else:
            self.profit_pulse_timer.stop()
            self._profit_pulse_state = False
            self.profit_card.setProperty("pulse", False)
        self.profit_card.style().unpolish(self.profit_card)
        self.profit_card.style().polish(self.profit_card)

    def populate_my_escalations(self) -> None:
        if not hasattr(self, "my_escalations_table"):
            return
        entries = self._my_escalations()
        entries, timers_migrated = self._migrate_offer_based_timers(entries)
        if timers_migrated:
            self.config.data["my_escalations"] = entries
            self.config.save()
        self._loading_my_escalations = True
        self.my_escalations_table.setRowCount(0)
        self.escalation_row_by_id.clear()
        total_paid = float(self.config.get("additional_expenses_millions", 0.0) or 0.0)
        total_loot = 0.0
        status_options = (
            ("purchased", self.tr("my_status_purchased")),
            ("completed", self.tr("my_status_completed")),
            ("failed", self.tr("my_status_failed")),
        )
        for row, entry in enumerate(reversed(entries)):
            entry_id = str(entry.get("id", ""))
            paid = float(entry.get("price_paid_millions", 0.0) or 0.0)
            fuel_spent_millions = float(
                entry.get("fuel_spent_cost_isk", 0.0) or 0.0
            ) / 1_000_000.0
            invested = paid + fuel_spent_millions
            loot = float(entry.get("loot_millions", 0.0) or 0.0)
            profit = loot - invested
            total_paid += invested
            total_loot += loot
            self.my_escalations_table.insertRow(row)
            self.escalation_row_by_id[entry_id] = row

            status_combo = ClickOnlyComboBox()
            for value, label in status_options:
                status_combo.addItem(label, value)
            status_index = status_combo.findData(str(entry.get("status", "purchased")))
            status_combo.setCurrentIndex(max(0, status_index))
            status_combo.currentIndexChanged.connect(
                lambda _index, combo=status_combo, item_id=entry_id:
                self.update_my_escalation(item_id, "status", str(combo.currentData()))
            )
            self.my_escalations_table.setCellWidget(row, 0, status_combo)

            expiration = self._expiration_from_entry(entry)
            navigation_bits: list[str] = []
            fuel_summary = ""
            if entry.get("distance_jumps") is not None:
                navigation_bits.append(f"{int(entry['distance_jumps'])}j")
            if entry.get("distance_light_years") is not None:
                navigation_bits.append(f"{float(entry['distance_light_years']):.2f} LY")
            if entry.get("fuel_total_units") is not None:
                fuel_units = self._format_integer(
                    int(entry.get("fuel_total_units", 0) or 0)
                )
                isotope = str(entry.get("fuel_isotope_name", ""))
                fuel_cost = self._format_isk(
                    float(entry["fuel_cost_isk"])
                    if entry.get("fuel_cost_isk") is not None else None
                )
                fuel_summary = f"{fuel_units} {isotope} · {fuel_cost}"
            system_text = str(entry.get("system", ""))
            if navigation_bits:
                system_text += "\n" + " · ".join(navigation_bits)
            if fuel_summary:
                system_text += "\n" + fuel_summary
            if int(entry.get("fuel_spent_units", 0) or 0) > 0:
                spent_units = self._format_integer(
                    int(entry.get("fuel_spent_units", 0) or 0)
                )
                spent_cost = self._format_isk(
                    float(entry.get("fuel_spent_cost_isk", 0.0) or 0.0)
                )
                system_text += "\n" + self.tr(
                    "fuel_spent_summary",
                    units=spent_units,
                    cost=spent_cost,
                )
            for column, value in (
                (1, system_text),
                (2, self.display_region(str(entry.get("region", "")))),
                (3, str(entry.get("seller", ""))),
                (4, str(entry.get("purchased_at", "")).replace("T", " ")[:16]),
                (6, expiration.strftime("%Y-%m-%d %H:%M") if expiration else "—"),
            ):
                item = QTableWidgetItem(value)
                item.setData(Qt.ItemDataRole.UserRole, entry_id)
                item.setToolTip(value)
                self.my_escalations_table.setItem(row, column, item)

            if expiration is None:
                duration_edit = QLineEdit()
                duration_edit.setPlaceholderText(self.tr("manual_duration_placeholder"))
                duration_edit.setToolTip(self.tr("manual_duration_tooltip"))
                duration_edit.editingFinished.connect(
                    lambda item_id=entry_id, edit=duration_edit:
                    self.commit_duration_edit(item_id, edit)
                )
                self.my_escalations_table.setCellWidget(row, 5, duration_edit)
            else:
                remaining_item = QTableWidgetItem(self._remaining_text_for_entry(entry))
                remaining_item.setData(Qt.ItemDataRole.UserRole, entry_id)
                remaining_item.setToolTip(
                    self.tr("edit_escalation_timer_tooltip")
                )
                self.my_escalations_table.setItem(row, 5, remaining_item)

            paid_edit = QLineEdit(self._format_money_value(paid))
            paid_edit.setAlignment(Qt.AlignmentFlag.AlignRight)
            paid_edit.setPlaceholderText("M ISK")
            paid_edit.editingFinished.connect(
                lambda item_id=entry_id, edit=paid_edit:
                self.commit_money_edit(item_id, "price_paid_millions", edit)
            )
            self.my_escalations_table.setCellWidget(row, 7, paid_edit)

            loot_edit = QLineEdit(self._format_money_value(loot))
            loot_edit.setAlignment(Qt.AlignmentFlag.AlignRight)
            loot_edit.setPlaceholderText("M ISK")
            loot_edit.editingFinished.connect(
                lambda item_id=entry_id, edit=loot_edit:
                self.commit_money_edit(item_id, "loot_millions", edit)
            )
            self.my_escalations_table.setCellWidget(row, 8, loot_edit)

            profit_item = QTableWidgetItem(f"{self._format_money_value(profit)} M")
            profit_item.setForeground(Qt.GlobalColor.green if profit >= 0 else Qt.GlobalColor.red)
            self.my_escalations_table.setItem(row, 9, profit_item)

            remove_button = QPushButton(self.tr("remove"))
            remove_button.clicked.connect(
                lambda _checked=False, item_id=entry_id: self.remove_my_escalation(item_id)
            )
            self.my_escalations_table.setCellWidget(row, 10, remove_button)

        self._loading_my_escalations = False
        self.refresh_escalation_timers()
        if not entries and self._demo_ui:
            total_paid, total_loot = self._populate_demo_escalation_rows()
        self.update_profit_cards(total_paid, total_loot)
        self.refresh_navigation_targets()
        if hasattr(self, "timers_widget"):
            self.timers_widget.refresh_escalations()
        if hasattr(self, "teamwork_tool"):
            self.teamwork_tool.refresh_summary()

    def _populate_demo_escalation_rows(self) -> tuple[float, float]:
        """Populate the table only, without writing simulated escalations to config."""
        demos = [
            (self.tr("my_status_completed"), "UALX-3\n4j · 3.82 LY\n3.450 Helium Isotopes", "Tenerifis", self.tr("ui_demo_seller"), "2026-08-04 09:20", "18:42", "2026-08-05 04:20", 150.0, 482.0),
            (self.tr("my_status_completed"), self.tr("ui_demo_gate_route", system="ABE-M2"), "Tenerifis", "Seller Example", "2026-08-04 08:41", "23:07", "2026-08-05 03:41", 145.0, 315.0),
            (self.tr("my_status_completed"), "3L3N-X\n6j · 5.12 LY\n4.880 Hydrogen Isotopes", "Tenerifis", "Screen Tester", "2026-08-03 23:02", "16:21", "2026-08-04 18:02", 160.0, 690.0),
            (self.tr("my_status_completed"), self.tr("ui_demo_ansiblex_route", system="IL-YTR"), "Tenerifis", "Layout Pilot", "2026-08-03 21:45", "20:56", "2026-08-04 16:45", 150.0, 228.0),
            (self.tr("my_status_failed"), self.tr("ui_demo_cancelled_route", system="6X7-JO"), "Tenerifis", "Demo Seller", "2026-08-03 20:10", "07:14", "2026-08-04 15:10", 120.0, 0.0),
        ]
        total_paid = 0.0
        total_loot = 0.0
        self.my_escalations_table.setRowCount(0)
        for row, (status, system, region, seller, purchased, duration, expires, paid, loot) in enumerate(demos):
            self.my_escalations_table.insertRow(row)
            status_combo = ClickOnlyComboBox()
            status_combo.addItem(status, "demo")
            status_combo.setEnabled(False)
            self.my_escalations_table.setCellWidget(row, 0, status_combo)
            values = {
                1: system, 2: region, 3: seller, 4: purchased, 5: duration,
                6: expires, 9: f"{loot - paid:.1f} M",
            }
            for column, value in values.items():
                item = QTableWidgetItem(str(value))
                item.setData(Qt.ItemDataRole.UserRole + 5, True)
                item.setToolTip(self.tr("ui_demo_row_tooltip"))
                font = item.font()
                font.setItalic(True)
                item.setFont(font)
                if column == 9:
                    item.setForeground(Qt.GlobalColor.green if loot >= paid else Qt.GlobalColor.red)
                self.my_escalations_table.setItem(row, column, item)
            for column, number in ((7, paid), (8, loot)):
                editor = QLineEdit(f"{number:.1f}")
                editor.setAlignment(Qt.AlignmentFlag.AlignRight)
                editor.setEnabled(False)
                editor.setToolTip(self.tr("ui_demo_short_placeholder"))
                self.my_escalations_table.setCellWidget(row, column, editor)
            remove_button = QPushButton(self.tr("test"))
            remove_button.setEnabled(False)
            self.my_escalations_table.setCellWidget(row, 10, remove_button)
            total_paid += paid
            total_loot += loot
        return total_paid, total_loot

    # ---------------------------- Monitoring ----------------------------
    def _set_monitor_ui_state(self, running: bool) -> None:
        self.monitoring = running
        self.start_button.setText(
            self.tr("status_monitoring") if running else self.tr("start_monitoring_attention")
        )
        self.start_button.setProperty("monitoring", running)
        self.start_button.style().unpolish(self.start_button)
        self.start_button.style().polish(self.start_button)
        self.tray_start_action.setEnabled(not running)
        self.tray_stop_action.setEnabled(running)
        if running:
            self.start_attention_timer.stop()
            self._start_attention_state = False
            self.start_button.setProperty("attention", False)
            self.start_button.style().unpolish(self.start_button)
            self.start_button.style().polish(self.start_button)
        else:
            if not self._lite_mode:
                self.start_attention_timer.start()
                self.toggle_start_attention()

    def toggle_start_attention(self) -> None:
        if self.monitoring:
            return
        self._start_attention_state = not self._start_attention_state
        self.start_button.setProperty("attention", self._start_attention_state)
        self.start_button.style().unpolish(self.start_button)
        self.start_button.style().polish(self.start_button)

    def start_monitoring(self) -> None:
        # Never replace a QThread that is still running. Doing so can terminate
        # the process with "QThread: Destroyed while thread is still running".
        if self.monitor_thread is not None and self.monitor_thread.isRunning():
            self._restart_pending = True
            self.request_monitor_stop()
            return

        self._restart_pending = False
        self.save_settings()
        self.rebuild_matcher()
        market_selected = self.selected_channels()
        intel_selected = self.selected_intel_channels()
        selected = sorted(set(market_selected) | set(intel_selected), key=str.casefold)
        if not selected:
            self._set_monitor_ui_state(False)
            self.statusBar().showMessage(self.tr("monitoring_stopped"))
            return
        if market_selected and not self.matcher.targets:
            self._set_monitor_ui_state(False)
            QMessageBox.warning(self, self.tr("no_system_title"), self.tr("no_system_body"))
            return

        channel_paths = {channel: self.channels[channel] for channel in selected if channel in self.channels}
        if not channel_paths:
            self._set_monitor_ui_state(False)
            QMessageBox.warning(self, self.tr("invalid_channel_title"), self.tr("invalid_channel_body"))
            return

        thread = QThread(self)
        worker = ChatMonitorWorker(
            channel_paths,
            self.chatlogs_dir,
            self.matcher,
            interval_ms=2_000 if self._lite_mode else 750,
            market_channels=set(market_selected),
        )
        self.monitor_thread = thread
        self.monitor_worker = worker
        worker.moveToThread(thread)
        thread.started.connect(worker.start)
        worker.message_found.connect(self.process_monitored_message)
        worker.alert_found.connect(self.trigger_alert)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        worker.failed.connect(self.on_monitor_failed)
        thread.finished.connect(self.on_monitor_thread_finished)
        thread.finished.connect(thread.deleteLater)
        thread.start()

        self._set_monitor_ui_state(True)
        self.statusBar().showMessage(self.tr("monitoring_channels", count=len(channel_paths)))

    def request_monitor_stop(self) -> None:
        worker = self.monitor_worker
        if worker is not None:
            QMetaObject.invokeMethod(worker, "stop", Qt.ConnectionType.QueuedConnection)
        elif self.monitor_thread is not None and self.monitor_thread.isRunning():
            self.monitor_thread.quit()

    def stop_monitor_worker(self, wait: bool = False) -> None:
        self.request_monitor_stop()
        thread = self.monitor_thread
        if wait and thread is not None and thread.isRunning():
            thread.quit()
            thread.wait(1500)

    def stop_monitoring(self) -> None:
        self._restart_pending = False
        self._set_monitor_ui_state(False)
        self.request_monitor_stop()
        self.statusBar().showMessage(self.tr("monitoring_stopped"))

    def restart_monitoring(self) -> None:
        if not self.monitoring:
            return
        if not (self.selected_channels() or self.selected_intel_channels()):
            self.stop_monitoring()
            return
        if self._restart_pending:
            return
        self._restart_pending = True
        self.statusBar().showMessage(self.tr("monitor_restarting"))
        self.request_monitor_stop()

    def on_monitor_thread_finished(self) -> None:
        should_restart = self._restart_pending and not self.quitting
        self.monitor_thread = None
        self.monitor_worker = None
        self._restart_pending = False
        if should_restart:
            QTimer.singleShot(0, self.start_monitoring)
        elif not self.monitoring:
            self._set_monitor_ui_state(False)

    def on_monitor_failed(self, error: str) -> None:
        self._restart_pending = False
        self._set_monitor_ui_state(False)
        self.statusBar().showMessage(self.tr("monitoring_stopped"))
        QMessageBox.warning(self, APP_TITLE, self.tr("monitor_failed", error=error))

    def clear_history(self) -> None:
        self.history_table.setRowCount(0)
        self.history_offer_buttons.clear()
        self.history_escalation_buttons.clear()
        self.history_fuel_labels.clear()

    def export_escalations(self) -> None:
        self.save_settings()
        suggested = (
            Path.home()
            / f"PEARL-escalations-{datetime.now().strftime('%Y%m%d-%H%M')}.json"
        )
        selected, _filter = QFileDialog.getSaveFileName(
            self,
            self.tr("export_escalations_title"),
            str(suggested),
            self.tr("pea_transfer_filter"),
        )
        if not selected:
            return
        selected_path = Path(selected)
        if selected_path.suffix.casefold() != ".json":
            selected_path = selected_path.with_suffix(".json")
            selected = str(selected_path)
        payload = build_transfer_payload(
            self._my_escalations(),
            self.config.data,
            __version__,
        )
        try:
            Path(selected).write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as error:
            QMessageBox.critical(
                self,
                self.tr("export_escalations_title"),
                self.tr("export_escalations_error", error=error),
            )
            return
        QMessageBox.information(
            self,
            self.tr("export_escalations_title"),
            self.tr(
                "export_escalations_success",
                count=len(self._my_escalations()),
                path=selected,
            ),
        )

    def _apply_transfer_payload(
        self,
        payload: object,
    ) -> dict[str, int]:
        entries, portable_settings, stats = import_transfer_payload(
            payload,
            self._my_escalations(),
        )
        self.config.data.update(portable_settings)
        self.config.data["my_escalations"] = entries
        imported_regions = self.config.get("selected_regions", [])
        self._selected_region_names = {
            str(region).strip()
            for region in imported_regions
            if str(region).strip()
        } if isinstance(imported_regions, list) else set()
        self.config.save()

        self._restoring_settings = True
        try:
            self._restore_settings()
        finally:
            self._restoring_settings = False
        self.populate_regions()
        self.rebuild_matcher()
        self.refresh_buyer_character_options()
        self.populate_my_escalations()
        return stats

    def import_escalations(self) -> None:
        selected, _filter = QFileDialog.getOpenFileName(
            self,
            self.tr("import_escalations_title"),
            str(Path.home()),
            self.tr("pea_transfer_filter"),
        )
        if not selected:
            return
        try:
            payload = json.loads(Path(selected).read_text(encoding="utf-8"))
            stats = self._apply_transfer_payload(payload)
        except (OSError, json.JSONDecodeError, ValueError) as error:
            QMessageBox.critical(
                self,
                self.tr("import_escalations_title"),
                self.tr("import_escalations_error", error=error),
            )
            return

        QMessageBox.information(
            self,
            self.tr("import_escalations_title"),
            self.tr(
                "import_escalations_success",
                imported=stats["imported"],
                replaced=stats["replaced"],
                expired=stats["expired"],
                undefined=stats["undefined"],
            ),
        )

    def _save_updated_esi_record(self, updated: object) -> None:
        if not isinstance(updated, dict):
            return
        character_id = int(updated.get("character_id", 0) or 0)
        if not character_id:
            return
        characters = self._esi_characters()
        for index, character in enumerate(characters):
            if int(character.get("character_id", 0) or 0) == character_id:
                characters[index] = dict(updated)
                self._save_esi_characters(characters)
                return

    def _selected_mail_sync_record(self) -> dict[str, object] | None:
        return self._character_by_id(self.mail_sync_sender_combo.currentData())

    def _mail_scope_ready(
        self,
        character: dict[str, object] | None,
        required_scope: str,
    ) -> bool:
        if character is None:
            QMessageBox.warning(
                self,
                self.tr("mail_sync_title"),
                self.tr("mail_sync_select_characters"),
            )
            return False
        if EsiClient.record_has_scopes(character, (required_scope,)):
            return True
        QMessageBox.warning(
            self,
            self.tr("mail_sync_title"),
            self.tr(
                "mail_sync_reconnect",
                name=str(character.get("name", "")),
            ),
        )
        return False

    def run_mail_sync_task(
        self,
        function: Callable[[], object],
        on_success: Callable[[object], None],
    ) -> None:
        if self.background_tasks.is_active("mail_sync"):
            self.mail_sync_status_label.setText(self.tr("mail_sync_busy"))
            return
        self.mail_sync_send_button.setEnabled(False)
        self.mail_sync_load_button.setEnabled(False)
        self.mail_sync_success_callback = on_success
        self.background_tasks.start(
            "mail_sync",
            function,
            on_success=self.on_mail_sync_task_succeeded,
            on_error=self.on_mail_sync_task_failed,
            on_done=self.on_mail_sync_thread_finished,
        )

    def on_mail_sync_task_succeeded(self, result: object) -> None:
        callback = self.mail_sync_success_callback
        if callback is None:
            return
        try:
            callback(result)
        except Exception as error:  # keep UI callbacks from escaping the Qt event loop
            self.on_mail_sync_task_failed(str(error))

    def on_mail_sync_task_failed(self, error: str) -> None:
        self.mail_sync_status_label.setText(
            self.tr("mail_sync_failed", error=error)
        )
        QMessageBox.critical(
            self,
            self.tr("mail_sync_title"),
            self.tr("mail_sync_failed", error=error),
        )

    def on_mail_sync_thread_finished(self) -> None:
        self.mail_sync_success_callback = None
        has_characters = bool(self._esi_characters())
        self.mail_sync_send_button.setEnabled(has_characters)
        self.mail_sync_load_button.setEnabled(has_characters)

    def send_escalations_to_eve_mail(self) -> None:
        sender = self._selected_mail_sync_record()
        if not self._mail_scope_ready(sender, "esi-mail.send_mail.v1"):
            return
        self.save_settings()
        payload = build_transfer_payload(
            self._my_escalations(),
            self.config.data,
            __version__,
        )
        messages = build_mail_sync_messages(payload)
        sender_record = dict(sender)
        target_name = self.mail_sync_target_edit.text().strip()
        sender_id = int(sender_record.get("character_id", 0) or 0)
        self.mail_sync_status_label.setText(
            self.tr("mail_sync_sending", parts=len(messages))
        )

        def task() -> object:
            receiver_id = (
                self.esi_client.resolve_character_id(target_name)
                if target_name else sender_id
            )
            mail_ids: list[int] = []
            for index, message in enumerate(messages):
                mail_ids.append(
                    self.esi_client.send_mail(
                        sender_record,
                        DEFAULT_ESI_CLIENT_ID,
                        receiver_id,
                        str(message["subject"]),
                        str(message["body"]),
                    )
                )
                if index + 1 < len(messages):
                    time.sleep(0.8)
            return {
                "sender": sender_record,
                "parts": len(messages),
                "sync_id": str(messages[0]["sync_id"]),
                "mail_ids": mail_ids,
                "target": target_name or str(sender_record.get("name", "")),
            }

        self.run_mail_sync_task(task, self.on_mail_sync_sent)

    def on_mail_sync_sent(self, result: object) -> None:
        payload = result if isinstance(result, dict) else {}
        self._save_updated_esi_record(payload.get("sender"))
        parts = int(payload.get("parts", 0) or 0)
        self.mail_sync_status_label.setText(
            self.tr("mail_sync_sent", parts=parts)
        )
        QMessageBox.information(
            self,
            self.tr("mail_sync_title"),
            self.tr("mail_sync_sent", parts=parts),
        )

    def load_escalations_from_eve_mail(self) -> None:
        receiver = self._selected_mail_sync_record()
        if not self._mail_scope_ready(receiver, "esi-mail.read_mail.v1"):
            return
        receiver_record = dict(receiver)
        self.mail_sync_status_label.setText(self.tr("mail_sync_loading"))

        def task() -> object:
            def load_bundle(
                headers: list[dict[str, object]],
            ) -> object:
                return find_latest_complete_mail_sync(
                    headers,
                    lambda mail_id: self.esi_client.mail_detail(
                        receiver_record,
                        DEFAULT_ESI_CLIENT_ID,
                        mail_id,
                    ),
                    # Accept a package sent by the same character or by another
                    # PEARL user. The signed EVE Mail sender remains visible in
                    # the mailbox and the payload itself is integrity checked.
                    expected_sender_id=None,
                )

            try:
                # Most syncs fit in the newest ESI page. Only request older
                # pages when the first 50 headers do not contain a complete
                # PEARL/PEA export, reducing unnecessary ESI traffic and delays.
                initial_limit = min(50, MAIL_SYNC_MAX_HEADERS)
                headers = self.esi_client.mail_headers(
                    receiver_record,
                    DEFAULT_ESI_CLIENT_ID,
                    maximum=initial_limit,
                )
                try:
                    bundle = load_bundle(headers)
                except ValueError:
                    if (
                        MAIL_SYNC_MAX_HEADERS <= initial_limit
                        or len(headers) < initial_limit
                    ):
                        raise
                    headers = self.esi_client.mail_headers(
                        receiver_record,
                        DEFAULT_ESI_CLIENT_ID,
                        maximum=MAIL_SYNC_MAX_HEADERS,
                    )
                    bundle = load_bundle(headers)
            except EsiTemporaryError as error:
                raise RuntimeError(
                    self.tr("mail_sync_temporary_unavailable")
                ) from error
            return {
                "receiver": receiver_record,
                "bundle": bundle,
            }

        self.run_mail_sync_task(task, self.on_mail_sync_loaded)

    def on_mail_sync_loaded(self, result: object) -> None:
        raw = result if isinstance(result, dict) else {}
        self._save_updated_esi_record(raw.get("receiver"))
        bundle = raw.get("bundle")
        if bundle is None:
            raise ValueError("Missing EVE Mail sync result")
        try:
            stats = self._apply_transfer_payload(bundle.payload)
        except ValueError as error:
            self.on_mail_sync_task_failed(str(error))
            return
        message = self.tr(
            "mail_sync_loaded",
            imported=stats["imported"],
            replaced=stats["replaced"],
            expired=stats["expired"],
            undefined=stats["undefined"],
        )
        self.mail_sync_status_label.setText(message)
        QMessageBox.information(self, self.tr("mail_sync_title"), message)

    def toggle_history_unavailable(
        self,
        button: QPushButton,
        unavailable: bool | None = None,
        reason: str = "manual",
    ) -> None:
        current = str(button.property("availability") or "available")
        mark_unavailable = current != "unavailable" if unavailable is None else unavailable
        button.setProperty(
            "availability",
            "unavailable" if mark_unavailable else "available",
        )
        button.setProperty(
            "availabilityReason",
            reason if mark_unavailable else "",
        )
        self.set_history_button_state(button, "ready")
        self._set_market_offer_state(
            str(button.property("mapMarketEventId") or ""),
            "unavailable" if mark_unavailable else "available",
        )
        button.setToolTip(
            self.tr(
                "history_unavailable_tooltip"
                if mark_unavailable else "history_move_tooltip",
                system=str(button.property("systemName") or ""),
            )
        )

    def refresh_buyer_character_options(self, *_args: object) -> None:
        if not hasattr(self, "buyer_characters_list"):
            return
        selected_names = split_lines(self.buyer_characters_edit.text())
        selected = {name.casefold() for name in selected_names}
        available: dict[str, str] = {}
        for character in self._esi_characters():
            name = str(character.get("name", "") or "").strip()
            if name:
                available.setdefault(name.casefold(), name)
        if self.chatlogs_dir is not None:
            for name in discover_character_names(self.chatlogs_dir):
                available.setdefault(name.casefold(), name)

        self._loading_buyer_characters = True
        self.buyer_characters_list.clear()
        for name in sorted(available.values(), key=str.casefold):
            item = QListWidgetItem(name)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(
                Qt.CheckState.Checked
                if name.casefold() in selected
                else Qt.CheckState.Unchecked
            )
            self.buyer_characters_list.addItem(item)
        self._loading_buyer_characters = False

    def on_buyer_character_selection_changed(
        self, _item: QListWidgetItem | None = None
    ) -> None:
        if self._loading_buyer_characters:
            return
        available = {
            self.buyer_characters_list.item(index).text().casefold()
            for index in range(self.buyer_characters_list.count())
        }
        names = [
            name for name in split_lines(self.buyer_characters_edit.text())
            if name.casefold() not in available
        ]
        names.extend(
            self.buyer_characters_list.item(index).text()
            for index in range(self.buyer_characters_list.count())
            if self.buyer_characters_list.item(index).checkState()
            == Qt.CheckState.Checked
        )
        self.buyer_characters_edit.setText("; ".join(dict.fromkeys(names)))
        if not self._restoring_settings:
            self.save_settings()

    def buyer_character_names(self) -> set[str]:
        return {
            name.casefold()
            for name in split_lines(self.buyer_characters_edit.text())
        }

    def mark_previous_seller_offers_outdated(
        self,
        channel: str,
        seller: str,
        new_systems: Iterable[str],
    ) -> None:
        """Replace only unsold copies of the same systems from this seller.

        Offers that were explicitly purchased or marked unavailable by a market
        reply remain in history. A later listing in the same system is therefore
        recorded as a separate escalation instead of overwriting the sold copy.
        """
        seller_name = seller.strip().casefold()
        systems = {str(system).strip().upper() for system in new_systems if str(system).strip()}
        if not seller_name or not systems:
            return
        for button in self.history_offer_buttons:
            try:
                system = str(button.property("systemName") or "").upper()
                if system not in systems:
                    continue
                state = str(button.property("escalationState") or "")
                previous_seller = str(button.property("offerSeller") or "")
                if not should_mark_offer_outdated(
                    str(button.property("offerChannel") or ""),
                    previous_seller,
                    state,
                    channel,
                    seller_name,
                ):
                    continue
                button.setProperty("availability", "outdated")
                button.setProperty("availabilityReason", "relisted")
                self.set_history_button_state(button, "ready")
                self._set_market_offer_state(
                    str(button.property("mapMarketEventId") or ""), "outdated"
                )
                button.setToolTip(
                    self.tr(
                        "history_outdated_tooltip",
                        system=system,
                    )
                )
            except RuntimeError:
                continue

    def process_monitored_message(self, channel: str, message: object) -> None:
        if not isinstance(message, ChatMessage):
            return
        if channel in set(self.selected_intel_channels()):
            self.process_intel_message(channel, message)
        if channel not in set(self.selected_channels()):
            return
        text = message.text
        valid_buttons: list[QPushButton] = []
        offer_groups: dict[str, list[QPushButton]] = {}
        for button in self.history_offer_buttons:
            try:
                state = str(button.property("escalationState") or "")
                if state not in {"ready", "unavailable"}:
                    valid_buttons.append(button)
                    continue
                if str(button.property("offerChannel") or "") != channel:
                    valid_buttons.append(button)
                    continue
                offer_id = str(button.property("offerId") or id(button))
                offer_groups.setdefault(offer_id, []).append(button)
                valid_buttons.append(button)
            except RuntimeError:
                # The table row was already removed and Qt deleted its widget.
                continue
        self.history_offer_buttons = valid_buttons

        buyer_characters = self.buyer_character_names()
        for buttons in offer_groups.values():
            offered_systems = tuple(
                str(button.property("systemName") or "").upper()
                for button in buttons
            )
            seller = str(buttons[0].property("offerSeller") or "") if buttons else ""
            quantities = offer_reply_quantities(text, seller, offered_systems)
            if not quantities:
                continue
            action = (
                "purchased"
                if message.author.strip().casefold() in buyer_characters
                else "unavailable"
            )
            for system, quantity in quantities.items():
                candidates = [
                    button for button in buttons
                    if str(button.property("systemName") or "").upper() == system
                    and str(button.property("escalationState") or "") == "ready"
                ]
                for button in candidates[:max(0, int(quantity))]:
                    if action == "purchased":
                        button.click()
                    else:
                        self.toggle_history_unavailable(button, True, reason="market_reply")

    def update_history_fuel(
        self,
        entry_id: str,
        _result: dict[str, object],
    ) -> None:
        label = self.history_fuel_labels.get(entry_id)
        if label is None:
            return
        related_ids = {
            item_id
            for item_id, related_label in self.history_fuel_labels.items()
            if related_label is label
        }
        entries = {
            str(entry.get("id", "")): entry for entry in self._my_escalations()
        }
        lines: list[str] = []
        tooltip_lines: list[str] = []
        for item_id in related_ids:
            entry = entries.get(item_id, {})
            if not entry:
                continue
            system = str(entry.get("system", ""))
            isotope = str(entry.get("fuel_isotope_name", ""))
            item_lines = [f"<b>{html.escape(system)}</b>"]
            if entry.get("fuel_total_units") is not None:
                units = self._format_integer(
                    int(entry.get("fuel_total_units", 0) or 0)
                )
                cost = self._format_isk(
                    float(entry["fuel_cost_isk"])
                    if entry.get("fuel_cost_isk") is not None else None
                )
                item_lines.append(
                    f"{html.escape(self.tr('fuel_estimated_short'))}: {units} "
                    f"{html.escape(isotope)} · {html.escape(cost)}"
                )
                tooltip_lines.append(
                    f"{system} · {self.tr('fuel_estimated_short')}: "
                    f"{units} {isotope} · {cost}"
                )
            spent_units_value = int(entry.get("fuel_spent_units", 0) or 0)
            if spent_units_value > 0:
                spent_units = self._format_integer(spent_units_value)
                spent_cost = self._format_isk(
                    float(entry.get("fuel_spent_cost_isk", 0.0) or 0.0)
                )
                item_lines.append(
                    f"<span style='color:#78d99b'>"
                    f"{html.escape(self.tr('fuel_spent_short'))}: {spent_units} "
                    f"{html.escape(isotope)} · {html.escape(spent_cost)}</span>"
                )
                tooltip_lines.append(
                    f"{system} · {self.tr('fuel_spent_short')}: "
                    f"{spent_units} {isotope} · {spent_cost}"
                )
            if len(item_lines) > 1:
                lines.append("<br>".join(item_lines))
        label.setText("<br>".join(lines) if lines else "—")
        label.setToolTip("\n".join(tooltip_lines))

    def refresh_history_fuel_label(self, label: QLabel | None) -> None:
        if label is None:
            return
        entries = {
            str(entry.get("id", "")): entry for entry in self._my_escalations()
        }
        for item_id, related_label in self.history_fuel_labels.items():
            if related_label is label and item_id in entries:
                self.update_history_fuel(item_id, entries[item_id])
                return
        label.setText("—")
        label.setToolTip(self.tr("fuel_not_calculated"))

    def trigger_alert(self, channel: str, message: ChatMessage, result: MatchResult) -> None:
        # Valid market offers are always recorded so the gold map animation and
        # history stay useful outside the configured alert region.  Audio and
        # desktop notifications remain exclusive to monitored/accepted systems.
        self.add_history(channel, message, result)
        if not result.matched:
            return
        if not self._claim_alert_cooldown("market"):
            return
        preset, custom = self.profile_for_channel(channel)
        self.sound_manager.play(
            preset, custom, volume=self.market_alert_volume()
        )
        region = self.display_region(result.region)
        if not bool(self.config.get("disable_windows_alert_balloons", True)):
            self.tray.showMessage(
                self.tr("alert_title", system=result.system),
                f"{channel} | {region} | {message.author}: {message.text}",
                QSystemTrayIcon.MessageIcon.Information,
                8000,
            )
        self.statusBar().showMessage(
            self.tr("alert_status", channel=channel, system=result.system, region=region, message=message.text),
            10000,
        )

    def add_history(
        self,
        channel: str,
        message: ChatMessage,
        result: MatchResult,
        manual: bool = False,
    ) -> None:
        systems = result.systems or ()
        if not manual:
            self.mark_previous_seller_offers_outdated(
                channel,
                message.author,
                (
                    item.system
                    for item in systems
                    if item.system.strip().upper()
                    not in {str(value).strip().upper() for value in getattr(self.matcher, "ignored", set())}
                ),
            )
        self.history_table.insertRow(0)
        offer_id = message.fingerprint
        market_event_ids = (
            self._record_market_offer_events(offer_id, channel, message, result, systems)
            if not manual else {}
        )
        offer_parts: list[str] = []
        has_individual_times = any(item.remaining_time for item in systems)
        for item in systems:
            color = "#78d99b" if item.accepted else "#ef7777"
            region = self.display_region(item.region)
            time_part = (
                f' <span style="color:#e4bc55">· {html.escape(item.remaining_time)}</span>'
                if item.remaining_time else ""
            )
            offer_parts.append(
                f'<span style="color:{color}; font-weight:700">{html.escape(item.system)}</span>'
                f' <span style="color:#a8b9ae">({html.escape(region)})</span>'
                f'{time_part}'
            )
        details = " · ".join(
            html.escape(value)
            for value in (
                result.price,
                "" if has_individual_times else result.remaining_time,
            )
            if value
        )
        offer_html = "<br>".join(offer_parts)
        if result.faction:
            offer_html += (
                f'<br><span style="color:#78b9eb">'
                f'{html.escape(self.tr(f"faction_{result.faction}"))}</span>'
            )
        if details:
            offer_html += f'<br><span style="color:#e4bc55">{details}</span>'
        offer_html = (
            f'<span style="color:#9fb0a6">{message.timestamp.strftime("%H:%M:%S")} · '
            f'{html.escape(message.author)} · {html.escape(channel)}</span><br>'
            + offer_html
        )
        offer_label = QLabel(offer_html or html.escape(result.system))
        offer_label.setWordWrap(True)
        offer_label.setContentsMargins(6, 3, 6, 3)
        offer_label.setToolTip(message.text)
        self.history_table.setCellWidget(0, 0, offer_label)
        message_item = QTableWidgetItem(message.text)
        message_item.setToolTip(message.text)
        message_item.setTextAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
        )
        self.history_table.setItem(0, 1, message_item)
        fuel_label = QLabel("—")
        fuel_label.setWordWrap(True)
        fuel_label.setContentsMargins(6, 3, 6, 3)
        fuel_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
        )
        fuel_label.setToolTip(self.tr("fuel_not_calculated"))
        self.history_table.setCellWidget(0, 2, fuel_label)
        actions_widget = QWidget()
        actions_layout = QVBoxLayout(actions_widget)
        actions_layout.setContentsMargins(2, 2, 2, 2)
        actions_layout.setSpacing(3)
        market_ordinals: Counter[str] = Counter()
        ignored_systems = {str(value).strip().upper() for value in getattr(self.matcher, "ignored", set())}
        visible_action_count = 0
        for item in systems:
            system_key = item.system.strip().upper()
            if not system_key or system_key in ignored_systems:
                continue
            visible_action_count += 1
            buy_button = QPushButton()
            buy_button.setProperty("outsideMonitoring", not bool(item.accepted))
            buy_button.setProperty("systemName", item.system)
            buy_button.setProperty("offerSeller", message.author)
            buy_button.setProperty("offerChannel", channel)
            buy_button.setProperty("offerId", offer_id)
            market_ordinal = market_ordinals[system_key]
            market_ordinals[system_key] += 1
            buy_button.setProperty(
                "mapMarketEventId",
                market_event_ids.get((system_key, market_ordinal), ""),
            )
            buy_button.setProperty("availability", "available")
            buy_button.setProperty("availabilityReason", "")
            setattr(buy_button, "_history_fuel_label", fuel_label)
            action_line = QHBoxLayout()
            action_line.setContentsMargins(0, 0, 0, 0)
            action_line.setSpacing(3)
            action_line.addWidget(buy_button, 1)
            if manual:
                buy_button.setProperty("manualEntry", True)
                self.add_my_escalation(
                    channel,
                    message,
                    item,
                    result.price,
                    (
                        item.remaining_time
                        if has_individual_times else result.remaining_time
                    ),
                    buy_button,
                    manual=True,
                )
                buy_button.setToolTip(
                    self.tr("history_manual_tooltip", system=item.system)
                )
            else:
                self.set_history_button_state(buy_button, "ready")
                buy_button.setToolTip(
                    self.tr(
                        "history_outside_monitoring_tooltip"
                        if not item.accepted else "history_move_tooltip",
                        system=item.system,
                    )
                )
                buy_button.clicked.connect(
                    lambda _checked=False, matched_system=item, button=buy_button:
                    self.add_my_escalation(
                        channel,
                        message,
                        matched_system,
                        result.price,
                        (
                            matched_system.remaining_time
                            if has_individual_times else result.remaining_time
                        ),
                        button,
                    )
                )
                unavailable_button = QToolButton()
                unavailable_button.setText("X")
                unavailable_button.setToolTip(
                    self.tr("history_mark_unavailable", system=item.system)
                )
                unavailable_button.clicked.connect(
                    lambda _checked=False, button=buy_button:
                    self.toggle_history_unavailable(button)
                )
                setattr(buy_button, "_availability_button", unavailable_button)
                action_line.addWidget(unavailable_button)
                self.history_offer_buttons.append(buy_button)
            actions_layout.addLayout(action_line)
        actions_layout.addStretch()
        self.history_table.setCellWidget(0, 3, actions_widget)
        # Scale the row to the actual amount of content.  The old 156 px cap
        # clipped multi-system offers, while using a fixed large row wastes a
        # lot of space for normal one/two-system offers.
        system_lines = max(1, len(systems))
        metadata_lines = 1 + int(bool(result.faction)) + int(bool(details))
        message_lines = max(1, (len(message.text) + 69) // 70)
        content_lines = max(system_lines + metadata_lines, visible_action_count, message_lines)
        self.history_table.setRowHeight(0, max(82, 24 * content_lines + 18))
        if self.history_table.rowCount() > 200:
            self.history_table.removeRow(self.history_table.rowCount() - 1)

    # ---------------------------- Window/tray ----------------------------
    def on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason in {QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick}:
            self.show_normal()

    def show_normal(self) -> None:
        self.show()
        self.showNormal()
        self.raise_()
        self.activateWindow()
        QTimer.singleShot(0, self._update_preview_host_topmost)

    def stop_updater_task(self, wait: bool = False) -> None:
        del wait
        self.background_tasks.cancel("universe_update")

    def stop_app_update_task(self, wait: bool = False) -> None:
        del wait
        self.background_tasks.cancel("app_update")

    def quit_application(self) -> None:
        self.quitting = True
        WindowsApi.set_topmost(int(self.winId()), False)
        self._preview_host_topmost_state = False
        self.save_settings()
        self.shutdown_detached_map()
        if hasattr(self, "timers_widget"):
            self.timers_widget.shutdown_overlay()
        self.stop_navigation_task(wait=True)
        self.stop_monitor_worker(wait=True)
        self.stop_updater_task(wait=True)
        self.stop_app_update_task(wait=True)
        self.background_task_timer.stop()
        self.background_tasks.close()
        if hasattr(self, "preview_tool"):
            self.preview_tool.shutdown()
        QApplication.quit()

    def closeEvent(self, event: QCloseEvent) -> None:
        self.save_settings()
        if self.minimize_tray_checkbox.isChecked() and not self.quitting:
            event.ignore()
            WindowsApi.set_topmost(int(self.winId()), False)
            self._preview_host_topmost_state = False
            self.hide()
            self.tray.showMessage(
                self.tr("tray_active_title"),
                self.tr("tray_active_body"),
                QSystemTrayIcon.MessageIcon.Information,
                3500,
            )
            return
        self.quitting = True
        WindowsApi.set_topmost(int(self.winId()), False)
        self._preview_host_topmost_state = False
        self.shutdown_detached_map()
        if hasattr(self, "timers_widget"):
            self.timers_widget.shutdown_overlay()
        self.stop_navigation_task(wait=True)
        self.stop_monitor_worker(wait=True)
        self.stop_updater_task(wait=True)
        self.stop_app_update_task(wait=True)
        self.background_task_timer.stop()
        self.background_tasks.close()
        if hasattr(self, "preview_tool"):
            self.preview_tool.shutdown()
        event.accept()
        QTimer.singleShot(0, QApplication.quit)

    def shutdown_detached_map(self) -> None:
        """Dispose the detached host without emitting a second attach cycle."""

        if hasattr(self, "_detached_geometry_save_timer"):
            self._detached_geometry_save_timer.stop()
        self.map_display_settings_dialog.hide()
        window = self._detached_map_window
        if window is None:
            return
        self._save_detached_map_geometry()
        self._destroying_detached_map = True
        try:
            window.setProperty("pearlShuttingDown", True)
            window.blockSignals(True)
            if not self._map_attached:
                window.show_surface("map")
                window.release_map_widget(self.map_tool.view)
                self.map_tool.view.setParent(self.map_tool.map_splitter)
                self.map_tool.map_splitter.insertWidget(0, self.map_tool.view)
                self.map_tool.view.show()
                self.map_tool.map_splitter.setSizes([max(1, self.map_tool.map_splitter.width()), 0])
                self.map_tool.set_detached_mode(False)
                self.map_tool.set_detached_background_opacity(100)
                self._map_attached = True
            window.hide()
            window.close()
            window.deleteLater()
        except RuntimeError:
            pass
        finally:
            self._detached_map_window = None
            self._destroying_detached_map = False

    def stop_navigation_task(self, wait: bool = False) -> None:
        del wait
        for key in (
            "navigation",
            "location",
            "mail_sync",
            "pharolux",
            "ansiblex",
            "killfeed",
            "blue_contacts",
            "teamwork_fleet",
        ):
            self.background_tasks.cancel(key)
