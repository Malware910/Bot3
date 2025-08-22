#!/usr/bin/env python3
"""
System Status Checker
Quick status check for the Telegram Userbot System
"""

import os
import sys
import requests
import psutil
from pathlib import Path

def check_system_status():
    """Check the status of all system components"""
    print("🤖 TELEGRAM USERBOT SYSTEM STATUS")
    print("=" * 50)
    
    # Check if main files exist
    files_to_check = ["main.py", "config.py", ".env", "userbot.db"]
    print("\n📁 File Status:")
    for file in files_to_check:
        if Path(file).exists():
            print(f"✅ {file}")
        else:
            print(f"❌ {file}")
    
    # Check if processes are running
    print("\n⚙️ Process Status:")
    processes = {
        'userbot': 'main.py',
        'web_dashboard': 'web_dashboard/app.py',
        'maintenance': 'utils/maintenance.py'
    }
    
    for name, script in processes.items():
        running = False
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['name'] in ['python.exe', 'python']:
                    cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                    if script in cmdline:
                        running = True
                        print(f"✅ {name} (PID: {proc.info['pid']})")
                        break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        if not running:
            print(f"❌ {name} (Not running)")
    
    # Check web dashboard
    print("\n🌐 Web Dashboard:")
    try:
        response = requests.get('http://127.0.0.1:5000', timeout=5)
        if response.status_code == 200:
            print("✅ Online (http://127.0.0.1:5000)")
            print("   Login: admin / admin123")
        else:
            print(f"⚠️ Responding but status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Offline")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Check log files
    print("\n📄 Log Files:")
    log_files = ["userbot.log", "maintenance.log", "system.log"]
    for log_file in log_files:
        if Path(log_file).exists():
            size = Path(log_file).stat().st_size / 1024  # KB
            print(f"✅ {log_file} ({size:.1f} KB)")
        else:
            print(f"❌ {log_file}")
    
    print("\n" + "=" * 50)
    print("💡 Quick Commands:")
    print("• Start: python launch.py")
    print("• Status: python status.py")
    print("• Stop: Ctrl+C in terminal")

if __name__ == "__main__":
    check_system_status()
