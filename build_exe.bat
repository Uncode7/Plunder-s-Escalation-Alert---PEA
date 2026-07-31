@echo off
cd /d "%~dp0"

py -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --onefile ^
  --windowed ^
  --name "PEA-Plunder's Escalation Alert" ^
  --icon "resources\pea.ico" ^
  --add-data "resources;resources" ^
  --add-data "data;data" ^
  --collect-all PySide6.QtMultimedia ^
  main.py

if errorlevel 1 (
  echo.
  echo Falha ao compilar o PEA.
  pause
  exit /b 1
)

echo.
echo Compilacao concluida: dist\PEA-Plunder's Escalation Alert.exe
pause
