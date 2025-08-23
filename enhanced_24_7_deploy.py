#!/usr/bin/env python3
"""
Enhanced 24/7 Telegram Userbot Deployment
========================================

Advanced deployment script with multiple deployment options:
1. Local 24/7 deployment with monitoring
2. Cloud deployment (Heroku, Railway, DigitalOcean)
3. Docker containerization
4. System service setup
5. Advanced monitoring and auto-restart
6. Health checks and notifications
"""

import os
import sys
import time
import signal
import subprocess
import threading
import json
import logging
import requests
import psutil
from datetime import datetime, timedelta
import argparse
import platform
import shutil
from pathlib import Path

class EnhancedDeployer:
    def __init__(self):
        self.processes = {}
        self.running = True
        self.restart_count = {}
        self.max_restarts = 15
        self.restart_delay = 20
        self.health_check_interval = 30
        self.last_health_check = {}
        
        # Setup enhanced logging
        self.setup_logging()
        
        # Signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        # Performance monitoring
        self.performance_data = {
            'cpu_usage': [],
            'memory_usage': [],
            'uptime': datetime.now()
        }
    
    def setup_logging(self):
        """Setup enhanced logging with rotation"""
        log_dir = Path('logs')
        log_dir.mkdir(exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/enhanced_deployment.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def signal_handler(self, signum, frame):
        """Enhanced signal handler with graceful shutdown"""
        self.logger.info(f"🛑 Received signal {signum}, initiating graceful shutdown...")
        self.running = False
        self.stop_all_processes()
        self.save_performance_data()
        sys.exit(0)
    
    def check_system_requirements(self):
        """Check system requirements and resources"""
        self.logger.info("🔍 Checking system requirements...")
        
        # Check Python version
        if sys.version_info < (3, 8):
            self.logger.error("❌ Python 3.8+ required")
            return False
        
        # Check available memory
        memory = psutil.virtual_memory()
        if memory.available < 500 * 1024 * 1024:  # 500MB
            self.logger.warning("⚠️ Low memory available: {:.1f}MB".format(memory.available / 1024 / 1024))
        
        # Check disk space
        disk = psutil.disk_usage('.')
        if disk.free < 100 * 1024 * 1024:  # 100MB
            self.logger.error("❌ Insufficient disk space")
            return False
        
        # Check internet connectivity
        try:
            requests.get('https://api.telegram.org', timeout=5)
            self.logger.info("✅ Internet connectivity OK")
        except:
            self.logger.warning("⚠️ Internet connectivity issues")
        
        return True
    
    def install_dependencies(self):
        """Install all required dependencies"""
        self.logger.info("📦 Installing dependencies...")
        
        requirements = [
            'telethon>=1.24.0',
            'flask>=2.0.0',
            'sqlalchemy>=1.4.0',
            'cryptography>=3.4.0',
            'requests>=2.25.0',
            'psutil>=5.8.0',
            'python-dotenv>=0.19.0',
            'gunicorn>=20.1.0',
            'tgcrypto>=1.2.0',
            'schedule>=1.1.0'
        ]
        
        for req in requirements:
            try:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', req])
                self.logger.info(f"✅ Installed {req}")
            except subprocess.CalledProcessError:
                self.logger.error(f"❌ Failed to install {req}")
                return False
        
        return True
    
    def create_enhanced_launcher(self):
        """Create an enhanced launcher script"""
        launcher_content = '''#!/usr/bin/env python3
"""
Enhanced 24/7 Launcher
======================
Advanced launcher with monitoring, auto-restart, and health checks
"""

import os
import sys
import time
import signal
import subprocess
import threading
import logging
from datetime import datetime
import psutil

class EnhancedLauncher:
    def __init__(self):
        self.processes = {}
        self.running = True
        self.restart_count = {}
        self.max_restarts = 20
        self.restart_delay = 15
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/enhanced_launcher.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        self.logger.info(f"Shutdown signal received: {signum}")
        self.running = False
        self.stop_all_processes()
        sys.exit(0)
    
    def start_process(self, name, command, cwd=None):
        try:
            self.logger.info(f"Starting {name}...")
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=cwd or os.getcwd(),
                text=True
            )
            
            self.processes[name] = process
            self.restart_count[name] = 0
            self.logger.info(f"{name} started with PID {process.pid}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to start {name}: {e}")
            return False
    
    def stop_process(self, name):
        if name in self.processes:
            process = self.processes[name]
            try:
                process.terminate()
                process.wait(timeout=10)
                self.logger.info(f"{name} stopped gracefully")
            except subprocess.TimeoutExpired:
                process.kill()
                self.logger.warning(f"{name} force killed")
            del self.processes[name]
    
    def stop_all_processes(self):
        for name in list(self.processes.keys()):
            self.stop_process(name)
    
    def check_process_health(self, name):
        if name not in self.processes:
            return False
        
        process = self.processes[name]
        if process.poll() is not None:
            return False
        
        # Check memory usage
        try:
            process_obj = psutil.Process(process.pid)
            memory_mb = process_obj.memory_info().rss / 1024 / 1024
            if memory_mb > 1000:  # 1GB limit
                self.logger.warning(f"{name} high memory usage: {memory_mb:.1f}MB")
        except:
            pass
        
        return True
    
    def restart_process(self, name):
        if name not in self.processes:
            return False
        
        self.restart_count[name] += 1
        if self.restart_count[name] > self.max_restarts:
            self.logger.error(f"{name} exceeded max restarts")
            return False
        
        self.logger.info(f"Restarting {name} (attempt {self.restart_count[name]})")
        self.stop_process(name)
        time.sleep(self.restart_delay)
        
        # Restart based on process type
        if name == 'userbot':
            return self.start_process(name, [sys.executable, 'main.py'])
        elif name == 'web_dashboard':
            return self.start_process(name, [sys.executable, 'web_dashboard/app.py'])
        elif name == 'maintenance':
            return self.start_process(name, [sys.executable, 'utils/maintenance.py'])
        
        return False
    
    def monitor_processes(self):
        while self.running:
            for name in list(self.processes.keys()):
                if not self.check_process_health(name):
                    if not self.restart_process(name):
                        self.logger.error(f"Failed to restart {name}")
                        del self.processes[name]
            time.sleep(30)
    
    def start_all_services(self):
        services = [
            ('userbot', [sys.executable, 'main.py']),
            ('web_dashboard', [sys.executable, 'web_dashboard/app.py']),
            ('maintenance', [sys.executable, 'utils/maintenance.py'])
        ]
        
        for name, command in services:
            if not self.start_process(name, command):
                self.logger.error(f"Failed to start {name}")
                return False
        
        return True
    
    def run(self):
        self.logger.info("🚀 Starting Enhanced 24/7 Launcher...")
        
        if not self.start_all_services():
            self.logger.error("Failed to start services")
            return
        
        # Start monitoring
        monitor_thread = threading.Thread(target=self.monitor_processes, daemon=True)
        monitor_thread.start()
        
        self.logger.info("✅ All services started and monitoring active")
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("Keyboard interrupt received")
        finally:
            self.stop_all_processes()

if __name__ == '__main__':
    launcher = EnhancedLauncher()
    launcher.run()
'''
        
        with open('enhanced_launcher.py', 'w') as f:
            f.write(launcher_content)
        
        # Make executable on Unix systems
        if platform.system() != 'Windows':
            os.chmod('enhanced_launcher.py', 0o755)
        
        self.logger.info("✅ Enhanced launcher created")
    
    def create_docker_enhanced(self):
        """Create enhanced Docker configuration"""
        dockerfile_content = '''# Enhanced Telegram Userbot Dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    curl \\
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create logs directory
RUN mkdir -p logs

# Create non-root user
RUN useradd -m -u 1000 userbot && chown -R userbot:userbot /app
USER userbot

# Expose web dashboard port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:5000/api/health || exit 1

# Start the enhanced launcher
CMD ["python", "enhanced_launcher.py"]
'''
        
        with open('Dockerfile.enhanced', 'w') as f:
            f.write(dockerfile_content)
        
        # Enhanced docker-compose
        compose_content = '''version: '3.8'

services:
  telegram-userbot:
    build:
      context: .
      dockerfile: Dockerfile.enhanced
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - PYTHONUNBUFFERED=1
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./userbot_session.session:/app/userbot_session.session
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    deploy:
      resources:
        limits:
          memory: 1G
        reservations:
          memory: 512M
'''
        
        with open('docker-compose.enhanced.yml', 'w') as f:
            f.write(compose_content)
        
        self.logger.info("✅ Enhanced Docker files created")
    
    def create_cloud_deployment(self):
        """Create cloud deployment configurations"""
        
        # Heroku Procfile
        procfile_content = '''web: gunicorn web_dashboard.app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120
worker: python enhanced_launcher.py
'''
        with open('Procfile.enhanced', 'w') as f:
            f.write(procfile_content)
        
        # Railway configuration
        railway_config = {
            "build": {
                "builder": "nixpacks"
            },
            "deploy": {
                "startCommand": "python enhanced_launcher.py",
                "healthcheckPath": "/api/health",
                "healthcheckTimeout": 300,
                "restartPolicyType": "ON_FAILURE",
                "restartPolicyMaxRetries": 10
            }
        }
        
        with open('railway.json', 'w') as f:
            json.dump(railway_config, f, indent=2)
        
        # DigitalOcean App Platform
        do_app_spec = {
            "name": "telegram-userbot",
            "services": [
                {
                    "name": "userbot",
                    "source_dir": "/",
                    "github": {
                        "repo": "your-username/telegram-userbot",
                        "branch": "main"
                    },
                    "run_command": "python enhanced_launcher.py",
                    "environment_slug": "python",
                    "instance_count": 1,
                    "instance_size_slug": "basic-xxs"
                }
            ],
            "envs": [
                {
                    "key": "FLASK_ENV",
                    "value": "production"
                }
            ]
        }
        
        with open('do-app.yaml', 'w') as f:
            json.dump(do_app_spec, f, indent=2)
        
        self.logger.info("✅ Cloud deployment files created")
    
    def create_system_service_enhanced(self):
        """Create enhanced system service"""
        service_content = '''[Unit]
Description=Enhanced Telegram Userbot Service
After=network.target
Wants=network-online.target

[Service]
Type=simple
User=root
WorkingDirectory=/path/to/your/bot
ExecStart=/usr/bin/python3 /path/to/your/bot/enhanced_launcher.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
Environment=PYTHONUNBUFFERED=1

# Resource limits
LimitNOFILE=65536
LimitNPROC=4096

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths=/path/to/your/bot

[Install]
WantedBy=multi-user.target
'''
        
        with open('telegram-userbot-enhanced.service', 'w') as f:
            f.write(service_content)
        
        self.logger.info("✅ Enhanced system service file created")
    
    def create_monitoring_script(self):
        """Create monitoring and health check script"""
        monitor_content = '''#!/usr/bin/env python3
"""
Enhanced Monitoring Script
==========================
Monitors system health, performance, and sends notifications
"""

import os
import sys
import time
import requests
import psutil
import json
from datetime import datetime
import logging

class EnhancedMonitor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.health_data = {}
        
    def check_web_dashboard(self):
        """Check web dashboard health"""
        try:
            response = requests.get('http://localhost:5000/api/health', timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def check_userbot_process(self):
        """Check if userbot process is running"""
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if 'python' in proc.info['name'] and 'main.py' in ' '.join(proc.info['cmdline']):
                    return True
            except:
                continue
        return False
    
    def get_system_stats(self):
        """Get system statistics"""
        return {
            'cpu_percent': psutil.cpu_percent(),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_percent': psutil.disk_usage('.').percent,
            'uptime': time.time() - psutil.boot_time()
        }
    
    def save_health_report(self):
        """Save health report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'web_dashboard': self.check_web_dashboard(),
            'userbot_process': self.check_userbot_process(),
            'system_stats': self.get_system_stats()
        }
        
        with open('logs/health_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def run_monitoring(self):
        """Run continuous monitoring"""
        while True:
            report = self.save_health_report()
            
            # Log status
            status = "✅" if report['web_dashboard'] and report['userbot_process'] else "❌"
            self.logger.info(f"{status} Health Check - Web: {report['web_dashboard']}, Bot: {report['userbot_process']}")
            
            time.sleep(60)  # Check every minute

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    monitor = EnhancedMonitor()
    monitor.run_monitoring()
'''
        
        with open('enhanced_monitor.py', 'w') as f:
            f.write(monitor_content)
        
        if platform.system() != 'Windows':
            os.chmod('enhanced_monitor.py', 0o755)
        
        self.logger.info("✅ Enhanced monitoring script created")
    
    def deploy_local_enhanced(self):
        """Deploy locally with enhanced features"""
        self.logger.info("🚀 Starting enhanced local deployment...")
        
        # Create enhanced launcher
        self.create_enhanced_launcher()
        
        # Start the enhanced launcher
        try:
            subprocess.run([sys.executable, 'enhanced_launcher.py'])
        except KeyboardInterrupt:
            self.logger.info("Shutdown requested")
    
    def deploy_cloud_enhanced(self):
        """Prepare for enhanced cloud deployment"""
        self.logger.info("☁️ Preparing enhanced cloud deployment...")
        
        self.create_enhanced_launcher()
        self.create_docker_enhanced()
        self.create_cloud_deployment()
        self.create_monitoring_script()
        
        self.logger.info("✅ Enhanced cloud deployment ready!")
        self.logger.info("📁 Files created:")
        self.logger.info("  - enhanced_launcher.py")
        self.logger.info("  - Dockerfile.enhanced")
        self.logger.info("  - docker-compose.enhanced.yml")
        self.logger.info("  - Procfile.enhanced")
        self.logger.info("  - railway.json")
        self.logger.info("  - do-app.yaml")
        self.logger.info("  - enhanced_monitor.py")
    
    def save_performance_data(self):
        """Save performance data"""
        data = {
            'uptime': str(datetime.now() - self.performance_data['uptime']),
            'final_stats': {
                'cpu_usage': self.performance_data['cpu_usage'][-10:] if self.performance_data['cpu_usage'] else [],
                'memory_usage': self.performance_data['memory_usage'][-10:] if self.performance_data['memory_usage'] else []
            }
        }
        
        with open('logs/performance_data.json', 'w') as f:
            json.dump(data, f, indent=2)

def main():
    parser = argparse.ArgumentParser(description='Enhanced 24/7 Telegram Userbot Deployment')
    parser.add_argument('--mode', choices=['local', 'cloud', 'docker', 'service', 'monitor'], 
                       default='local', help='Deployment mode')
    parser.add_argument('--install-deps', action='store_true', 
                       help='Install dependencies')
    
    args = parser.parse_args()
    
    deployer = EnhancedDeployer()
    
    # Check system requirements
    if not deployer.check_system_requirements():
        sys.exit(1)
    
    # Install dependencies if requested
    if args.install_deps:
        if not deployer.install_dependencies():
            sys.exit(1)
    
    # Deploy based on mode
    if args.mode == 'local':
        deployer.deploy_local_enhanced()
    elif args.mode == 'cloud':
        deployer.deploy_cloud_enhanced()
    elif args.mode == 'docker':
        deployer.create_docker_enhanced()
        deployer.logger.info("✅ Docker files created. Run: docker-compose -f docker-compose.enhanced.yml up -d")
    elif args.mode == 'service':
        deployer.create_system_service_enhanced()
        deployer.logger.info("✅ Service file created. Install with systemctl")
    elif args.mode == 'monitor':
        deployer.create_monitoring_script()
        deployer.logger.info("✅ Monitor script created. Run: python enhanced_monitor.py")

if __name__ == '__main__':
    main()
