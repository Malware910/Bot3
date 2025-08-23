#!/usr/bin/env python3
"""
Status Checker for Telegram Userbot
==================================

Simple script to check the status of your Telegram Userbot
and provide useful information about its health.
"""

import os
import sys
import time
import psutil
import requests
import json
from datetime import datetime
from pathlib import Path

def check_python_version():
    """Check Python version"""
    print(f"🐍 Python Version: {sys.version}")
    if sys.version_info < (3, 8):
        print("⚠️  Warning: Python 3.8+ recommended")
    else:
        print("✅ Python version OK")

def check_dependencies():
    """Check if required dependencies are installed"""
    print("\n📦 Checking Dependencies:")
    
    dependencies = [
        'telethon', 'flask', 'sqlalchemy', 'cryptography',
        'requests', 'psutil', 'dotenv', 'tgcrypto'
    ]
    
    missing = []
    for dep in dependencies:
        try:
            if dep == 'dotenv':
                __import__('dotenv')
            else:
                __import__(dep)
            print(f"✅ {dep}")
        except ImportError:
            print(f"❌ {dep} - MISSING")
            missing.append(dep)
    
    if missing:
        print(f"\n⚠️  Missing dependencies: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
    else:
        print("\n✅ All dependencies installed")

def check_configuration():
    """Check configuration files"""
    print("\n⚙️  Checking Configuration:")
    
    # Check .env file
    if Path('.env').exists():
        print("✅ .env file exists")
        try:
            with open('.env', 'r') as f:
                content = f.read()
                if 'API_ID' in content and 'API_HASH' in content:
                    print("✅ API credentials configured")
                else:
                    print("❌ API credentials missing in .env")
        except Exception as e:
            print(f"❌ Error reading .env: {e}")
    else:
        print("❌ .env file missing")
    
    # Check main.py
    if Path('main.py').exists():
        print("✅ main.py exists")
    else:
        print("❌ main.py missing")
    
    # Check web dashboard
    if Path('web_dashboard/app.py').exists():
        print("✅ Web dashboard exists")
    else:
        print("❌ Web dashboard missing")

def check_processes():
    """Check if bot processes are running"""
    print("\n🤖 Checking Running Processes:")
    
    processes_found = []
    
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = ' '.join(proc.info['cmdline'])
            if 'python' in proc.info['name']:
                if 'main.py' in cmdline:
                    print(f"✅ Userbot running (PID: {proc.info['pid']})")
                    processes_found.append('userbot')
                elif 'web_dashboard/app.py' in cmdline:
                    print(f"✅ Web dashboard running (PID: {proc.info['pid']})")
                    processes_found.append('web_dashboard')
                elif 'enhanced_launcher.py' in cmdline:
                    print(f"✅ Enhanced launcher running (PID: {proc.info['pid']})")
                    processes_found.append('launcher')
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    if not processes_found:
        print("❌ No bot processes found running")
        print("💡 Start the bot with: python enhanced_launcher.py")
    else:
        print(f"✅ Found {len(processes_found)} running processes")

def check_web_dashboard():
    """Check if web dashboard is accessible"""
    print("\n🌐 Checking Web Dashboard:")
    
    try:
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        if response.status_code == 200:
            print("✅ Web dashboard accessible")
            try:
                data = response.json()
                print(f"📊 Status: {data.get('status', 'Unknown')}")
            except:
                pass
        else:
            print(f"⚠️  Web dashboard returned status {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Web dashboard not accessible")
        print("💡 Make sure the web dashboard is running")
    except Exception as e:
        print(f"❌ Error checking web dashboard: {e}")

def check_system_resources():
    """Check system resources"""
    print("\n💻 System Resources:")
    
    # CPU usage
    cpu_percent = psutil.cpu_percent(interval=1)
    print(f"🖥️  CPU Usage: {cpu_percent:.1f}%")
    
    # Memory usage
    memory = psutil.virtual_memory()
    print(f"🧠 Memory Usage: {memory.percent:.1f}% ({memory.used / 1024**3:.1f}GB / {memory.total / 1024**3:.1f}GB)")
    
    # Disk usage
    disk = psutil.disk_usage('.')
    print(f"💾 Disk Usage: {disk.percent:.1f}% ({disk.used / 1024**3:.1f}GB / {disk.total / 1024**3:.1f}GB)")
    
    # Network
    try:
        net_io = psutil.net_io_counters()
        print(f"🌐 Network: {net_io.bytes_sent / 1024**2:.1f}MB sent, {net_io.bytes_recv / 1024**2:.1f}MB received")
    except:
        print("🌐 Network: Unable to get network stats")

def check_logs():
    """Check recent logs"""
    print("\n📋 Recent Logs:")
    
    log_files = [
        'userbot.log',
        'system.log',
        'deployment.log',
        'logs/enhanced_launcher.log'
    ]
    
    for log_file in log_files:
        if Path(log_file).exists():
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    if lines:
                        last_line = lines[-1].strip()
                        print(f"📄 {log_file}: {last_line[:100]}...")
                    else:
                        print(f"📄 {log_file}: Empty")
            except Exception as e:
                print(f"📄 {log_file}: Error reading - {e}")
        else:
            print(f"📄 {log_file}: Not found")

def check_session_file():
    """Check session file"""
    print("\n🔐 Session File:")
    
    session_files = [
        'userbot_session.session',
        'anon.session'
    ]
    
    for session_file in session_files:
        if Path(session_file).exists():
            size = Path(session_file).stat().st_size
            print(f"✅ {session_file} exists ({size} bytes)")
        else:
            print(f"❌ {session_file} missing")

def generate_health_report():
    """Generate a comprehensive health report"""
    print("\n📊 Generating Health Report...")
    
    report = {
        'timestamp': datetime.now().isoformat(),
        'python_version': sys.version,
        'system_resources': {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_percent': psutil.disk_usage('.').percent
        },
        'processes': [],
        'web_dashboard': False,
        'session_files': []
    }
    
    # Check processes
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = ' '.join(proc.info['cmdline'])
            if 'python' in proc.info['name']:
                if 'main.py' in cmdline:
                    report['processes'].append('userbot')
                elif 'web_dashboard/app.py' in cmdline:
                    report['processes'].append('web_dashboard')
                elif 'enhanced_launcher.py' in cmdline:
                    report['processes'].append('launcher')
        except:
            continue
    
    # Check web dashboard
    try:
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        report['web_dashboard'] = response.status_code == 200
    except:
        pass
    
    # Check session files
    for session_file in ['userbot_session.session', 'anon.session']:
        if Path(session_file).exists():
            report['session_files'].append(session_file)
    
    # Save report
    with open('health_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print("✅ Health report saved to health_report.json")
    
    # Overall status
    overall_status = "🟢 Healthy" if (len(report['processes']) > 0 and report['web_dashboard']) else "🔴 Issues Detected"
    print(f"\n🎯 Overall Status: {overall_status}")

def main():
    print("🔍 Telegram Userbot Status Checker")
    print("=" * 40)
    print(f"⏰ Check time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    check_python_version()
    check_dependencies()
    check_configuration()
    check_processes()
    check_web_dashboard()
    check_system_resources()
    check_logs()
    check_session_file()
    generate_health_report()
    
    print("\n" + "=" * 40)
    print("✅ Status check complete!")
    print("\n💡 Quick Actions:")
    print("- Start bot: python enhanced_launcher.py")
    print("- View logs: tail -f logs/enhanced_launcher.log")
    print("- Web dashboard: http://localhost:5000")
    print("- Deploy to cloud: python deploy_to_cloud.py")

if __name__ == '__main__':
    main()
