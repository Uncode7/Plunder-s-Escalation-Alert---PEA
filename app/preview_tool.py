from __future__ import annotations

import ctypes
import os
import re
import threading
import time
import uuid
from ctypes import wintypes
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QObject, QEvent, QItemSelectionModel, QPoint, QRect, QSize, Qt, QTimer, Signal
from PySide6.QtGui import (
    QColor,
    QCloseEvent,
    QCursor,
    QGuiApplication,
    QImage,
    QKeyEvent,
    QMouseEvent,
    QPainter,
    QPen,
    QPixmap,
    QWheelEvent,
)
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .translations import translate
from .preview_policy import foreground_context_allowed, hotkey_foreground_context_allowed, inactive_eve_windows, previous_managed_window
from .preview_sharing import (
    build_crop_favorite,
    build_layout_template,
    crop_values_for_targets,
    layout_values_for_targets,
    shared_hotkey_targets,
)


IS_WINDOWS = os.name == "nt"
EVE_EXECUTABLES = {"exefile.exe", "eve.exe"}
EVE_TITLE_RE = re.compile(r"^EVE(?:\s*-\s*(?P<character>.+))?$", re.IGNORECASE)


DEFAULT_PREVIEW_SETTINGS: dict[str, object] = {
    "grid_enabled": False,
    "grid_size": 10,
    "snap_previews": True,
    "hide_login_clients": True,
    "hide_active_preview": False,
    "minimize_inactive_clients": False,
    "restore_on_activate": True,
    "hotkeys_only_when_eve_active": True,
    "cycle_next_hotkey": "Tab",
    "cycle_previous_hotkey": "Shift+Tab",
    "cycle_last_hotkey": "",
    "toggle_previews_hotkey": "",
    "previews_visible": True,
    "top_mode": "always",
    "global_width": 320,
    "global_height": 190,
    "global_opacity": 1.0,
    "active_border_enabled": True,
    "active_border_color": "#e8c24f",
    "active_border_width": 3,
    "cycle_include_custom_windows": False,
    "watchdog_enabled": False,
    "snap_distance": 14,
    "show_offline_profiles": False,
}


DEFAULT_PROFILE: dict[str, object] = {
    "enabled": True,
    "x": 30,
    "y": 90,
    "width": 320,
    "height": 190,
    "crop": {"x": 0.0, "y": 0.0, "w": 1.0, "h": 1.0},
    "zoom": 1.0,
    "hotkey": "",
    "opacity": 1.0,
    "custom_opacity": False,
    "custom_size": False,
    "show_name": True,
    "show_location": False,
    "lock_position": False,
    "lock_size": False,
    "preserve_aspect": False,
    "scale_mode": "stretch",
    "hover_zoom": 1.0,
    "border_color": "",
    "border_width": 3,
    "display_name": "",
    "cycle_order": 0,
}


TOP_MODES = (
    ("off", "preview_top_off"),
    ("always", "preview_top_always"),
    ("active_client", "preview_top_active_client"),
    ("eve_active", "preview_top_eve_pea_active"),
)

SCALE_MODES = (
    ("stretch", "preview_scale_stretch"),
    ("fit", "preview_scale_fit"),
    ("fill", "preview_scale_fill"),
)


@dataclass(frozen=True)
class EveClient:
    hwnd: int
    pid: int
    title: str
    character: str
    executable: str = ""
    is_eve: bool = True
    profile_key: str = ""



_KEY_ALIASES = {
    "ESC": "Escape",
    "ESCAPE": "Escape",
    "RETURN": "Enter",
    "ENTER": "Enter",
    "SPACE": "Space",
    "BACKSPACE": "Backspace",
    "DELETE": "Delete",
    "INSERT": "Insert",
    "PAGEUP": "PageUp",
    "PAGEDOWN": "PageDown",
    "PGUP": "PageUp",
    "PGDN": "PageDown",
    "UP": "Up",
    "DOWN": "Down",
    "LEFT": "Left",
    "RIGHT": "Right",
    "TAB": "Tab",
    "HOME": "Home",
    "END": "End",
}


_VK_TO_NAME = {
    0x08: "Backspace",
    0x09: "Tab",
    0x0D: "Enter",
    0x1B: "Escape",
    0x20: "Space",
    0x21: "PageUp",
    0x22: "PageDown",
    0x23: "End",
    0x24: "Home",
    0x25: "Left",
    0x26: "Up",
    0x27: "Right",
    0x28: "Down",
    0x2D: "Insert",
    0x2E: "Delete",
}
for _index in range(1, 25):
    _VK_TO_NAME[0x6F + _index] = f"F{_index}"
for _index in range(10):
    _VK_TO_NAME[0x60 + _index] = f"NumPad{_index}"
_VK_TO_NAME.update({
    0x6A: "NumPadMultiply",
    0x6B: "NumPadAdd",
    0x6D: "NumPadSubtract",
    0x6E: "NumPadDecimal",
    0x6F: "NumPadDivide",
})


_NAME_TO_VK: dict[str, int] = {name.casefold(): vk for vk, name in _VK_TO_NAME.items()}
for _char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    _NAME_TO_VK[_char.casefold()] = ord(_char)
for _char in "0123456789":
    _NAME_TO_VK[_char.casefold()] = ord(_char)
for _index in range(1, 25):
    _NAME_TO_VK[f"f{_index}"] = 0x6F + _index


def normalize_hotkey(text: str) -> str:
    raw_parts = [part.strip() for part in str(text or "").split("+") if part.strip()]
    if not raw_parts:
        return ""
    modifiers: list[str] = []
    key = ""
    for part in raw_parts:
        upper = part.upper().replace(" ", "")
        if upper in {"CTRL", "CONTROL"}:
            if "Ctrl" not in modifiers:
                modifiers.append("Ctrl")
        elif upper == "ALT":
            if "Alt" not in modifiers:
                modifiers.append("Alt")
        elif upper == "SHIFT":
            if "Shift" not in modifiers:
                modifiers.append("Shift")
        elif upper in {"WIN", "WINDOWS", "META", "SUPER"}:
            if "Win" not in modifiers:
                modifiers.append("Win")
        else:
            if upper.startswith("NUMPAD"):
                suffix = part.replace(" ", "")[6:]
                key = f"NumPad{suffix}"
            elif upper in _KEY_ALIASES:
                key = _KEY_ALIASES[upper]
            elif re.fullmatch(r"F(?:[1-9]|1\d|2[0-4])", upper):
                key = upper
            elif len(part) == 1:
                key = part.upper()
            else:
                key = part[:1].upper() + part[1:]
    if not key:
        return ""
    ordered = [name for name in ("Ctrl", "Alt", "Shift", "Win") if name in modifiers]
    return "+".join((*ordered, key))



def _event_key_name(event: QKeyEvent) -> str:
    key = event.key()
    if Qt.Key.Key_F1 <= key <= Qt.Key.Key_F24:
        return f"F{key - Qt.Key.Key_F1 + 1}"
    mapping = {
        Qt.Key.Key_Tab: "Tab",
        Qt.Key.Key_Backtab: "Tab",
        Qt.Key.Key_Return: "Enter",
        Qt.Key.Key_Enter: "Enter",
        Qt.Key.Key_Escape: "Escape",
        Qt.Key.Key_Space: "Space",
        Qt.Key.Key_Backspace: "Backspace",
        Qt.Key.Key_Delete: "Delete",
        Qt.Key.Key_Insert: "Insert",
        Qt.Key.Key_Home: "Home",
        Qt.Key.Key_End: "End",
        Qt.Key.Key_PageUp: "PageUp",
        Qt.Key.Key_PageDown: "PageDown",
        Qt.Key.Key_Left: "Left",
        Qt.Key.Key_Right: "Right",
        Qt.Key.Key_Up: "Up",
        Qt.Key.Key_Down: "Down",
    }
    if key in mapping:
        return mapping[key]
    text = event.text()
    if event.modifiers() & Qt.KeyboardModifier.KeypadModifier:
        if text and text in "0123456789":
            return f"NumPad{text}"
        keypad_names = {
            "+": "NumPadAdd",
            "-": "NumPadSubtract",
            "*": "NumPadMultiply",
            "/": "NumPadDivide",
            ".": "NumPadDecimal",
        }
        if text in keypad_names:
            return keypad_names[text]
    if Qt.Key.Key_0 <= key <= Qt.Key.Key_9:
        return str(key - Qt.Key.Key_0)
    if Qt.Key.Key_A <= key <= Qt.Key.Key_Z:
        return chr(ord("A") + key - Qt.Key.Key_A)
    return ""


class HotkeyCaptureEdit(QLineEdit):
    hotkeyChanged = Signal(str)

    def __init__(self, text: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._capture_prompt = "Press the desired hotkey"
        self._idle_placeholder = "Click and press a key"
        self._idle_tooltip = "Click here, then press the desired hotkey. Delete/Backspace clears it."
        self._capturing = False
        self._previous_text = ""
        self.setReadOnly(True)
        self.setText(normalize_hotkey(text))
        self.setPlaceholderText(self._idle_placeholder)
        self.setToolTip(self._idle_tooltip)

    def setCapturePrompt(self, text: str) -> None:
        self._capture_prompt = str(text or self._capture_prompt)

    def setIdleText(self, placeholder: str, tooltip: str) -> None:
        self._idle_placeholder = str(placeholder or self._idle_placeholder)
        self._idle_tooltip = str(tooltip or self._idle_tooltip)
        if not self._capturing:
            self.setPlaceholderText(self._idle_placeholder)
        self.setToolTip(self._idle_tooltip)

    def _begin_capture(self) -> None:
        if not self._capturing:
            self._previous_text = self.text()
        self._capturing = True
        self.clear()
        self.setPlaceholderText(self._capture_prompt)
        self.setStyleSheet("border:2px solid #d09632;background:#251d0f;")
        self.setFocus(Qt.FocusReason.MouseFocusReason)

    def _finish_capture(self) -> None:
        self._capturing = False
        self.setStyleSheet("")
        self.setPlaceholderText(self._idle_placeholder)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        super().mousePressEvent(event)
        self._begin_capture()
        event.accept()

    def focusOutEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        if self._capturing:
            if not self.text() and self._previous_text:
                self.setText(self._previous_text)
            self._finish_capture()
        super().focusOutEvent(event)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if not self._capturing:
            self._begin_capture()
        if event.key() in {Qt.Key.Key_Backspace, Qt.Key.Key_Delete} and not event.modifiers():
            self.clear()
            self._previous_text = ""
            self._finish_capture()
            self.hotkeyChanged.emit("")
            event.accept()
            return
        if event.key() in {
            Qt.Key.Key_Control,
            Qt.Key.Key_Shift,
            Qt.Key.Key_Alt,
            Qt.Key.Key_Meta,
        }:
            event.accept()
            return
        key_name = _event_key_name(event)
        if not key_name:
            event.accept()
            return
        modifiers = event.modifiers()
        parts: list[str] = []
        if modifiers & Qt.KeyboardModifier.ControlModifier:
            parts.append("Ctrl")
        if modifiers & Qt.KeyboardModifier.AltModifier:
            parts.append("Alt")
        if modifiers & Qt.KeyboardModifier.ShiftModifier:
            parts.append("Shift")
        if modifiers & Qt.KeyboardModifier.MetaModifier:
            parts.append("Win")
        parts.append(key_name)
        value = normalize_hotkey("+".join(parts))
        self.setText(value)
        self._previous_text = value
        self._finish_capture()
        self.hotkeyChanged.emit(value)
        event.accept()

    def event(self, event: QEvent) -> bool:
        # QWidget normally consumes Tab/Backtab for focus traversal before
        # QLineEdit.keyPressEvent sees it. Catch those keys here so Tab can be
        # configured as the next-client hotkey from the UI.
        if event.type() == QEvent.Type.KeyPress and isinstance(event, QKeyEvent):
            if event.key() in {Qt.Key.Key_Tab, Qt.Key.Key_Backtab}:
                self.keyPressEvent(event)
                return True
        return super().event(event)


class WheelSafeComboBox(QComboBox):
    """Do not let the page scroll wheel silently change a combo selection."""

    def wheelEvent(self, event: QWheelEvent) -> None:
        event.ignore()


class WheelSafeSpinBox(QSpinBox):
    def wheelEvent(self, event: QWheelEvent) -> None:
        event.ignore()


class WheelSafeDoubleSpinBox(QDoubleSpinBox):
    def wheelEvent(self, event: QWheelEvent) -> None:
        event.ignore()


class WheelSafeSlider(QSlider):
    def wheelEvent(self, event: QWheelEvent) -> None:
        event.ignore()


if IS_WINDOWS:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    dwmapi = ctypes.WinDLL("dwmapi", use_last_error=True)
    gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)

    class RECT(ctypes.Structure):
        _fields_ = [
            ("left", ctypes.c_long),
            ("top", ctypes.c_long),
            ("right", ctypes.c_long),
            ("bottom", ctypes.c_long),
        ]

    class POINT(ctypes.Structure):
        _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", wintypes.DWORD),
            ("biWidth", ctypes.c_long),
            ("biHeight", ctypes.c_long),
            ("biPlanes", wintypes.WORD),
            ("biBitCount", wintypes.WORD),
            ("biCompression", wintypes.DWORD),
            ("biSizeImage", wintypes.DWORD),
            ("biXPelsPerMeter", ctypes.c_long),
            ("biYPelsPerMeter", ctypes.c_long),
            ("biClrUsed", wintypes.DWORD),
            ("biClrImportant", wintypes.DWORD),
        ]

    class RGBQUAD(ctypes.Structure):
        _fields_ = [
            ("rgbBlue", ctypes.c_ubyte),
            ("rgbGreen", ctypes.c_ubyte),
            ("rgbRed", ctypes.c_ubyte),
            ("rgbReserved", ctypes.c_ubyte),
        ]

    class BITMAPINFO(ctypes.Structure):
        _fields_ = [
            ("bmiHeader", BITMAPINFOHEADER),
            ("bmiColors", RGBQUAD * 1),
        ]

    class DWM_THUMBNAIL_PROPERTIES(ctypes.Structure):
        _fields_ = [
            ("dwFlags", wintypes.DWORD),
            ("rcDestination", RECT),
            ("rcSource", RECT),
            ("opacity", ctypes.c_ubyte),
            ("fVisible", wintypes.BOOL),
            ("fSourceClientAreaOnly", wintypes.BOOL),
        ]

    class KBDLLHOOKSTRUCT(ctypes.Structure):
        _fields_ = [
            ("vkCode", wintypes.DWORD),
            ("scanCode", wintypes.DWORD),
            ("flags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_void_p),
        ]

    class GUITHREADINFO(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.DWORD),
            ("flags", wintypes.DWORD),
            ("hwndActive", wintypes.HWND),
            ("hwndFocus", wintypes.HWND),
            ("hwndCapture", wintypes.HWND),
            ("hwndMenuOwner", wintypes.HWND),
            ("hwndMoveSize", wintypes.HWND),
            ("hwndCaret", wintypes.HWND),
            ("rcCaret", RECT),
        ]

    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    LOWLEVELKEYBOARDPROC = ctypes.WINFUNCTYPE(
        ctypes.c_ssize_t,
        ctypes.c_int,
        wintypes.WPARAM,
        wintypes.LPARAM,
    )
    WINEVENTPROC = ctypes.WINFUNCTYPE(
        None,
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.HWND,
        ctypes.c_long,
        ctypes.c_long,
        wintypes.DWORD,
        wintypes.DWORD,
    )

    # Explicit signatures are required on 64-bit Windows. Without them ctypes
    # assumes 32-bit integer return values and can truncate HWND/HANDLE values.
    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.QueryFullProcessImageNameW.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.LPWSTR,
        ctypes.POINTER(wintypes.DWORD),
    ]
    kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    kernel32.GetModuleHandleW.restype = ctypes.c_void_p
    kernel32.GetCurrentThreadId.argtypes = []
    kernel32.GetCurrentThreadId.restype = wintypes.DWORD
    kernel32.GetCurrentProcessId.argtypes = []
    kernel32.GetCurrentProcessId.restype = wintypes.DWORD

    user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
    user32.EnumWindows.restype = wintypes.BOOL
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.IsWindow.restype = wintypes.BOOL
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.restype = ctypes.c_int
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.GetForegroundWindow.argtypes = []
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
    user32.GetAncestor.restype = wintypes.HWND
    user32.IsIconic.argtypes = [wintypes.HWND]
    user32.IsIconic.restype = wintypes.BOOL
    user32.ShowWindowAsync.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.ShowWindowAsync.restype = wintypes.BOOL
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.SetForegroundWindow.restype = wintypes.BOOL
    user32.SetActiveWindow.argtypes = [wintypes.HWND]
    user32.SetActiveWindow.restype = wintypes.HWND
    user32.SetFocus.argtypes = [wintypes.HWND]
    user32.SetFocus.restype = wintypes.HWND
<<<<<<< HEAD
    user32.GetGUIThreadInfo.argtypes = [wintypes.DWORD, ctypes.POINTER(GUITHREADINFO)]
    user32.GetGUIThreadInfo.restype = wintypes.BOOL
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
    user32.RegisterHotKey.restype = wintypes.BOOL
    user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.UnregisterHotKey.restype = wintypes.BOOL
    user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
    user32.AttachThreadInput.restype = wintypes.BOOL
    user32.SetWindowPos.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]
    user32.SetWindowPos.restype = wintypes.BOOL
    user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(RECT)]
    user32.GetClientRect.restype = wintypes.BOOL
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(RECT)]
    user32.GetWindowRect.restype = wintypes.BOOL
    user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(POINT)]
    user32.ClientToScreen.restype = wintypes.BOOL
    user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
    user32.GetAsyncKeyState.restype = ctypes.c_short
    user32.GetDC.argtypes = [wintypes.HWND]
    user32.GetDC.restype = wintypes.HDC
    user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
    user32.ReleaseDC.restype = ctypes.c_int
    user32.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, wintypes.UINT]
    user32.PrintWindow.restype = wintypes.BOOL
    user32.SetWindowsHookExW.argtypes = [
        ctypes.c_int,
        LOWLEVELKEYBOARDPROC,
        ctypes.c_void_p,
        wintypes.DWORD,
    ]
    user32.SetWindowsHookExW.restype = ctypes.c_void_p
    user32.CallNextHookEx.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int,
        wintypes.WPARAM,
        wintypes.LPARAM,
    ]
    user32.CallNextHookEx.restype = ctypes.c_ssize_t
    user32.UnhookWindowsHookEx.argtypes = [ctypes.c_void_p]
    user32.UnhookWindowsHookEx.restype = wintypes.BOOL
    user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
    user32.GetMessageW.restype = ctypes.c_int
    user32.PeekMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT, wintypes.UINT]
    user32.PeekMessageW.restype = wintypes.BOOL
    user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
    user32.TranslateMessage.restype = wintypes.BOOL
    user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
    user32.DispatchMessageW.restype = wintypes.LPARAM
    user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.PostThreadMessageW.restype = wintypes.BOOL
    user32.SetWinEventHook.argtypes = [
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HMODULE,
        WINEVENTPROC,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.DWORD,
    ]
    user32.SetWinEventHook.restype = wintypes.HANDLE
    user32.UnhookWinEvent.argtypes = [wintypes.HANDLE]
    user32.UnhookWinEvent.restype = wintypes.BOOL

    gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
    gdi32.CreateCompatibleDC.restype = wintypes.HDC
    gdi32.DeleteDC.argtypes = [wintypes.HDC]
    gdi32.DeleteDC.restype = wintypes.BOOL
    gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
    gdi32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
    gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
    gdi32.SelectObject.restype = wintypes.HGDIOBJ
    gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
    gdi32.DeleteObject.restype = wintypes.BOOL
    gdi32.BitBlt.argtypes = [
        wintypes.HDC,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.HDC,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.DWORD,
    ]
    gdi32.BitBlt.restype = wintypes.BOOL
    gdi32.GetDIBits.argtypes = [
        wintypes.HDC,
        wintypes.HBITMAP,
        wintypes.UINT,
        wintypes.UINT,
        ctypes.c_void_p,
        ctypes.POINTER(BITMAPINFO),
        wintypes.UINT,
    ]
    gdi32.GetDIBits.restype = ctypes.c_int

    dwmapi.DwmRegisterThumbnail.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.POINTER(ctypes.c_void_p),
    ]
    dwmapi.DwmRegisterThumbnail.restype = ctypes.c_long
    dwmapi.DwmUpdateThumbnailProperties.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(DWM_THUMBNAIL_PROPERTIES),
    ]
    dwmapi.DwmUpdateThumbnailProperties.restype = ctypes.c_long
    dwmapi.DwmUnregisterThumbnail.argtypes = [ctypes.c_void_p]
    dwmapi.DwmUnregisterThumbnail.restype = ctypes.c_long
    dwmapi.DwmFlush.argtypes = []
    dwmapi.DwmFlush.restype = ctypes.c_long
else:
    RECT = object  # type: ignore[assignment,misc]
    POINT = object  # type: ignore[assignment,misc]
    DWM_THUMBNAIL_PROPERTIES = object  # type: ignore[assignment,misc]
    KBDLLHOOKSTRUCT = object  # type: ignore[assignment,misc]
    GUITHREADINFO = object  # type: ignore[assignment,misc]
    BITMAPINFOHEADER = object  # type: ignore[assignment,misc]
    BITMAPINFO = object  # type: ignore[assignment,misc]
    WINEVENTPROC = object  # type: ignore[assignment,misc]


class WindowsApi:
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    SW_RESTORE = 9
    SW_MINIMIZE = 6
    HWND_TOP = 0
    HWND_TOPMOST = -1
    HWND_NOTOPMOST = -2
    SWP_NOMOVE = 0x0002
    SWP_NOSIZE = 0x0001
    SWP_NOACTIVATE = 0x0010
    GA_ROOT = 2
    DWM_TNP_RECTDESTINATION = 0x00000001
    DWM_TNP_RECTSOURCE = 0x00000002
    DWM_TNP_OPACITY = 0x00000004
    DWM_TNP_VISIBLE = 0x00000008
    DWM_TNP_SOURCECLIENTAREAONLY = 0x00000010

    @staticmethod
    def available() -> bool:
        return IS_WINDOWS

    @staticmethod
    def _process_path(pid: int) -> str:
        if not IS_WINDOWS:
            return ""
        handle = kernel32.OpenProcess(WindowsApi.PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return ""
        try:
            size = wintypes.DWORD(32768)
            buffer = ctypes.create_unicode_buffer(size.value)
            if kernel32.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(size)):
                return buffer.value
            return ""
        finally:
            kernel32.CloseHandle(handle)

    @staticmethod
    def enumerate_eve_clients() -> list[EveClient]:
        if not IS_WINDOWS:
            return []
        clients: list[EveClient] = []

        @WNDENUMPROC
        def callback(hwnd: int, _lparam: int) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return True
            buffer = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buffer, length + 1)
            title = buffer.value.strip()
            match = EVE_TITLE_RE.match(title)
            if not match:
                return True
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            process_path = WindowsApi._process_path(int(pid.value))
            executable = Path(process_path).name.casefold() if process_path else ""
            if executable and executable not in EVE_EXECUTABLES:
                return True
            character = (match.group("character") or "").strip()
            clients.append(
                EveClient(
                    int(hwnd),
                    int(pid.value),
                    title,
                    character,
                    executable,
                    True,
                    character,
                )
            )
            return True

        user32.EnumWindows(callback, 0)
        clients.sort(key=lambda item: (not bool(item.character), item.character.casefold(), item.pid))
        return clients

    @staticmethod
    def enumerate_visible_windows() -> list[EveClient]:
        """Return normal visible top-level windows for optional non-EVE previews."""
        if not IS_WINDOWS:
            return []
        current_pid = os.getpid()
        windows: list[EveClient] = []

        @WNDENUMPROC
        def callback(hwnd: int, _lparam: int) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return True
            buffer = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buffer, length + 1)
            title = buffer.value.strip()
            if not title:
                return True
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if int(pid.value) == current_pid:
                return True
            process_path = WindowsApi._process_path(int(pid.value))
            executable = Path(process_path).name if process_path else ""
            executable_folded = executable.casefold()
            if executable_folded in EVE_EXECUTABLES and EVE_TITLE_RE.match(title):
                return True
            windows.append(
                EveClient(
                    int(hwnd),
                    int(pid.value),
                    title,
                    title,
                    executable,
                    False,
                    "",
                )
            )
            return True

        user32.EnumWindows(callback, 0)
        windows.sort(key=lambda item: (item.executable.casefold(), item.title.casefold(), item.pid))
        return windows

    @staticmethod
    def is_window(hwnd: int) -> bool:
        return bool(user32.IsWindow(hwnd)) if IS_WINDOWS and hwnd else False

    @staticmethod
    def is_window_visible(hwnd: int) -> bool:
        return bool(user32.IsWindowVisible(hwnd)) if IS_WINDOWS and hwnd else False

    @staticmethod
    def foreground_window() -> int:
        if not IS_WINDOWS:
            return 0
        return int(user32.GetForegroundWindow() or 0)

    @staticmethod
    def root_window(hwnd: int) -> int:
        if not IS_WINDOWS or not hwnd:
            return int(hwnd or 0)
        return int(user32.GetAncestor(wintypes.HWND(hwnd), WindowsApi.GA_ROOT) or hwnd)

    @staticmethod
    def process_id(hwnd: int) -> int:
        if not IS_WINDOWS or not hwnd:
            return 0
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(wintypes.HWND(hwnd), ctypes.byref(pid))
        return int(pid.value)

    @staticmethod
    def current_process_id() -> int:
        if not IS_WINDOWS:
            return os.getpid()
        return int(kernel32.GetCurrentProcessId())

    @staticmethod
    def is_iconic(hwnd: int) -> bool:
        return bool(user32.IsIconic(hwnd)) if IS_WINDOWS and hwnd else False

    @staticmethod
