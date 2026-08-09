from __future__ import annotations

import json
import threading
from typing import Any, Callable

from PySide6.QtCore import QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .pathfinder import DEFAULT_PATHFINDER_URL, decode_browser_snapshot, is_pathfinder_map_url
from .pathfinder_webview import (
    pathfinder_browser_profile_dir,
    probe_webview_backend,
    safe_browser_route,
)


# qtwebview2 0.5 evaluates a block inside an async function, so the outer
# ``return`` is intentional. Only Pathfinder application state is returned.
_PATHFINDER_SNAPSHOT_JS = r"""
return (function () {
    try {
        if (typeof require !== 'function') {
            return JSON.stringify({status: 'loading', maps: []});
        }
        var util = require('app/util');
        var maps = util && util.getCurrentMapData ? util.getCurrentMapData() : false;
        var characterId = util && util.getCurrentCharacterId ? util.getCurrentCharacterId() : 0;
        var locationData = util && util.getCurrentLocationData ? util.getCurrentLocationData() : {};
        return JSON.stringify({
            status: Array.isArray(maps) ? 'ready' : 'loading',
            maps: Array.isArray(maps) ? maps : [],
            characterId: characterId || 0,
            location: locationData || {}
        });
    } catch (error) {
        return JSON.stringify({
            status: 'loading', maps: [],
            error: String(error && error.message ? error.message : error)
        });
    }
})();
"""


def _webview_type() -> Any:
    """Lazy import so PEARL starts normally if the optional native backend fails."""
    try:
        from qtwebview2 import QtWebView2Widget
        return QtWebView2Widget
    except (ImportError, RuntimeError):
        return None


