@echo off
title Type It Messy debug
cd /d "%~dp0"
echo Node version:
node -v
echo.
echo Starting Type It Messy. Keep this window open. Messages appear below.
echo.
node server.js --app
echo.
echo Type It Messy stopped (exit code %errorlevel%).
pause
