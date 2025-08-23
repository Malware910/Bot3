#!/usr/bin/env python3
"""
One-Click Cloud Deployment Script
=================================

This script helps you deploy your Telegram Userbot to various cloud platforms
with minimal configuration and setup.
"""

import os
import sys
import subprocess
import json
import requests
from pathlib import Path

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    
    # Check if .env exists
    if not Path('.env').exists():
        print("❌ .env file not found")
        print("Please create .env file with your API credentials")
        return False
    
    # Check if main.py exists
    if not Path('main.py').exists():
        print("❌ main.py not found")
        print("Please run this script from the project directory")
        return False
    
    print("✅ Requirements check passed")
    return True

def create_heroku_files():
    """Create Heroku deployment files"""
    print("📝 Creating Heroku files...")
    
    # Create Procfile
    procfile_content = '''web: gunicorn web_dashboard.app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120
worker: python enhanced_launcher.py
'''
    with open('Procfile', 'w') as f:
        f.write(procfile_content)
    
    # Create runtime.txt
    with open('runtime.txt', 'w') as f:
        f.write('python-3.11.0\n')
    
    # Update requirements for Heroku
    heroku_requirements = [
        'telethon>=1.24.0',
        'flask>=2.0.0',
        'sqlalchemy>=1.4.0',
        'cryptography>=3.4.0',
        'requests>=2.25.0',
        'psutil>=5.8.0',
        'python-dotenv>=0.19.0',
        'gunicorn>=20.1.0',
        'tgcrypto>=1.2.0'
    ]
    
    with open('requirements.txt', 'w') as f:
        f.write('\n'.join(heroku_requirements))
    
    print("✅ Heroku files created")

def create_railway_files():
    """Create Railway deployment files"""
    print("📝 Creating Railway files...")
    
    # Create railway.json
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
    
    print("✅ Railway files created")

def create_docker_files():
    """Create Docker deployment files"""
    print("📝 Creating Docker files...")
    
    # Create Dockerfile
    dockerfile_content = '''# Telegram Userbot Dockerfile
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
    
    with open('Dockerfile', 'w') as f:
        f.write(dockerfile_content)
    
    # Create docker-compose.yml
    compose_content = '''version: '3.8'

services:
  telegram-userbot:
    build: .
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
    
    with open('docker-compose.yml', 'w') as f:
        f.write(compose_content)
    
    print("✅ Docker files created")

def deploy_to_heroku():
    """Deploy to Heroku"""
    print("🚀 Deploying to Heroku...")
    
    # Check if Heroku CLI is installed
    try:
        subprocess.run(['heroku', '--version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Heroku CLI not found")
        print("Please install Heroku CLI first:")
        print("Windows: winget install --id=Heroku.HerokuCLI")
        print("Mac: brew tap heroku/brew && brew install heroku")
        print("Linux: curl https://cli-assets.heroku.com/install.sh | sh")
        return False
    
    # Create Heroku files
    create_heroku_files()
    
    # Get app name from user
    app_name = input("Enter Heroku app name (or press Enter for auto-generated): ").strip()
    
    try:
        # Login to Heroku
        print("🔐 Logging into Heroku...")
        subprocess.run(['heroku', 'login'], check=True)
        
        # Create app
        if app_name:
            subprocess.run(['heroku', 'create', app_name], check=True)
        else:
            subprocess.run(['heroku', 'create'], check=True)
        
        # Set environment variables
        print("⚙️ Setting environment variables...")
        with open('.env', 'r') as f:
            env_content = f.read()
            for line in env_content.split('\n'):
                if '=' in line and not line.startswith('#'):
                    key, value = line.split('=', 1)
                    subprocess.run(['heroku', 'config:set', f'{key}={value}'], check=True)
        
        # Deploy
        print("📤 Deploying to Heroku...")
        subprocess.run(['git', 'add', '.'], check=True)
        subprocess.run(['git', 'commit', '-m', 'Deploy to Heroku'], check=True)
        subprocess.run(['git', 'push', 'heroku', 'main'], check=True)
        
        print("✅ Successfully deployed to Heroku!")
        print(f"🌐 Your app is available at: https://{app_name}.herokuapp.com")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Deployment failed: {e}")
        return False
    
    return True

def deploy_to_railway():
    """Deploy to Railway"""
    print("🚀 Preparing for Railway deployment...")
    
    create_railway_files()
    
    print("✅ Railway files created!")
    print("📋 Next steps:")
    print("1. Go to https://railway.app")
    print("2. Sign up with GitHub")
    print("3. Click 'New Project' → 'Deploy from GitHub repo'")
    print("4. Select your userbot repository")
    print("5. Add environment variables in Railway dashboard:")
    print("   - API_ID")
    print("   - API_HASH")
    print("   - PHONE")
    print("   - FLASK_ENV=production")
    print("6. Railway will automatically deploy your app")
    
    return True

def deploy_with_docker():
    """Deploy using Docker"""
    print("🐳 Preparing Docker deployment...")
    
    create_docker_files()
    
    print("✅ Docker files created!")
    print("📋 To deploy with Docker:")
    print("1. Build and run: docker-compose up -d")
    print("2. View logs: docker-compose logs -f")
    print("3. Stop: docker-compose down")
    
    # Ask if user wants to run Docker now
    run_now = input("Do you want to run Docker now? (y/n): ").lower().strip()
    if run_now == 'y':
        try:
            print("🐳 Starting Docker deployment...")
            subprocess.run(['docker-compose', 'up', '-d'], check=True)
            print("✅ Docker deployment started!")
            print("🌐 Web dashboard available at: http://localhost:5000")
        except subprocess.CalledProcessError as e:
            print(f"❌ Docker deployment failed: {e}")
            return False
    
    return True

def main():
    print("🚀 Telegram Userbot Cloud Deployment")
    print("=" * 40)
    
    if not check_requirements():
        return
    
    print("\nChoose deployment platform:")
    print("1. Heroku (Free tier, easy setup)")
    print("2. Railway (Free tier, GitHub integration)")
    print("3. Docker (Local/self-hosted)")
    print("4. All platforms (create all files)")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == '1':
        deploy_to_heroku()
    elif choice == '2':
        deploy_to_railway()
    elif choice == '3':
        deploy_with_docker()
    elif choice == '4':
        print("📝 Creating files for all platforms...")
        create_heroku_files()
        create_railway_files()
        create_docker_files()
        print("✅ All deployment files created!")
        print("📋 You can now deploy to any platform")
    else:
        print("❌ Invalid choice")
        return
    
    print("\n🎉 Deployment setup complete!")
    print("📚 For more information, see QUICK_24_7_SETUP.md")

if __name__ == '__main__':
    main()
