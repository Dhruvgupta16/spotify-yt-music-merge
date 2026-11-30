@echo off
cd /d "%~dp0"
title Spotify to YouTube Music Syncer
python app.py
if errorlevel 1 (
    echo.
    echo An error occurred running the app. Press any key to exit.
    pause >nul
)
