from __future__ import annotations

import os
import sys
from pathlib import Path

APP_RUN_NAME = "PEARL_PlunderEscalationRoutesLocals"


def launch_command() -> str:
    if getattr(sys, "frozen", False):
        return f'"{Path(sys.executable).resolve()}" --minimized'
    pythonw = Path(sys.executable)
    if os.name == "nt" and pythonw.name.lower() == "python.exe":
        possible = pythonw.with_name("pythonw.exe")
        if possible.exists():
            pythonw = possible
    main_script = Path(__file__).resolve().parent.parent / "main.py"
    return f'"{pythonw}" "{main_script}" --minimized'


def set_start_with_windows(enabled: bool) -> tuple[bool, str]:
    if os.name != "nt":
        return False, "A inicialização automática está disponível apenas no Windows."
    try:
        import winreg

        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            key_path,
            0,
            winreg.KEY_SET_VALUE,
        ) as key:
            if enabled:
                winreg.SetValueEx(key, APP_RUN_NAME, 0, winreg.REG_SZ, launch_command())
            else:
                try:
                    winreg.DeleteValue(key, APP_RUN_NAME)
                except FileNotFoundError:
                    pass
        return True, ""
    except OSError as exc:
        return False, str(exc)