<<<<<<< HEAD
    def activate_hotkey_window(
=======
    def activate_window(
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        hwnd: int,
        restore: bool = True,
        diagnostics: dict[str, object] | None = None,
    ) -> bool:
<<<<<<< HEAD
        """Activate a client directly from the WM_HOTKEY message thread.

        RegisterHotKey delivers WM_HOTKEY to the thread that registered it.
        Calling SetForegroundWindow from that same native message turn lets
        Windows perform its normal application activation/focus hand-off.  Do
        not AttachThreadInput or force SetFocus here: AttachThreadInput resets
        keyboard state and the extra cross-thread focus manipulation can leave
        EVE visually foreground before its own input queue is ready.
        """
        if not IS_WINDOWS or not hwnd:
            return False
        target = int(WindowsApi.root_window(hwnd) or hwnd)
        details = diagnostics if diagnostics is not None else {}
        details["target"] = target
        details["foreground_before"] = int(user32.GetForegroundWindow() or 0)
        started = time.perf_counter()
        if restore and user32.IsIconic(target):
            user32.ShowWindowAsync(target, WindowsApi.SW_RESTORE)
            details["restored"] = True
        accepted = bool(user32.SetForegroundWindow(target))
        details["set_foreground_ms"] = round((time.perf_counter() - started) * 1000.0, 3)
        foreground_after = int(user32.GetForegroundWindow() or 0)
        details["foreground_after"] = foreground_after
        details["foreground_api_accepted"] = accepted
        return int(WindowsApi.root_window(foreground_after) or foreground_after) == target

    @staticmethod
    def activate_window(
        hwnd: int,
        restore: bool = True,
        diagnostics: dict[str, object] | None = None,
    ) -> bool:
        """Transfer foreground *and keyboard focus* to a managed client immediately.

        A visible z-order switch is not enough for multibox hotkeys: Windows can
        report the target as foreground while keyboard focus still belongs to
        the previous input queue. PEARL therefore joins the relevant input
        queues first, performs SetForegroundWindow + SetActiveWindow + SetFocus
        as one short native transaction, verifies the target GUI thread, and
        detaches immediately. No sleeps, retries on timers or BringWindowToTop
        are used.
        """
        if not IS_WINDOWS or not hwnd:
            return False
=======
        """Activate a managed client without the blocking z-order call.

        PEARL 1.0.6 follows the proven EVE-O Preview activation shape:
        SetForegroundWindow + SetFocus, with ShowWindowAsync for minimized
        clients. If Windows still denies foreground ownership, the fallback
        temporarily joins both the current foreground and target input queues,
        retries foreground/focus, and detaches immediately. BringWindowToTop is
        intentionally absent because logs showed that single call blocking for
        up to 15.26 seconds.
        """
        if not IS_WINDOWS or not hwnd:
            return False
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

        target = int(WindowsApi.root_window(hwnd) or hwnd)
        details = diagnostics if diagnostics is not None else {}
        details["target"] = target
        foreground_before = int(user32.GetForegroundWindow() or 0)
        details["foreground_before"] = foreground_before
<<<<<<< HEAD
=======
        if int(WindowsApi.root_window(foreground_before) or foreground_before) == target:
            details["already_foreground"] = True
            details["foreground_after"] = foreground_before
            return True
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

        def timed(name: str, callback):  # type: ignore[no-untyped-def]
            started = time.perf_counter()
            try:
                return callback()
            finally:
                details[f"{name}_ms"] = round((time.perf_counter() - started) * 1000.0, 3)

        if restore and user32.IsIconic(target):
            details["restored"] = True
            timed("restore_async", lambda: user32.ShowWindowAsync(target, WindowsApi.SW_RESTORE))

<<<<<<< HEAD
        current_thread = int(kernel32.GetCurrentThreadId())
        foreground = int(user32.GetForegroundWindow() or 0)
=======
        accepted_fast = bool(timed("set_foreground_fast", lambda: user32.SetForegroundWindow(target)))
        # EVE-O Preview has long used SetForegroundWindow + SetFocus. SetFocus
        # itself was consistently sub-millisecond in the user's freeze logs; the
        # pathological wait was BringWindowToTop, which remains forbidden.
        timed("set_focus_fast", lambda: user32.SetFocus(target))
        foreground_after_fast = int(user32.GetForegroundWindow() or 0)
        details["foreground_after_fast"] = foreground_after_fast
        details["fast_api_accepted"] = accepted_fast
        if int(WindowsApi.root_window(foreground_after_fast) or foreground_after_fast) == target:
            details["fast_path"] = True
            details["foreground_after"] = foreground_after_fast
            return True

        details["fast_path"] = False
        details["fallback_used"] = True
        foreground = int(user32.GetForegroundWindow() or 0)
        current_thread = int(kernel32.GetCurrentThreadId())
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        foreground_pid = wintypes.DWORD()
        target_pid = wintypes.DWORD()
        foreground_thread = (
            int(user32.GetWindowThreadProcessId(foreground, ctypes.byref(foreground_pid)) or 0)
<<<<<<< HEAD
            if foreground else 0
        )
        target_thread = int(user32.GetWindowThreadProcessId(target, ctypes.byref(target_pid)) or 0)
        details["foreground_thread"] = foreground_thread
        details["target_thread"] = target_thread

        # Preserve the target thread's own focus window when available. EVE may
        # keep keyboard focus on a child/render surface rather than the top-level
        # client HWND; forcing focus to the frame can produce a visible switch
        # followed by a short interval where gameplay keys are rejected.
        preferred_focus = target
        if target_thread:
            gui_before = GUITHREADINFO()
            gui_before.cbSize = ctypes.sizeof(GUITHREADINFO)
            if bool(timed("get_gui_thread_info_before", lambda: user32.GetGUIThreadInfo(target_thread, ctypes.byref(gui_before)))):
                candidate = int(gui_before.hwndFocus or 0)
                candidate_root = int(WindowsApi.root_window(candidate) or candidate) if candidate else 0
                if candidate and candidate_root == target and bool(user32.IsWindow(candidate)):
                    preferred_focus = candidate
        details["preferred_focus"] = preferred_focus

        attached_foreground = False
        attached_target = False
        target_gui_focus = 0
        target_gui_active = 0
        accepted_foreground = False
        try:
            if foreground_thread and foreground_thread != current_thread:
                attached_foreground = bool(
                    timed(
                        "attach_foreground",
                        lambda: user32.AttachThreadInput(current_thread, foreground_thread, True),
                    )
                )
                details["attached_foreground"] = attached_foreground
            if target_thread and target_thread not in {current_thread, foreground_thread}:
                attached_target = bool(
                    timed(
                        "attach_target",
                        lambda: user32.AttachThreadInput(current_thread, target_thread, True),
                    )
                )
                details["attached_target"] = attached_target

            accepted_foreground = bool(
                timed("set_foreground", lambda: user32.SetForegroundWindow(target))
            )
            timed("set_active", lambda: user32.SetActiveWindow(target))
            timed("set_focus", lambda: user32.SetFocus(preferred_focus))

            if target_thread:
                gui = GUITHREADINFO()
                gui.cbSize = ctypes.sizeof(GUITHREADINFO)
                if bool(timed("get_gui_thread_info", lambda: user32.GetGUIThreadInfo(target_thread, ctypes.byref(gui)))):
                    target_gui_focus = int(gui.hwndFocus or 0)
                    target_gui_active = int(gui.hwndActive or 0)
        finally:
            if attached_target:
                timed(
                    "detach_target",
                    lambda: user32.AttachThreadInput(current_thread, target_thread, False),
                )
            if attached_foreground:
                timed(
                    "detach_foreground",
                    lambda: user32.AttachThreadInput(current_thread, foreground_thread, False),
                )

        foreground_after = int(user32.GetForegroundWindow() or 0)
        foreground_root = int(WindowsApi.root_window(foreground_after) or foreground_after)
        focus_root = int(WindowsApi.root_window(target_gui_focus) or target_gui_focus) if target_gui_focus else 0
        active_root = int(WindowsApi.root_window(target_gui_active) or target_gui_active) if target_gui_active else 0
        details["foreground_after"] = foreground_after
        details["target_gui_focus"] = target_gui_focus
        details["target_gui_active"] = target_gui_active
        details["foreground_api_accepted"] = accepted_foreground
        details["focus_confirmed"] = bool(focus_root == target or active_root == target)
        return foreground_root == target and bool(focus_root == target or active_root == target)
=======
            if foreground
            else 0
        )
        target_thread = int(
            user32.GetWindowThreadProcessId(target, ctypes.byref(target_pid)) or 0
        )

        attached_foreground = False
        attached_target = False
        try:
            if foreground_thread and foreground_thread != current_thread:
                attach_started = time.perf_counter()
                attached_foreground = bool(user32.AttachThreadInput(current_thread, foreground_thread, True))
                details["attach_foreground_ms"] = round((time.perf_counter() - attach_started) * 1000.0, 3)
                details["attached_foreground"] = attached_foreground
            if target_thread and target_thread not in {current_thread, foreground_thread}:
                attach_started = time.perf_counter()
                attached_target = bool(user32.AttachThreadInput(current_thread, target_thread, True))
                details["attach_target_ms"] = round((time.perf_counter() - attach_started) * 1000.0, 3)
                details["attached_target"] = attached_target

            accepted_attached = bool(
                timed("set_foreground_attached", lambda: user32.SetForegroundWindow(target))
            )
            timed("set_focus_attached", lambda: user32.SetFocus(target))
            details["attached_api_accepted"] = accepted_attached
        finally:
            if attached_target:
                detach_started = time.perf_counter()
                user32.AttachThreadInput(current_thread, target_thread, False)
                details["detach_target_ms"] = round((time.perf_counter() - detach_started) * 1000.0, 3)
            if attached_foreground:
                detach_started = time.perf_counter()
                user32.AttachThreadInput(current_thread, foreground_thread, False)
                details["detach_foreground_ms"] = round((time.perf_counter() - detach_started) * 1000.0, 3)

        foreground_after = int(user32.GetForegroundWindow() or 0)
        details["foreground_after"] = foreground_after
        return int(WindowsApi.root_window(foreground_after) or foreground_after) == target
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

    @staticmethod
    def minimize_window(hwnd: int) -> None:
        if IS_WINDOWS and hwnd:
            user32.ShowWindowAsync(hwnd, WindowsApi.SW_MINIMIZE)

    @staticmethod
    def begin_window_move(hwnd: int) -> bool:
        if not IS_WINDOWS or not hwnd:
            return False
        try:
            user32.ReleaseCapture()
            user32.SendMessageW(int(hwnd), 0x00A1, 2, 0)  # WM_NCLBUTTONDOWN / HTCAPTION
            return True
        except (AttributeError, OSError, TypeError, ValueError):
            return False

    @staticmethod
    def begin_window_resize(hwnd: int) -> bool:
        if not IS_WINDOWS or not hwnd:
            return False
        try:
            user32.ReleaseCapture()
            user32.SendMessageW(int(hwnd), 0x00A1, 17, 0)  # HTBOTTOMRIGHT
            return True
        except (AttributeError, OSError, TypeError, ValueError):
            return False

    @staticmethod
    def set_topmost(hwnd: int, enabled: bool) -> None:
        if not IS_WINDOWS or not hwnd:
            return
        user32.SetWindowPos(
            hwnd,
            WindowsApi.HWND_TOPMOST if enabled else WindowsApi.HWND_NOTOPMOST,
            0,
            0,
            0,
            0,
            WindowsApi.SWP_NOMOVE | WindowsApi.SWP_NOSIZE | WindowsApi.SWP_NOACTIVATE,
        )

    @staticmethod
    def raise_no_activate(hwnd: int, topmost: bool = False) -> None:
        if not IS_WINDOWS or not hwnd:
            return
        user32.SetWindowPos(
            hwnd,
            WindowsApi.HWND_TOPMOST if topmost else WindowsApi.HWND_TOP,
            0, 0, 0, 0,
            WindowsApi.SWP_NOMOVE | WindowsApi.SWP_NOSIZE | WindowsApi.SWP_NOACTIVATE,
        )

    @staticmethod
    def client_size(hwnd: int) -> tuple[int, int]:
        if not IS_WINDOWS or not hwnd:
            return (0, 0)
        rect = RECT()
        if not user32.GetClientRect(hwnd, ctypes.byref(rect)):
            return (0, 0)
        return (max(0, rect.right - rect.left), max(0, rect.bottom - rect.top))

    @staticmethod
    def client_origin(hwnd: int) -> tuple[int, int]:
        if not IS_WINDOWS or not hwnd:
            return (0, 0)
        point = POINT(0, 0)
        if not user32.ClientToScreen(hwnd, ctypes.byref(point)):
            return (0, 0)
        return (int(point.x), int(point.y))


class DwmThumbnail:
    def __init__(self, destination_hwnd: int, source_hwnd: int) -> None:
        self.destination_hwnd = int(destination_hwnd)
        self.source_hwnd = int(source_hwnd)
        self.handle = ctypes.c_void_p()
        self.registered = False
        if IS_WINDOWS and self.destination_hwnd and self.source_hwnd:
            result = dwmapi.DwmRegisterThumbnail(
                wintypes.HWND(self.destination_hwnd),
                wintypes.HWND(self.source_hwnd),
                ctypes.byref(self.handle),
            )
            self.registered = result == 0 and bool(self.handle.value)

    def update(
        self,
        destination: QRect,
        source: QRect,
        opacity: float = 1.0,
        visible: bool = True,
    ) -> bool:
        if not self.registered or not IS_WINDOWS:
            return False
        properties = DWM_THUMBNAIL_PROPERTIES()
        properties.dwFlags = (
            WindowsApi.DWM_TNP_RECTDESTINATION
            | WindowsApi.DWM_TNP_RECTSOURCE
            | WindowsApi.DWM_TNP_OPACITY
            | WindowsApi.DWM_TNP_VISIBLE
            | WindowsApi.DWM_TNP_SOURCECLIENTAREAONLY
        )
        properties.rcDestination = RECT(
            destination.left(), destination.top(), destination.right() + 1, destination.bottom() + 1
        )
        properties.rcSource = RECT(source.left(), source.top(), source.right() + 1, source.bottom() + 1)
        properties.opacity = max(0, min(255, round(float(opacity) * 255)))
        properties.fVisible = bool(visible)
        properties.fSourceClientAreaOnly = True
        result = dwmapi.DwmUpdateThumbnailProperties(self.handle, ctypes.byref(properties))
        if result != 0:
            self.registered = False
            return False
        return True

    def close(self) -> None:
        if self.handle.value and IS_WINDOWS:
            try:
                dwmapi.DwmUnregisterThumbnail(self.handle)
            finally:
                self.registered = False
                self.handle = ctypes.c_void_p()

    def __del__(self) -> None:
        self.close()


class GlobalKeyboardHook(QWidget):
    """Global Preview hotkeys with EVE-O style RegisterHotKey delivery.

    RegisterHotKey/WM_HOTKEY is the primary path because Windows treats it as a
    genuine global hotkey message and EVE-O Preview has used this mechanism for
    years. Registration is dynamically enabled only while the configured PEARL/
    EVE context is active, so keys such as Tab/NumPad remain untouched in other
    applications. A low-level hook is retained only for keys Windows refuses to
    register; it runs on the same dedicated message-loop thread and never calls
    Qt directly.
    """

    hotkeyPressed = Signal(str)
    hotkeyWindowActivated = Signal(str, object, object)

    WM_KEYDOWN = 0x0100
    WM_KEYUP = 0x0101
    WM_SYSKEYDOWN = 0x0104
    WM_SYSKEYUP = 0x0105
    WM_HOTKEY = 0x0312
    WM_QUIT = 0x0012
    WM_REFRESH = 0x8000 + 0x156
    WH_KEYBOARD_LL = 13
    HC_ACTION = 0
    MOD_ALT = 0x0001
    MOD_CONTROL = 0x0002
    MOD_SHIFT = 0x0004
    MOD_WIN = 0x0008
    MOD_NOREPEAT = 0x4000
    HOTKEY_ID_BASE = 0xA100

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.hide()
        self._hook = None
        self._callback = None
        self._pressed: set[int] = set()
        self._last_fire: dict[str, float] = {}
        self._thread: threading.Thread | None = None
        self._thread_id = 0
        self._ready = threading.Event()
        self._snapshot_lock = threading.Lock()
        self._snapshot_hotkeys: frozenset[str] = frozenset()
        self._snapshot_only_when_context = True
        self._snapshot_has_clients = False
        self._snapshot_eve_pids: frozenset[int] = frozenset()
        self._snapshot_eve_roots: frozenset[int] = frozenset()
        self._snapshot_custom_roots: frozenset[int] = frozenset()
<<<<<<< HEAD
        self._snapshot_direct_targets: dict[str, tuple[int, ...]] = {}
        self._snapshot_cycle_targets: tuple[int, ...] = ()
        self._snapshot_cycle_next = ""
        self._snapshot_cycle_previous = ""
        self._snapshot_restore_on_activate = True
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        self._snapshot_process_id = int(kernel32.GetCurrentProcessId()) if IS_WINDOWS else 0
        self._registered_ids: dict[int, str] = {}
        self._fallback_hotkeys: frozenset[str] = frozenset()
        if IS_WINDOWS:
            self.install()

    def update_snapshot(
        self,
        hotkeys: set[str],
        *,
        only_when_context: bool,
        has_clients: bool,
        eve_pids: set[int],
        eve_roots: set[int],
        custom_roots: set[int],
<<<<<<< HEAD
        direct_targets: dict[str, tuple[int, ...]] | None = None,
        cycle_targets: tuple[int, ...] = (),
        cycle_next: str = "",
        cycle_previous: str = "",
        restore_on_activate: bool = True,
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    ) -> None:
        with self._snapshot_lock:
            self._snapshot_hotkeys = frozenset(normalize_hotkey(value) for value in hotkeys if value)
            self._snapshot_only_when_context = bool(only_when_context)
            self._snapshot_has_clients = bool(has_clients)
            self._snapshot_eve_pids = frozenset(int(pid) for pid in eve_pids if int(pid) > 0)
            self._snapshot_eve_roots = frozenset(int(hwnd) for hwnd in eve_roots if int(hwnd) > 0)
            self._snapshot_custom_roots = frozenset(int(hwnd) for hwnd in custom_roots if int(hwnd) > 0)
<<<<<<< HEAD
            self._snapshot_direct_targets = {
                normalize_hotkey(key): tuple(int(hwnd) for hwnd in values if int(hwnd) > 0)
                for key, values in (direct_targets or {}).items()
                if normalize_hotkey(key)
            }
            self._snapshot_cycle_targets = tuple(int(hwnd) for hwnd in cycle_targets if int(hwnd) > 0)
            self._snapshot_cycle_next = normalize_hotkey(cycle_next)
            self._snapshot_cycle_previous = normalize_hotkey(cycle_previous)
            self._snapshot_restore_on_activate = bool(restore_on_activate)
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        self.refresh_context()

    def refresh_context(self, _foreground: int = 0) -> None:
        if IS_WINDOWS and self._thread_id:
            user32.PostThreadMessageW(self._thread_id, self.WM_REFRESH, 0, 0)

    @staticmethod
    def _modifier_down(vk: int) -> bool:
        return bool(user32.GetAsyncKeyState(vk) & 0x8000) if IS_WINDOWS else False

    @staticmethod
    def _canonical_from_vk(vk: int) -> str:
        key = _VK_TO_NAME.get(vk)
        if key is None:
            if 0x30 <= vk <= 0x39 or 0x41 <= vk <= 0x5A:
                key = chr(vk)
            else:
                return ""
        parts: list[str] = []
        if GlobalKeyboardHook._modifier_down(0x11):
            parts.append("Ctrl")
        if GlobalKeyboardHook._modifier_down(0x12):
            parts.append("Alt")
        if GlobalKeyboardHook._modifier_down(0x10):
            parts.append("Shift")
        if GlobalKeyboardHook._modifier_down(0x5B) or GlobalKeyboardHook._modifier_down(0x5C):
            parts.append("Win")
        parts.append(key)
        return normalize_hotkey("+".join(parts))

    @staticmethod
    def _native_hotkey(value: str) -> tuple[int, int] | None:
        normalized = normalize_hotkey(value)
        parts = [part for part in normalized.split("+") if part]
        if not parts:
            return None
        modifiers = GlobalKeyboardHook.MOD_NOREPEAT
        key_name = parts[-1]
        for part in parts[:-1]:
            if part == "Ctrl":
                modifiers |= GlobalKeyboardHook.MOD_CONTROL
            elif part == "Alt":
                modifiers |= GlobalKeyboardHook.MOD_ALT
            elif part == "Shift":
                modifiers |= GlobalKeyboardHook.MOD_SHIFT
            elif part == "Win":
                modifiers |= GlobalKeyboardHook.MOD_WIN
        vk = int(_NAME_TO_VK.get(key_name.casefold(), 0) or 0)
        return (modifiers, vk) if vk else None

    def _snapshot_allows(self, hotkey: str) -> bool:
        with self._snapshot_lock:
            hotkeys = self._snapshot_hotkeys
            only_when_context = self._snapshot_only_when_context
            has_clients = self._snapshot_has_clients
            eve_pids = self._snapshot_eve_pids
            eve_roots = self._snapshot_eve_roots
            custom_roots = self._snapshot_custom_roots
            own_pid = self._snapshot_process_id
        if hotkey not in hotkeys or not has_clients:
            return False
        if not only_when_context:
            return True
        foreground = int(user32.GetForegroundWindow() or 0)
        if not foreground:
            return False
        root = int(user32.GetAncestor(foreground, WindowsApi.GA_ROOT) or foreground)
        minimized = bool(user32.IsIconic(root))
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(root, ctypes.byref(pid))
        return hotkey_foreground_context_allowed(
            root,
            int(pid.value),
            own_pid,
            eve_roots,
            eve_pids,
            custom_roots,
            foreground_minimized=minimized,
        )

    def _context_active(self) -> bool:
        with self._snapshot_lock:
            hotkeys = self._snapshot_hotkeys
            only_when_context = self._snapshot_only_when_context
            has_clients = self._snapshot_has_clients
            eve_pids = self._snapshot_eve_pids
            eve_roots = self._snapshot_eve_roots
            custom_roots = self._snapshot_custom_roots
            own_pid = self._snapshot_process_id
        if not hotkeys or not has_clients:
            return False
        if not only_when_context:
            return True
        foreground = int(user32.GetForegroundWindow() or 0)
        if not foreground:
            return False
        root = int(user32.GetAncestor(foreground, WindowsApi.GA_ROOT) or foreground)
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(root, ctypes.byref(pid))
        return hotkey_foreground_context_allowed(
            root, int(pid.value), own_pid, eve_roots, eve_pids, custom_roots,
            foreground_minimized=bool(user32.IsIconic(root)),
        )

    def _unregister_all(self) -> None:
        for hotkey_id in tuple(self._registered_ids):
            user32.UnregisterHotKey(None, int(hotkey_id))
        self._registered_ids.clear()

    def _apply_registrations(self) -> None:
        import logging
        logger = logging.getLogger("pearl.preview")
        self._unregister_all()
        self._fallback_hotkeys = frozenset()
        if not self._context_active():
            return
        with self._snapshot_lock:
            hotkeys = sorted(self._snapshot_hotkeys)
        failed: set[str] = set()
        for index, hotkey in enumerate(hotkeys):
            native = self._native_hotkey(hotkey)
            hotkey_id = self.HOTKEY_ID_BASE + index
            if native is None:
                failed.add(hotkey)
                continue
            modifiers, vk = native
            ctypes.set_last_error(0)
            if bool(user32.RegisterHotKey(None, hotkey_id, modifiers, vk)):
                self._registered_ids[hotkey_id] = hotkey
            else:
                failed.add(hotkey)
                logger.warning(
                    "Preview RegisterHotKey failed; using low-level fallback (hotkey=%s, error=%s)",
                    hotkey, ctypes.get_last_error(),
                )
        self._fallback_hotkeys = frozenset(failed)

