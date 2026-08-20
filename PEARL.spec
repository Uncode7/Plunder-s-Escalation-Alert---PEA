# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

from PyInstaller.utils.hooks import get_package_paths


datas = [('resources', 'resources'), ('data', 'data')]
binaries = []

# qtwebview2 0.5 has a PyInstaller path mismatch: its bundled hook stores
# package data under qtwebview2/lib, while its frozen-path helper resolves
# managed WebView2 assemblies from sys._MEIPASS/lib.  Mirror the package lib
# directly at bundle root so the one-file executable resolves the exact path
# the library requests.  The package copy is removed after Analysis to avoid
# paying the size cost twice.
_qtwebview2_base, _qtwebview2_package = get_package_paths('qtwebview2')
_qtwebview2_lib = Path(_qtwebview2_package) / 'lib'
if not _qtwebview2_lib.is_dir():
    raise SystemExit(f'qtwebview2 lib directory not found: {_qtwebview2_lib}')
datas.append((str(_qtwebview2_lib), 'lib'))
hiddenimports = ['qtwebview2', 'qtpy', 'clr', 'pythonnet']

<<<<<<< HEAD
# PEARL 1.0.10 uses qtwebview2 0.5 + Python.NET to host the Windows-provided
=======
# PEARL 1.0.6 uses qtwebview2 0.5 + Python.NET to host the Windows-provided
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
# WebView2 runtime. Qt WebEngine/Chromium must stay out of the executable.
webengine_excludes = [
    'PySide6.QtWebView',
    'PySide6.QtWebEngineCore',
    'PySide6.QtWebEngineQuick',
    'PySide6.QtWebEngineWidgets',
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=webengine_excludes,
    noarchive=False,
    optimize=0,
)


def _drop_webengine(entries):
    blocked = ('qtwebengine', 'webengineprocess', 'qt6webengine', 'chromium')
    return [
        entry for entry in entries
        if not any(token in ' '.join(str(part) for part in entry).lower() for token in blocked)
    ]


a.binaries = _drop_webengine(a.binaries)
a.datas = _drop_webengine(a.datas)


def _drop_duplicate_qtwebview2_package_lib(entries):
    cleaned = []
    for entry in entries:
        destination = str(entry[0]).replace('\\', '/').casefold().lstrip('./')
        if destination.startswith('qtwebview2/lib/'):
            continue
        cleaned.append(entry)
    return cleaned


# The explicit root/lib copy above is the canonical frozen payload.  Remove
# the package-hook duplicate so Pathfinder stays close to the pre-WebEngine
# executable size rather than carrying the assemblies twice.
a.binaries = _drop_duplicate_qtwebview2_package_lib(a.binaries)
a.datas = _drop_duplicate_qtwebview2_package_lib(a.datas)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="PEARL",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['resources\\pearl.ico'],
)
