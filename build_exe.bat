@echo off
setlocal
cd /d "%~dp0"

echo Verificando dependencias...
py -c "import PySide6, requests, PyInstaller" >nul 2>&1
if errorlevel 1 (
  echo.
  echo Dependencias ausentes neste Python. Execute install_requirements.bat primeiro.
  pause
  exit /b 1
)

echo Compilando o PEARL 0.6.3 oficial...
py -m PyInstaller ^
  --noconfirm ^
  --clean ^
  PEARL.spec

if errorlevel 1 (
  echo.
  echo Falha ao compilar o PEARL.
  pause
  exit /b 1
)

echo.
echo Compilacao concluida: dist\PEARL.exe
pause
endlocal