<<<<<<< HEAD
    @staticmethod
    def _next_target(targets: tuple[int, ...], direction: int) -> tuple[int, int]:
        if not targets:
            return (0, 0)
        current = int(user32.GetForegroundWindow() or 0)
        current_root = int(WindowsApi.root_window(current) or current)
        roots = tuple(int(WindowsApi.root_window(hwnd) or hwnd) for hwnd in targets)
        try:
            current_index = roots.index(current_root)
            target_index = (current_index + direction) % len(targets)
        except ValueError:
            target_index = 0 if direction > 0 else len(targets) - 1
        return (int(targets[target_index]), current_root)

    def _native_window_target(self, hotkey: str) -> tuple[int, int, str, bool]:
        with self._snapshot_lock:
            direct = tuple(self._snapshot_direct_targets.get(hotkey, ()))
            cycle_targets = tuple(self._snapshot_cycle_targets)
            cycle_next = self._snapshot_cycle_next
            cycle_previous = self._snapshot_cycle_previous
            restore = self._snapshot_restore_on_activate
        if direct:
            target, previous = self._next_target(direct, 1)
            return (target, previous, "hotkey:shared", restore)
        if hotkey == cycle_next and cycle_targets:
            target, previous = self._next_target(cycle_targets, 1)
            return (target, previous, "hotkey:cycle", restore)
        if hotkey == cycle_previous and cycle_targets:
            target, previous = self._next_target(cycle_targets, -1)
            return (target, previous, "hotkey:cycle", restore)
        return (0, 0, "", restore)

=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    def _fire(self, hotkey: str, source: str) -> None:
        if not hotkey or not self._snapshot_allows(hotkey):
            return
        now = time.monotonic()
        if now - self._last_fire.get(hotkey, 0.0) <= 0.12:
            return
        self._last_fire[hotkey] = now
        import logging
<<<<<<< HEAD
        logger = logging.getLogger("pearl.preview")
        logger.info(
            "Preview global hotkey received (hotkey=%s, delivery=%s)", hotkey, source
        )
        # Keep the entire critical switch inside the WM_HOTKEY message turn.
        # Qt receives only the post-switch notification; it is no longer in the
        # path between the physical key press and EVE becoming foreground.
        if source == "wm_hotkey":
            target, previous, dispatch_source, restore = self._native_window_target(hotkey)
            if target:
                diagnostics: dict[str, object] = {}
                if WindowsApi.activate_hotkey_window(target, restore, diagnostics):
                    logger.info(
                        "Preview native hotkey activation confirmed (target=%s, previous=%s, source=%s, set_foreground_ms=%s)",
                        target, previous, dispatch_source, diagnostics.get("set_foreground_ms"),
                    )
                    self.hotkeyWindowActivated.emit(dispatch_source, int(target), int(previous))
                    return
                logger.warning(
                    "Preview native hotkey activation was not confirmed; using Qt fallback (target=%s, previous=%s, source=%s, foreground=%s)",
                    target, previous, dispatch_source, diagnostics.get("foreground_after"),
                )
