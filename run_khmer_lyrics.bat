@echo off
echo Setting up Windows Terminal for Khmer text display...

:: Set console to UTF-8
chcp 65001 > nul

:: Set environment variables for better Unicode support
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

echo.
echo 🇰🇭 Khmer Lyrics Viewer
echo =====================
echo.
echo Choose your preferred version:
echo [1] Terminal version (with romanization fallback)
echo [2] GUI version (better Khmer font support)
echo.
set /p choice="Enter your choice (1 or 2): "

if "%choice%"=="1" (
    echo.
    echo Starting terminal version...
    python Lyrics.py
) else if "%choice%"=="2" (
    echo.
    echo Starting GUI version...
    python lyrics_gui.py
) else (
    echo.
    echo Invalid choice. Starting terminal version by default...
    python Lyrics.py
)

echo.
pause
