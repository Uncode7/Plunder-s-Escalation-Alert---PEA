@echo off
setlocal
cd /d "%~dp0"

set "PY=py -3.13"

echo Verificando Python 3.13 de 64 bits...
%PY% -c "import sys; print('Python', sys.version.split()[0], '64-bit' if sys.maxsize > 2**32 else '32-bit'); raise SystemExit(0 if sys.maxsize > 2**32 else 2)"
if errorlevel 1 goto :python_missing

%PY% -m pip install --upgrade pip
if errorlevel 1 goto :install_failed
%PY% -m pip install -r requirements-build.txt
if errorlevel 1 goto :install_failed

echo.
%PY% tools\check_build_environment.py
if errorlevel 1 goto :environment_failed
%PY% tools\check_qt_symbol_imports.py
if errorlevel 1 goto :environment_failed
%PY% tools\check_pathfinder_privacy.py
if errorlevel 1 goto :environment_failed

echo.
echo Testando inicializacao real do WebView2 no Python 3.13...
%PY% main.py --pathfinder-webview-probe
if errorlevel 1 goto :webview_failed
pause
exit /b 0

:environment_failed
echo.
echo O ambiente ou os imports Qt do PEARL nao passaram na verificacao.
pause
exit /b 1

:webview_failed
echo.
echo O backend WebView2 do Pathfinder nao inicializou neste Windows.
echo Nao compile ainda. Execute test_pathfinder_webview.bat e envie a saida junto com Exportar medidas.
pause
exit /b 1

:python_missing
echo.
echo Python 3.13 de 64 bits nao foi encontrado pelo Python Launcher.
echo Instale Python 3.13 x64 mantendo o Python Launcher habilitado e execute este BAT novamente.
pause
exit /b 1

:install_failed
echo.
echo Nao foi possivel instalar as dependencias no Python 3.13.
echo Revise a saida acima antes de compilar o PEARL.
pause
exit /b 1
