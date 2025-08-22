#!/bin/bash

# Telegram Userbot System Launcher
# For Linux and macOS

echo ""
echo "========================================"
echo "   TELEGRAM USERBOT SYSTEM LAUNCHER"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if we're in the right directory
if [ ! -f "start_system.py" ]; then
    echo "❌ start_system.py not found. Please run this script from the project directory."
    exit 1
fi

echo "🚀 Starting Telegram Userbot System..."
echo ""

# Start the system
python3 start_system.py

echo ""
echo "System stopped."
