#!/usr/bin/env python3
"""
One-Command System Launcher
Simple launcher for the Telegram Userbot System
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def main():
    """Main launcher function"""
    print("🚀 Starting Telegram Userbot System...")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("main.py").exists():
        print("❌ Error: main.py not found!")
        print("Please run this script from the project directory.")
        return
    
    # Check if .env exists
    if not Path(".env").exists():
        print("❌ Error: .env file not found!")
        print("Please configure your API credentials first.")
        return
    
    try:
        # Start the system using the main launcher
        print("🔧 Initializing system components...")
        result = subprocess.run([sys.executable, "start_system.py"], 
                              capture_output=False, text=True)
        
        if result.returncode != 0:
            print("❌ System startup failed!")
            return
            
    except KeyboardInterrupt:
        print("\n🛑 System shutdown requested by user")
    except Exception as e:
        print(f"❌ Error starting system: {e}")

if __name__ == "__main__":
    main()
