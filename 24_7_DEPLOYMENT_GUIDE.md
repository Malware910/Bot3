# 🚀 24/7 Telegram Userbot Deployment Guide

## 🎯 Overview
This guide provides multiple options to deploy your Telegram Userbot system to run 24/7 with automatic restart, monitoring, and high availability.

## 📋 Prerequisites
- ✅ Telegram Userbot system working locally
- ✅ Valid API credentials in `.env` file
- ✅ Python 3.8+ installed
- ✅ Internet connection

## 🚀 Quick Start Options

### **Option 1: Local 24/7 Deployment (Easiest)**
```bash
# Start with monitoring and auto-restart
python deploy_24_7.py --mode local
```

### **Option 2: Cloud Deployment (Recommended)**
```bash
# Prepare for cloud deployment
python deploy_24_7.py --mode cloud
```

### **Option 3: Docker Deployment**
```bash
# Create Docker files
python deploy_24_7.py --mode docker
```

### **Option 4: System Service**
```bash
# Create system service
python deploy_24_7.py --mode service
```

## 🌐 Cloud Deployment Options

### **1. Heroku (Free Tier Available)**

#### **Setup Steps:**
1. **Create Heroku Account**
   - Go to [heroku.com](https://heroku.com)
   - Sign up for free account

2. **Install Heroku CLI**
   ```bash
   # Windows
   winget install --id=Heroku.HerokuCLI
   
   # macOS
   brew tap heroku/brew && brew install heroku
   
   # Linux
   curl https://cli-assets.heroku.com/install.sh | sh
   ```

3. **Deploy to Heroku**
   ```bash
   # Login to Heroku
   heroku login
   
   # Create new app
   heroku create your-userbot-app
   
   # Set environment variables
   heroku config:set API_ID=your_api_id
   heroku config:set API_HASH=your_api_hash
   heroku config:set PHONE=your_phone_number
   
   # Deploy
   git add .
   git commit -m "Deploy to Heroku"
   git push heroku main
   ```

4. **Monitor Your App**
   ```bash
   # View logs
   heroku logs --tail
   
   # Open app
   heroku open
   ```

### **2. Railway (Free Tier Available)**

#### **Setup Steps:**
1. **Create Railway Account**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub

2. **Connect Repository**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your userbot repository

3. **Configure Environment**
   - Add environment variables:
     - `API_ID`
     - `API_HASH`
     - `PHONE`
     - `FLASK_ENV=production`

4. **Deploy**
   - Railway automatically deploys on git push
   - Monitor deployment in Railway dashboard

### **3. DigitalOcean (Paid, $5/month)**

#### **Setup Steps:**
1. **Create Droplet**
   - Go to [digitalocean.com](https://digitalocean.com)
   - Create account and add payment method
   - Create new droplet:
     - **Size**: Basic ($5/month)
     - **Region**: Choose closest to you
     - **Image**: Ubuntu 20.04 LTS

2. **Connect to Droplet**
   ```bash
   ssh root@your_droplet_ip
   ```

3. **Install Dependencies**
   ```bash
   # Update system
   apt update && apt upgrade -y
   
   # Install Python and dependencies
   apt install python3 python3-pip git curl -y
   
   # Clone your repository
   git clone https://github.com/yourusername/telegram-userbot.git
   cd telegram-userbot
   
   # Install Python packages
   pip3 install -r requirements.txt
   ```

4. **Setup Environment**
   ```bash
   # Create .env file
   nano .env
   
   # Add your credentials
   API_ID=your_api_id
   API_HASH=your_api_hash
   PHONE=your_phone_number
   ```

5. **Run as Service**
   ```bash
   # Create systemd service
   sudo nano /etc/systemd/system/telegram-userbot.service
   
   # Add service configuration
   [Unit]
   Description=Telegram Userbot Service
   After=network.target
   
   [Service]
   Type=simple
   User=root
   WorkingDirectory=/root/telegram-userbot
   ExecStart=/usr/bin/python3 /root/telegram-userbot/launch.py
   Restart=always
   RestartSec=10
   
   [Install]
   WantedBy=multi-user.target
   
   # Enable and start service
   sudo systemctl daemon-reload
   sudo systemctl enable telegram-userbot.service
   sudo systemctl start telegram-userbot.service
   
   # Check status
   sudo systemctl status telegram-userbot.service
   ```

## 🐳 Docker Deployment

### **Local Docker Setup**
```bash
# Create Docker files
python deploy_24_7.py --mode docker

# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### **Cloud Docker Deployment**

#### **Docker Hub**
1. **Build and Push**
   ```bash
   # Build image
   docker build -t yourusername/telegram-userbot .
   
   # Push to Docker Hub
   docker push yourusername/telegram-userbot
   ```

2. **Deploy on Any Platform**
   ```bash
   # Pull and run
   docker pull yourusername/telegram-userbot
   docker run -d -p 5000:5000 --env-file .env yourusername/telegram-userbot
   ```

## 🏠 Home Server Setup

### **Raspberry Pi (Recommended)**

#### **Hardware Requirements:**
- Raspberry Pi 4 (2GB RAM minimum)
- 16GB+ MicroSD card
- Power supply
- Internet connection

#### **Setup Steps:**
1. **Install Raspberry Pi OS**
   - Download Raspberry Pi Imager
   - Flash OS to SD card
   - Enable SSH during setup

2. **Connect and Update**
   ```bash
   ssh pi@raspberrypi.local
   sudo apt update && sudo apt upgrade -y
   ```

3. **Install Python Dependencies**
   ```bash
   # Install Python packages
   sudo apt install python3 python3-pip git -y
   
   # Clone repository
   git clone https://github.com/yourusername/telegram-userbot.git
   cd telegram-userbot
   
   # Install requirements
   pip3 install -r requirements.txt
   ```

4. **Setup Auto-Start**
   ```bash
   # Create startup script
   nano ~/start_userbot.sh
   
   # Add content
   #!/bin/bash
   cd /home/pi/telegram-userbot
   python3 launch.py
   
   # Make executable
   chmod +x ~/start_userbot.sh
   
   # Add to startup
   sudo nano /etc/systemd/system/telegram-userbot.service
   
   # Add service configuration
   [Unit]
   Description=Telegram Userbot Service
   After=network.target
   
   [Service]
   Type=simple
   User=pi
   WorkingDirectory=/home/pi/telegram-userbot
   ExecStart=/home/pi/start_userbot.sh
   Restart=always
   RestartSec=10
   
   [Install]
   WantedBy=multi-user.target
   
   # Enable service
   sudo systemctl daemon-reload
   sudo systemctl enable telegram-userbot.service
   sudo systemctl start telegram-userbot.service
   ```

### **Old Computer Setup**

#### **Requirements:**
- Any computer with 2GB+ RAM
- Linux OS (Ubuntu recommended)
- Internet connection

#### **Setup Steps:**
1. **Install Ubuntu Server**
   - Download Ubuntu Server ISO
   - Install on old computer
   - Enable SSH during installation

2. **Follow Same Steps as Raspberry Pi**
   - Install Python and dependencies
   - Clone repository
   - Setup systemd service

## 📊 Monitoring and Maintenance

### **Health Monitoring**
```bash
# Check system status
python status.py

# View logs
tail -f deployment.log

# Monitor processes
htop
```

### **Automatic Restart**
The deployment script includes:
- ✅ **Process monitoring** every 30 seconds
- ✅ **Automatic restart** on failure
- ✅ **Memory/CPU monitoring**
- ✅ **Graceful shutdown** handling

### **Log Management**
```bash
# View recent logs
tail -f userbot.log

# View web dashboard logs
tail -f web_dashboard.log

# View system logs
journalctl -u telegram-userbot.service -f
```

## 🔧 Troubleshooting

### **Common Issues**

#### **Bot Not Starting**
```bash
# Check configuration
python deploy_24_7.py --check-only

# Check logs
tail -f deployment.log

# Restart service
sudo systemctl restart telegram-userbot.service
```

#### **Web Dashboard Not Accessible**
```bash
# Check if port is open
netstat -tlnp | grep 5000

# Check firewall
sudo ufw status

# Allow port 5000
sudo ufw allow 5000
```

#### **High Memory Usage**
```bash
# Monitor memory
htop

# Restart if needed
sudo systemctl restart telegram-userbot.service
```

### **Performance Optimization**

#### **For Raspberry Pi:**
- Use lightweight OS (Raspberry Pi OS Lite)
- Disable unnecessary services
- Monitor temperature
- Use SSD instead of SD card

#### **For Cloud:**
- Choose appropriate instance size
- Enable auto-scaling
- Use CDN for static files
- Monitor costs

## 💰 Cost Comparison

| Platform | Cost | Pros | Cons |
|----------|------|------|------|
| **Heroku** | Free - $25/month | Easy setup, auto-scaling | Limited free tier |
| **Railway** | Free - $20/month | Simple deployment | Limited bandwidth |
| **DigitalOcean** | $5/month | Full control, reliable | Requires management |
| **Raspberry Pi** | $35 one-time | No monthly cost | Limited performance |
| **Old Computer** | Free | No cost | High power usage |

## 🎯 Recommended Setup

### **For Beginners:**
1. **Start with Heroku** (free tier)
2. **Use Railway** as backup
3. **Monitor costs** and performance

### **For Advanced Users:**
1. **DigitalOcean droplet** for reliability
2. **Docker deployment** for consistency
3. **Multiple instances** for redundancy

### **For Home Use:**
1. **Raspberry Pi** for low cost
2. **Old computer** for performance
3. **Local monitoring** with scripts

## 🚀 Quick Commands

### **Start 24/7 Deployment**
```bash
# Local with monitoring
python deploy_24_7.py --mode local

# Check system health
python status.py

# View logs
tail -f deployment.log
```

### **Cloud Deployment**
```bash
# Prepare for cloud
python deploy_24_7.py --mode cloud

# Deploy to Heroku
heroku create your-app-name
git push heroku main

# Deploy to Railway
# Connect GitHub repo in Railway dashboard
```

### **Docker Deployment**
```bash
# Create Docker files
python deploy_24_7.py --mode docker

# Run with Docker
docker-compose up -d

# Monitor
docker-compose logs -f
```

## 🎉 Success!

Your Telegram Userbot is now running 24/7 with:
- ✅ **Automatic restart** on failure
- ✅ **Process monitoring** and health checks
- ✅ **Log management** and debugging
- ✅ **High availability** across platforms
- ✅ **Cost-effective** deployment options

**🚀 Your bot will now run continuously and automatically restart if it crashes!**

