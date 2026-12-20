@echo off
setlocal
cd /d "%~dp0"
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
%PY% "%~dp0main.py"
if errorlevel 1 (
  echo.
  echo [Ritmada Arcade] Falha ao iniciar. Instale dependencias:
  echo %PY% -m pip install PySide6 pillow
  echo.
  pause
)
