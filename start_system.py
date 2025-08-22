#!/usr/bin/env python3
"""
Master System Launcher
Starts the entire Telegram Userbot system with one command
"""

import os
import sys
import time
import signal
import subprocess
import threading
import asyncio
import logging
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('system.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class SystemLauncher:
    def __init__(self):
        self.processes = {}
        self.running = False
        self.startup_time = None
        
    def check_dependencies(self):
        """Check if all required dependencies are installed"""
        logger.info("🔍 Checking system dependencies...")
        
        required_packages = [
            'telethon', 'flask', 'sqlalchemy', 'cryptography', 
            'requests', 'python-dotenv', 'tgcrypto'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package.replace('-', '_'))
                logger.info(f"✅ {package}")
            except ImportError:
                missing_packages.append(package)
                logger.error(f"❌ {package} - MISSING")
        
        if missing_packages:
            logger.error(f"❌ Missing packages: {', '.join(missing_packages)}")
            logger.info("🔧 Installing missing packages...")
            for package in missing_packages:
                try:
                    subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
                    logger.info(f"✅ Installed {package}")
                except subprocess.CalledProcessError:
                    logger.error(f"❌ Failed to install {package}")
                    return False
        
        return True
    
    def check_configuration(self):
        """Check if configuration files exist and are valid"""
        logger.info("🔧 Checking configuration...")
        
        # Check .env file
        if not os.path.exists('.env'):
            logger.error("❌ .env file not found")
            logger.info("🔧 Creating default .env file...")
            self.create_default_env()
        
        # Check if API credentials are set
        try:
            from config import Config
            if not Config.API_ID or Config.API_ID == 'your_api_id_here':
                logger.error("❌ API_ID not configured in .env")
                return False
            if not Config.API_HASH or Config.API_HASH == 'your_api_hash_here':
                logger.error("❌ API_HASH not configured in .env")
                return False
            logger.info("✅ Configuration valid")
            return True
        except Exception as e:
            logger.error(f"❌ Configuration error: {e}")
            return False
    
    def create_default_env(self):
        """Create default .env file"""
        env_content = """# Telegram API Configuration
API_ID=your_api_id_here
API_HASH=your_api_hash_here
DATABASE_URL=sqlite:///userbot.db
SECRET_KEY=your-secret-key-change-this-in-production

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=userbot.log

# Session Configuration
SESSION_NAME=userbot_session

# Offline Recovery Settings
CHECK_MISSED_MESSAGES=true
MISSED_MESSAGES_LIMIT=100
OFFLINE_RECOVERY_DELAY=0.1

# Web Dashboard Settings
WEB_DASHBOARD_HOST=127.0.0.1
WEB_DASHBOARD_PORT=5000
WEB_DASHBOARD_DEBUG=false

# Spam Detection Settings
SPAM_SCORE_THRESHOLD=2.5
RATE_LIMIT_MESSAGES=3
RATE_LIMIT_WINDOW=30

# Auto-Restrict Settings
AUTO_RESTRICT_ENABLED=true
AUTO_RESTRICT_DURATION=3600
"""
        
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(env_content)
        logger.info("✅ Created default .env file")
    
    def start_userbot(self):
        """Start the Telegram userbot"""
        logger.info("🤖 Starting Telegram Userbot...")
        try:
            process = subprocess.Popen(
                [sys.executable, 'main.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            self.processes['userbot'] = process
            logger.info("✅ Telegram Userbot started")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to start userbot: {e}")
            return False
    
    def start_web_dashboard(self):
        """Start the web dashboard"""
        logger.info("🌐 Starting Web Dashboard...")
        try:
            process = subprocess.Popen(
                [sys.executable, 'web_dashboard/app.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            self.processes['web_dashboard'] = process
            logger.info("✅ Web Dashboard started")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to start web dashboard: {e}")
            return False
    
    def start_background_tasks(self):
        """Start background maintenance tasks"""
        logger.info("⚙️ Starting background tasks...")
        try:
            # Start database maintenance
            process = subprocess.Popen(
                [sys.executable, 'utils/maintenance.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            self.processes['maintenance'] = process
            logger.info("✅ Background tasks started")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to start background tasks: {e}")
            return False
    
    def monitor_processes(self):
        """Monitor running processes"""
        while self.running:
            for name, process in self.processes.items():
                if process.poll() is not None:
                    logger.warning(f"⚠️ {name} process stopped unexpectedly")
                    # Restart the process
                    if name == 'userbot':
                        self.start_userbot()
                    elif name == 'web_dashboard':
                        self.start_web_dashboard()
                    elif name == 'maintenance':
                        self.start_background_tasks()
            time.sleep(10)
    
    def show_status(self):
        """Show system status"""
        logger.info("📊 System Status:")
        logger.info(f"🕐 Uptime: {datetime.now() - self.startup_time}")
        
        for name, process in self.processes.items():
            status = "🟢 Running" if process.poll() is None else "🔴 Stopped"
            logger.info(f"  {name}: {status}")
        
        # Show web dashboard info
        logger.info("🌐 Web Dashboard:")
        logger.info("  URL: http://127.0.0.1:5000")
        logger.info("  Username: admin")
        logger.info("  Password: admin123")
        
        # Show userbot info
        logger.info("🤖 Telegram Userbot:")
        logger.info("  Commands: /help for available commands")
        logger.info("  Logs: userbot.log")
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"🛑 Received signal {signum}, shutting down...")
        self.stop()
    
    def stop(self):
        """Stop all processes"""
        logger.info("🛑 Stopping all processes...")
        self.running = False
        
        for name, process in self.processes.items():
            try:
                process.terminate()
                process.wait(timeout=5)
                logger.info(f"✅ {name} stopped")
            except subprocess.TimeoutExpired:
                process.kill()
                logger.warning(f"⚠️ {name} force killed")
            except Exception as e:
                logger.error(f"❌ Error stopping {name}: {e}")
        
        logger.info("✅ System shutdown complete")
    
    def start(self):
        """Start the entire system"""
        logger.info("🚀 Starting Telegram Userbot System...")
        self.startup_time = datetime.now()
        
        # Check dependencies
        if not self.check_dependencies():
            logger.error("❌ Dependency check failed")
            return False
        
        # Check configuration
        if not self.check_configuration():
            logger.error("❌ Configuration check failed")
            logger.info("🔧 Please configure your API credentials in .env file")
            return False
        
        # Start processes
        success = True
        success &= self.start_userbot()
        success &= self.start_web_dashboard()
        success &= self.start_background_tasks()
        
        if not success:
            logger.error("❌ Failed to start some processes")
            self.stop()
            return False
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        self.running = True
        
        # Start monitoring thread
        monitor_thread = threading.Thread(target=self.monitor_processes, daemon=True)
        monitor_thread.start()
        
        # Show status
        time.sleep(3)  # Wait for processes to start
        self.show_status()
        
        logger.info("🎉 System started successfully!")
        logger.info("📱 Press Ctrl+C to stop the system")
        
        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("🛑 Keyboard interrupt received")
        finally:
            self.stop()
        
        return True

def main():
    """Main function"""
    launcher = SystemLauncher()
    launcher.start()

if __name__ == "__main__":
    main()
