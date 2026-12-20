@echo off
setlocal
cd /d "%~dp0"

set "PY=python"
where py >nul 2>nul && set "PY=py -3"

echo [Ritmada Arcade] Instalando dependencias de build...
%PY% -m pip install --upgrade pyinstaller PySide6 pillow >nul

echo [Ritmada Arcade] Gerando .exe standalone...
%PY% -m PyInstaller --noconfirm --clean --name RitmadaArcade --windowed ^
  --add-data "app;app" ^
  --collect-all PySide6.QtWebEngineCore ^
  --collect-all PySide6.QtWebEngineWidgets ^
  --collect-all PySide6.QtWebEngineCommon ^
  --hidden-import PySide6.QtWebEngineCore ^
  --hidden-import PySide6.QtWebEngineWidgets ^
  main.py

if errorlevel 1 (
  echo.
  echo [ERRO] Falha no build.
  pause
  exit /b 1
)

echo.
echo [OK] Build concluido.
echo Saida: %~dp0dist\RitmadaArcade\RitmadaArcade.exe
echo.
pause
