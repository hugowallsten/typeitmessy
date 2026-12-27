@echo off
title Type It Messy
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo.
  echo  Type It Messy needs Node.js, which is free. Opening the download page...
  echo  Install it, then double-click TypeItMessy.bat again.
  echo.
  start "" https://nodejs.org/en/download
  pause
  exit /b 1
)
node setup.js
if errorlevel 1 pause
timeout /t 6 >nul
