# PEARL 0.6.5

## Build-runtime guidance

PEARL now recommends Python 3.14 or newer for anyone compiling from source. The build scripts use the newest registered Python 3, verify the installed dependency versions and do not reject a future Python release merely for being newer.

PySide6 6.10.1+ is required because 6.10.1 introduced official Python 3.14 support. PyInstaller 6.15+ is required because 6.15 introduced Python 3.14 support.

If PEARL is built or run from source with Python older than 3.14, it displays a localized recommendation with a persistent “Do not show again” action. This does not mean users of the official PEARL.exe need Python installed: PyInstaller bundles the interpreter and dependencies into the executable.

PEARL 0.6.5 otherwise preserves the 0.6.4 concurrency redesign, serialized Ansiblex/Pharolux structure access, crash diagnostics and existing application behavior.
