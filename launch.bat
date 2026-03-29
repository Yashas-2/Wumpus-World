@echo off
REM Wumpus World Game Launcher for Windows
REM This script automatically finds and runs the game

title Wumpus World - Game Launcher
color 0A

echo.
echo ====================================
echo    WUMPUS WORLD - INTERACTIVE GAME
echo ====================================
echo.
echo Starting game...
echo.

REM Try to find Python in common locations
if exist "python.exe" (
    python.exe wumpus_world_game.py
    goto end
)

if exist ".venv\Scripts\python.exe" (
    .venv\Scripts\python.exe wumpus_world_game.py
    goto end
)

if exist "venv\Scripts\python.exe" (
    venv\Scripts\python.exe wumpus_world_game.py
    goto end
)

REM Try to call Python from PATH
python wumpus_world_game.py
if errorlevel 1 (
    echo.
    echo ERROR: Could not find Python!
    echo Please ensure Python 3.7+ is installed
    echo and Tkinter is available.
    echo.
    echo Download Python from: https://www.python.org/downloads/
    pause
)

:end
