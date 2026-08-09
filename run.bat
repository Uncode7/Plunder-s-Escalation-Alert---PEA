@echo off
cd /d "%~dp0"
py -3.13 tools\check_build_environment.py
if errorlevel 1 (
  echo.
  echo Execute install_requirements.bat antes de iniciar esta versao.
  pause
  exit /b 1
)
py -3.13 main.py
