#!/bin/bash

# Wumpus World Game Launcher for Linux/macOS
# This script automatically finds and runs the game

echo ""
echo "===================================="
echo "   WUMPUS WORLD - INTERACTIVE GAME"
echo "===================================="
echo ""
echo "Starting game..."
echo ""

# Try to run with python3
if command -v python3 &> /dev/null; then
    python3 wumpus_world_game.py
    exit 0
fi

# Try to run with python
if command -v python &> /dev/null; then
    python wumpus_world_game.py
    exit 0
fi

# If we get here, Python wasn't found
echo "ERROR: Could not find Python!"
echo "Please ensure Python 3.7+ is installed"
echo ""
echo "Install Python:"
echo "  Ubuntu/Debian: sudo apt-get install python3 python3-tk"
echo "  macOS: brew install python3"
echo ""
