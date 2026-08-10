@echo off
setlocal
cd /d "%~dp0"
set "PY=py -3.13"

echo Testando o componente nativo WebView2 usado pelo Pathfinder...
echo Uma pequena janela de teste pode aparecer por alguns segundos na primeira inicializacao.
echo.
%PY% main.py --pathfinder-webview-probe
set "RC=%ERRORLEVEL%"
echo.
if "%RC%"=="0" (
  echo [OK] WebView2/Python.NET inicializou corretamente no source.
) else (
  echo [ERROR] O teste WebView2 falhou com codigo %RC%.
  echo Envie esta saida junto com Exportar medidas antes de compilar.
)
pause
exit /b %RC%