class PathfinderWidget(QWidget):
    snapshotChanged = Signal(object)
    availabilityChanged = Signal(bool)
    backendProbeFinished = Signal(bool, str)
    browserNavigationChanged = Signal(str, bool)

    def __init__(
        self,
        config: Any,
        translator: Callable[..., str],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.config = config
        self.translate = translator
        self._last_snapshot_signature = ""
        self._loaded = False
        self._started = False
        self._load_requested = False
        self._probe_in_progress = False
        self._probe_ok = False
        self._creation_attempted = False
        self._lite_mode = bool(config.get("lite_mode", False))
        self._detached_views: list[Any] = []
        self._native_event_handlers: list[tuple[Any, Any, Any, Any]] = []
        self._current_safe_route = ""
        self._browser_initialized = False

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        controls = QHBoxLayout()
        controls.setContentsMargins(0, 0, 0, 0)
        controls.setSpacing(5)
        self.back_button = QPushButton()
        self.forward_button = QPushButton()
        self.reload_button = QPushButton()
        self.home_button = QPushButton()
        self.retry_button = QPushButton()
        self.external_button = QPushButton()
        self.integration_checkbox = QCheckBox()
        self.detached_checkbox = QCheckBox()
        self.status_label = QLabel()
        self.status_label.setMinimumWidth(170)
        self.info_button = QToolButton()
        self.info_button.setText("?")
        self.info_button.setObjectName("compactGearButton")
        self.info_button.setAutoRaise(True)
        self.info_button.setToolTip(self.translate("pathfinder_login_notice"))
        self.info_button.clicked.connect(self.show_login_notice)
        for button in (
            self.back_button,
            self.forward_button,
            self.reload_button,
            self.home_button,
            self.retry_button,
            self.external_button,
        ):
            controls.addWidget(button)
        controls.addWidget(self.integration_checkbox)
        controls.addWidget(self.detached_checkbox)
        controls.addStretch(1)
        controls.addWidget(self.status_label)
        controls.addWidget(self.info_button)
        root.addLayout(controls)

        self.integration_checkbox.setChecked(bool(config.get("pathfinder_integration_enabled", True)))
        self.detached_checkbox.setChecked(bool(config.get("pathfinder_auto_detached_map", True)))
        self.integration_checkbox.toggled.connect(self._settings_changed)
        self.detached_checkbox.toggled.connect(self._settings_changed)
        self.external_button.clicked.connect(self.open_external)
        self.home_button.clicked.connect(self.go_home)
        self.retry_button.clicked.connect(self.retry_embedded_browser)
        self.backendProbeFinished.connect(self._on_backend_probe_finished)
        self.browserNavigationChanged.connect(self._on_browser_navigation_changed)

        self.web_view: Any | None = None
        self.web_host = QWidget(self)
        self.web_host_layout = QVBoxLayout(self.web_host)
        self.web_host_layout.setContentsMargins(0, 0, 0, 0)
        self.missing_label = QLabel()
        self.missing_label.setWordWrap(True)
        self.missing_label.setTextInteractionFlags(self.missing_label.textInteractionFlags())
        self.web_host_layout.addWidget(self.missing_label, 1)
        root.addWidget(self.web_host, 1)

        for button in (self.back_button, self.forward_button, self.reload_button):
            button.setEnabled(False)
        self.retry_button.hide()

        self.poll_timer = QTimer(self)
        self.poll_timer.setInterval(15_000 if self._lite_mode else 5_000)
        self.poll_timer.timeout.connect(self.poll_snapshot)
        self.poll_timer.start()
        self.retranslate_ui()
        self.availabilityChanged.emit(False)

    def show_login_notice(self) -> None:
        QMessageBox.information(
            self,
            self.translate("pathfinder_info_title"),
            self.translate("pathfinder_login_notice"),
        )

    def pathfinder_url(self) -> str:
        value = str(self.config.get("pathfinder_url", DEFAULT_PATHFINDER_URL) or "").strip()
        return value or DEFAULT_PATHFINDER_URL

    def integration_enabled(self) -> bool:
        return bool(self.integration_checkbox.isChecked())

    def auto_detached_enabled(self) -> bool:
        return bool(self.detached_checkbox.isChecked())

    def set_lite_mode(self, enabled: bool) -> None:
        self._lite_mode = bool(enabled)
        self.poll_timer.setInterval(15_000 if self._lite_mode else 5_000)

    def _settings_changed(self, _checked: bool) -> None:
        self.config.data["pathfinder_integration_enabled"] = self.integration_enabled()
        self.config.data["pathfinder_auto_detached_map"] = self.auto_detached_enabled()
        self.config.save()
        if self.integration_enabled():
            self.poll_snapshot()

    def _start_backend_probe(self, force: bool = False) -> None:
        if self.web_view is not None or self._probe_in_progress:
            return
        if self._probe_ok and not force:
            self._create_web_view()
            return
        self._probe_in_progress = True
        self._creation_attempted = True
        self.retry_button.hide()
        self._update_status("loading")
        self.missing_label.setText(self.translate("pathfinder_webview_testing"))

        def worker() -> None:
            ok, detail = probe_webview_backend()
            self.backendProbeFinished.emit(bool(ok), str(detail))

        threading.Thread(target=worker, name="PEARL-Pathfinder-WebView2-Probe", daemon=True).start()

    def _on_backend_probe_finished(self, ok: bool, _detail: str) -> None:
        self._probe_in_progress = False
        self._probe_ok = bool(ok)
        if not ok:
            self._loaded = False
            self._update_status("unavailable")
            self.missing_label.show()
            self.missing_label.setText(self.translate("pathfinder_webview_missing"))
            self.retry_button.show()
            self.availabilityChanged.emit(False)
            return
        if not self._create_web_view():
            self._probe_ok = False
            self._update_status("unavailable")
            self.missing_label.show()
            self.missing_label.setText(self.translate("pathfinder_webview_missing"))
            self.retry_button.show()
            self.availabilityChanged.emit(False)
            return
        if self._load_requested:
            self.go_home()

    def _make_core_webview_hook(self, track_primary: bool) -> Callable[[Any], None]:
        """Attach only navigation lifecycle handlers to the native WebView2 control.

        Full URLs are never persisted. Query strings/fragments are stripped before
        anything crosses into Qt state. New-window/SSO requests are redirected by
        WebView2 itself into the same control/profile and are not logged by PEARL.
        """
        def hook(core_webview: Any) -> None:
            def navigation_starting(_sender: Any, args: Any) -> None:
                if not track_primary:
                    return
                route = safe_browser_route(getattr(args, "Uri", ""))
                self.browserNavigationChanged.emit(route, False)

            def navigation_completed(sender: Any, _args: Any) -> None:
                if not track_primary:
                    return
                source = getattr(sender, "Source", "")
                route = safe_browser_route(getattr(source, "AbsoluteUri", source))
                self.browserNavigationChanged.emit(route, True)

            def new_window_requested(sender: Any, args: Any) -> None:
                # Keep OAuth/SSO popup navigation inside the same browser profile.
                # The URI is used transiently by WebView2 and is never stored/logged.
                try:
                    target = getattr(args, "Uri", None)
                    args.Handled = True
                    if target:
                        sender.Navigate(target)
                except Exception:
                    try:
                        args.Handled = True
                    except Exception:
                        pass

            core_webview.NavigationStarting += navigation_starting
            core_webview.NavigationCompleted += navigation_completed
            core_webview.NewWindowRequested += new_window_requested
            self._native_event_handlers.append(
                (core_webview, navigation_starting, navigation_completed, new_window_requested)
            )

        return hook

    def _create_web_view(self) -> bool:
        if self.web_view is not None:
            return True
        QtWebView2Widget = _webview_type()
        if QtWebView2Widget is None:
            return False
        try:
            view = QtWebView2Widget(
                parent=self.web_host,
                user_data_folder=str(pathfinder_browser_profile_dir()),
                no_local_storage=False,
                debug=False,
                context_menus=False,
                handle_new_window=False,
                init_settings_hook=self._make_core_webview_hook(track_primary=True),
                fullscreen_support=False,
            )
            view.bridge.domContentLoaded.connect(self._on_dom_loaded)
        except Exception:
            return False
        self.missing_label.hide()
        self.retry_button.hide()
        self.web_view = view
        self.web_host_layout.addWidget(view, 1)
        self.back_button.clicked.connect(lambda: self._history_navigation(-1))
        self.forward_button.clicked.connect(lambda: self._history_navigation(1))
        self.reload_button.clicked.connect(view.reload)
        return True

    def _mark_browser_ready(self) -> None:
        """Mark WebView2 usable only after it has rendered a DOM page.

        qtwebview2's public lifecycle exposes domContentLoaded as the practical
        readiness point.  Relying on its internal initialization signal can
        miss an already-completed eager initialization and incorrectly disable
        a working WebView2 control.
        """
        first_ready = not self._browser_initialized
        self._browser_initialized = True
        self.back_button.setEnabled(True)
        self.forward_button.setEnabled(True)
        self.reload_button.setEnabled(True)
        if first_ready:
            self.availabilityChanged.emit(True)

    def _on_browser_navigation_changed(self, safe_route: str, finished: bool) -> None:
        self._current_safe_route = str(safe_route or "")
        if not finished:
            self._loaded = False
            self._update_status("loading")

    def _on_dom_loaded(self) -> None:
        self._mark_browser_ready()
        self._loaded = True
        if self._current_page_is_pathfinder_map():
            self._update_status("loading")
            QTimer.singleShot(1200 if self._lite_mode else 900, self.poll_snapshot)
        else:
            self._update_status("login_required")

    def _history_navigation(self, direction: int) -> None:
        if self.web_view is None:
            return
        script = "window.history.back();" if int(direction) < 0 else "window.history.forward();"
        try:
            self.web_view.evaluate_js(script)
        except Exception:
            pass

    def _update_status(self, status: str | None = None) -> None:
        if status == "unavailable":
            key = "pathfinder_status_unavailable"
        elif status == "login_required":
            key = "pathfinder_status_login_required"
        elif status == "ready":
            key = "pathfinder_status_ready"
        else:
            key = "pathfinder_status_loading"
        self.status_label.setText(self.translate(key))

    def ensure_loaded(self) -> None:
        self._load_requested = True
        if self.web_view is not None:
            if not self._started:
                self.go_home()
            return
        self._start_backend_probe()

    def retry_embedded_browser(self) -> None:
        # If a control was created but its asynchronous initialization failed,
        # dispose that failed instance before probing again.
        if self.web_view is not None and not self._browser_initialized:
            try:
                self.web_view.close()
                self.web_view.deleteLater()
            except Exception:
                pass
            self.web_view = None
        self._probe_ok = False
        self._creation_attempted = False
        self._load_requested = True
        self._start_backend_probe(force=True)

    def go_home(self) -> None:
        self._load_requested = True
        if self.web_view is None:
            self._start_backend_probe()
            return
        self._started = True
        self._loaded = False
        self._update_status("loading")
        try:
            self.web_view.load_url(self.pathfinder_url())
        except Exception:
            self._update_status("unavailable")
            self.retry_button.show()

    def open_external(self) -> None:
        QDesktopServices.openUrl(QUrl(self.pathfinder_url()))

    def _current_url_text(self) -> str:
        # Only a sanitized scheme/host/path route is retained. Query strings and
        # fragments from OAuth redirects never enter this state.
        return self._current_safe_route

    def _current_page_is_pathfinder_map(self) -> bool:
        return is_pathfinder_map_url(self._current_url_text(), self.pathfinder_url())

    def poll_snapshot(self) -> None:
        if not self.integration_enabled() or not self._loaded or self.web_view is None:
            return
        # Security boundary: never execute PEARL's Pathfinder bridge on EVE SSO,
        # login, authorization callbacks or any origin/path other than /map.
        if not self._current_page_is_pathfinder_map():
            self._update_status("login_required")
            return
        try:
            self.web_view.evaluate_js(_PATHFINDER_SNAPSHOT_JS, self._snapshot_received)
        except Exception:
            self._update_status("unavailable")

    def _snapshot_received(self, raw: object) -> None:
        # qtwebview2 0.5 wraps evaluate_js callbacks as
        # {"success": bool, "result": value}.
        if isinstance(raw, dict) and "success" in raw:
            if not bool(raw.get("success")):
                return
            raw = raw.get("result")
        payload = decode_browser_snapshot(raw)
        if not payload:
            return
        payload.pop("href", None)
        signature = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        status = str(payload.get("status", "loading") or "loading")
        self._update_status(status)
        if signature == self._last_snapshot_signature:
            return
        self._last_snapshot_signature = signature
        self.snapshotChanged.emit(payload)

    def create_companion_view(self, parent: QWidget | None = None) -> QWidget | None:
        """Create a second native WebView2 surface using the same browser profile."""
        if self.web_view is None or not self._browser_initialized:
            return None
        QtWebView2Widget = _webview_type()
        if QtWebView2Widget is None:
            return None
        try:
            current_url = self._current_url_text() or self.pathfinder_url()
            view = QtWebView2Widget(
                url=current_url,
                parent=parent,
                user_data_folder=str(pathfinder_browser_profile_dir()),
                no_local_storage=False,
                debug=False,
                context_menus=False,
                handle_new_window=False,
                init_settings_hook=self._make_core_webview_hook(track_primary=False),
                fullscreen_support=False,
            )
        except Exception:
            return None
        self._detached_views.append(view)
        return view

    def retranslate_ui(self) -> None:
        self.info_button.setToolTip(self.translate("pathfinder_login_notice"))
        self.back_button.setText(self.translate("pathfinder_back"))
        self.forward_button.setText(self.translate("pathfinder_forward"))
        self.reload_button.setText(self.translate("pathfinder_reload"))
        self.home_button.setText(self.translate("pathfinder_home"))
        self.retry_button.setText(self.translate("pathfinder_retry"))
        self.external_button.setText(self.translate("pathfinder_open_external"))
        self.integration_checkbox.setText(self.translate("pathfinder_integrate"))
        self.detached_checkbox.setText(self.translate("pathfinder_auto_detached"))
        if self.web_view is None and not self._probe_in_progress:
            self.missing_label.setText(self.translate("pathfinder_webview_missing"))
        self._update_status(
            "unavailable"
            if self._creation_attempted and not self._probe_ok and not self._probe_in_progress
            else None
        )
