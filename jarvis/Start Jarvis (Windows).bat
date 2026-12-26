@echo off
rem Double-click to start Jarvis. The first time, this installs uv
rem (https://docs.astral.sh/uv), which fetches Python and everything Jarvis needs.
title Jarvis
cd /d "%~dp0"
set "PATH=%USERPROFILE%\.local\bin;%PATH%"
where uv >nul 2>nul
if not errorlevel 1 goto run
echo First start: getting Jarvis ready. This takes a few minutes.
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
where uv >nul 2>nul
if not errorlevel 1 goto run
echo Setup did not finish. Check your internet connection and try again.
pause
exit /b 1
:run
uv run --no-project --python 3.13 --with-requirements requirements.txt jarvis.py %*
pause