=======
        logging.getLogger("pearl.preview").info(
            "Preview global hotkey received (hotkey=%s, delivery=%s)", hotkey, source
        )
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        self.hotkeyPressed.emit(hotkey)

    def install(self) -> None:
        if not IS_WINDOWS or (self._thread is not None and self._thread.is_alive()):
            return
        self._ready.clear()
        self._thread = threading.Thread(target=self._hotkey_thread_main, name="PEARL-HotkeyThread", daemon=True)
        self._thread.start()
        self._ready.wait(timeout=1.0)

    def _hotkey_thread_main(self) -> None:
        self._thread_id = int(kernel32.GetCurrentThreadId())
        message = wintypes.MSG()
        # Explicitly create the thread message queue before update_snapshot can
        # PostThreadMessage(WM_REFRESH).
        user32.PeekMessageW(ctypes.byref(message), None, 0, 0, 0)

        @LOWLEVELKEYBOARDPROC
        def callback(code: int, wparam: int, lparam: int) -> int:
            if code == self.HC_ACTION and self._fallback_hotkeys:
                data = ctypes.cast(lparam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                vk = int(data.vkCode)
                if wparam in {self.WM_KEYUP, self.WM_SYSKEYUP}:
                    self._pressed.discard(vk)
                elif wparam in {self.WM_KEYDOWN, self.WM_SYSKEYDOWN}:
                    if vk not in {0x10, 0x11, 0x12, 0x5B, 0x5C} and vk not in self._pressed:
                        self._pressed.add(vk)
                        text = self._canonical_from_vk(vk)
                        if text in self._fallback_hotkeys and self._snapshot_allows(text):
                            self._fire(text, "low-level-fallback")
                            return 1
            return user32.CallNextHookEx(self._hook or 0, code, wparam, lparam)

        self._callback = callback
        module = kernel32.GetModuleHandleW(None)
        self._hook = user32.SetWindowsHookExW(self.WH_KEYBOARD_LL, callback, module, 0)
        self._apply_registrations()
        self._ready.set()
        try:
            while user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
                if int(message.message) == self.WM_REFRESH:
                    self._apply_registrations()
                    continue
                if int(message.message) == self.WM_HOTKEY:
                    hotkey = self._registered_ids.get(int(message.wParam), "")
                    if hotkey:
                        self._fire(hotkey, "wm_hotkey")
                    continue
                user32.TranslateMessage(ctypes.byref(message))
                user32.DispatchMessageW(ctypes.byref(message))
        finally:
            self._unregister_all()
            if self._hook:
                user32.UnhookWindowsHookEx(self._hook)
            self._hook = None
            self._callback = None
            self._thread_id = 0
            self._pressed.clear()
            self._fallback_hotkeys = frozenset()

    def uninstall(self) -> None:
        if IS_WINDOWS and self._thread_id:
            user32.PostThreadMessageW(self._thread_id, self.WM_QUIT, 0, 0)
        thread = self._thread
        if thread is not None and thread.is_alive() and thread is not threading.current_thread():
            thread.join(timeout=1.0)
        self._thread = None
        self._hook = None
        self._callback = None
        self._thread_id = 0
        self._pressed.clear()
        self._registered_ids.clear()
        self._fallback_hotkeys = frozenset()

    def closeEvent(self, event: QCloseEvent) -> None:
        self.uninstall()
        super().closeEvent(event)


class CropCanvas(QWidget):
    selectionChanged = Signal(dict)

    HANDLE_SIZE = 8

    def __init__(self, pixmap: QPixmap, crop: dict[str, float], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.pixmap = pixmap
        self.crop = self._clean_crop(crop)
        self._drag_mode = ""
        self._drag_handle = ""
        self._drag_start: QPoint | None = None
        self._start_rect: QRect | None = None
        self.setMinimumSize(640, 360)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def set_pixmap(self, pixmap: QPixmap) -> None:
        if not pixmap.isNull():
            self.pixmap = pixmap
            self.update()

    @staticmethod
    def _clean_crop(crop: dict[str, float]) -> dict[str, float]:
        x = max(0.0, min(0.99, float(crop.get("x", 0.0))))
        y = max(0.0, min(0.99, float(crop.get("y", 0.0))))
        w = max(0.01, min(1.0 - x, float(crop.get("w", 1.0))))
        h = max(0.01, min(1.0 - y, float(crop.get("h", 1.0))))
        return {"x": x, "y": y, "w": w, "h": h}

    def image_rect(self) -> QRect:
        if self.pixmap.isNull():
            return self.rect().adjusted(8, 8, -8, -8)
        size = self.pixmap.size()
        size.scale(self.rect().size() - QSize(16, 16), Qt.AspectRatioMode.KeepAspectRatio)
        x = (self.width() - size.width()) // 2
        y = (self.height() - size.height()) // 2
        return QRect(x, y, size.width(), size.height())

    def crop_rect(self) -> QRect:
        image = self.image_rect()
        return QRect(
            image.x() + round(self.crop["x"] * image.width()),
            image.y() + round(self.crop["y"] * image.height()),
            max(4, round(self.crop["w"] * image.width())),
            max(4, round(self.crop["h"] * image.height())),
        ).intersected(image)

    def _rect_to_crop(self, rect: QRect) -> dict[str, float]:
        image = self.image_rect()
        clean = rect.normalized().intersected(image)
        return self._clean_crop({
            "x": (clean.left() - image.left()) / max(1, image.width()),
            "y": (clean.top() - image.top()) / max(1, image.height()),
            "w": clean.width() / max(1, image.width()),
            "h": clean.height() / max(1, image.height()),
        })

    def set_crop(self, crop: dict[str, float], emit: bool = True) -> None:
        self.crop = self._clean_crop(crop)
        if emit:
            self.selectionChanged.emit(dict(self.crop))
        self.update()

    def _handles(self) -> dict[str, QPoint]:
        rect = self.crop_rect()
        return {
            "nw": rect.topLeft(),
            "n": QPoint(rect.center().x(), rect.top()),
            "ne": rect.topRight(),
            "e": QPoint(rect.right(), rect.center().y()),
            "se": rect.bottomRight(),
            "s": QPoint(rect.center().x(), rect.bottom()),
            "sw": rect.bottomLeft(),
            "w": QPoint(rect.left(), rect.center().y()),
        }

    def _hit_test(self, point: QPoint) -> tuple[str, str]:
        radius = self.HANDLE_SIZE + 3
        for name, center in self._handles().items():
            if QRect(center.x() - radius, center.y() - radius, radius * 2, radius * 2).contains(point):
                return ("resize", name)
        if self.crop_rect().contains(point):
            return ("move", "")
        if self.image_rect().contains(point):
            return ("new", "")
        return ("", "")

    @staticmethod
    def _cursor_for(mode: str, handle: str) -> Qt.CursorShape:
        if mode == "move":
            return Qt.CursorShape.SizeAllCursor
        if mode != "resize":
            return Qt.CursorShape.CrossCursor
        if handle in {"nw", "se"}:
            return Qt.CursorShape.SizeFDiagCursor
        if handle in {"ne", "sw"}:
            return Qt.CursorShape.SizeBDiagCursor
        if handle in {"n", "s"}:
            return Qt.CursorShape.SizeVerCursor
        return Qt.CursorShape.SizeHorCursor

    def paintEvent(self, _event) -> None:  # type: ignore[no-untyped-def]
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#0b120e"))
        image = self.image_rect()
        if self.pixmap.isNull():
            painter.setPen(QColor("#9aa9a0"))
            painter.drawText(image, Qt.AlignmentFlag.AlignCenter, getattr(self, "empty_text", "Preview image unavailable"))
        else:
            painter.drawPixmap(image, self.pixmap)
        overlay = QColor(0, 0, 0, 145)
        selected = self.crop_rect().intersected(image)
        painter.fillRect(QRect(image.left(), image.top(), image.width(), max(0, selected.top() - image.top())), overlay)
        painter.fillRect(QRect(image.left(), selected.bottom() + 1, image.width(), max(0, image.bottom() - selected.bottom())), overlay)
        painter.fillRect(QRect(image.left(), selected.top(), max(0, selected.left() - image.left()), selected.height()), overlay)
        painter.fillRect(QRect(selected.right() + 1, selected.top(), max(0, image.right() - selected.right()), selected.height()), overlay)
        painter.setPen(QPen(QColor("#ffd45c"), 2))
        painter.drawRect(selected)
        for point in self._handles().values():
            handle = QRect(
                point.x() - self.HANDLE_SIZE // 2,
                point.y() - self.HANDLE_SIZE // 2,
                self.HANDLE_SIZE,
                self.HANDLE_SIZE,
            )
            painter.fillRect(handle, QColor("#ffd45c"))
            painter.setPen(QColor("#161b16"))
            painter.drawRect(handle)
        painter.setPen(QColor("#f5f6f2"))
        painter.drawText(
            selected.adjusted(8, 8, -8, -8),
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft,
            getattr(self, "hint_text", "Drag inside to move · drag handles to resize"),
        )

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return
        point = event.position().toPoint()
        mode, handle = self._hit_test(point)
        if not mode:
            return
        self.setFocus()
        self._drag_mode = mode
        self._drag_handle = handle
        self._drag_start = point
        self._start_rect = self.crop_rect()
        if mode == "new":
            self._start_rect = QRect(point, point)
        event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        point = event.position().toPoint()
        if self._drag_start is None or self._start_rect is None:
            mode, handle = self._hit_test(point)
            self.setCursor(QCursor(self._cursor_for(mode, handle)))
            return
        image = self.image_rect()
        delta = point - self._drag_start
        rect = QRect(self._start_rect)
        if self._drag_mode == "new":
            rect = QRect(self._drag_start, point).normalized()
        elif self._drag_mode == "move":
            rect.translate(delta)
            if rect.left() < image.left():
                rect.moveLeft(image.left())
            if rect.top() < image.top():
                rect.moveTop(image.top())
            if rect.right() > image.right():
                rect.moveRight(image.right())
            if rect.bottom() > image.bottom():
                rect.moveBottom(image.bottom())
        elif self._drag_mode == "resize":
            handle = self._drag_handle
            if "w" in handle:
                rect.setLeft(min(point.x(), rect.right() - 7))
            if "e" in handle:
                rect.setRight(max(point.x(), rect.left() + 7))
            if "n" in handle:
                rect.setTop(min(point.y(), rect.bottom() - 7))
            if "s" in handle:
                rect.setBottom(max(point.y(), rect.top() + 7))
            if handle == "n":
                rect.setTop(min(point.y(), rect.bottom() - 7))
            elif handle == "s":
                rect.setBottom(max(point.y(), rect.top() + 7))
            elif handle == "w":
                rect.setLeft(min(point.x(), rect.right() - 7))
            elif handle == "e":
                rect.setRight(max(point.x(), rect.left() + 7))
        rect = rect.normalized().intersected(image)
        if rect.width() >= 8 and rect.height() >= 8:
            self.set_crop(self._rect_to_crop(rect))
        event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self._drag_start is not None:
            self._drag_mode = ""
            self._drag_handle = ""
            self._drag_start = None
            self._start_rect = None
            event.accept()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        arrows = {
            Qt.Key.Key_Left: (-1, 0),
            Qt.Key.Key_Right: (1, 0),
            Qt.Key.Key_Up: (0, -1),
            Qt.Key.Key_Down: (0, 1),
        }
        if event.key() not in arrows:
            super().keyPressEvent(event)
            return
        dx, dy = arrows[event.key()]
        rect = self.crop_rect()
        if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            rect.setRight(max(rect.left() + 7, rect.right() + dx))
            rect.setBottom(max(rect.top() + 7, rect.bottom() + dy))
        else:
            rect.translate(dx, dy)
        rect = rect.intersected(self.image_rect())
        if rect.width() >= 8 and rect.height() >= 8:
            self.set_crop(self._rect_to_crop(rect))
        event.accept()


class CropResultPreview(QWidget):
    """Shows the exact selected pixels stretched into a resizable preview display."""

    cropChanged = Signal()

    def __init__(
        self,
        pixmap: QPixmap,
        crop: dict[str, float],
        target_size: QSize,
        preview_options: dict[str, object] | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.pixmap = pixmap
        self.crop = dict(crop)
        self.preview_options = dict(preview_options or {})
        self._drag_start: QPoint | None = None
        self._start_size = QSize()
        self.setMinimumSize(160, 100)
        width = max(160, min(580, target_size.width()))
        height = max(100, min(380, target_size.height()))
        self.setFixedSize(width, height)
        self.setMouseTracking(True)

    def set_pixmap(self, pixmap: QPixmap) -> None:
        if not pixmap.isNull():
            self.pixmap = pixmap
            self.update()

    def set_crop(self, crop: dict[str, float]) -> None:
        self.crop = dict(crop)
        self.update()

    def _grip_rect(self) -> QRect:
        return QRect(self.width() - 18, self.height() - 18, 18, 18)

    def paintEvent(self, _event) -> None:  # type: ignore[no-untyped-def]
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#030504"))
        raw_border = str(self.preview_options.get("border_color", "") or "")
        border_color = QColor(raw_border)
        border_width = (
            max(1, min(12, int(self.preview_options.get("border_width", 3) or 3)))
            if raw_border and border_color.isValid()
            else 0
        )
        destination = self.rect().adjusted(
            border_width,
            border_width,
            -border_width,
            -border_width,
        )
        if not self.pixmap.isNull():
            x = round(float(self.crop.get("x", 0.0)) * self.pixmap.width())
            y = round(float(self.crop.get("y", 0.0)) * self.pixmap.height())
            w = max(1, round(float(self.crop.get("w", 1.0)) * self.pixmap.width()))
            h = max(1, round(float(self.crop.get("h", 1.0)) * self.pixmap.height()))
            source = self.pixmap.copy(QRect(x, y, w, h).intersected(self.pixmap.rect()))
            mode = str(self.preview_options.get("scale_mode", "") or "").lower()
            if mode not in {"stretch", "fit", "fill"}:
                mode = "fit" if bool(self.preview_options.get("preserve_aspect", False)) else "stretch"
            if mode == "fit" and not source.isNull():
                fitted = source.size()
                fitted.scale(destination.size(), Qt.AspectRatioMode.KeepAspectRatio)
                destination = QRect(
                    destination.x() + (destination.width() - fitted.width()) // 2,
                    destination.y() + (destination.height() - fitted.height()) // 2,
                    fitted.width(),
                    fitted.height(),
                )
            elif mode == "fill" and not source.isNull() and destination.height() > 0:
                source_ratio = source.width() / max(1, source.height())
                target_ratio = destination.width() / max(1, destination.height())
                crop_rect = source.rect()
                if source_ratio > target_ratio:
                    new_width = max(1, round(source.height() * target_ratio))
                    crop_rect.setLeft((source.width() - new_width) // 2)
                    crop_rect.setWidth(new_width)
                elif source_ratio < target_ratio:
                    new_height = max(1, round(source.width() / target_ratio))
                    crop_rect.setTop((source.height() - new_height) // 2)
                    crop_rect.setHeight(new_height)
                source = source.copy(crop_rect.intersected(source.rect()))
            painter.drawPixmap(destination, source)
        else:
            painter.setPen(QColor("#9aa9a0"))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, getattr(self, "empty_text", "Preview unavailable"))
        if border_width:
            painter.setPen(QPen(border_color, border_width))
            inset = max(1, border_width // 2)
            painter.drawRect(self.rect().adjusted(inset, inset, -inset - 1, -inset - 1))
        else:
            painter.setPen(QPen(QColor("#727c75"), 1))
            painter.drawRect(self.rect().adjusted(0, 0, -1, -1))
        if bool(self.preview_options.get("show_name", True)):
            label_text = str(self.preview_options.get("label_text", "Preview source") or "Preview source")
            inset = max(4, border_width + 2)
            label_rect = QRect(inset, self.height() - 26 - inset, self.width() - inset * 2, 24)
            painter.fillRect(label_rect, QColor(4, 7, 5, 210))
            painter.setPen(QColor("#f0e4bd"))
            painter.drawText(
                label_rect.adjusted(5, 0, -5, 0),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                label_text,
            )
        grip = self._grip_rect()
        painter.fillRect(grip, QColor(0, 0, 0, 130))
        painter.setPen(QColor("#e5c65c"))
        for offset in (4, 8, 12):
            painter.drawLine(
                grip.right() - offset,
                grip.bottom(),
                grip.right(),
                grip.bottom() - offset,
            )

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self._grip_rect().contains(event.position().toPoint()):
            self._drag_start = event.globalPosition().toPoint()
            self._start_size = self.size()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._drag_start is None:
            self.setCursor(
                Qt.CursorShape.SizeFDiagCursor
                if self._grip_rect().contains(event.position().toPoint())
                else Qt.CursorShape.ArrowCursor
            )
            return
        delta = event.globalPosition().toPoint() - self._drag_start
        self.setFixedSize(
            max(160, min(700, self._start_size.width() + delta.x())),
            max(100, min(500, self._start_size.height() + delta.y())),
        )
        event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self._drag_start is not None:
            self._drag_start = None
            event.accept()


def capture_client_pixmap(hwnd: int) -> QPixmap:
    """Capture a fresh client frame for the crop editor.

    ``QScreen.grabWindow(hwnd)`` may return the first cached DWM frame for
    hardware-accelerated clients.  PrintWindow/BitBlt produces a new bitmap on
    every timer tick, so the selector remains live while it is open.
    """
    if not IS_WINDOWS or not hwnd or not WindowsApi.is_window(hwnd):
        return QPixmap()
    width, height = WindowsApi.client_size(hwnd)
    if width <= 0 or height <= 0:
        return QPixmap()

    # Do not call DwmFlush here. It synchronously waits for compositor work and
    # can stall the GUI when the crop editor is open; PrintWindow/BitBlt is a
    # best-effort preview and may safely lag by one frame.
    source_dc = user32.GetDC(wintypes.HWND(hwnd))
    if source_dc:
        memory_dc = gdi32.CreateCompatibleDC(source_dc)
        bitmap = gdi32.CreateCompatibleBitmap(source_dc, width, height) if memory_dc else None
        old_object = None
        try:
            if memory_dc and bitmap:
                old_object = gdi32.SelectObject(memory_dc, bitmap)
                # PW_CLIENTONLY | PW_RENDERFULLCONTENT.  The BitBlt fallback is
                # faster and handles clients that decline PrintWindow.
                captured = bool(user32.PrintWindow(hwnd, memory_dc, 0x00000003))
                if not captured:
                    captured = bool(
                        gdi32.BitBlt(
                            memory_dc,
                            0,
                            0,
                            width,
                            height,
                            source_dc,
                            0,
                            0,
                            0x00CC0020,  # SRCCOPY
                        )
                    )
                if captured:
                    info = BITMAPINFO()
                    info.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
                    info.bmiHeader.biWidth = width
                    info.bmiHeader.biHeight = -height  # top-down DIB
                    info.bmiHeader.biPlanes = 1
                    info.bmiHeader.biBitCount = 32
                    info.bmiHeader.biCompression = 0  # BI_RGB
                    stride = width * 4
                    buffer = ctypes.create_string_buffer(stride * height)
                    copied = gdi32.GetDIBits(
                        memory_dc,
                        bitmap,
                        0,
                        height,
                        buffer,
                        ctypes.byref(info),
                        0,
                    )
                    if copied == height:
                        raw_frame = buffer.raw
                        sample_step = max(4, (len(raw_frame) // 2048) // 4 * 4)
                        has_visible_pixels = any(
                            raw_frame[index]
                            or raw_frame[index + 1]
                            or raw_frame[index + 2]
                            for index in range(0, max(1, len(raw_frame) - 3), sample_step)
                        )
                        if has_visible_pixels:
                            image = QImage(
                                raw_frame,
                                width,
                                height,
                                stride,
                                QImage.Format.Format_RGB32,
                            ).copy()
                            if not image.isNull():
                                return QPixmap.fromImage(image)
        finally:
            if memory_dc and old_object:
                gdi32.SelectObject(memory_dc, old_object)
            if bitmap:
                gdi32.DeleteObject(bitmap)
            if memory_dc:
                gdi32.DeleteDC(memory_dc)
            user32.ReleaseDC(wintypes.HWND(hwnd), source_dc)

    # Last-resort desktop capture.  It is still refreshed on every call and is
    # preferable to keeping the stale first frame in the editor.
    origin_x, origin_y = WindowsApi.client_origin(hwnd)
    screen = QGuiApplication.screenAt(QPoint(origin_x, origin_y)) or QGuiApplication.primaryScreen()
    if screen is None:
        return QPixmap()
    geometry = screen.geometry()
    try:
        return screen.grabWindow(
            0,
            origin_x - geometry.x(),
            origin_y - geometry.y(),
            width,
            height,
        )
    except Exception:  # noqa: BLE001
        return QPixmap()


class CropSelectionDialog(QDialog):
    PRESETS: dict[str, dict[str, float]] = {
        "Full client": {"x": 0.0, "y": 0.0, "w": 1.0, "h": 1.0},
        "Top left": {"x": 0.0, "y": 0.0, "w": 0.5, "h": 0.5},
        "Top right": {"x": 0.5, "y": 0.0, "w": 0.5, "h": 0.5},
        "Bottom left": {"x": 0.0, "y": 0.5, "w": 0.5, "h": 0.5},
        "Bottom right": {"x": 0.5, "y": 0.5, "w": 0.5, "h": 0.5},
        "Top strip": {"x": 0.0, "y": 0.0, "w": 1.0, "h": 0.33},
        "Bottom strip": {"x": 0.0, "y": 0.67, "w": 1.0, "h": 0.33},
        "Left side": {"x": 0.0, "y": 0.0, "w": 0.4, "h": 1.0},
        "Right side": {"x": 0.6, "y": 0.0, "w": 0.4, "h": 1.0},
        "Center": {"x": 0.25, "y": 0.25, "w": 0.5, "h": 0.5},
    }

    def __init__(
        self,
        client: EveClient,
        crop: dict[str, float],
        target_size: QSize | None = None,
        preview_options: dict[str, object] | None = None,
        parent: QWidget | None = None,
        translator: Callable[..., str] | None = None,
    ) -> None:
        super().__init__(parent)
        self._loading = False
        self.client = client
        self._tr = translator or (lambda key, **values: key.format(**values))
        self.setWindowTitle(self._tr("preview_crop_window_title", source=client.character or client.title))
        self.resize(1180, 700)
        WindowsApi.activate_window(client.hwnd)
        QApplication.processEvents()
        pixmap = capture_client_pixmap(client.hwnd)

        layout = QVBoxLayout(self)
        help_label = QLabel(self._tr("preview_crop_help"))
        help_label.setWordWrap(True)
        layout.addWidget(help_label)

        controls = QHBoxLayout()
        controls.addWidget(QLabel(self._tr("preview_crop_preset")))
        preset_combo = WheelSafeComboBox()
        for name in self.PRESETS:
            preset_combo.addItem(self._tr("preview_crop_preset_" + name.lower().replace(" ", "_")), name)
        controls.addWidget(preset_combo)
        apply_preset = QPushButton(self._tr("preview_crop_apply_preset"))
        controls.addWidget(apply_preset)
        controls.addSpacing(12)
        self.coordinate_boxes: dict[str, WheelSafeDoubleSpinBox] = {}
        for key, label in (("x", "X"), ("y", "Y"), ("w", "W"), ("h", "H")):
            controls.addWidget(QLabel(f"{label}:"))
            box = WheelSafeDoubleSpinBox()
            box.setRange(0.0 if key in {"x", "y"} else 1.0, 100.0)
            box.setDecimals(2)
            box.setSuffix(" %")
            box.setSingleStep(0.25)
            box.valueChanged.connect(self._numbers_changed)
            controls.addWidget(box)
            self.coordinate_boxes[key] = box
        controls.addStretch()
        layout.addLayout(controls)

        body = QHBoxLayout()
        self.canvas = CropCanvas(pixmap, crop)
        self.canvas.empty_text = self._tr("preview_crop_image_unavailable")
        self.canvas.hint_text = self._tr("preview_crop_drag_hint")
        body.addWidget(self.canvas, 1)
        preview_column = QVBoxLayout()
        preview_title = QLabel(self._tr("preview_crop_result"))
        preview_title.setStyleSheet("font-weight:700;")
        preview_column.addWidget(preview_title)
        preview_help = QLabel(self._tr("preview_crop_result_help"))
        preview_help.setWordWrap(True)
        preview_column.addWidget(preview_help)
        self.result_preview = CropResultPreview(
            pixmap,
            self.canvas.crop,
            target_size or QSize(320, 190),
            preview_options,
        )
        self.result_preview.empty_text = self._tr("preview_crop_result_unavailable")
        preview_column.addWidget(self.result_preview, 0, Qt.AlignmentFlag.AlignTop)
        preview_column.addStretch()
        body.addLayout(preview_column)
        layout.addLayout(body, 1)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        apply_preset.clicked.connect(
            lambda: self.canvas.set_crop(dict(self.PRESETS[str(preset_combo.currentData())]))
        )
        self.canvas.selectionChanged.connect(self._crop_changed)
        self._crop_changed(dict(self.canvas.crop))
        self.live_preview_timer = QTimer(self)
        self.live_preview_timer.setInterval(250)
        self.live_preview_timer.timeout.connect(self._refresh_live_preview)
        self.live_preview_timer.start()

    def _refresh_live_preview(self) -> None:
        pixmap = capture_client_pixmap(self.client.hwnd)
        if pixmap.isNull():
            return
        self.canvas.set_pixmap(pixmap)
        self.result_preview.set_pixmap(pixmap)

    def closeEvent(self, event: QCloseEvent) -> None:
        self.live_preview_timer.stop()
        super().closeEvent(event)

    def done(self, result: int) -> None:
        self.live_preview_timer.stop()
        super().done(result)

    def _crop_changed(self, crop: dict[str, float]) -> None:
        self._loading = True
        for key, box in self.coordinate_boxes.items():
            box.setValue(float(crop.get(key, 0.0 if key in {"x", "y"} else 1.0)) * 100.0)
        self._loading = False
        self.result_preview.set_crop(crop)

    def _numbers_changed(self, *_args: object) -> None:
        if self._loading:
            return
        crop = {key: box.value() / 100.0 for key, box in self.coordinate_boxes.items()}
        self.canvas.set_crop(crop)

    def selected_crop(self) -> dict[str, float]:
        return dict(self.canvas.crop)


class PreviewNameOverlay(QLabel):
    """Separate native overlay kept above the DWM thumbnail surface."""

    def __init__(self, owner: QWidget) -> None:
        super().__init__(
            owner,
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowDoesNotAcceptFocus,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NativeWindow, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setWindowFlag(Qt.WindowType.WindowDoesNotAcceptFocus, True)
        self.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        self.setContentsMargins(5, 0, 5, 0)
        self.setStyleSheet(
            "background-color:rgba(4,7,5,210);color:#f0e4bd;border:none;"
        )


class PreviewDisplay(QWidget):
    profileChanged = Signal(str)
    activated = Signal(int)

    def __init__(
        self,
        client: EveClient,
        profile: dict[str, object],
        settings: dict[str, object],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        self.client = client
        self.profile = profile
        self.settings = settings
        self.location = ""
        self.active = False
        self.thumbnail: DwmThumbnail | None = None
        self._right_drag_origin: QPoint | None = None
        self._right_drag_geometry: QRect | None = None
        self._resize_drag = False
        self._hover_geometry: QRect | None = None
        self._applying_profile = False
        self._topmost_state: bool | None = None
        self._last_health_recovery = 0.0
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.setInterval(180)
        self._save_timer.timeout.connect(lambda: self.profileChanged.emit(self.client.character))
        self.setAttribute(Qt.WidgetAttribute.WA_NativeWindow, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.setWindowFlag(Qt.WindowType.WindowDoesNotAcceptFocus, True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setMouseTracking(True)
        self.setMinimumSize(120, 80)
        self.setStyleSheet("background:#030504;")
        self.name_overlay = PreviewNameOverlay(self)
        self.name_overlay.hide()
        self.apply_profile(initial=True)

    def _effective_size(self) -> tuple[int, int]:
        if bool(self.profile.get("custom_size", False)):
            width = int(self.profile.get("width", 320) or 320)
            height = int(self.profile.get("height", 190) or 190)
        else:
            width = int(self.settings.get("global_width", 320) or 320)
            height = int(self.settings.get("global_height", 190) or 190)
        return (max(120, width), max(80, height))

    def _effective_opacity(self) -> float:
        value = (
            self.profile.get("opacity", 1.0)
            if bool(self.profile.get("custom_opacity", False))
            else self.settings.get("global_opacity", 1.0)
        )
        return max(0.25, min(1.0, float(value or 1.0)))

    def _border_style(self) -> tuple[QColor | None, int]:
        if self.active and bool(self.settings.get("active_border_enabled", True)):
            color = QColor(str(self.settings.get("active_border_color", "#e8c24f") or "#e8c24f"))
            width = max(1, min(12, int(self.settings.get("active_border_width", 3) or 3)))
            return (color if color.isValid() else QColor("#e8c24f"), width)
        raw_color = str(self.profile.get("border_color", "") or "").strip()
        if not raw_color:
            return (None, 0)
        color = QColor(raw_color)
        if not color.isValid():
            return (None, 0)
        width = max(1, min(12, int(self.profile.get("border_width", 3) or 3)))
        return (color, width)

    def apply_profile(self, initial: bool = False, force_size: bool = False) -> None:
        width, height = self._effective_size()
        self._applying_profile = True
        try:
            if initial:
                self.setGeometry(
                    int(self.profile.get("x", 30) or 30),
                    int(self.profile.get("y", 90) or 90),
                    width,
                    height,
                )
            elif force_size or not bool(self.profile.get("lock_size", False)):
                self.resize(width, height)
            self.setWindowOpacity(self._effective_opacity())
        finally:
            self._applying_profile = False
        self._update_name_overlay()
        self.update()
        self.update_thumbnail()

    def showEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        super().showEvent(event)
        self.ensure_thumbnail(force=True)
        self._update_name_overlay()

    def hideEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        self.name_overlay.hide()
        super().hideEvent(event)

    def closeEvent(self, event: QCloseEvent) -> None:
        self.name_overlay.hide()
        self.name_overlay.close()
        if self.thumbnail is not None:
            self.thumbnail.close()
            self.thumbnail = None
        super().closeEvent(event)

    def set_client(self, client: EveClient) -> None:
        if client.hwnd == self.client.hwnd:
            self.client = client
            self._update_name_overlay()
            return
        self.client = client
        if self.thumbnail is not None:
            self.thumbnail.close()
        self.thumbnail = None
        if self.isVisible():
            self.thumbnail = DwmThumbnail(int(self.winId()), self.client.hwnd)
            self.update_thumbnail()
        self._update_name_overlay()

    def set_location(self, location: str) -> None:
        clean = str(location or "").strip().upper()
        if clean != self.location:
            self.location = clean
            self._update_name_overlay()
            self.update()

    def _update_name_overlay(self) -> None:
        if not hasattr(self, "name_overlay"):
            return
        visible = bool(self.profile.get("show_name", True)) and self.isVisible()
        if not visible:
            self.name_overlay.hide()
            return
        name = self.client.character or self.client.title
        if bool(self.profile.get("show_location", False)) and self.location:
            name = f"{self.location} · {name}"
        _color, border_width = self._border_style()
        inset = max(4, border_width + 2)
        top_left = self.mapToGlobal(QPoint(inset, max(inset, self.height() - 26 - inset)))
        self.name_overlay.setText(name)
        self.name_overlay.setWindowOpacity(self._effective_opacity())
        self.name_overlay.setGeometry(
            top_left.x(),
            top_left.y(),
            max(1, self.width() - inset * 2),
            24,
        )
        self.name_overlay.show()
        self.name_overlay.raise_()
        WindowsApi.raise_no_activate(
            int(self.name_overlay.winId()), bool(self._topmost_state)
        )
        if self._topmost_state is not None:
            WindowsApi.set_topmost(int(self.name_overlay.winId()), self._topmost_state)
            WindowsApi.raise_no_activate(int(self.name_overlay.winId()), self._topmost_state)

    def set_topmost_state(self, enabled: bool, force: bool = False) -> None:
        value = bool(enabled)
        changed = force or self._topmost_state is None or value != self._topmost_state
        if not changed:
            return
        WindowsApi.set_topmost(int(self.winId()), value)
        self._topmost_state = value
        if self.name_overlay.isVisible():
            WindowsApi.set_topmost(int(self.name_overlay.winId()), value)
            WindowsApi.raise_no_activate(int(self.name_overlay.winId()), value)

    def set_active(self, active: bool) -> None:
        value = bool(active)
        if value != self.active:
            self.active = value
            self._update_name_overlay()
            self.update()
            self.update_thumbnail()

    def _scale_mode(self) -> str:
        mode = str(self.profile.get("scale_mode", "") or "").strip().lower()
        if mode not in {"stretch", "fit", "fill"}:
            mode = "fit" if bool(self.profile.get("preserve_aspect", False)) else "stretch"
        return mode

    def _source_rect(self) -> QRect:
        width, height = WindowsApi.client_size(self.client.hwnd)
        width = max(1, width)
        height = max(1, height)
        crop = self.profile.get("crop", {})
        if not isinstance(crop, dict):
            crop = DEFAULT_PROFILE["crop"]
        x = max(0.0, min(0.99, float(crop.get("x", 0.0))))
        y = max(0.0, min(0.99, float(crop.get("y", 0.0))))
        w = max(0.01, min(1.0 - x, float(crop.get("w", 1.0))))
        h = max(0.01, min(1.0 - y, float(crop.get("h", 1.0))))
        zoom = max(1.0, min(8.0, float(self.profile.get("zoom", 1.0) or 1.0)))
        if zoom > 1.0:
            new_w = w / zoom
            new_h = h / zoom
            x += (w - new_w) / 2
            y += (h - new_h) / 2
            w, h = new_w, new_h
        source = QRect(
            round(x * width),
            round(y * height),
            max(1, round(w * width)),
            max(1, round(h * height)),
        ).intersected(QRect(0, 0, width, height))
        if self._scale_mode() == "fill" and source.width() > 0 and source.height() > 0:
            _color, border = self._border_style()
            target_width = max(1, self.width() - border * 2)
            target_height = max(1, self.height() - border * 2)
            source_ratio = source.width() / source.height()
            target_ratio = target_width / target_height
            if source_ratio > target_ratio:
                new_width = max(1, round(source.height() * target_ratio))
                source.setLeft(source.left() + (source.width() - new_width) // 2)
                source.setWidth(new_width)
            elif source_ratio < target_ratio:
                new_height = max(1, round(source.width() / target_ratio))
                source.setTop(source.top() + (source.height() - new_height) // 2)
                source.setHeight(new_height)
        return source

    def _destination_rect(self, source: QRect) -> QRect:
        _color, border = self._border_style()
        available = self.rect().adjusted(border, border, -border, -border)
        if available.width() <= 0 or available.height() <= 0:
            return self.rect()
        if self._scale_mode() != "fit" or source.height() <= 0:
            return available
        source_ratio = source.width() / source.height()
        target_ratio = available.width() / max(1, available.height())
        if target_ratio > source_ratio:
            height = available.height()
            width = round(height * source_ratio)
        else:
            width = available.width()
            height = round(width / source_ratio)
        return QRect(
            available.x() + (available.width() - width) // 2,
            available.y() + (available.height() - height) // 2,
            max(1, width),
            max(1, height),
        )

    def update_thumbnail(self) -> None:
        if self.thumbnail is None or not self.thumbnail.registered:
            return
        source = self._source_rect()
        destination = self._destination_rect(source)
        if not self.thumbnail.update(destination, source, 1.0, self.isVisible()):
            self.ensure_thumbnail(force=True)
        else:
            self._update_name_overlay()

    def ensure_thumbnail(self, force: bool = False) -> bool:
        if not IS_WINDOWS or not WindowsApi.is_window(self.client.hwnd):
            return False
        destination_hwnd = int(self.winId())
        needs_new = (
            force
            or self.thumbnail is None
            or not self.thumbnail.registered
            or self.thumbnail.source_hwnd != self.client.hwnd
            or self.thumbnail.destination_hwnd != destination_hwnd
        )
        if needs_new:
            if self.thumbnail is not None:
                self.thumbnail.close()
            self.thumbnail = DwmThumbnail(destination_hwnd, self.client.hwnd)
        if self.thumbnail is None or not self.thumbnail.registered:
            return False
        source = self._source_rect()
        destination = self._destination_rect(source)
        updated = self.thumbnail.update(destination, source, 1.0, self.isVisible())
        if updated:
            self._update_name_overlay()
        return updated

    def paintEvent(self, _event) -> None:  # type: ignore[no-untyped-def]
        painter = QPainter(self)
        color, border_width = self._border_style()
        if color is not None and border_width > 0:
            painter.setPen(QPen(color, border_width))
            inset = max(1, border_width // 2)
            painter.drawRect(self.rect().adjusted(inset, inset, -inset - 1, -inset - 1))

    def resizeEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        super().resizeEvent(event)
        self.update_thumbnail()
        self._update_name_overlay()
        if self.isVisible() and not self._applying_profile and self._hover_geometry is None:
            self._save_geometry_later()

    def moveEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        super().moveEvent(event)
        self._update_name_overlay()
        if self.isVisible() and not self._applying_profile and self._hover_geometry is None:
            self._save_geometry_later()

    def _save_geometry_later(self) -> None:
        self.profile.update(
            {
                "x": self.x(),
                "y": self.y(),
                "width": self.width(),
                "height": self.height(),
            }
        )
        self._save_timer.start()

    @staticmethod
    def _ranges_near(first_start: int, first_end: int, second_start: int, second_end: int, threshold: int) -> bool:
        return not (first_end < second_start - threshold or second_end < first_start - threshold)

    def _snap_point(self, point: QPoint) -> QPoint:
        result = QPoint(point)
        if bool(self.settings.get("grid_enabled", False)):
            size = max(2, int(self.settings.get("grid_size", 10) or 10))
            result = QPoint(round(result.x() / size) * size, round(result.y() / size) * size)
        if not bool(self.settings.get("snap_previews", True)):
            return result

        threshold = max(3, min(60, int(self.settings.get("snap_distance", 14) or 14)))
        moving = QRect(result, self.size())
        x_candidates: list[tuple[int, int]] = []
        y_candidates: list[tuple[int, int]] = []
        for widget in QApplication.topLevelWidgets():
            if widget is self or not isinstance(widget, PreviewDisplay) or not widget.isVisible():
                continue
            other = widget.frameGeometry()
            if self._ranges_near(moving.top(), moving.bottom(), other.top(), other.bottom(), threshold):
                for candidate in (
                    other.right() + 1,
                    other.left() - moving.width(),
                    other.left(),
                    other.right() + 1 - moving.width(),
                ):
                    x_candidates.append((abs(candidate - result.x()), candidate))
            if self._ranges_near(moving.left(), moving.right(), other.left(), other.right(), threshold):
                for candidate in (
                    other.bottom() + 1,
                    other.top() - moving.height(),
                    other.top(),
                    other.bottom() + 1 - moving.height(),
                ):
                    y_candidates.append((abs(candidate - result.y()), candidate))

        screen = QApplication.screenAt(result + QPoint(self.width() // 2, self.height() // 2))
        if screen is not None:
            area = screen.availableGeometry()
            x_candidates.extend((
                (abs(area.left() - result.x()), area.left()),
                (abs(area.right() + 1 - moving.width() - result.x()), area.right() + 1 - moving.width()),
            ))
            y_candidates.extend((
                (abs(area.top() - result.y()), area.top()),
                (abs(area.bottom() + 1 - moving.height() - result.y()), area.bottom() + 1 - moving.height()),
            ))

        if x_candidates:
            distance, candidate = min(x_candidates, key=lambda item: item[0])
            if distance <= threshold:
                result.setX(candidate)
                moving.moveLeft(candidate)
        if y_candidates:
            distance, candidate = min(y_candidates, key=lambda item: item[0])
            if distance <= threshold:
                result.setY(candidate)
        return result

    def nativeEvent(self, event_type, message):  # type: ignore[no-untyped-def]
        """Prevent a preview click from becoming foreground before switching the source."""
        try:
            event_name = bytes(event_type)
        except (TypeError, ValueError):
            event_name = event_type
        if IS_WINDOWS and event_name in {b"windows_generic_MSG", b"windows_dispatcher_MSG"}:
            try:
                msg = ctypes.cast(int(message), ctypes.POINTER(wintypes.MSG)).contents
                if int(msg.message) == 0x0021:  # WM_MOUSEACTIVATE
                    return True, 3  # MA_NOACTIVATE
            except (TypeError, ValueError, OSError):
                pass
        return super().nativeEvent(event_type, message)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        # Preview windows are deliberately mouse-only. Keyboard modifiers are
        # gameplay state and never change what a thumbnail does.
        if event.button() == Qt.MouseButton.LeftButton:
<<<<<<< HEAD
=======
            # Modifiers belong to EVE/gameplay, not to Preview window management.
            # Ctrl/Alt/Shift + click must therefore activate exactly like a plain
            # click; the old Ctrl-click minimize behavior could make a client look
            # as if it were reopening from the Windows taskbar.
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            self.activated.emit(int(self.client.hwnd))
            event.accept()
            return
        if event.button() == Qt.MouseButton.RightButton and not bool(self.profile.get("lock_position", False)):
            self._right_drag_origin = event.globalPosition().toPoint()
            self._right_drag_geometry = self.geometry()
            self._resize_drag = False
            event.accept()
            return
        if event.button() == Qt.MouseButton.MiddleButton and not bool(self.profile.get("lock_size", False)):
            self._right_drag_origin = event.globalPosition().toPoint()
            self._right_drag_geometry = self.geometry()
            self._resize_drag = True
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._right_drag_origin is None or self._right_drag_geometry is None:
            return
        delta = event.globalPosition().toPoint() - self._right_drag_origin
        if self._resize_drag:
            width = max(self.minimumWidth(), self._right_drag_geometry.width() + delta.x())
            height = max(self.minimumHeight(), self._right_drag_geometry.height() + delta.y())
            if (
                bool(self.settings.get("grid_enabled", False))
                and bool(self.settings.get("snap_previews", True))
            ):
                size = max(2, int(self.settings.get("grid_size", 10) or 10))
                width = round(width / size) * size
                height = round(height / size) * size
            self.resize(width, height)
        else:
            self.move(self._snap_point(self._right_drag_geometry.topLeft() + delta))
        event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() in {Qt.MouseButton.RightButton, Qt.MouseButton.MiddleButton}:
            if self._resize_drag:
                self.profile["custom_size"] = True
            self._right_drag_origin = None
            self._right_drag_geometry = None
            self._resize_drag = False
            self._save_geometry_later()
            event.accept()

    def enterEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        scale = max(1.0, min(2.5, float(self.profile.get("hover_zoom", 1.0) or 1.0)))
        if scale > 1.0 and self._hover_geometry is None and not bool(self.profile.get("lock_size", False)):
            self._hover_geometry = self.geometry()
            center = self._hover_geometry.center()
            width = round(self._hover_geometry.width() * scale)
            height = round(self._hover_geometry.height() * scale)
            self.setGeometry(center.x() - width // 2, center.y() - height // 2, width, height)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        if self._hover_geometry is not None:
            geometry = self._hover_geometry
            self._hover_geometry = None
            self.setGeometry(geometry)
        super().leaveEvent(event)


class WindowsEventBridge(QObject):
    """Notify PreviewManager when top-level Windows windows structurally change.

    DWM thumbnails remain live continuously. This bridge only replaces the
    expensive two-second full EnumWindows scan; it never inspects pixels and
    never decides that a static crop is inactive.
    """

    windowsChanged = Signal()
    foregroundChanged = Signal()

    EVENT_SYSTEM_FOREGROUND = 0x0003
    EVENT_SYSTEM_MINIMIZESTART = 0x0016
    EVENT_SYSTEM_MINIMIZEEND = 0x0017
    EVENT_OBJECT_CREATE = 0x8000
    EVENT_OBJECT_DESTROY = 0x8001
    EVENT_OBJECT_SHOW = 0x8002
    EVENT_OBJECT_HIDE = 0x8003
    EVENT_OBJECT_NAMECHANGE = 0x800C
    OBJID_WINDOW = 0
    WINEVENT_OUTOFCONTEXT = 0x0000
    WINEVENT_SKIPOWNPROCESS = 0x0002

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._hooks: list[int] = []
        self._callback = None
        if IS_WINDOWS:
            self._install()

    def _install(self) -> None:
        @WINEVENTPROC
        def callback(
            _hook: int,
            event: int,
            _hwnd: int,
            object_id: int,
            child_id: int,
            _thread_id: int,
            _event_time: int,
        ) -> None:
            if event == self.EVENT_SYSTEM_FOREGROUND:
                self.foregroundChanged.emit()
                return
            if event in {self.EVENT_SYSTEM_MINIMIZESTART, self.EVENT_SYSTEM_MINIMIZEEND}:
                self.windowsChanged.emit()
                return
            if object_id == self.OBJID_WINDOW and child_id == 0:
                self.windowsChanged.emit()

        self._callback = callback
        # Foreground/minimize notifications include PEARL itself so preview state
        # changes immediately when the user changes applications. Structural
        # window events skip our own process: reacting to PEARL creating/hiding its
        # own helper windows can recursively trigger refresh/show/hide cycles inside
        # the native WinEvent callback and has caused hard Qt/Windows exits.
        for event in (
            self.EVENT_SYSTEM_FOREGROUND,
            self.EVENT_SYSTEM_MINIMIZESTART,
            self.EVENT_SYSTEM_MINIMIZEEND,
        ):
            hook = user32.SetWinEventHook(
                event, event, None, callback, 0, 0, self.WINEVENT_OUTOFCONTEXT
            )
            if hook:
                self._hooks.append(int(hook))
        structural_flags = self.WINEVENT_OUTOFCONTEXT | self.WINEVENT_SKIPOWNPROCESS
        for event in (
            self.EVENT_OBJECT_CREATE,
            self.EVENT_OBJECT_DESTROY,
            self.EVENT_OBJECT_SHOW,
            self.EVENT_OBJECT_HIDE,
            self.EVENT_OBJECT_NAMECHANGE,
        ):
            hook = user32.SetWinEventHook(
                event, event, None, callback, 0, 0, structural_flags
            )
            if hook:
                self._hooks.append(int(hook))

    def shutdown(self) -> None:
        if IS_WINDOWS:
            for hook in self._hooks:
                try:
                    user32.UnhookWinEvent(wintypes.HANDLE(hook))
                except Exception:
                    pass
        self._hooks.clear()
        self._callback = None



class PreviewManager(QWidget):
    clientsChanged = Signal()
    profilesChanged = Signal()
    activeClientChanged = Signal()

    PROFILE_SCHEMA_VERSION = 3

    def __init__(self, config_store, parent: QWidget | None = None) -> None:  # type: ignore[no-untyped-def]
        super().__init__(parent)
        self.hide()
        self.config = config_store
        self.settings = self._load_settings()
        self._lite_mode = bool(self.config.get("lite_mode", False))
        self.profiles = self._load_profiles()
        self.layouts = self._load_layouts()
        self.crop_favorites = self._load_crop_favorites()
        self.custom_windows = self._load_custom_windows()
        self.clients: dict[str, EveClient] = {}
        self.displays: dict[str, PreviewDisplay] = {}
        self.last_activated_hwnd = 0
        self._last_client_signature: tuple[tuple[str, int, str], ...] = ()
        self._last_foreground = 0
        self._last_active_eve_key = ""
        self._last_hotkey_context_active: bool | None = None
        self._watchdog_cursor = 0
        self.client_refresh_debounce = QTimer(self)
        self.client_refresh_debounce.setSingleShot(True)
        self.client_refresh_debounce.setInterval(750 if self._lite_mode else 250)
        self.client_refresh_debounce.timeout.connect(self.refresh_clients)
        # Foreground changes arrive in bursts when Windows switches between an
        # external application, PEARL and one of the EVE clients. Coalesce them
        # into one Qt-side refresh instead of forcing SetWindowPos on every
        # preview several times per switch.
        self.foreground_refresh_timer = QTimer(self)
        self.foreground_refresh_timer.setSingleShot(True)
        self.foreground_refresh_timer.setInterval(30)
        self.foreground_refresh_timer.timeout.connect(
            lambda: self.update_active_states(force=False)
        )
        self.window_events = WindowsEventBridge(self)
        # Force native WinEvent callbacks to hand work back to the Qt event loop.
        # Never run window enumeration, DWM thumbnail work or SetWindowPos while
        # still inside the Windows callback itself.
        self.window_events.windowsChanged.connect(
            self.schedule_client_refresh, Qt.ConnectionType.QueuedConnection
        )
        self.window_events.foregroundChanged.connect(
            self._confirm_foreground_change, Qt.ConnectionType.QueuedConnection
        )
        # Slow safety fallback only. DWM preview frames themselves remain live.
        self.scan_timer = QTimer(self)
        self.scan_timer.setInterval(90_000 if self._lite_mode else 30_000)
        self.scan_timer.timeout.connect(self.refresh_clients)
        self.scan_timer.start()
        self.focus_timer = QTimer(self)
        self.focus_timer.setInterval(1_000 if self._lite_mode else 500)
        self.focus_timer.timeout.connect(self.update_active_states)
        self.focus_timer.start()
        self.watchdog_timer = QTimer(self)
        self.watchdog_timer.setTimerType(Qt.TimerType.VeryCoarseTimer)
        self.watchdog_timer.setInterval(90_000 if self._lite_mode else 30_000)
        self.watchdog_timer.timeout.connect(self.watchdog)
        self.watchdog_timer.start()
        self.location_timer = QTimer(self)
        self.location_timer.setTimerType(Qt.TimerType.CoarseTimer)
        self.location_timer.setInterval(90_000 if self._lite_mode else 30_000)
        self.location_timer.timeout.connect(self.refresh_locations)
        self.location_timer.start()
        self.keyboard_hook = GlobalKeyboardHook(self)
        self.keyboard_hook.hotkeyPressed.connect(
            self.handle_hotkey, Qt.ConnectionType.QueuedConnection
        )
        self.keyboard_hook.hotkeyWindowActivated.connect(
            self._native_hotkey_window_activated, Qt.ConnectionType.QueuedConnection
        )
        self.refresh_clients()
        self._refresh_hotkey_hook_snapshot()

    def set_lite_mode(self, enabled: bool) -> None:
        self._lite_mode = bool(enabled)
        self.client_refresh_debounce.setInterval(750 if self._lite_mode else 250)
        self.scan_timer.setInterval(90_000 if self._lite_mode else 30_000)
        self.focus_timer.setInterval(1_000 if self._lite_mode else 500)
        self.watchdog_timer.setInterval(90_000 if self._lite_mode else 30_000)
        self.location_timer.setInterval(90_000 if self._lite_mode else 30_000)

    def tr(self, key: str, **values: object) -> str:
        return translate(str(self.config.get("language", "en") or "en"), key, **values)

    def _load_settings(self) -> dict[str, object]:
        loaded = self.config.get("preview_settings", {})
        values = dict(DEFAULT_PREVIEW_SETTINGS)
        if isinstance(loaded, dict):
            values.update(loaded)
        if not bool(self.config.get("preview_watchdog_default_v049_applied", False)):
            values["watchdog_enabled"] = False
            self.config.data["preview_watchdog_default_v049_applied"] = True
            self.config.data["preview_settings"] = dict(values)
            self.config.save()
        for key in (
            "cycle_next_hotkey",
            "cycle_previous_hotkey",
            "cycle_last_hotkey",
            "toggle_previews_hotkey",
        ):
            values[key] = normalize_hotkey(str(values.get(key, "") or ""))
        values["top_mode"] = str(values.get("top_mode", "always") or "always")
        if values["top_mode"] not in {value for value, _label in TOP_MODES}:
            values["top_mode"] = "always"
        values["global_width"] = max(120, int(values.get("global_width", 320) or 320))
        values["global_height"] = max(80, int(values.get("global_height", 190) or 190))
        values["global_opacity"] = max(0.25, min(1.0, float(values.get("global_opacity", 1.0) or 1.0)))
        values["snap_distance"] = max(3, min(60, int(values.get("snap_distance", 14) or 14)))
        return values

    def _load_profiles(self) -> dict[str, dict[str, object]]:
        loaded = self.config.get("preview_profiles", {})
        schema = int(self.config.get("preview_profile_schema_version", 0) or 0)
        profiles: dict[str, dict[str, object]] = {}
        if isinstance(loaded, dict):
            for name, raw in loaded.items():
                if not isinstance(raw, dict):
                    continue
                profile = dict(DEFAULT_PROFILE)
                profile.update(raw)
                profile["hotkey"] = normalize_hotkey(str(profile.get("hotkey", "") or ""))
                scale_mode = str(profile.get("scale_mode", "") or "").lower()
                if scale_mode not in {"stretch", "fit", "fill"}:
                    scale_mode = "fit" if bool(profile.get("preserve_aspect", False)) else "stretch"
                profile["scale_mode"] = scale_mode
                profile["preserve_aspect"] = scale_mode == "fit"
                crop = profile.get("crop")
                profile["crop"] = dict(crop) if isinstance(crop, dict) else dict(DEFAULT_PROFILE["crop"])
                if schema < 2:
                    # 0.6.0 reserved an empty footer and forced aspect ratio, which caused black bars.
                    # This migration must run only once. Schema 3 adds reusable
                    # sharing metadata and must not reset existing visual settings.
                    profile["preserve_aspect"] = False
                    profile["border_color"] = ""
                    profile["custom_size"] = True
                    profile["custom_opacity"] = True
                profiles[str(name)] = profile
        return profiles

    def _load_layouts(self) -> dict[str, dict[str, object]]:
        loaded = self.config.get("preview_layouts", {})
        return (
            {str(name): dict(value) for name, value in loaded.items() if isinstance(value, dict)}
            if isinstance(loaded, dict)
            else {}
        )

    def _load_crop_favorites(self) -> dict[str, dict[str, object]]:
        loaded = self.config.get("preview_crop_favorites", {})
        return (
            {str(name): dict(value) for name, value in loaded.items() if isinstance(value, dict)}
            if isinstance(loaded, dict)
            else {}
        )

    def _load_custom_windows(self) -> list[dict[str, str]]:
        loaded = self.config.get("preview_custom_windows", [])
        if not isinstance(loaded, list):
            return []
        rules: list[dict[str, str]] = []
        for item in loaded:
            if not isinstance(item, dict):
                continue
            title = str(item.get("title", "") or "").strip()
            executable = str(item.get("executable", "") or "").strip()
            if not title:
                continue
            rules.append({
                "id": str(item.get("id", "") or f"window:{uuid.uuid4().hex}"),
                "title": title,
                "executable": executable,
                "display_name": str(item.get("display_name", "") or title).strip(),
            })
        return rules

    def save(self) -> None:
        self._refresh_hotkey_hook_snapshot()
        self.config.data["preview_settings"] = self.settings
        self.config.data["preview_profiles"] = self.profiles
        self.config.data["preview_layouts"] = self.layouts
        self.config.data["preview_crop_favorites"] = self.crop_favorites
        self.config.data["preview_custom_windows"] = self.custom_windows
        self.config.data["preview_profile_schema_version"] = self.PROFILE_SCHEMA_VERSION
        self.config.save()
        self.profilesChanged.emit()

    def ensure_profile(self, character: str) -> dict[str, object]:
        profile = self.profiles.get(character)
        if profile is None:
            profile = dict(DEFAULT_PROFILE)
            profile["crop"] = dict(DEFAULT_PROFILE["crop"])
            offset = len(self.profiles) * 26
            profile["x"] = 30 + offset
            profile["y"] = 90 + offset
            self.profiles[character] = profile
        return profile

    def display_name(self, key: str) -> str:
        client = self.clients.get(key)
        if client is not None:
            return client.character or client.title
        profile = self.profiles.get(key, {})
        return str(profile.get("display_name", "") or key)

    def is_custom_profile(self, key: str) -> bool:
        return any(rule.get("id") == key for rule in self.custom_windows)

    def available_windows(self) -> list[EveClient]:
        configured = {
            (str(rule.get("executable", "")).casefold(), str(rule.get("title", "")).casefold())
            for rule in self.custom_windows
        }
        return [
            client
            for client in WindowsApi.enumerate_visible_windows()
            if (client.executable.casefold(), client.title.casefold()) not in configured
        ]

    def add_custom_window(self, client: EveClient, display_name: str = "") -> str:
        key = f"window:{uuid.uuid4().hex}"
        rule = {
            "id": key,
            "title": client.title,
            "executable": client.executable,
            "display_name": display_name.strip() or client.title,
        }
        self.custom_windows.append(rule)
        profile = self.ensure_profile(key)
        profile["display_name"] = rule["display_name"]
        self.save()
        self._last_client_signature = ()
        self.refresh_clients()
        return key

    def remove_custom_window(self, key: str) -> bool:
        before = len(self.custom_windows)
        self.custom_windows = [rule for rule in self.custom_windows if rule.get("id") != key]
        if len(self.custom_windows) == before:
            return False
        display = self.displays.pop(key, None)
        if display is not None:
            display.hide()
            display.close()
            display.deleteLater()
        self.clients.pop(key, None)
        self.profiles.pop(key, None)
        self._last_client_signature = ()
        self.save()
        self.clientsChanged.emit()
        return True

    def _find_custom_source(
        self,
        rule: dict[str, str],
        windows: list[EveClient],
    ) -> EveClient | None:
        expected_title = str(rule.get("title", "") or "").casefold()
        expected_exe = str(rule.get("executable", "") or "").casefold()
        exact = [
            item for item in windows
            if item.title.casefold() == expected_title
            and (not expected_exe or item.executable.casefold() == expected_exe)
        ]
        if exact:
            return exact[0]
        same_app = [
            item for item in windows
            if expected_exe and item.executable.casefold() == expected_exe
            and (expected_title in item.title.casefold() or item.title.casefold() in expected_title)
        ]
        return same_app[0] if len(same_app) == 1 else None

    def schedule_client_refresh(self) -> None:
        """Debounce bursts of native create/show/title events into one scan."""
        self.client_refresh_debounce.start()

    def refresh_clients(self) -> None:
        started = time.perf_counter()
        detected = WindowsApi.enumerate_eve_clients()
        if bool(self.settings.get("hide_login_clients", True)):
            detected = [client for client in detected if client.character]
        new_clients: dict[str, EveClient] = {}
        login_index = 0
        for client in detected:
            if client.character:
                key = client.character
            else:
                login_index += 1
                key = f"Login {login_index} ({client.pid})"
            new_clients[key] = EveClient(
                client.hwnd,
                client.pid,
                client.title,
                client.character or key,
                client.executable,
                True,
                key,
            )

        other_windows = WindowsApi.enumerate_visible_windows() if self.custom_windows else []
        for rule in self.custom_windows:
            source = self._find_custom_source(rule, other_windows)
            if source is None:
                continue
            key = str(rule.get("id", "") or "")
            display_name = str(rule.get("display_name", "") or source.title)
            new_clients[key] = EveClient(
                source.hwnd,
                source.pid,
                source.title,
                display_name,
                source.executable,
                False,
                key,
            )
            self.ensure_profile(key)["display_name"] = display_name

        signature = tuple(
            sorted((key, client.hwnd, client.title) for key, client in new_clients.items())
        )
        if signature == self._last_client_signature:
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            if elapsed_ms >= 150.0:
                import logging
                logging.getLogger("pearl.performance").warning(
                    "Preview window enumeration took %.1f ms", elapsed_ms
                )
            return
        self._last_client_signature = signature

        for key, client in new_clients.items():
            profile = self.ensure_profile(key)
            display = self.displays.get(key)
            if display is not None:
                display.set_client(client)
            elif bool(profile.get("enabled", True)):
                self._create_display(key, client, profile)
        removed = set(self.clients) - set(new_clients)
        for key in removed:
            display = self.displays.pop(key, None)
            if display is not None:
                display.hide()
                display.close()
                display.deleteLater()
        self.clients = new_clients
        self._refresh_hotkey_hook_snapshot()
        self.refresh_locations()
        self.sync_display_visibility()
        self.save()
        self.clientsChanged.emit()
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        if elapsed_ms >= 150.0:
            import logging
            logging.getLogger("pearl.performance").warning(
                "Preview client refresh took %.1f ms", elapsed_ms
            )

    def _create_display(self, key: str, client: EveClient, profile: dict[str, object]) -> PreviewDisplay:
        display = PreviewDisplay(client, profile, self.settings)
        display.profileChanged.connect(lambda _name, name=key: self._on_display_profile_changed(name))
        display.activated.connect(self.activate_client)
        self.displays[key] = display
        if bool(self.settings.get("previews_visible", True)) and bool(profile.get("enabled", True)):
            display.show()
            display.ensure_thumbnail(force=True)
        return display

    def _on_display_profile_changed(self, _name: str) -> None:
        self.save()

    def _locations_by_character(self) -> dict[str, str]:
        values = self.config.get("esi_characters", [])
        if not isinstance(values, list):
            return {}
        result: dict[str, str] = {}
        for item in values:
            if not isinstance(item, dict):
                continue
            name = str(item.get("name", "") or "").strip().casefold()
            system = str(item.get("current_system_name", "") or "").strip().upper()
            if name and system:
                result[name] = system
        return result

    def has_enabled_eve_previews(self) -> bool:
        if not bool(self.settings.get("previews_visible", True)):
            return False
        return any(
            client.is_eve and bool(self.ensure_profile(key).get("enabled", True))
            for key, client in self.clients.items()
        )

    def active_eve_character(self) -> str:
        foreground = WindowsApi.foreground_window()
        for key, client in self.clients.items():
            if client.is_eve and self._client_is_foreground(client, foreground):
                self._last_active_eve_key = key
                return str(client.character or client.profile_key or key or client.title or "")
        return ""

    def active_or_last_eve_character(self) -> str:
        """Return the foreground EVE client, or the last EVE client seen.

        Clicking PEARL's map toolbar makes PEARL the foreground process before
        the button handler runs. Remembering the last EVE client keeps the map
        focus command useful without changing any route-origin setting.
        """
        current = self.active_eve_character()
        if current:
            return current
        client = self.clients.get(self._last_active_eve_key)
        if client is None or not client.is_eve:
            return ""
        return str(
            client.character
            or client.profile_key
            or self._last_active_eve_key
            or client.title
            or ""
        )

    def refresh_locations(self) -> None:
        locations = self._locations_by_character()
        for key, display in self.displays.items():
            client = self.clients.get(key)
            location = ""
            if client is not None and client.is_eve:
                location = locations.get((client.character or key).casefold(), "")
            display.set_location(location)

    def sync_display_visibility(self) -> None:
        global_visible = bool(self.settings.get("previews_visible", True))
        foreground = WindowsApi.foreground_window()
        context_visible = (
            str(self.settings.get("top_mode", "always") or "always") != "eve_active"
            or self._top_context_active(foreground)
        )
        for name, client in self.clients.items():
            profile = self.ensure_profile(name)
            display = self.displays.get(name)
            should_exist = bool(profile.get("enabled", True))
            if should_exist and display is None:
                display = self._create_display(name, client, profile)
            if display is None:
                continue
            hide_active = bool(self.settings.get("hide_active_preview", False)) and self._client_is_foreground(
                client, foreground
            )
            desired = global_visible and context_visible and should_exist and not hide_active
            if desired and not display.isVisible():
                display.show()
            elif not desired and display.isVisible():
                display.hide()
            display.apply_profile()
            if desired:
                display.ensure_thumbnail()
                display.set_topmost_state(self._display_topmost(display, foreground), force=True)
                display._update_name_overlay()

<<<<<<< HEAD
    def _hotkey_context_active_for_foreground(self, foreground: int) -> bool:
        if not self.clients:
            return False
        if not bool(self.settings.get("hotkeys_only_when_eve_active", True)):
            return True
        root = WindowsApi.root_window(foreground) or foreground
        if not root or WindowsApi.is_iconic(root):
            return False
        eve_pids = {int(client.pid) for client in self.clients.values() if client.is_eve}
        eve_roots = {
            WindowsApi.root_window(client.hwnd) or int(client.hwnd)
            for client in self.clients.values() if client.is_eve
        }
        custom_roots = {
            WindowsApi.root_window(client.hwnd) or int(client.hwnd)
            for client in self.clients.values() if not client.is_eve
        }
        return hotkey_foreground_context_allowed(
            int(root), WindowsApi.process_id(root), WindowsApi.current_process_id(),
            eve_roots, eve_pids, custom_roots, foreground_minimized=False,
        )

    def _refresh_hotkey_registration_context(self, foreground: int, *, force: bool = False) -> None:
        """Re-register global hotkeys only when entering/leaving PEARL/EVE context.

        EVE->EVE switches stay inside the same registration context, so there is
        no reason to tear down and recreate RegisterHotKey while the user is
        trying to press the next gameplay key.
        """
        hook = getattr(self, "keyboard_hook", None)
        if hook is None:
            return
        active = self._hotkey_context_active_for_foreground(foreground)
        if force or self._last_hotkey_context_active is None or active != self._last_hotkey_context_active:
            self._last_hotkey_context_active = active
            hook.refresh_context(foreground)

    def _apply_immediate_active_state(self, foreground: int) -> None:
        """Update the active border/state in the same turn as native activation."""
        previous_key = self._last_active_eve_key
        foreground = int(foreground or 0)
        active_key = ""
        for name, display in self.displays.items():
            client = self.clients.get(name)
            if client is None:
                continue
            client_active = self._client_is_foreground(client, foreground)
            display.set_active(client_active)
            if client_active and client.is_eve:
                active_key = name
        if active_key:
            self._last_active_eve_key = active_key
        if active_key and active_key != previous_key:
            self.activeClientChanged.emit()

    def _confirm_foreground_change(self) -> None:
        """Reflect foreground immediately, then coalesce only the heavier preview work."""
        foreground = WindowsApi.foreground_window()
        self._apply_immediate_active_state(foreground)
        self._refresh_hotkey_registration_context(foreground)
        self.foreground_refresh_timer.start()

    def _native_hotkey_window_activated(self, source: str, hwnd: int, previous: int) -> None:
        """Qt-side notification after the native WM_HOTKEY thread already switched EVE."""
        if previous and previous != hwnd:
            self.last_activated_hwnd = int(previous)
        foreground = WindowsApi.foreground_window()
        # Set the active border/map signal in this Qt turn.  The keyboard focus
        # switch has already happened natively and never waits for this method.
        self._apply_immediate_active_state(foreground)
        self._refresh_hotkey_registration_context(foreground)
        self.foreground_refresh_timer.start()
=======
    def _confirm_foreground_change(self) -> None:
        """Refresh hotkey registration immediately, coalesce visual work."""
        hook = getattr(self, "keyboard_hook", None)
        if hook is not None:
            hook.refresh_context(WindowsApi.foreground_window())
        self.foreground_refresh_timer.start()

    @staticmethod
    def _modifier_text(modifiers: Qt.KeyboardModifier) -> str:
        names: list[str] = []
        if modifiers & Qt.KeyboardModifier.ControlModifier:
            names.append("Ctrl")
        if modifiers & Qt.KeyboardModifier.AltModifier:
            names.append("Alt")
        if modifiers & Qt.KeyboardModifier.ShiftModifier:
            names.append("Shift")
        if modifiers & Qt.KeyboardModifier.MetaModifier:
            names.append("Meta")
        return "+".join(names) or "None"
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

    def activate_client(self, hwnd: int, source: str = "thumbnail") -> None:
        current = WindowsApi.foreground_window()
        managed_hwnds = {client.hwnd for client in self.clients.values()}
        target = next((client for client in self.clients.values() if client.hwnd == hwnd), None)
        previous = previous_managed_window(current, hwnd, managed_hwnds)
        if previous:
            self.last_activated_hwnd = previous
<<<<<<< HEAD
        diagnostics: dict[str, object] = {
            "source": str(source or "unknown"),
=======
        modifiers = QApplication.keyboardModifiers()
        modifier_text = self._modifier_text(modifiers)
        diagnostics: dict[str, object] = {
            "source": str(source or "unknown"),
            "modifiers": modifier_text,
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        }
        started = time.perf_counter()
        activated = WindowsApi.activate_window(
            hwnd,
            bool(self.settings.get("restore_on_activate", True)),
            diagnostics=diagnostics,
        )
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        foreground_after = WindowsApi.foreground_window()
        if elapsed_ms >= 100.0 or not activated or bool(diagnostics.get("fallback_used")):
            import logging
            logger = logging.getLogger("pearl.preview")
            native_steps = ",".join(
                f"{key}={value}"
                for key, value in diagnostics.items()
                if key.endswith("_ms")
            ) or "none"
            if elapsed_ms >= 100.0:
                logger.warning(
<<<<<<< HEAD
                    "Preview foreground activation took %.1f ms (target=%s, previous=%s, source=%s, steps=%s, after=%s, focus=%s, active=%s)",
                    elapsed_ms, hwnd, current, source, native_steps, foreground_after,
                    diagnostics.get("target_gui_focus"), diagnostics.get("target_gui_active"),
                )
            elif bool(diagnostics.get("fallback_used")):
                logger.info(
                    "Preview foreground activation used fallback (target=%s, previous=%s, source=%s, steps=%s, after=%s)",
                    hwnd, current, source, native_steps, foreground_after,
                )
            if not activated:
                logger.warning(
                    "Preview foreground activation was not confirmed (target=%s, foreground=%s, source=%s, focus=%s, active=%s)",
                    hwnd, foreground_after, source, diagnostics.get("target_gui_focus"), diagnostics.get("target_gui_active"),
                )
        if activated:
            # Foreground and keyboard focus were verified by the native path, so
            # update the visible active state now instead of waiting for the
            # WinEvent/focus safety timer.
            self._apply_immediate_active_state(foreground_after)
            self._refresh_hotkey_registration_context(foreground_after)
            if str(source).startswith("hotkey") or str(source) == "thumbnail":
                import logging
                logging.getLogger("pearl.preview").info(
                    "Preview input activation confirmed (target=%s, source=%s, elapsed_ms=%.3f, foreground=%s, preferred_focus=%s, focus=%s, active=%s)",
                    hwnd, source, elapsed_ms, foreground_after, diagnostics.get("preferred_focus"),
                    diagnostics.get("target_gui_focus"), diagnostics.get("target_gui_active"),
                )
        if target is not None and target.is_eve:
=======
                    "Preview foreground activation took %.1f ms (target=%s, previous=%s, source=%s, modifiers=%s, fast=%s, fallback=%s, steps=%s, after=%s)",
                    elapsed_ms, hwnd, current, source, modifier_text,
                    diagnostics.get("fast_path"), diagnostics.get("fallback_used", False),
                    native_steps, foreground_after,
                )
            elif bool(diagnostics.get("fallback_used")):
                logger.info(
                    "Preview foreground activation used fallback (target=%s, previous=%s, source=%s, modifiers=%s, steps=%s, after=%s)",
                    hwnd, current, source, modifier_text, native_steps, foreground_after,
                )
            if not activated:
                logger.warning(
                    "Preview foreground activation was not confirmed (target=%s, foreground=%s, source=%s, modifiers=%s)",
                    hwnd, foreground_after, source, modifier_text,
                )
        if target is not None and target.is_eve:
            self._last_active_eve_key = next(
                (key for key, value in self.clients.items() if value.hwnd == target.hwnd),
                self._last_active_eve_key,
            )
        if target is not None and target.is_eve:
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
            eve_hwnds = (client.hwnd for client in self.clients.values() if client.is_eve)
            for inactive_hwnd in inactive_eve_windows(
                hwnd,
                eve_hwnds,
                enabled=bool(self.settings.get("minimize_inactive_clients", False)),
            ):
                WindowsApi.minimize_window(inactive_hwnd)
        # Native foreground hooks and this explicit request share the same
        # coalesced timer, so one switch never fans out into several forced
        # topmost/overlay updates.
        self._confirm_foreground_change()

    def _top_context_active(self, foreground: int) -> bool:
        """Return true only when the *current* foreground window is EVE or PEARL."""
        if not foreground:
            return False
        root = WindowsApi.root_window(foreground) or foreground
        pid = WindowsApi.process_id(root)
        eve_pids = {int(client.pid) for client in self.clients.values() if client.is_eve}
        return foreground_context_allowed(
            pid,
            WindowsApi.current_process_id(),
            eve_pids,
            foreground_minimized=WindowsApi.is_iconic(root),
        )

    def _display_topmost(self, display: PreviewDisplay, foreground: int) -> bool:
        mode = str(self.settings.get("top_mode", "always") or "always")
        return (
            mode == "always"
            or (mode == "active_client" and self._client_is_foreground(display.client, foreground))
            or (mode == "eve_active" and self._top_context_active(foreground))
        )

    @staticmethod
    def _client_is_foreground(client: EveClient, foreground: int) -> bool:
        if not foreground:
            return False
        return (
            foreground == client.hwnd
            or WindowsApi.root_window(foreground) == WindowsApi.root_window(client.hwnd)
        )

    def update_active_states(self, force: bool = False) -> None:
        started = time.perf_counter()
<<<<<<< HEAD
        previous_active_key = self._last_active_eve_key
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        foreground = WindowsApi.foreground_window()
        if not force and foreground == self._last_foreground:
            return
        if foreground != self._last_foreground:
            previous = next(
                (
                    client.hwnd for client in self.clients.values()
                    if self._client_is_foreground(client, self._last_foreground)
                ),
                0,
            )
            if previous:
                self.last_activated_hwnd = previous
        self._last_foreground = foreground
        for name, display in self.displays.items():
            client = self.clients.get(name)
            if client is None:
                continue
            client_active = self._client_is_foreground(client, foreground)
            if client_active and client.is_eve:
                self._last_active_eve_key = name
            display.set_active(client_active)
            display.set_topmost_state(self._display_topmost(display, foreground), force=force)
            hide_active = bool(self.settings.get("hide_active_preview", False)) and client_active
            context_visible = (
                str(self.settings.get("top_mode", "always") or "always") != "eve_active"
                or self._top_context_active(foreground)
            )
            desired = (
                bool(self.settings.get("previews_visible", True))
                and context_visible
                and bool(display.profile.get("enabled", True))
                and not hide_active
            )
            if desired and not display.isVisible():
                display.show()
                display.ensure_thumbnail(force=True)
            elif not desired and display.isVisible():
                display.hide()

<<<<<<< HEAD
        if self._last_active_eve_key and self._last_active_eve_key != previous_active_key:
            self.activeClientChanged.emit()
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        if elapsed_ms >= 150.0:
            import logging
            logging.getLogger("pearl.preview").warning(
                "Preview foreground-state refresh took %.1f ms (%d displays)",
                elapsed_ms, len(self.displays),
            )

    def watchdog(self) -> None:
        """Low-cost round-robin health check; never rebuild every preview in one tick."""
        if not bool(self.settings.get("watchdog_enabled", False)):
            return
        names = list(self.displays)
        if not names:
            return
        name = names[self._watchdog_cursor % len(names)]
        self._watchdog_cursor = (self._watchdog_cursor + 1) % max(1, len(names))
        display = self.displays.get(name)
        client = self.clients.get(name)
        if display is None or client is None:
            return
        if not WindowsApi.is_window(client.hwnd):
            self._last_client_signature = ()
            QTimer.singleShot(0, self.refresh_clients)
            return
        foreground = WindowsApi.foreground_window()
        hide_active = bool(self.settings.get("hide_active_preview", False)) and self._client_is_foreground(
            client, foreground
        )
        context_visible = (
            str(self.settings.get("top_mode", "always") or "always") != "eve_active"
            or self._top_context_active(foreground)
        )
        desired = (
            bool(self.settings.get("previews_visible", True))
            and context_visible
            and bool(display.profile.get("enabled", True))
            and not hide_active
        )
        if not desired:
            if display.isVisible():
                display.hide()
            return
        now = time.monotonic()
        native_missing = not WindowsApi.is_window_visible(int(display.winId()))
        thumbnail_missing = display.thumbnail is None or not display.thumbnail.registered
        if (native_missing or thumbnail_missing) and now - display._last_health_recovery > 5.0:
            display._last_health_recovery = now
            if native_missing:
                display.show()
            display.ensure_thumbnail(force=True)
            display._update_name_overlay()
            display.set_topmost_state(self._display_topmost(display, foreground), force=True)


    def _hotkeys(self) -> set[str]:
        values = {
            normalize_hotkey(str(self.settings.get(key, "") or ""))
            for key in (
                "cycle_next_hotkey",
                "cycle_previous_hotkey",
                "cycle_last_hotkey",
                "toggle_previews_hotkey",
            )
        }
        # Only online sources participate in direct/shared shortcuts. Saved
        # offline profiles keep their hotkeys but never swallow a key while the
        # corresponding EVE client is closed.
        values.update(
            normalize_hotkey(str(self.ensure_profile(key).get("hotkey", "") or ""))
            for key in self.clients
        )
        values.discard("")
        return values

    def _refresh_hotkey_hook_snapshot(self) -> None:
        hook = getattr(self, "keyboard_hook", None)
        if hook is None:
            return
<<<<<<< HEAD
        self._last_hotkey_context_active = self._hotkey_context_active_for_foreground(
            WindowsApi.foreground_window()
        )
        direct_targets: dict[str, tuple[int, ...]] = {}
        for hotkey in self._hotkeys():
            candidates = self._direct_hotkey_candidates(hotkey)
            if candidates:
                direct_targets[hotkey] = tuple(int(client.hwnd) for _key, client in candidates)
        ordered_cycle = tuple(int(client.hwnd) for _key, client in self._ordered_candidates())
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        hook.update_snapshot(
            self._hotkeys(),
            only_when_context=bool(self.settings.get("hotkeys_only_when_eve_active", True)),
            has_clients=bool(self.clients),
            eve_pids={int(client.pid) for client in self.clients.values() if client.is_eve},
            eve_roots={
                WindowsApi.root_window(client.hwnd) or int(client.hwnd)
                for client in self.clients.values()
                if client.is_eve
            },
            custom_roots={
                WindowsApi.root_window(client.hwnd) or int(client.hwnd)
                for client in self.clients.values()
                if not client.is_eve
            },
<<<<<<< HEAD
            direct_targets=direct_targets,
            cycle_targets=ordered_cycle,
            cycle_next=str(self.settings.get("cycle_next_hotkey", "") or ""),
            cycle_previous=str(self.settings.get("cycle_previous_hotkey", "") or ""),
            restore_on_activate=bool(self.settings.get("restore_on_activate", True)),
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        )

    def _direct_hotkey_candidates(self, value: str) -> list[tuple[str, EveClient]]:
        keys = shared_hotkey_targets(self.profiles, self.clients.keys(), value)
        candidates = [(key, self.clients[key]) for key in keys if key in self.clients]
        return sorted(
            candidates,
            key=lambda item: (
                int(self.ensure_profile(item[0]).get("cycle_order", 0) or 0) <= 0,
                int(self.ensure_profile(item[0]).get("cycle_order", 0) or 0)
                if int(self.ensure_profile(item[0]).get("cycle_order", 0) or 0) > 0
                else 999999,
                self.display_name(item[0]).casefold(),
            ),
        )

    def handle_hotkey(self, hotkey: str) -> None:
        value = normalize_hotkey(hotkey)
        # Direct/shared assignments are intentionally allowed to repeat. They
        # take precedence over global cycle bindings and rotate only through
        # currently open clients sharing that same key.
        candidates = self._direct_hotkey_candidates(value)
        if candidates:
            import logging
            logging.getLogger("pearl.preview").info(
                "Preview hotkey dispatch (hotkey=%s, mode=shared, candidates=%d)",
                value, len(candidates),
            )
            self._cycle_candidates(candidates, 1, source="hotkey:shared")
            return
        if value == normalize_hotkey(str(self.settings.get("cycle_next_hotkey", "") or "")):
            self.cycle_clients(1)
            return
        if value == normalize_hotkey(str(self.settings.get("cycle_previous_hotkey", "") or "")):
            self.cycle_clients(-1)
            return
        if value == normalize_hotkey(str(self.settings.get("cycle_last_hotkey", "") or "")):
            if self.last_activated_hwnd:
                self.activate_client(self.last_activated_hwnd, source="hotkey:last")
            return
        if value == normalize_hotkey(str(self.settings.get("toggle_previews_hotkey", "") or "")):
            self.settings["previews_visible"] = not bool(self.settings.get("previews_visible", True))
            self.sync_display_visibility()
            self.save()
            return

    def _ordered_candidates(self) -> list[tuple[str, EveClient]]:
        include_custom = bool(self.settings.get("cycle_include_custom_windows", False))
        candidates = [
            item for item in self.clients.items()
            if include_custom or item[1].is_eve
        ]
        return sorted(
            candidates,
            key=lambda item: (
                int(self.ensure_profile(item[0]).get("cycle_order", 0) or 0) <= 0,
                int(self.ensure_profile(item[0]).get("cycle_order", 0) or 0)
                if int(self.ensure_profile(item[0]).get("cycle_order", 0) or 0) > 0
                else 999999,
                self.display_name(item[0]).casefold(),
            ),
        )

    def _cycle_candidates(
        self,
        candidates: list[tuple[str, EveClient]],
        direction: int,
        source: str = "hotkey:cycle",
    ) -> None:
        if not candidates:
            return
        current = WindowsApi.foreground_window()
        current_root = WindowsApi.root_window(current) or current
        indexes = {
            (WindowsApi.root_window(client.hwnd) or client.hwnd): index
            for index, (_name, client) in enumerate(candidates)
        }
        if current_root in indexes:
            index = (indexes[current_root] + direction) % len(candidates)
        else:
            index = 0 if direction > 0 else len(candidates) - 1
        target_hwnd = candidates[index][1].hwnd
        import logging
        logging.getLogger("pearl.preview").info(
            "Preview hotkey target selected (source=%s, candidates=%d, index=%d, target=%s)",
            source, len(candidates), index, target_hwnd,
        )
        self.activate_client(target_hwnd, source=source)

    def cycle_clients(self, direction: int = 1) -> None:
        self._cycle_candidates(self._ordered_candidates(), direction, source="hotkey:cycle")

    def set_profile_enabled(self, name: str, enabled: bool) -> None:
        profile = self.ensure_profile(name)
        profile["enabled"] = bool(enabled)
        if not enabled:
            display = self.displays.get(name)
            if display is not None:
                display.hide()
        elif name in self.clients and name not in self.displays:
            self._create_display(name, self.clients[name], profile)
        self.sync_display_visibility()
        self.save()

    def update_profile(self, name: str, **values: object) -> None:
        profile = self.ensure_profile(name)
        copied_values = {
            key: dict(value) if isinstance(value, dict) else value
            for key, value in values.items()
        }
        profile.update(copied_values)
        profile["hotkey"] = normalize_hotkey(str(profile.get("hotkey", "") or ""))
        if "scale_mode" in copied_values:
            mode = str(profile.get("scale_mode", "stretch") or "stretch").lower()
            profile["scale_mode"] = mode if mode in {"stretch", "fit", "fill"} else "stretch"
            profile["preserve_aspect"] = profile["scale_mode"] == "fit"
        display = self.displays.get(name)
        if display is not None:
            display.apply_profile()
        self.save()

    def update_profiles(self, names: list[str], **values: object) -> None:
        for name in names:
            profile = self.ensure_profile(name)
            profile.update({
                key: dict(value) if isinstance(value, dict) else value
                for key, value in values.items()
            })
            profile["hotkey"] = normalize_hotkey(str(profile.get("hotkey", "") or ""))
            if "scale_mode" in values:
                mode = str(profile.get("scale_mode", "stretch") or "stretch").lower()
                profile["scale_mode"] = mode if mode in {"stretch", "fit", "fill"} else "stretch"
                profile["preserve_aspect"] = profile["scale_mode"] == "fit"
            display = self.displays.get(name)
            if display is not None:
                display.apply_profile()
        self.save()

    def apply_global_size_to_all(self) -> None:
        width = max(120, int(self.settings.get("global_width", 320) or 320))
        height = max(80, int(self.settings.get("global_height", 190) or 190))
        for profile in self.profiles.values():
            profile.update({
                "width": width,
                "height": height,
                "custom_size": False,
            })
        for display in self.displays.values():
            display.apply_profile(force_size=True)
        self.save()

    def apply_global_opacity_to_all(self) -> None:
        opacity = max(0.25, min(1.0, float(self.settings.get("global_opacity", 1.0) or 1.0)))
        for profile in self.profiles.values():
            profile.update({
                "opacity": opacity,
                "custom_opacity": False,
            })
        for display in self.displays.values():
            display.apply_profile()
        self.save()

    def delete_profile(self, name: str) -> bool:
        if self.is_custom_profile(name):
            return self.remove_custom_window(name)
        if name in self.clients:
            return False
        display = self.displays.pop(name, None)
        if display is not None:
            display.hide()
            display.close()
            display.deleteLater()
        removed = self.profiles.pop(name, None) is not None
        if removed:
            self.save()
            self.clientsChanged.emit()
        return removed

    def edit_crop(self, name: str, parent: QWidget) -> dict[str, float] | None:
        client = self.clients.get(name)
        if client is None:
            QMessageBox.information(parent, self.tr("preview_crop_title"), self.tr("preview_crop_source_closed"))
            return None
        profile = self.ensure_profile(name)
        crop = profile.get("crop", {})
        display = self.displays.get(name)
        if display is not None:
            target_size = display.size()
        elif bool(profile.get("custom_size", False)):
            target_size = QSize(
                max(120, int(profile.get("width", 320) or 320)),
                max(80, int(profile.get("height", 190) or 190)),
            )
        else:
            target_size = QSize(
                max(120, int(self.settings.get("global_width", 320) or 320)),
                max(80, int(self.settings.get("global_height", 190) or 190)),
            )
        label_text = client.character or client.title
        location = display.location if display is not None else ""
        if bool(profile.get("show_location", False)) and location:
            label_text = f"{location} · {label_text}"
        preview_options = {
            "show_name": bool(profile.get("show_name", True)),
            "label_text": label_text,
            "preserve_aspect": bool(profile.get("preserve_aspect", False)),
            "scale_mode": str(profile.get("scale_mode", "stretch") or "stretch"),
            "border_color": str(profile.get("border_color", "") or ""),
            "border_width": int(profile.get("border_width", 3) or 3),
        }
        dialog = CropSelectionDialog(
            client,
            dict(crop) if isinstance(crop, dict) else {},
            target_size,
            preview_options,
            parent,
            translator=self.tr,
        )
        if dialog.exec() == QDialog.DialogCode.Accepted:
            selected = dialog.selected_crop()
            self.update_profile(name, crop=selected, zoom=1.0)
            return selected
        return None

    def save_crop_favorite(self, name: str, characters: list[str]) -> None:
        clean_name = name.strip()
        ordered = [str(character) for character in characters if str(character)]
        if not clean_name or not ordered:
            return
        self.crop_favorites[clean_name] = build_crop_favorite(self.profiles, ordered)
        self.save()

    def apply_crop_favorite(self, name: str, characters: list[str]) -> int:
        favorite = self.crop_favorites.get(name, {})
        if not isinstance(favorite, dict) or not characters:
            return 0
        resolved = crop_values_for_targets(favorite, characters)
        applied = 0
        for character in characters:
            values = resolved.get(str(character))
            if not isinstance(values, dict):
                continue
            self.ensure_profile(str(character)).update(values)
            display = self.displays.get(str(character))
            if display is not None:
                display.apply_profile()
            applied += 1
        if applied:
            self.save()
        return applied

    def apply_crop_favorite_to_matching_profiles(self, name: str) -> int:
        favorite = self.crop_favorites.get(name, {})
        profiles = favorite.get("profiles", {}) if isinstance(favorite, dict) else {}
        if not isinstance(profiles, dict):
            return 0
        # Exact-profile application remains useful for restoring a personalized
        # set. The normal Apply action is universal and can target any selected
        # online group by saved slot/template.
        matching = [str(key) for key in profiles if str(key) in self.profiles]
        return self.apply_crop_favorite(name, matching)

    def delete_crop_favorite(self, name: str) -> None:
        self.crop_favorites.pop(name, None)
        self.save()

    def save_layout(self, name: str, include_crops: bool = True) -> None:
        clean_name = name.strip()
        if not clean_name:
            return
        fields = {
            "enabled", "x", "y", "width", "height", "zoom", "opacity",
            "custom_size", "custom_opacity", "show_name", "show_location",
            "lock_position", "lock_size", "preserve_aspect", "scale_mode",
            "hover_zoom", "border_color", "border_width", "cycle_order",
        }
        # A layout describes the clients that are actually open now. Offline
        # profiles remain saved independently and are never injected into the
        # source/hotswap lists merely because a layout was recorded.
        ordered_keys = [key for key, _client in self._ordered_candidates()]
        if not ordered_keys:
            ordered_keys = list(self.clients)
        self.layouts[clean_name] = build_layout_template(
            self.profiles,
            ordered_keys,
            fields,
            include_crops=include_crops,
            grid_enabled=bool(self.settings.get("grid_enabled", False)),
            grid_size=int(self.settings.get("grid_size", 10) or 10),
        )
        self.save()

    def apply_layout(self, name: str) -> bool:
        layout = self.layouts.get(name)
        if not isinstance(layout, dict):
            return False
        target_keys = [key for key, _client in self._ordered_candidates()]
        if not target_keys:
            target_keys = list(self.clients)
        resolved = layout_values_for_targets(layout, target_keys)
        if not resolved and target_keys:
            return False
        for character, values in resolved.items():
            self.ensure_profile(character).update(values)
        self.settings["grid_enabled"] = bool(layout.get("grid_enabled", self.settings.get("grid_enabled", False)))
        self.settings["grid_size"] = int(layout.get("grid_size", self.settings.get("grid_size", 10)) or 10)
        for character, display in self.displays.items():
            profile = self.ensure_profile(character)
            width, height = display._effective_size()
            display.setGeometry(
                int(profile.get("x", 30) or 30),
                int(profile.get("y", 90) or 90),
                width,
                height,
            )
            display.apply_profile()
        self.sync_display_visibility()
        self.save()
        return True

    def delete_layout(self, name: str) -> None:
        self.layouts.pop(name, None)
        self.save()

    def shutdown(self) -> None:
        self.scan_timer.stop()
        self.focus_timer.stop()
        self.watchdog_timer.stop()
        self.location_timer.stop()
        self.client_refresh_debounce.stop()
        self.foreground_refresh_timer.stop()
        self.window_events.shutdown()
        self.keyboard_hook.uninstall()
        for display in list(self.displays.values()):
            display.hide()
            display.close()
        self.displays.clear()


class PreviewToolWidget(QWidget):
    def __init__(self, config_store, parent: QWidget | None = None) -> None:  # type: ignore[no-untyped-def]
        super().__init__(parent)
        self.config = config_store
        self.manager = PreviewManager(config_store, self)
        self._loading = False
        self._selected_character = ""
        self._selected_profile_keys: set[str] = set()
        self._other_window_items: list[EveClient] = []
        self._translation_bindings: list[tuple[QWidget, str, str]] = []
        self._build_ui()
        self.manager.clientsChanged.connect(self._on_clients_changed)
        self.manager.profilesChanged.connect(self._on_profiles_changed)
        self.refresh_client_table()
        self.refresh_layouts()
        self.refresh_crop_favorites()
        self.refresh_other_windows()
        self._load_global_controls()
        self.retranslate_ui()

    def set_lite_mode(self, enabled: bool) -> None:
        self.manager.set_lite_mode(bool(enabled))

    def tr(self, key: str, **values: object) -> str:
        return translate(str(self.config.get("language", "en") or "en"), key, **values)

    def _bind_translation(self, widget: QWidget, key: str, kind: str = "text") -> QWidget:
        self._translation_bindings.append((widget, key, kind))
        if kind == "title" and isinstance(widget, QGroupBox):
            widget.setTitle(self.tr(key))
        elif kind == "placeholder" and isinstance(widget, QLineEdit):
            widget.setPlaceholderText(self.tr(key))
        elif kind == "tooltip":
            widget.setToolTip(self.tr(key))
        elif hasattr(widget, "setText"):
            widget.setText(self.tr(key))
        return widget

    def _t_label(self, key: str) -> QLabel:
        return self._bind_translation(QLabel(), key)  # type: ignore[return-value]

    def _t_button(self, key: str) -> QPushButton:
        return self._bind_translation(QPushButton(), key)  # type: ignore[return-value]

    def _t_checkbox(self, key: str) -> QCheckBox:
        return self._bind_translation(QCheckBox(), key)  # type: ignore[return-value]

    def _t_group(self, key: str) -> QGroupBox:
        return self._bind_translation(QGroupBox(), key, "title")  # type: ignore[return-value]

    def retranslate_ui(self) -> None:
        for widget, key, kind in self._translation_bindings:
            if kind == "title" and isinstance(widget, QGroupBox):
                widget.setTitle(self.tr(key))
            elif kind == "placeholder" and isinstance(widget, QLineEdit):
                widget.setPlaceholderText(self.tr(key))
            elif kind == "tooltip":
                widget.setToolTip(self.tr(key))
            elif hasattr(widget, "setText"):
                widget.setText(self.tr(key))
        self.client_table.setHorizontalHeaderLabels([
            self.tr("preview_column_preview"), self.tr("preview_column_character"),
            self.tr("preview_column_window"), self.tr("preview_column_hotkey"),
            self.tr("preview_column_crop"), self.tr("preview_column_actions"),
        ])
        self.clients_tabs.setTabText(0, self.tr("preview_clients_tab"))
        self.clients_tabs.setTabText(1, self.tr("preview_hotswap_tab"))
        self._toggle_other_windows(self.other_windows_toggle.isChecked())
        self.hotswap_table.setHorizontalHeaderLabels([
            self.tr("preview_hotswap_order"),
            self.tr("preview_column_character"),
        ])
        for combo, options in ((self.profile_scale_mode, SCALE_MODES), (self.global_top_mode, TOP_MODES)):
            current = combo.currentData()
            combo.blockSignals(True)
            combo.clear()
            for value, label_key in options:
                combo.addItem(self.tr(label_key), value)
            combo.setCurrentIndex(max(0, combo.findData(current)))
            combo.blockSignals(False)
        self.profile_height.setPrefix(self.tr("preview_height_prefix"))
        self.global_width.setPrefix(self.tr("preview_width_prefix"))
        self.global_height.setPrefix(self.tr("preview_height_prefix"))
        self.profile_border_width.setSuffix(self.tr("preview_px_suffix"))
        self.grid_size.setSuffix(self.tr("preview_px_suffix"))
        self.snap_distance.setSuffix(self.tr("preview_px_suffix"))
        self.active_border_width.setSuffix(self.tr("preview_px_suffix"))
        for edit in (self.profile_hotkey, self.cycle_next_hotkey, self.cycle_previous_hotkey, self.cycle_last_hotkey, self.toggle_previews_hotkey):
            if isinstance(edit, HotkeyCaptureEdit):
                edit.setCapturePrompt(self.tr("preview_hotkey_capture_prompt"))
                edit.setIdleText(self.tr("preview_hotkey_placeholder"), self.tr("preview_hotkey_tooltip"))
            if not edit.text().strip():
                edit.setPlaceholderText(self.tr("preview_hotkey_placeholder"))
            edit.setToolTip(self.tr("preview_hotkey_tooltip"))
        if not str(self.profile_border_button.property("color_value") or ""):
            self.profile_border_button.setText(self.tr("preview_add_border"))
        self._load_global_controls()
        self._load_selected_profile()
        self.refresh_client_table()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(8, 8, 8, 8)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        self.intro_label = self._t_label("preview_intro")
        self.intro_label.setWordWrap(True)
        layout.addWidget(self.intro_label)

        toolbar = QHBoxLayout()
        self.refresh_sources_button = self._t_button("preview_refresh_sources")
        self.refresh_sources_button.clicked.connect(self._refresh_everything)
        self.show_all_button = self._t_button("preview_show_all")
        self.show_all_button.clicked.connect(lambda: self._set_previews_visible(True))
        self.hide_all_button = self._t_button("preview_hide_all")
        self.hide_all_button.clicked.connect(lambda: self._set_previews_visible(False))
        self.toggle_previews_hotkey = HotkeyCaptureEdit()
        self.toggle_previews_hotkey.setCapturePrompt(self.tr("preview_hotkey_capture_prompt"))
        self.toggle_previews_hotkey.setMaximumWidth(190)
        self.toggle_previews_hotkey.hotkeyChanged.connect(self._save_global_settings)
        toolbar.addWidget(self.refresh_sources_button)
        toolbar.addWidget(self.show_all_button)
        toolbar.addWidget(self.hide_all_button)
        toolbar.addSpacing(8)
        toolbar.addWidget(self._t_label("preview_toggle_hotkey_short"))
        toolbar.addWidget(self.toggle_previews_hotkey)
        toolbar.addStretch()
        layout.addLayout(toolbar)

        self.clients_group = self._t_group("preview_detected_clients")
        clients_layout = QVBoxLayout(self.clients_group)
        profile_toolbar = QHBoxLayout()
        self.offline_profile_name = QLineEdit()
        self._bind_translation(self.offline_profile_name, "preview_offline_placeholder", "placeholder")
        self.add_profile_button = self._t_button("preview_add_character")
        self.remove_profile_button = self._t_button("preview_remove_source")
        self.show_offline_profiles = self._t_checkbox("preview_show_offline_profiles")
        self.show_offline_profiles.setChecked(bool(self.manager.settings.get("show_offline_profiles", False)))
        self.add_profile_button.clicked.connect(self._add_offline_profile)
        self.remove_profile_button.clicked.connect(self._remove_selected_profile)
        self.show_offline_profiles.toggled.connect(self._toggle_offline_profiles)
        self.offline_profile_name.returnPressed.connect(self._add_offline_profile)
        profile_toolbar.addWidget(self.offline_profile_name, 1)
        profile_toolbar.addWidget(self.add_profile_button)
        profile_toolbar.addWidget(self.remove_profile_button)
        profile_toolbar.addWidget(self.show_offline_profiles)
        clients_layout.addLayout(profile_toolbar)

        self.clients_tabs = QTabWidget()
        self.client_table = QTableWidget(0, 6)
        self.client_table.setHorizontalHeaderLabels([
            self.tr("preview_column_preview"), self.tr("preview_column_character"),
            self.tr("preview_column_window"), self.tr("preview_column_hotkey"),
            self.tr("preview_column_crop"), self.tr("preview_column_actions"),
        ])
        self.client_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.client_table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.client_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.client_table.verticalHeader().setVisible(False)
        header = self.client_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.client_table.setColumnWidth(5, 96)
        self.client_table.itemSelectionChanged.connect(self._on_table_selection_changed)
        self.client_table.cellDoubleClicked.connect(self._edit_client_hotkey_from_table)
        self.clients_tabs.addTab(self.client_table, "")

        self.hotswap_table = QTableWidget(0, 2)
        self.hotswap_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.hotswap_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.hotswap_table.verticalHeader().setVisible(False)
        hotswap_header = self.hotswap_table.horizontalHeader()
        hotswap_header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hotswap_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.clients_tabs.addTab(self.hotswap_table, "")
        clients_layout.addWidget(self.clients_tabs)
        self.offline_profiles_note = QLabel()
        self.offline_profiles_note.setWordWrap(True)
        self.offline_profiles_note.setStyleSheet("color:#8fa097;font-size:9px;")
        self.offline_profiles_note.hide()
        clients_layout.addWidget(self.offline_profiles_note)

        self.other_windows_toggle = QToolButton()
        self._bind_translation(self.other_windows_toggle, "preview_other_windows")
        self.other_windows_toggle.setCheckable(True)
        self.other_windows_toggle.setChecked(False)
        self.other_windows_toggle.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextOnly
        )
        self.other_windows_toggle.setArrowType(Qt.ArrowType.NoArrow)
        self.other_windows_toggle.toggled.connect(self._toggle_other_windows)
        clients_layout.addWidget(self.other_windows_toggle)
        self.other_windows_panel = QWidget()
        other_layout = QHBoxLayout(self.other_windows_panel)
        other_layout.setContentsMargins(18, 2, 0, 2)
        self.other_window_combo = WheelSafeComboBox()
        self.refresh_other_button = self._t_button("preview_refresh_list")
        self.add_other_button = self._t_button("preview_add_selected_window")
        self.refresh_other_button.clicked.connect(self.refresh_other_windows)
        self.add_other_button.clicked.connect(self._add_other_window)
        other_layout.addWidget(self.other_window_combo, 1)
        other_layout.addWidget(self.refresh_other_button)
        other_layout.addWidget(self.add_other_button)
        self.other_windows_panel.hide()
        clients_layout.addWidget(self.other_windows_panel)
        layout.addWidget(self.clients_group)

        self.profile_group = self._t_group("preview_selected_group")
        profile_layout = QVBoxLayout(self.profile_group)
        profile_layout.setSpacing(8)
        self.selected_name_label = self._t_label("preview_none_selected")
        self.selected_name_label.setStyleSheet("font-weight:700;color:#e4bc55;")
        profile_layout.addWidget(self.selected_name_label)
        self.selection_hint = self._t_label("preview_selection_hint")
        self.selection_hint.setWordWrap(True)
        self.selection_hint.setStyleSheet("color:#9aa9a0;")
        profile_layout.addWidget(self.selection_hint)

        visibility_group = self._t_group("preview_visibility_group")
        visibility_layout = QHBoxLayout(visibility_group)
        self.profile_enabled = self._t_checkbox("preview_enable")
        self.profile_show_name = self._t_checkbox("preview_show_name")
        self.profile_show_location = self._t_checkbox("preview_show_location")
        visibility_layout.addWidget(self.profile_enabled)
        visibility_layout.addWidget(self.profile_show_name)
        visibility_layout.addWidget(self.profile_show_location)
        visibility_layout.addStretch()
        profile_layout.addWidget(visibility_group)

        geometry_group = self._t_group("preview_geometry_group")
        geometry_layout = QGridLayout(geometry_group)
        self.profile_lock_position = self._t_checkbox("preview_lock_position")
        self.profile_lock_size = self._t_checkbox("preview_lock_size")
        self.profile_scale_mode = WheelSafeComboBox()
        for value, label_key in SCALE_MODES:
            self.profile_scale_mode.addItem(self.tr(label_key), value)
        geometry_layout.addWidget(self.profile_lock_position, 0, 0)
        geometry_layout.addWidget(self.profile_lock_size, 0, 1)
        self.profile_scale_label = self._t_label("preview_display_scaling")
        geometry_layout.addWidget(self.profile_scale_label, 0, 2)
        geometry_layout.addWidget(self.profile_scale_mode, 0, 3)

        self.profile_custom_size = self._t_checkbox("preview_custom_size")
        geometry_layout.addWidget(self.profile_custom_size, 1, 0)
        geometry_layout.addWidget(self._t_label("preview_width"), 1, 1)
        self.profile_width = WheelSafeSpinBox()
        self.profile_width.setRange(120, 2400)
        geometry_layout.addWidget(self.profile_width, 1, 2)
        self.profile_height = WheelSafeSpinBox()
        self.profile_height.setRange(80, 1600)
        self.profile_height.setPrefix("H: ")
        geometry_layout.addWidget(self.profile_height, 1, 3)

        geometry_layout.addWidget(self._t_label("preview_crop_zoom"), 2, 0)
        self.profile_zoom = WheelSafeDoubleSpinBox()
        self.profile_zoom.setRange(1.0, 8.0)
        self.profile_zoom.setSingleStep(0.1)
        geometry_layout.addWidget(self.profile_zoom, 2, 1)
        geometry_layout.addWidget(self._t_label("preview_hover_zoom"), 2, 2)
        self.profile_hover_zoom = WheelSafeDoubleSpinBox()
        self.profile_hover_zoom.setRange(1.0, 2.5)
        self.profile_hover_zoom.setSingleStep(0.1)
        geometry_layout.addWidget(self.profile_hover_zoom, 2, 3)
        geometry_layout.setColumnStretch(3, 1)
        profile_layout.addWidget(geometry_group)

        hotkey_group = self._t_group("preview_direct_hotkey_group")
        hotkey_row = QHBoxLayout(hotkey_group)
        hotkey_row.addWidget(self._t_label("preview_direct_hotkey"))
        self.profile_hotkey = HotkeyCaptureEdit()
        self.profile_hotkey.setCapturePrompt(self.tr("preview_hotkey_capture_prompt"))
        hotkey_row.addWidget(self.profile_hotkey, 1)
        profile_layout.addWidget(hotkey_group)

        appearance_group = self._t_group("preview_appearance_group")
        appearance_layout = QGridLayout(appearance_group)
        self.profile_custom_opacity = self._t_checkbox("preview_custom_opacity")
        appearance_layout.addWidget(self.profile_custom_opacity, 0, 0)
        self.profile_opacity = WheelSafeSlider(Qt.Orientation.Horizontal)
        self.profile_opacity.setRange(25, 100)
        appearance_layout.addWidget(self.profile_opacity, 0, 1, 1, 2)
        self.profile_opacity_value = QLabel("100%")
        appearance_layout.addWidget(self.profile_opacity_value, 0, 3)

        appearance_layout.addWidget(self._t_label("preview_normal_border"), 1, 0)
        self.profile_border_button = QPushButton(self.tr("preview_add_border"))
        self.profile_border_button.clicked.connect(self._choose_profile_border)
        no_border_button = self._t_button("preview_remove_border")
        no_border_button.clicked.connect(self._remove_profile_border)
        self.profile_border_width = WheelSafeSpinBox()
        self.profile_border_width.setRange(1, 12)
        self.profile_border_width.setSuffix(" px")
        appearance_layout.addWidget(self.profile_border_button, 1, 1)
        appearance_layout.addWidget(no_border_button, 1, 2)
        appearance_layout.addWidget(self.profile_border_width, 1, 3)
        profile_layout.addWidget(appearance_group)

        crop_row = QHBoxLayout()
        self.crop_summary = self._t_label("preview_full_client")
        crop_button = self._t_button("preview_create_crop")
        crop_button.setObjectName("primaryButton")
        crop_button.clicked.connect(self._select_crop)
        reset_crop_button = self._t_button("preview_reset_crop")
        reset_crop_button.clicked.connect(self._reset_crop)
        crop_row.addWidget(self.crop_summary, 1)
        crop_row.addWidget(crop_button)
        crop_row.addWidget(reset_crop_button)
        profile_layout.addLayout(crop_row)
        layout.addWidget(self.profile_group)

        self.crop_favorites_group = self._t_group("preview_favorite_crops")
        crop_favorites_layout = QGridLayout(self.crop_favorites_group)
        self.crop_favorite_combo = WheelSafeComboBox()
        self.crop_favorite_name = QLineEdit()
        self._bind_translation(self.crop_favorite_name, "preview_crop_name_placeholder", "placeholder")
        save_selected_crop = self._t_button("preview_save_selected_crop")
        save_all_crops = self._t_button("preview_save_all_crops")
        apply_crop = self._t_button("preview_apply_selected_crop")
        apply_matching_crop = self._t_button("preview_apply_matching_crop")
        delete_crop = self._t_button("preview_delete")
        save_selected_crop.clicked.connect(self._save_selected_crop_favorite)
        save_all_crops.clicked.connect(self._save_all_crop_favorite)
        apply_crop.clicked.connect(self._apply_crop_favorite)
        apply_matching_crop.clicked.connect(self._apply_crop_favorite_matching)
        delete_crop.clicked.connect(self._delete_crop_favorite)
        crop_favorites_layout.addWidget(self._t_label("preview_saved_crop_sets"), 0, 0)
        crop_favorites_layout.addWidget(self.crop_favorite_combo, 0, 1)
        crop_favorites_layout.addWidget(apply_crop, 0, 2)
        crop_favorites_layout.addWidget(apply_matching_crop, 0, 3)
        crop_favorites_layout.addWidget(delete_crop, 0, 4)
        crop_favorites_layout.addWidget(self._t_label("preview_name"), 1, 0)
        crop_favorites_layout.addWidget(self.crop_favorite_name, 1, 1)
        crop_favorites_layout.addWidget(save_selected_crop, 1, 2)
        crop_favorites_layout.addWidget(save_all_crops, 1, 3, 1, 2)
        self.crop_favorite_hint = self._t_label("preview_crop_favorite_hint")
        self.crop_favorite_hint.setWordWrap(True)
        crop_favorites_layout.addWidget(self.crop_favorite_hint, 2, 0, 1, 5)
        layout.addWidget(self.crop_favorites_group)

        self.global_group = self._t_group("preview_global_behavior")
        global_layout = QGridLayout(self.global_group)
        global_layout.addWidget(self._t_label("preview_top_mode"), 0, 0)
        self.global_top_mode = WheelSafeComboBox()
        for value, label in TOP_MODES:
            self.global_top_mode.addItem(self.tr(label), value)
        global_layout.addWidget(self.global_top_mode, 0, 1, 1, 2)

        global_layout.addWidget(self._t_label("preview_global_size"), 1, 0)
        self.global_width = WheelSafeSpinBox()
        self.global_width.setRange(120, 2400)
        self.global_width.setPrefix("W: ")
        self.global_height = WheelSafeSpinBox()
        self.global_height.setRange(80, 1600)
        self.global_height.setPrefix("H: ")
        global_layout.addWidget(self.global_width, 1, 1)
        global_layout.addWidget(self.global_height, 1, 2)
        self.global_opacity = WheelSafeSlider(Qt.Orientation.Horizontal)
        self.global_opacity.setRange(25, 100)
        self.global_opacity_value = QLabel("100%")
        global_layout.addWidget(self._t_label("preview_global_opacity"), 2, 0)
        global_layout.addWidget(self.global_opacity, 2, 1, 1, 2)
        global_layout.addWidget(self.global_opacity_value, 2, 3)
        self.apply_global_size_button = self._t_button("preview_apply_size_all")
        self._bind_translation(self.apply_global_size_button, "preview_apply_size_tip", "tooltip")
        self.apply_global_size_button.clicked.connect(self._apply_global_size_to_all)
        self.apply_global_opacity_button = self._t_button("preview_apply_opacity_all")
        self._bind_translation(self.apply_global_opacity_button, "preview_apply_opacity_tip", "tooltip")
        self.apply_global_opacity_button.clicked.connect(self._apply_global_opacity_to_all)
        global_layout.addWidget(self.apply_global_size_button, 1, 3)
        global_layout.addWidget(self.apply_global_opacity_button, 2, 4)

        self.grid_enabled = self._t_checkbox("preview_use_grid")
        self.snap_previews = self._t_checkbox("preview_snap")
        self.hide_login_clients = self._t_checkbox("preview_hide_login")
        self.hide_active_preview = self._t_checkbox("preview_hide_active")
        self.minimize_inactive = self._t_checkbox("preview_minimize_inactive")
        self.restore_on_activate = self._t_checkbox("preview_restore_selected")
        self.hotkeys_context = self._t_checkbox("preview_hotkeys_context")
        self.cycle_include_custom = self._t_checkbox("preview_cycle_custom")
        self.preview_watchdog = self._t_checkbox("preview_watchdog")
        self.grid_size = WheelSafeSpinBox()
        self.grid_size.setRange(2, 200)
        self.grid_size.setSuffix(" px")
        self.snap_distance_label = self._t_label("preview_magnet_distance")
        self.snap_distance = WheelSafeSpinBox()
        self.snap_distance.setRange(3, 60)
        self.snap_distance.setSuffix(" px")
        global_layout.addWidget(self.grid_enabled, 3, 0)
        global_layout.addWidget(self._t_label("preview_grid_size"), 3, 1)
        global_layout.addWidget(self.grid_size, 3, 2)
        global_layout.addWidget(self.snap_previews, 3, 3, 1, 2)
        global_layout.addWidget(self.snap_distance_label, 4, 0)
        global_layout.addWidget(self.snap_distance, 4, 1)
        global_layout.addWidget(self.hide_login_clients, 5, 0, 1, 2)
        global_layout.addWidget(self.hide_active_preview, 5, 2, 1, 3)
        global_layout.addWidget(self.minimize_inactive, 6, 0, 1, 2)
        global_layout.addWidget(self.restore_on_activate, 6, 2, 1, 3)
        global_layout.addWidget(self.hotkeys_context, 7, 0, 1, 2)
        global_layout.addWidget(self.cycle_include_custom, 7, 2, 1, 3)
        global_layout.addWidget(self.preview_watchdog, 8, 0, 1, 5)
        self.preview_watchdog.setToolTip(self.tr("preview_watchdog_detail"))
        self.preview_watchdog_help = self._t_label("preview_watchdog_detail")
        self.preview_watchdog_help.setWordWrap(True)
        self.preview_watchdog_help.setStyleSheet("color:#9aa9a0;font-size:9px;")
        global_layout.addWidget(self.preview_watchdog_help, 9, 0, 1, 5)

        self.active_border_enabled = self._t_checkbox("preview_active_border")
        self.active_border_button = self._t_button("preview_choose_active_border")
        self.active_border_button.clicked.connect(self._choose_active_border)
        self.active_border_width = WheelSafeSpinBox()
        self.active_border_width.setRange(1, 12)
        self.active_border_width.setSuffix(" px")
        global_layout.addWidget(self.active_border_enabled, 10, 0)
        global_layout.addWidget(self.active_border_button, 10, 1, 1, 3)
        global_layout.addWidget(self.active_border_width, 10, 4)
        layout.addWidget(self.global_group)

        self.hotkey_group = self._t_group("preview_hotkey_group")
        hotkey_layout = QFormLayout(self.hotkey_group)
        self.cycle_next_hotkey = HotkeyCaptureEdit()
        self.cycle_previous_hotkey = HotkeyCaptureEdit()
        self.cycle_last_hotkey = HotkeyCaptureEdit()
        for hotkey_edit in (
            self.cycle_next_hotkey,
            self.cycle_previous_hotkey,
            self.cycle_last_hotkey,
        ):
            hotkey_edit.setCapturePrompt(self.tr("preview_hotkey_capture_prompt"))
        hotkey_layout.addRow(self._t_label("preview_next_source"), self.cycle_next_hotkey)
        hotkey_layout.addRow(self._t_label("preview_previous_source"), self.cycle_previous_hotkey)
        hotkey_layout.addRow(self._t_label("preview_last_source"), self.cycle_last_hotkey)
        self.hotkey_hint = self._t_label("preview_hotkey_hint")
        self.hotkey_hint.setWordWrap(True)
        hotkey_layout.addRow(self.hotkey_hint)
        layout.addWidget(self.hotkey_group)

        self.layouts_group = self._t_group("preview_layouts_group")
        layouts_layout = QGridLayout(self.layouts_group)
        self.layout_combo = WheelSafeComboBox()
        self.layout_name_edit = QLineEdit()
        self._bind_translation(self.layout_name_edit, "preview_layout_name_placeholder", "placeholder")
        self.layout_include_crops = self._t_checkbox("preview_layout_include_crops")
        self.layout_include_crops.setChecked(True)
        save_layout_button = self._t_button("preview_save_layout")
        apply_layout_button = self._t_button("preview_apply")
        delete_layout_button = self._t_button("preview_delete")
        save_layout_button.clicked.connect(self._save_layout)
        apply_layout_button.clicked.connect(self._apply_layout)
        delete_layout_button.clicked.connect(self._delete_layout)
        layouts_layout.addWidget(self._t_label("preview_saved_layouts"), 0, 0)
        layouts_layout.addWidget(self.layout_combo, 0, 1)
        layouts_layout.addWidget(apply_layout_button, 0, 2)
        layouts_layout.addWidget(delete_layout_button, 0, 3)
        layouts_layout.addWidget(self._t_label("preview_name"), 1, 0)
        layouts_layout.addWidget(self.layout_name_edit, 1, 1, 1, 2)
        layouts_layout.addWidget(save_layout_button, 1, 3)
        layouts_layout.addWidget(self.layout_include_crops, 2, 0, 1, 4)
        layout.addWidget(self.layouts_group)

        self.platform_note = self._t_label(
            "preview_platform_non_windows" if not IS_WINDOWS else "preview_platform_windows"
        )
        self.platform_note.setWordWrap(True)
        layout.addWidget(self.platform_note)
        layout.addStretch()
        scroll.setWidget(content)
        outer.addWidget(scroll)

        self.profile_enabled.toggled.connect(
            lambda value: self._save_selected_profile_values(enabled=bool(value))
        )
        self.profile_show_name.toggled.connect(
            lambda value: self._save_selected_profile_values(show_name=bool(value))
        )
        self.profile_show_location.toggled.connect(
            lambda value: self._save_selected_profile_values(show_location=bool(value))
        )
        self.profile_lock_position.toggled.connect(
            lambda value: self._save_selected_profile_values(lock_position=bool(value))
        )
        self.profile_lock_size.toggled.connect(
            lambda value: self._save_selected_profile_values(lock_size=bool(value))
        )
        self.profile_custom_size.toggled.connect(
            lambda value: self._save_selected_profile_values(custom_size=bool(value))
        )
        self.profile_custom_opacity.toggled.connect(
            lambda value: self._save_selected_profile_values(custom_opacity=bool(value))
        )
        self.profile_hotkey.hotkeyChanged.connect(
            lambda value: self._save_selected_profile_values(hotkey=normalize_hotkey(value))
        )
        self.profile_width.valueChanged.connect(
            lambda value: self._save_selected_profile_values(width=int(value))
        )
        self.profile_height.valueChanged.connect(
            lambda value: self._save_selected_profile_values(height=int(value))
        )
        self.profile_zoom.valueChanged.connect(
            lambda value: self._save_selected_profile_values(zoom=float(value))
        )
        self.profile_hover_zoom.valueChanged.connect(
            lambda value: self._save_selected_profile_values(hover_zoom=float(value))
        )
        self.profile_opacity.valueChanged.connect(self._on_opacity_changed)
        self.profile_border_width.valueChanged.connect(
            lambda value: self._save_selected_profile_values(border_width=int(value))
        )
        self.profile_scale_mode.currentIndexChanged.connect(self._save_profile_scale_mode)
        self.profile_custom_size.toggled.connect(self._update_override_controls)
        self.profile_custom_opacity.toggled.connect(self._update_override_controls)

        for widget in (
            self.grid_enabled,
            self.snap_previews,
            self.hide_login_clients,
            self.hide_active_preview,
            self.minimize_inactive,
            self.restore_on_activate,
            self.hotkeys_context,
            self.cycle_include_custom,
            self.preview_watchdog,
            self.active_border_enabled,
        ):
            widget.toggled.connect(self._save_global_settings)
        self.global_top_mode.currentIndexChanged.connect(self._save_global_settings)
        self.global_width.valueChanged.connect(self._save_global_settings)
        self.global_height.valueChanged.connect(self._save_global_settings)
        self.global_opacity.valueChanged.connect(self._on_global_opacity_changed)
        self.grid_size.valueChanged.connect(self._save_global_settings)
        self.snap_distance.valueChanged.connect(self._save_global_settings)
        self.active_border_width.valueChanged.connect(self._save_global_settings)
        self.cycle_next_hotkey.hotkeyChanged.connect(self._save_global_settings)
        self.cycle_previous_hotkey.hotkeyChanged.connect(self._save_global_settings)
        self.cycle_last_hotkey.hotkeyChanged.connect(self._save_global_settings)

    def _toggle_other_windows(self, checked: bool) -> None:
        suffix = "▼" if checked else ">"
        self.other_windows_toggle.setText(
            f"{self.tr('preview_other_windows')} {suffix}"
        )
        self.other_windows_panel.setVisible(checked)
        if checked:
            self.refresh_other_windows()

    def _refresh_everything(self) -> None:
        self.manager._last_client_signature = ()
        self.manager.refresh_clients()
        self.refresh_other_windows()

    def _on_clients_changed(self) -> None:
        self.refresh_client_table()
        if self.other_windows_panel.isVisible():
            self.refresh_other_windows()

    def _on_profiles_changed(self) -> None:
        self.refresh_layouts()
        self.refresh_crop_favorites()

    def _set_previews_visible(self, visible: bool) -> None:
        self.manager.settings["previews_visible"] = bool(visible)
        self.manager.sync_display_visibility()
        self.manager.save()

    def _selected_characters(self) -> list[str]:
        rows = sorted({index.row() for index in self.client_table.selectionModel().selectedRows()})
        values: list[str] = []
        for row in rows:
            item = self.client_table.item(row, 1)
            if item is None:
                continue
            key = str(item.data(Qt.ItemDataRole.UserRole) or "")
            if key:
                values.append(key)
        return values

    def refresh_client_table(self) -> None:
        selected = set(self._selected_profile_keys or self._selected_characters())
        self._loading = True
        self.client_table.setRowCount(0)
        self.hotswap_table.setRowCount(0)
        # Operational source/hotswap tables show only windows that are online.
        # Profiles for closed accounts stay untouched in config and are
        # automatically reused as soon as that character is detected again.
        names = list(self.manager.clients)
        offline_keys = [
            key for key in sorted(self.manager.profiles, key=lambda value: self.manager.display_name(value).casefold())
            if key not in self.manager.clients
        ]
        show_offline = bool(self.manager.settings.get("show_offline_profiles", False))
        if show_offline:
            names.extend(offline_keys)
        offline_count = len(offline_keys)
        if hasattr(self, "offline_profiles_note"):
            self.offline_profiles_note.setText(
                self.tr("preview_offline_profiles_hidden", count=offline_count)
            )
            self.offline_profiles_note.setVisible(offline_count > 0 and not show_offline)
        rows_to_select: list[int] = []
        for row, key in enumerate(names):
            client = self.manager.clients.get(key)
            profile = self.manager.ensure_profile(key)
            self.client_table.insertRow(row)
            self.hotswap_table.insertRow(row)
            enabled = QCheckBox()
            enabled.setChecked(bool(profile.get("enabled", True)))
            enabled.toggled.connect(
                lambda checked, source_key=key: self.manager.set_profile_enabled(source_key, checked)
            )
            container = QWidget()
            row_layout = QHBoxLayout(container)
            row_layout.setContentsMargins(4, 0, 4, 0)
            row_layout.addWidget(enabled)
            row_layout.addStretch()
            self.client_table.setCellWidget(row, 0, container)
            name_item = QTableWidgetItem(self.manager.display_name(key))
            name_item.setData(Qt.ItemDataRole.UserRole, key)
            self.client_table.setItem(row, 1, name_item)

            order_spin = WheelSafeSpinBox()
            order_spin.setRange(0, 999)
            order_spin.setSpecialValueText("—")
            order_spin.setValue(max(0, int(profile.get("cycle_order", 0) or 0)))
            order_spin.valueChanged.connect(
                lambda value, source_key=key: self._set_cycle_order(source_key, value)
            )
            self.hotswap_table.setCellWidget(row, 0, order_spin)
            hotswap_name = QTableWidgetItem(self.manager.display_name(key))
            hotswap_name.setData(Qt.ItemDataRole.UserRole, key)
            self.hotswap_table.setItem(row, 1, hotswap_name)
            if client is not None:
                kind = "EVE" if client.is_eve else (client.executable or self.tr("preview_column_window"))
                window_text = f"{kind} · {client.title}"
            else:
                window_text = self.tr("preview_offline_saved")
            self.client_table.setItem(row, 2, QTableWidgetItem(window_text))
            hotkey_value = normalize_hotkey(str(profile.get("hotkey", "") or ""))
            hotkey_text = hotkey_value or "—"
            if hotkey_value:
                shared_count = len(shared_hotkey_targets(
                    self.manager.profiles, self.manager.clients.keys(), hotkey_value
                ))
                if shared_count > 1:
                    hotkey_text = self.tr(
                        "preview_hotkey_shared_count", hotkey=hotkey_value, count=shared_count
                    )
            self.client_table.setItem(row, 3, QTableWidgetItem(hotkey_text))
            crop = profile.get("crop", {})
            crop_text = self._crop_text(crop if isinstance(crop, dict) else {})
            self.client_table.setItem(row, 4, QTableWidgetItem(crop_text))
            actions = QWidget()
            actions_layout = QHBoxLayout(actions)
            actions_layout.setContentsMargins(2, 2, 2, 2)
            focus_button = QPushButton(self.tr("preview_action_focus"))
            crop_button = QPushButton(self.tr("preview_action_crop"))
            focus_button.setFixedSize(40, 23)
            crop_button.setFixedSize(40, 23)
            if client is not None:
                focus_button.clicked.connect(
                    lambda _checked=False, hwnd=client.hwnd: self.manager.activate_client(hwnd, source="preview_settings")
                )
                crop_button.clicked.connect(
                    lambda _checked=False, source_key=key: self._crop_single_source(source_key)
                )
            else:
                focus_button.setEnabled(False)
                crop_button.setEnabled(False)
            actions_layout.addWidget(focus_button)
            actions_layout.addWidget(crop_button)
            self.client_table.setCellWidget(row, 5, actions)
            if key in selected:
                rows_to_select.append(row)
        self.client_table.clearSelection()
        selection_model = self.client_table.selectionModel()
        for row in rows_to_select:
            index = self.client_table.model().index(row, 0)
            selection_model.select(
                index,
                QItemSelectionModel.SelectionFlag.Select
                | QItemSelectionModel.SelectionFlag.Rows,
            )
        if self.client_table.rowCount() and not selection_model.hasSelection():
            index = self.client_table.model().index(0, 0)
            selection_model.select(
                index,
                QItemSelectionModel.SelectionFlag.Select
                | QItemSelectionModel.SelectionFlag.Rows,
            )
        self._loading = False
        if not self.client_table.rowCount():
            self._selected_character = ""
            self._selected_profile_keys.clear()
            self._load_selected_profile()
        else:
            self._on_table_selection_changed()

    def _edit_client_hotkey_from_table(self, row: int, column: int) -> None:
        if column != 3:
            return
        item = self.client_table.item(row, 1)
        if item is None:
            return
        source_key = str(item.data(Qt.ItemDataRole.UserRole) or "").strip()
        if not source_key:
            return
        profile = self.manager.ensure_profile(source_key)
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr("preview_hotkey_dialog_title"))
        dialog.setModal(True)
        dialog.setMinimumWidth(430)
        dialog_layout = QVBoxLayout(dialog)
        label = QLabel(
            self.tr(
                "preview_hotkey_dialog_message",
                character=self.manager.display_name(source_key),
            )
        )
        label.setWordWrap(True)
        dialog_layout.addWidget(label)
        capture = HotkeyCaptureEdit(str(profile.get("hotkey", "") or ""), dialog)
        capture.setCapturePrompt(self.tr("preview_hotkey_capture_prompt"))
        dialog_layout.addWidget(capture)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel,
            parent=dialog,
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        dialog_layout.addWidget(buttons)
        QTimer.singleShot(0, capture._begin_capture)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        self.manager.update_profiles(
            [source_key], hotkey=normalize_hotkey(capture.text())
        )
        self._selected_profile_keys = {source_key}
        self.refresh_client_table()

    def _set_cycle_order(self, source_key: str, value: int) -> None:
        if self._loading:
            return
        profile = self.manager.ensure_profile(source_key)
        profile["cycle_order"] = max(0, int(value))
        self.manager.save()

    def _toggle_offline_profiles(self, checked: bool) -> None:
        if self._loading:
            return
        self.manager.settings["show_offline_profiles"] = bool(checked)
        self.manager.save()
        self.refresh_client_table()

    def _add_offline_profile(self) -> None:
        name = self.offline_profile_name.text().strip()
        if not name:
            return
        self.manager.ensure_profile(name)
        self.manager.save()
        self.offline_profile_name.clear()
        self._selected_profile_keys = {name}
        self.refresh_client_table()

    def refresh_other_windows(self) -> None:
        self._other_window_items = self.manager.available_windows()
        self.other_window_combo.clear()
        for item in self._other_window_items:
            label = f"{item.executable or self.tr('preview_column_window')} · {item.title}"
            self.other_window_combo.addItem(label)
        self.other_window_combo.setEnabled(bool(self._other_window_items))

    def _add_other_window(self) -> None:
        index = self.other_window_combo.currentIndex()
        if index < 0 or index >= len(self._other_window_items):
            return
        source = self._other_window_items[index]
        name, accepted = QInputDialog.getText(
            self,
            self.tr("preview_add_source_title"),
            self.tr("preview_display_name"),
            text=source.title,
        )
        if not accepted:
            return
        key = self.manager.add_custom_window(source, name)
        self._selected_profile_keys = {key}
        self.refresh_client_table()
        self.refresh_other_windows()

    def _remove_selected_profile(self) -> None:
        names = self._selected_characters()
        if not names:
            return
        failed: list[str] = []
        for name in names:
            if name in self.manager.clients and not self.manager.is_custom_profile(name):
                failed.append(self.manager.display_name(name))
                continue
            self.manager.delete_profile(name)
        if failed:
            QMessageBox.information(
                self,
                self.tr("preview_character_profile_title"),
                self.tr("preview_close_before_remove") + "\n" + "\n".join(failed),
            )
        self._selected_profile_keys.clear()
        self.refresh_client_table()

    def _crop_text(self, crop: dict[str, object]) -> str:
        try:
            if all(
                abs(float(crop.get(key, default)) - default) < 0.001
                for key, default in (("x", 0.0), ("y", 0.0), ("w", 1.0), ("h", 1.0))
            ):
                return self.tr("preview_full_client")
            return (
                f"x {float(crop.get('x', 0)):.2f}, y {float(crop.get('y', 0)):.2f}, "
                f"w {float(crop.get('w', 1)):.2f}, h {float(crop.get('h', 1)):.2f}"
            )
        except (TypeError, ValueError):
            return self.tr("preview_full_client")

    def _on_table_selection_changed(self) -> None:
        if self._loading:
            return
        names = self._selected_characters()
        self._selected_profile_keys = set(names)
        self._selected_character = names[0] if names else ""
        self._load_selected_profile()

    def _set_color_button(self, button: QPushButton, color: str, empty_label: str) -> None:
        clean = str(color or "").strip()
        button.setProperty("color_value", clean)
        if not clean or not QColor(clean).isValid():
            button.setText(empty_label)
            button.setStyleSheet("")
            return
        qcolor = QColor(clean)
        text_color = "#000000" if qcolor.lightness() > 150 else "#ffffff"
        button.setText(clean.upper())
        button.setStyleSheet(f"background:{clean};color:{text_color};font-weight:700;")

    def _load_selected_profile(self) -> None:
        self._loading = True
        names = self._selected_characters()
        enabled = bool(names)
        self.profile_group.setEnabled(enabled)
        if not enabled:
            self.selected_name_label.setText(self.tr("preview_none_selected"))
            self._loading = False
            return
        name = names[0]
        profile = self.manager.ensure_profile(name)
        self.selected_name_label.setText(
            self.manager.display_name(name)
            if len(names) == 1
            else self.tr("preview_multiple_selected", count=len(names))
        )
        self.profile_enabled.setChecked(bool(profile.get("enabled", True)))
        self.profile_show_name.setChecked(bool(profile.get("show_name", True)))
        self.profile_show_location.setChecked(bool(profile.get("show_location", False)))
        self.profile_lock_position.setChecked(bool(profile.get("lock_position", False)))
        self.profile_lock_size.setChecked(bool(profile.get("lock_size", False)))
        scale_mode = str(profile.get("scale_mode", "fit" if profile.get("preserve_aspect") else "stretch") or "stretch")
        self.profile_scale_mode.setCurrentIndex(max(0, self.profile_scale_mode.findData(scale_mode)))
        self.profile_hotkey.setText(normalize_hotkey(str(profile.get("hotkey", "") or "")))
        self.profile_custom_size.setChecked(bool(profile.get("custom_size", False)))
        self.profile_width.setValue(max(120, int(profile.get("width", 320) or 320)))
        self.profile_height.setValue(max(80, int(profile.get("height", 190) or 190)))
        self.profile_zoom.setValue(max(1.0, float(profile.get("zoom", 1.0) or 1.0)))
        self.profile_hover_zoom.setValue(max(1.0, float(profile.get("hover_zoom", 1.0) or 1.0)))
        self.profile_custom_opacity.setChecked(bool(profile.get("custom_opacity", False)))
        opacity = round(max(0.25, min(1.0, float(profile.get("opacity", 1.0) or 1.0))) * 100)
        self.profile_opacity.setValue(opacity)
        self.profile_opacity_value.setText(f"{opacity}%")
        self._set_color_button(
            self.profile_border_button,
            str(profile.get("border_color", "") or ""),
            self.tr("preview_add_border"),
        )
        self.profile_border_width.setValue(max(1, int(profile.get("border_width", 3) or 3)))
        crop = profile.get("crop", {})
        self.crop_summary.setText(self._crop_text(crop if isinstance(crop, dict) else {}))
        self._loading = False
        self._update_override_controls()

    def _update_override_controls(self, *_args: object) -> None:
        self.profile_width.setEnabled(self.profile_custom_size.isChecked())
        self.profile_height.setEnabled(self.profile_custom_size.isChecked())
        self.profile_opacity.setEnabled(self.profile_custom_opacity.isChecked())

    def _save_selected_profile_values(self, **values: object) -> None:
        if self._loading or not values:
            return
        names = self._selected_characters()
        if not names:
            return
        self._update_override_controls()
        self.manager.update_profiles(names, **values)
        self.manager.sync_display_visibility()
        self._selected_profile_keys = set(names)
        self.refresh_client_table()

    def _save_profile_scale_mode(self, *_args: object) -> None:
        mode = str(self.profile_scale_mode.currentData() or "stretch")
        self._save_selected_profile_values(
            scale_mode=mode,
            preserve_aspect=mode == "fit",
        )

    def _save_selected_profile(self, *_args: object) -> None:
        # Compatibility helper for code paths that intentionally apply the
        # complete visible profile. Interactive controls use the property-
        # specific method above so a multi-selection changes only the setting
        # the user touched.
        self._save_selected_profile_values(
            enabled=self.profile_enabled.isChecked(),
            show_name=self.profile_show_name.isChecked(),
            show_location=self.profile_show_location.isChecked(),
            lock_position=self.profile_lock_position.isChecked(),
            lock_size=self.profile_lock_size.isChecked(),
            scale_mode=str(self.profile_scale_mode.currentData() or "stretch"),
            preserve_aspect=str(self.profile_scale_mode.currentData() or "stretch") == "fit",
            hotkey=normalize_hotkey(self.profile_hotkey.text()),
            custom_size=self.profile_custom_size.isChecked(),
            width=self.profile_width.value(),
            height=self.profile_height.value(),
            zoom=self.profile_zoom.value(),
            hover_zoom=self.profile_hover_zoom.value(),
            custom_opacity=self.profile_custom_opacity.isChecked(),
            opacity=self.profile_opacity.value() / 100.0,
            border_color=str(self.profile_border_button.property("color_value") or ""),
            border_width=self.profile_border_width.value(),
        )

    def _on_opacity_changed(self, value: int) -> None:
        self.profile_opacity_value.setText(f"{value}%")
        self._save_selected_profile_values(opacity=value / 100.0)

    def _choose_profile_border(self) -> None:
        current = QColor(str(self.profile_border_button.property("color_value") or "#d8b65a"))
        color = QColorDialog.getColor(current, self, self.tr("preview_border_color_title"))
        if color.isValid():
            self._set_color_button(self.profile_border_button, color.name(), self.tr("preview_add_border"))
            self._save_selected_profile_values(border_color=color.name())

    def _remove_profile_border(self) -> None:
        self._set_color_button(self.profile_border_button, "", self.tr("preview_add_border"))
        self._save_selected_profile_values(border_color="")

    def _crop_single_source(self, name: str) -> None:
        selected = self.manager.edit_crop(name, self)
        if selected is not None:
            self._selected_profile_keys = {name}
            self.refresh_client_table()

    def _select_crop(self) -> None:
        names = self._selected_characters()
        if not names:
            return
        primary = names[0]
        selected_crop = self.manager.edit_crop(primary, self)
        if selected_crop is None:
            return
        if len(names) > 1:
            for name in names[1:]:
                self.manager.ensure_profile(name).update({"crop": dict(selected_crop), "zoom": 1.0})
                display = self.manager.displays.get(name)
                if display is not None:
                    display.apply_profile()
            self.manager.save()
        favorite_name, accepted = QInputDialog.getText(
            self,
            self.tr("preview_save_crop_title"),
            self.tr("preview_favorite_name_optional"),
        )
        if accepted and favorite_name.strip():
            self.manager.save_crop_favorite(favorite_name, names)
            self.crop_favorite_combo.setCurrentText(favorite_name.strip())
        self._selected_profile_keys = set(names)
        self._load_selected_profile()
        self.refresh_client_table()

    def _reset_crop(self) -> None:
        names = self._selected_characters()
        if not names:
            return
        self.manager.update_profiles(
            names,
            crop=dict(DEFAULT_PROFILE["crop"]),
            zoom=1.0,
        )
        self._load_selected_profile()
        self.refresh_client_table()

    def refresh_crop_favorites(self) -> None:
        if not hasattr(self, "crop_favorite_combo"):
            return
        selected = self.crop_favorite_combo.currentText()
        self.crop_favorite_combo.clear()
        self.crop_favorite_combo.addItems(sorted(self.manager.crop_favorites, key=str.casefold))
        if selected:
            self.crop_favorite_combo.setCurrentText(selected)

    def _favorite_name(self) -> str:
        return self.crop_favorite_name.text().strip() or self.crop_favorite_combo.currentText().strip()

    def _save_selected_crop_favorite(self) -> None:
        names = self._selected_characters()
        name = self._favorite_name()
        if not names or not name:
            QMessageBox.information(self, self.tr("preview_favorite_crops"), self.tr("preview_crop_select_and_name"))
            return
        self.manager.save_crop_favorite(name, names)
        self.crop_favorite_name.clear()
        self.refresh_crop_favorites()
        self.crop_favorite_combo.setCurrentText(name)

    def _save_all_crop_favorite(self) -> None:
        name = self._favorite_name()
        if not name:
            QMessageBox.information(self, self.tr("preview_favorite_crops"), self.tr("preview_crop_enter_name"))
            return
        names: list[str] = []
        for source_key, profile in self.manager.profiles.items():
            crop = profile.get("crop", {})
            if not isinstance(crop, dict):
                continue
            is_full = all(
                abs(float(crop.get(key, default)) - default) < 0.001
                for key, default in (("x", 0.0), ("y", 0.0), ("w", 1.0), ("h", 1.0))
            )
            if not is_full or float(profile.get("zoom", 1.0) or 1.0) > 1.001:
                names.append(source_key)
        if not names:
            QMessageBox.information(self, self.tr("preview_favorite_crops"), self.tr("preview_crop_none_saved"))
            return
        self.manager.save_crop_favorite(name, names)
        self.crop_favorite_name.clear()
        self.refresh_crop_favorites()
        self.crop_favorite_combo.setCurrentText(name)

    def _apply_crop_favorite(self) -> None:
        name = self.crop_favorite_combo.currentText().strip()
        names = self._selected_characters()
        if not name or not names:
            return
        applied = self.manager.apply_crop_favorite(name, names)
        if not applied:
            QMessageBox.information(
                self,
                self.tr("preview_favorite_crops"),
                self.tr("preview_crop_no_matching_source"),
            )
        self._load_selected_profile()
        self.refresh_client_table()

    def _apply_crop_favorite_matching(self) -> None:
        name = self.crop_favorite_combo.currentText().strip()
        if not name:
            return
        applied = self.manager.apply_crop_favorite_to_matching_profiles(name)
        if not applied:
            QMessageBox.information(
                self,
                self.tr("preview_favorite_crops"),
                self.tr("preview_crop_no_matching_profile"),
            )
        self._load_selected_profile()
        self.refresh_client_table()

    def _delete_crop_favorite(self) -> None:
        name = self.crop_favorite_combo.currentText().strip()
        if name:
            self.manager.delete_crop_favorite(name)
            self.refresh_crop_favorites()

    def _load_global_controls(self) -> None:
        self._loading = True
        settings = self.manager.settings
        self.global_top_mode.setCurrentIndex(
            max(0, self.global_top_mode.findData(str(settings.get("top_mode", "always"))))
        )
        self.global_width.setValue(max(120, int(settings.get("global_width", 320) or 320)))
        self.global_height.setValue(max(80, int(settings.get("global_height", 190) or 190)))
        global_opacity = round(max(0.25, min(1.0, float(settings.get("global_opacity", 1.0) or 1.0))) * 100)
        self.global_opacity.setValue(global_opacity)
        self.global_opacity_value.setText(f"{global_opacity}%")
        self.grid_enabled.setChecked(bool(settings.get("grid_enabled", False)))
        self.grid_size.setValue(max(2, int(settings.get("grid_size", 10) or 10)))
        self.snap_distance.setValue(max(3, int(settings.get("snap_distance", 14) or 14)))
        self.snap_previews.setChecked(bool(settings.get("snap_previews", True)))
        self.hide_login_clients.setChecked(bool(settings.get("hide_login_clients", True)))
        self.hide_active_preview.setChecked(bool(settings.get("hide_active_preview", False)))
        self.minimize_inactive.setChecked(bool(settings.get("minimize_inactive_clients", False)))
        self.restore_on_activate.setChecked(bool(settings.get("restore_on_activate", True)))
        self.hotkeys_context.setChecked(bool(settings.get("hotkeys_only_when_eve_active", True)))
        self.cycle_include_custom.setChecked(bool(settings.get("cycle_include_custom_windows", False)))
        self.preview_watchdog.setChecked(bool(settings.get("watchdog_enabled", False)))
        self.active_border_enabled.setChecked(bool(settings.get("active_border_enabled", True)))
        self._set_color_button(
            self.active_border_button,
            str(settings.get("active_border_color", "#e8c24f") or "#e8c24f"),
            self.tr("preview_choose_active_border"),
        )
        self.active_border_width.setValue(max(1, int(settings.get("active_border_width", 3) or 3)))
        self.cycle_next_hotkey.setText(str(settings.get("cycle_next_hotkey", "Tab") or ""))
        self.cycle_previous_hotkey.setText(str(settings.get("cycle_previous_hotkey", "Shift+Tab") or ""))
        self.cycle_last_hotkey.setText(str(settings.get("cycle_last_hotkey", "") or ""))
        self.toggle_previews_hotkey.setText(str(settings.get("toggle_previews_hotkey", "") or ""))
        self._loading = False

    def _save_global_settings(self, *_args: object) -> None:
        if self._loading:
            return
        settings = self.manager.settings
        previous_hide_login = bool(settings.get("hide_login_clients", True))
        settings.update({
            "top_mode": str(self.global_top_mode.currentData() or "always"),
            "global_width": self.global_width.value(),
            "global_height": self.global_height.value(),
            "global_opacity": self.global_opacity.value() / 100.0,
            "grid_enabled": self.grid_enabled.isChecked(),
            "grid_size": self.grid_size.value(),
            "snap_distance": self.snap_distance.value(),
            "snap_previews": self.snap_previews.isChecked(),
            "hide_login_clients": self.hide_login_clients.isChecked(),
            "hide_active_preview": self.hide_active_preview.isChecked(),
            "minimize_inactive_clients": self.minimize_inactive.isChecked(),
            "restore_on_activate": self.restore_on_activate.isChecked(),
            "hotkeys_only_when_eve_active": self.hotkeys_context.isChecked(),
            "cycle_include_custom_windows": self.cycle_include_custom.isChecked(),
            "watchdog_enabled": self.preview_watchdog.isChecked(),
            "active_border_enabled": self.active_border_enabled.isChecked(),
            "active_border_color": str(self.active_border_button.property("color_value") or "#e8c24f"),
            "active_border_width": self.active_border_width.value(),
            "cycle_next_hotkey": normalize_hotkey(self.cycle_next_hotkey.text()),
            "cycle_previous_hotkey": normalize_hotkey(self.cycle_previous_hotkey.text()),
            "cycle_last_hotkey": normalize_hotkey(self.cycle_last_hotkey.text()),
            "toggle_previews_hotkey": normalize_hotkey(self.toggle_previews_hotkey.text()),
        })
        for display in self.manager.displays.values():
            display.apply_profile()
        self.manager.save()
        if previous_hide_login != self.hide_login_clients.isChecked():
            self.manager._last_client_signature = ()
            self.manager.refresh_clients()
        self.manager.sync_display_visibility()

    def _on_global_opacity_changed(self, value: int) -> None:
        self.global_opacity_value.setText(f"{value}%")
        self._save_global_settings()

    def _choose_active_border(self) -> None:
        current = QColor(str(self.active_border_button.property("color_value") or "#e8c24f"))
        color = QColorDialog.getColor(current, self, self.tr("preview_active_border_title"))
        if color.isValid():
            self._set_color_button(
                self.active_border_button,
                color.name(),
                self.tr("preview_choose_active_border"),
            )
            self._save_global_settings()

    def _apply_global_size_to_all(self) -> None:
        self.manager.settings["global_width"] = self.global_width.value()
        self.manager.settings["global_height"] = self.global_height.value()
        self.manager.apply_global_size_to_all()
        self._load_selected_profile()
        self.refresh_client_table()

    def _apply_global_opacity_to_all(self) -> None:
        self.manager.settings["global_opacity"] = self.global_opacity.value() / 100.0
        self.manager.apply_global_opacity_to_all()
        self._load_selected_profile()
        self.refresh_client_table()

    def refresh_layouts(self) -> None:
        if not hasattr(self, "layout_combo"):
            return
        selected = self.layout_combo.currentText()
        self.layout_combo.clear()
        self.layout_combo.addItems(sorted(self.manager.layouts, key=str.casefold))
        if selected:
            self.layout_combo.setCurrentText(selected)

    def _save_layout(self) -> None:
        name = self.layout_name_edit.text().strip() or self.layout_combo.currentText().strip()
        if not name:
            QMessageBox.information(self, self.tr("preview_layouts_group"), self.tr("preview_layout_enter_name"))
            return
        self.manager.save_layout(name, include_crops=self.layout_include_crops.isChecked())
        self.layout_name_edit.clear()
        self.refresh_layouts()
        self.layout_combo.setCurrentText(name)

    def _apply_layout(self) -> None:
        name = self.layout_combo.currentText().strip()
        if name and self.manager.apply_layout(name):
            self._load_global_controls()
            self.refresh_client_table()

    def _delete_layout(self) -> None:
        name = self.layout_combo.currentText().strip()
        if not name:
            return
        self.manager.delete_layout(name)
        self.refresh_layouts()

    def active_eve_character(self) -> str:
        return self.manager.active_eve_character()

    def active_or_last_eve_character(self) -> str:
        return self.manager.active_or_last_eve_character()

    def refresh_locations(self) -> None:
        self.manager.refresh_locations()

    def has_enabled_eve_previews(self) -> bool:
        return self.manager.has_enabled_eve_previews()

    def shutdown(self) -> None:
        self.manager.shutdown()

