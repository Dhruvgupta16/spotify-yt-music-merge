@echo off
cd /d "%~dp0"
title Build SpotifyToYTMusic Executable
echo ==============================================
echo Building Standalone Executable with PyInstaller...
echo ==============================================
python scripts/build_exe.py
if errorlevel 1 (
    echo.
    echo Build failed! Check the errors above.
    pause
    exit /b %errorlevel%
)
echo.
echo Executable is ready in dist\SpotifyToYTMusic\SpotifyToYTMusic.exe
pause
