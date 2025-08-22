#!/usr/bin/env python3
"""
24/7 Telegram Userbot Deployment Script
=======================================

This script provides multiple deployment options to run your Telegram Userbot 24/7:
1. Local service deployment
2. Cloud deployment preparation
3. Docker containerization
4. Systemd service setup
5. Monitoring and auto-restart

Usage:
    python deploy_24_7.py --mode [local|cloud|docker|service]
"""

import os
import sys
import time
import signal
import subprocess
import threading
import json
import logging
from datetime import datetime
import argparse
import psutil
import requests

class TelegramUserbotDeployer:
    def __init__(self):
        self.processes = {}
        self.running = True
        self.restart_count = 0
        self.max_restarts = 10
        self.restart_delay = 30
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('deployment.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        self.logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.running = False
        self.stop_all_processes()
        sys.exit(0)
    
    def check_dependencies(self):
        """Check if all required dependencies are installed"""
        required_packages = [
            'telethon', 'flask', 'sqlalchemy', 'cryptography',
            'requests', 'psutil', 'dotenv'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                if package == 'dotenv':
                    __import__('dotenv')
                else:
                    __import__(package)
            except ImportError:
                missing_packages.append(package)
        
        if missing_packages:
            self.logger.warning(f"Missing packages: {missing_packages}")
            self.logger.info("Attempting to install missing packages...")
            for package in missing_packages:
                try:
                    install_name = package if package != 'dotenv' else 'python-dotenv'
                    result = subprocess.run([sys.executable, '-m', 'pip', 'install', install_name], 
                                          capture_output=True, text=True)
                    if result.returncode == 0:
                        self.logger.info(f"Successfully installed {package}")
                    else:
                        self.logger.error(f"Failed to install {package}: {result.stderr}")
                except Exception as e:
                    self.logger.error(f"Error installing {package}: {e}")
        
        # Final check
        final_missing = []
        for package in required_packages:
            try:
                if package == 'dotenv':
                    __import__('dotenv')
                else:
                    __import__(package)
            except ImportError:
                final_missing.append(package)
        
        if final_missing:
            self.logger.error(f"Still missing packages after installation: {final_missing}")
            return False
        
        self.logger.info("All dependencies are available")
        return True
    
    def check_configuration(self):
        """Check if configuration files exist and are valid"""
        required_files = ['main.py', 'config.py', '.env']
        
        for file in required_files:
            if not os.path.exists(file):
                self.logger.error(f"Missing required file: {file}")
                return False
        
        # Check .env file
        try:
            with open('.env', 'r') as f:
                env_content = f.read()
                if 'API_ID' not in env_content or 'API_HASH' not in env_content:
                    self.logger.error("Missing API credentials in .env file")
                    return False
        except Exception as e:
            self.logger.error(f"Error reading .env file: {e}")
            return False
        
        return True
    
    def start_process(self, name, command, cwd=None):
        """Start a process and monitor it"""
        try:
            self.logger.info(f"Starting {name}...")
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=cwd or os.getcwd(),
                text=True
            )
            
            self.processes[name] = {
                'process': process,
                'command': command,
                'cwd': cwd,
                'start_time': datetime.now(),
                'restart_count': 0
            }
            
            self.logger.info(f"{name} started with PID {process.pid}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start {name}: {e}")
            return False
    
    def stop_process(self, name):
        """Stop a specific process"""
        if name in self.processes:
            process_info = self.processes[name]
            process = process_info['process']
            
            try:
                process.terminate()
                process.wait(timeout=10)
                self.logger.info(f"{name} stopped gracefully")
            except subprocess.TimeoutExpired:
                process.kill()
                self.logger.warning(f"{name} force killed")
            except Exception as e:
                self.logger.error(f"Error stopping {name}: {e}")
            
            del self.processes[name]
    
    def stop_all_processes(self):
        """Stop all running processes"""
        self.logger.info("Stopping all processes...")
        for name in list(self.processes.keys()):
            self.stop_process(name)
    
    def check_process_health(self, name):
        """Check if a process is still running and healthy"""
        if name not in self.processes:
            return False
        
        process_info = self.processes[name]
        process = process_info['process']
        
        # Check if process is still running
        if process.poll() is not None:
            self.logger.warning(f"{name} has stopped unexpectedly")
            return False
        
        # Check memory usage
        try:
            process_obj = psutil.Process(process.pid)
            memory_mb = process_obj.memory_info().rss / 1024 / 1024
            
            if memory_mb > 500:  # More than 500MB
                self.logger.warning(f"{name} using high memory: {memory_mb:.1f}MB")
            
            # Check CPU usage
            cpu_percent = process_obj.cpu_percent()
            if cpu_percent > 80:  # More than 80% CPU
                self.logger.warning(f"{name} using high CPU: {cpu_percent:.1f}%")
                
        except psutil.NoSuchProcess:
            self.logger.warning(f"{name} process not found")
            return False
        
        return True
    
    def restart_process(self, name):
        """Restart a specific process"""
        if name not in self.processes:
            return False
        
        process_info = self.processes[name]
        process_info['restart_count'] += 1
        
        if process_info['restart_count'] > self.max_restarts:
            self.logger.error(f"{name} exceeded maximum restart attempts")
            return False
        
        self.logger.info(f"Restarting {name} (attempt {process_info['restart_count']})")
        self.stop_process(name)
        time.sleep(self.restart_delay)
        return self.start_process(name, process_info['command'], process_info['cwd'])
    
    def monitor_processes(self):
        """Monitor all processes and restart if needed"""
        while self.running:
            for name in list(self.processes.keys()):
                if not self.check_process_health(name):
                    if not self.restart_process(name):
                        self.logger.error(f"Failed to restart {name}, removing from monitoring")
                        del self.processes[name]
            
            time.sleep(30)  # Check every 30 seconds
    
    def start_web_dashboard(self):
        """Start the web dashboard"""
        return self.start_process('web_dashboard', [sys.executable, 'web_dashboard/app.py'])
    
    def start_userbot(self):
        """Start the main userbot"""
        return self.start_process('userbot', [sys.executable, 'main.py'])
    
    def start_maintenance(self):
        """Start the maintenance service"""
        return self.start_process('maintenance', [sys.executable, 'utils/maintenance.py'])
    
    def deploy_local(self):
        """Deploy locally with monitoring"""
        self.logger.info("Starting local 24/7 deployment...")
        
        # Start all services
        services = [
            ('userbot', self.start_userbot),
            ('web_dashboard', self.start_web_dashboard),
            ('maintenance', self.start_maintenance)
        ]
        
        for name, start_func in services:
            if not start_func():
                self.logger.error(f"Failed to start {name}")
                return False
        
        # Start monitoring in a separate thread
        monitor_thread = threading.Thread(target=self.monitor_processes, daemon=True)
        monitor_thread.start()
        
        self.logger.info("All services started. Monitoring active...")
        
        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("Received interrupt, shutting down...")
            self.running = False
            self.stop_all_processes()
    
    def create_dockerfile(self):
        """Create a Dockerfile for containerization"""
        dockerfile_content = '''# Telegram Userbot Dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 userbot && chown -R userbot:userbot /app
USER userbot

# Expose web dashboard port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:5000/api/stats || exit 1

# Start the application
CMD ["python", "launch.py"]
'''
        
        with open('Dockerfile', 'w') as f:
            f.write(dockerfile_content)
        
        self.logger.info("Dockerfile created successfully")
    
    def create_docker_compose(self):
        """Create docker-compose.yml for easy deployment"""
        compose_content = '''version: '3.8'

services:
  telegram-userbot:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/api/stats"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
'''
        
        with open('docker-compose.yml', 'w') as f:
            f.write(compose_content)
        
        self.logger.info("docker-compose.yml created successfully")
    
    def create_systemd_service(self):
        """Create systemd service file for auto-start"""
        service_content = '''[Unit]
Description=Telegram Userbot Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/path/to/your/bot
ExecStart=/usr/bin/python3 /path/to/your/bot/launch.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
'''
        
        with open('telegram-userbot.service', 'w') as f:
            f.write(service_content)
        
        self.logger.info("systemd service file created (telegram-userbot.service)")
        self.logger.info("To install: sudo cp telegram-userbot.service /etc/systemd/system/")
        self.logger.info("To enable: sudo systemctl enable telegram-userbot.service")
        self.logger.info("To start: sudo systemctl start telegram-userbot.service")
    
    def create_cloud_config(self):
        """Create cloud deployment configuration"""
        cloud_config = {
            "deployment": {
                "type": "cloud",
                "platforms": {
                    "heroku": {
                        "requirements": ["gunicorn", "flask"],
                        "procfile": "web: gunicorn web_dashboard.app:app",
                        "environment": {
                            "FLASK_ENV": "production",
                            "PORT": "5000"
                        }
                    },
                    "railway": {
                        "start_command": "python launch.py",
                        "environment": {
                            "FLASK_ENV": "production"
                        }
                    },
                    "digitalocean": {
                        "droplet_size": "s-1vcpu-1gb",
                        "region": "nyc1",
                        "image": "ubuntu-20-04-x64"
                    }
                }
            },
            "monitoring": {
                "health_check_url": "/api/stats",
                "restart_policy": "always",
                "max_restarts": 10,
                "restart_delay": 30
            }
        }
        
        with open('cloud_config.json', 'w') as f:
            json.dump(cloud_config, f, indent=2)
        
        self.logger.info("Cloud configuration created (cloud_config.json)")
    
    def deploy_cloud(self):
        """Prepare for cloud deployment"""
        self.logger.info("Preparing for cloud deployment...")
        
        # Create necessary files
        self.create_dockerfile()
        self.create_docker_compose()
        self.create_cloud_config()
        
        # Create Procfile for Heroku
        procfile_content = "web: gunicorn web_dashboard.app:app"
        with open('Procfile', 'w') as f:
            f.write(procfile_content)
        
        # Update requirements.txt for cloud
        cloud_requirements = [
            "gunicorn>=20.1.0",
            "flask>=2.0.0",
            "telethon>=1.24.0",
            "sqlalchemy>=1.4.0",
            "cryptography>=3.4.0",
            "requests>=2.25.0",
            "psutil>=5.8.0",
            "python-dotenv>=0.19.0"
        ]
        
        with open('requirements_cloud.txt', 'w') as f:
            f.write('\n'.join(cloud_requirements))
        
        self.logger.info("Cloud deployment files created successfully")
        self.logger.info("Files created:")
        self.logger.info("- Dockerfile")
        self.logger.info("- docker-compose.yml")
        self.logger.info("- Procfile (for Heroku)")
        self.logger.info("- requirements_cloud.txt")
        self.logger.info("- cloud_config.json")
    
    def deploy_docker(self):
        """Deploy using Docker"""
        self.logger.info("Creating Docker deployment...")
        
        self.create_dockerfile()
        self.create_docker_compose()
        
        self.logger.info("Docker files created successfully")
        self.logger.info("To deploy:")
        self.logger.info("1. docker-compose up -d")
        self.logger.info("2. docker-compose logs -f")
        self.logger.info("3. docker-compose down (to stop)")
    
    def deploy_service(self):
        """Deploy as system service"""
        self.logger.info("Creating system service...")
        
        self.create_systemd_service()
        
        self.logger.info("System service file created")
        self.logger.info("To install the service:")
        self.logger.info("1. Edit telegram-userbot.service and update paths")
        self.logger.info("2. sudo cp telegram-userbot.service /etc/systemd/system/")
        self.logger.info("3. sudo systemctl daemon-reload")
        self.logger.info("4. sudo systemctl enable telegram-userbot.service")
        self.logger.info("5. sudo systemctl start telegram-userbot.service")

def main():
    parser = argparse.ArgumentParser(description='24/7 Telegram Userbot Deployment')
    parser.add_argument('--mode', choices=['local', 'cloud', 'docker', 'service'], 
                       default='local', help='Deployment mode')
    parser.add_argument('--check-only', action='store_true', 
                       help='Only check dependencies and configuration')
    
    args = parser.parse_args()
    
    deployer = TelegramUserbotDeployer()
    
    # Check dependencies and configuration
    if not deployer.check_dependencies():
        deployer.logger.error("Failed to install dependencies")
        sys.exit(1)
    
    if not deployer.check_configuration():
        deployer.logger.error("Configuration check failed")
        sys.exit(1)
    
    if args.check_only:
        deployer.logger.info("All checks passed!")
        return
    
    # Deploy based on mode
    if args.mode == 'local':
        deployer.deploy_local()
    elif args.mode == 'cloud':
        deployer.deploy_cloud()
    elif args.mode == 'docker':
        deployer.deploy_docker()
    elif args.mode == 'service':
        deployer.deploy_service()

if __name__ == '__main__':
    main()
