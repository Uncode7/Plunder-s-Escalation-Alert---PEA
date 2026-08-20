@echo off
setlocal
cd /d "%~dp0"

set "PY=py -3.13"

echo Verificando Python 3.13 de 64 bits...
%PY% -c "import sys; print('Python', sys.version.split()[0], '64-bit' if sys.maxsize > 2**32 else '32-bit'); raise SystemExit(0 if sys.maxsize > 2**32 else 2)"
if errorlevel 1 goto :python_missing

%PY% tools\check_build_environment.py
if errorlevel 1 (
  echo.
  echo Dependencias ausentes ou incorretas. Execute install_requirements.bat primeiro.
  pause
  exit /b 1
)
%PY% tools\check_module_import_contracts.py
if errorlevel 1 (
  echo.
  echo Um contrato de importacao entre modulos do PEARL esta quebrado.
  pause
  exit /b 1
)

echo.
echo Testando importacao completa da janela principal no ambiente source...
%PY% -c "import app.main_window; print('app.main_window import OK')"
if errorlevel 1 (
  echo.
  echo A janela principal nao pode ser importada. A compilacao foi cancelada antes do PyInstaller.
  pause
  exit /b 1
)

%PY% tools\check_qt_symbol_imports.py
if errorlevel 1 (
  echo.
  echo O codigo usa um simbolo Qt sem o import correspondente.
  pause
  exit /b 1
)
%PY% tools\check_pathfinder_privacy.py
if errorlevel 1 (
  echo.
  echo A auditoria de privacidade do Pathfinder falhou.
  pause
  exit /b 1
)

echo.
echo Testando WebView2 no ambiente source antes da compilacao...
%PY% main.py --pathfinder-webview-probe
if errorlevel 1 (
  echo.
  echo O WebView2 nao inicializou no ambiente source. A compilacao foi cancelada.
  echo Execute test_pathfinder_webview.bat e envie a saida junto com Exportar medidas.
  pause
  exit /b 1
)

echo.
<<<<<<< HEAD
echo Compilando o PEARL 1.1.0 com Python 3.13...
=======
echo Compilando o PEARL 1.0.6 com Python 3.13...
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
%PY% -m PyInstaller ^
  --noconfirm ^
  --clean ^
  PEARL.spec

if errorlevel 1 (
  echo.
  echo Falha ao compilar o PEARL.
  pause
  exit /b 1
)

%PY% tools\check_webview2_bundle.py
if errorlevel 1 (
  echo.
  echo A auditoria encontrou um backend WebView2 antigo/incompativel no pacote.
  pause
  exit /b 1
)

%PY% tools\check_no_webengine_bundle.py
if errorlevel 1 (
  echo.
<<<<<<< HEAD
  echo O executavel incluiu Qt WebEngine/Chromium e perderia o ganho de tamanho da 1.1.0.
=======
  echo O executavel incluiu Qt WebEngine/Chromium e perderia o ganho de tamanho da 1.0.6.
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
  echo A compilacao foi interrompida para evitar distribuir esse pacote.
  pause
  exit /b 1
)

echo.
echo Testando WebView2 dentro do executavel compilado...
set "PEARL_WEBVIEW_PROBE_REPORT=%TEMP%\pearl-webview2-frozen-probe.txt"
del /q "%PEARL_WEBVIEW_PROBE_REPORT%" >nul 2>nul
dist\PEARL.exe --pathfinder-webview-probe
set "WEBVIEW_PROBE_EXIT=%ERRORLEVEL%"
if exist "%PEARL_WEBVIEW_PROBE_REPORT%" (
  echo.
  echo Diagnostico WebView2 empacotado:
  type "%PEARL_WEBVIEW_PROBE_REPORT%"
)
set "PEARL_WEBVIEW_PROBE_REPORT="
if not "%WEBVIEW_PROBE_EXIT%"=="0" (
  echo.
  echo O executavel foi criado, mas o WebView2 empacotado nao inicializou.
  echo Nao distribua este PEARL.exe. Envie esta saida junto com Exportar medidas.
  pause
  exit /b 1
)

echo.
echo Compilacao concluida: dist\PEARL.exe
%PY% -c "from pathlib import Path; p=Path(r'dist\PEARL.exe'); print('Tamanho final:', f'{p.stat().st_size / 1048576:.1f} MB')"
%PY% -c "import sys; print('Runtime usado na compilacao: Python', sys.version.split()[0])"
pause
exit /b 0

:python_missing
echo.
echo Python 3.13 de 64 bits nao foi encontrado pelo Python Launcher.
<<<<<<< HEAD
echo Instale Python 3.13 x64 antes de compilar o PEARL 1.1.0.
=======
echo Instale Python 3.13 x64 antes de compilar o PEARL 1.0.6.
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
pause
exit /b 1
