# 🚀 Quick 24/7 Telegram Userbot Setup Guide

## 🎯 Choose Your Deployment Method

### **Option 1: One-Click Local Deployment (Easiest)**
```bash
# Windows
start_24_7.bat

# Linux/Mac
python enhanced_24_7_deploy.py --mode local
```

### **Option 2: Cloud Deployment (Recommended for 24/7)**
```bash
# Prepare for cloud deployment
python enhanced_24_7_deploy.py --mode cloud
```

### **Option 3: Docker Deployment**
```bash
# Create Docker files and run
python enhanced_24_7_deploy.py --mode docker
docker-compose -f docker-compose.enhanced.yml up -d
```

## 🌐 Cloud Deployment Options

### **A. Heroku (Free Tier)**
1. **Create Heroku Account**
   - Go to [heroku.com](https://heroku.com)
   - Sign up for free account

2. **Deploy with One Command**
   ```bash
   # Install Heroku CLI
   # Windows: winget install --id=Heroku.HerokuCLI
   # Mac: brew tap heroku/brew && brew install heroku
   
   # Login and deploy
   heroku login
   heroku create your-userbot-app
   heroku config:set API_ID=your_api_id
   heroku config:set API_HASH=your_api_hash
   heroku config:set PHONE=your_phone_number
   git add .
   git commit -m "Deploy to Heroku"
   git push heroku main
   ```

### **B. Railway (Free Tier)**
1. **Connect GitHub Repository**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your userbot repository

2. **Configure Environment Variables**
   - Add in Railway dashboard:
     - `API_ID`
     - `API_HASH`
     - `PHONE`
     - `FLASK_ENV=production`

3. **Deploy**
   - Railway automatically deploys on git push
   - Monitor in Railway dashboard

### **C. DigitalOcean (Paid, $5/month)**
1. **Create Droplet**
   ```bash
   # SSH into your droplet
   ssh root@your_droplet_ip
   
   # Install dependencies
   apt update && apt upgrade -y
   apt install python3 python3-pip git curl -y
   
   # Clone and setup
   git clone https://github.com/yourusername/telegram-userbot.git
   cd telegram-userbot
   pip3 install -r requirements.txt
   
   # Configure environment
   nano .env
   # Add your API credentials
   
   # Run as service
   python3 enhanced_24_7_deploy.py --mode service
   sudo cp telegram-userbot-enhanced.service /etc/systemd/system/
   sudo systemctl enable telegram-userbot-enhanced.service
   sudo systemctl start telegram-userbot-enhanced.service
   ```

## 🏠 Home Server Options

### **Raspberry Pi (One-time $35)**
1. **Flash Raspberry Pi OS**
2. **Setup SSH and connect**
   ```bash
   ssh pi@raspberrypi.local
   sudo apt update && sudo apt upgrade -y
   sudo apt install python3 python3-pip git -y
   
   # Clone and setup
   git clone https://github.com/yourusername/telegram-userbot.git
   cd telegram-userbot
   pip3 install -r requirements.txt
   
   # Configure and run
   nano .env  # Add your credentials
   python3 enhanced_24_7_deploy.py --mode local
   ```

### **Old Computer (Free)**
1. **Install Ubuntu Server**
2. **Follow same steps as Raspberry Pi**

## 📱 Mobile Responsive Web Dashboard

Your bot includes a web dashboard accessible from any device:

- **URL**: `http://your-server-ip:5000`
- **Username**: `admin`
- **Password**: `admin123`

### **Features:**
- ✅ Real-time bot status
- ✅ Message logs
- ✅ System statistics
- ✅ Remote control
- ✅ Mobile responsive design

## 🔧 Advanced Configuration

### **Environment Variables (.env file)**
```env
# Required
API_ID=your_api_id_here
API_HASH=your_api_hash_here
PHONE=your_phone_number

# Optional
DATABASE_URL=sqlite:///userbot.db
SECRET_KEY=your-secret-key
LOG_LEVEL=INFO
WEB_DASHBOARD_HOST=0.0.0.0  # For external access
WEB_DASHBOARD_PORT=5000
```

### **Performance Optimization**
```bash
# Monitor system resources
python enhanced_monitor.py

# View logs
tail -f logs/enhanced_launcher.log

# Check status
python status.py
```

## 🚨 Troubleshooting

### **Bot Not Starting**
```bash
# Check configuration
python enhanced_24_7_deploy.py --check-only

# Check logs
tail -f logs/enhanced_launcher.log

# Restart service
sudo systemctl restart telegram-userbot-enhanced.service
```

### **Web Dashboard Not Accessible**
```bash
# Check if port is open
netstat -tlnp | grep 5000

# Allow port in firewall
sudo ufw allow 5000
```

### **High Memory Usage**
```bash
# Monitor memory
htop

# Restart if needed
sudo systemctl restart telegram-userbot-enhanced.service
```

## 💰 Cost Comparison

| Platform | Cost | Pros | Cons |
|----------|------|------|------|
| **Heroku** | Free - $25/month | Easy setup, auto-scaling | Limited free tier |
| **Railway** | Free - $20/month | Simple deployment | Limited bandwidth |
| **DigitalOcean** | $5/month | Full control, reliable | Requires management |
| **Raspberry Pi** | $35 one-time | No monthly cost | Limited performance |
| **Old Computer** | Free | No cost | High power usage |

## 🎯 Recommended Setup by Skill Level

### **Beginner (No Technical Experience)**
1. **Start with Heroku** (free tier)
2. **Use Railway** as backup
3. **Monitor costs** and performance

### **Intermediate (Some Technical Experience)**
1. **DigitalOcean droplet** for reliability
2. **Docker deployment** for consistency
3. **Multiple instances** for redundancy

### **Advanced (Technical Experience)**
1. **Home server setup** (Raspberry Pi or old computer)
2. **Custom monitoring** and alerts
3. **Load balancing** and high availability

## 🚀 Quick Commands

### **Start 24/7 Deployment**
```bash
# Windows
start_24_7.bat

# Linux/Mac
python enhanced_24_7_deploy.py --mode local
```

### **Cloud Deployment**
```bash
# Prepare for cloud
python enhanced_24_7_deploy.py --mode cloud

# Deploy to Heroku
heroku create your-app-name
git push heroku main

# Deploy to Railway
# Connect GitHub repo in Railway dashboard
```

### **Docker Deployment**
```bash
# Create and run Docker
python enhanced_24_7_deploy.py --mode docker
docker-compose -f docker-compose.enhanced.yml up -d

# Monitor
docker-compose -f docker-compose.enhanced.yml logs -f
```

## 🎉 Success!

Your Telegram Userbot is now running 24/7 with:
- ✅ **Automatic restart** on failure
- ✅ **Process monitoring** and health checks
- ✅ **Log management** and debugging
- ✅ **High availability** across platforms
- ✅ **Cost-effective** deployment options
- ✅ **Mobile responsive** web dashboard

**🚀 Your bot will now run continuously and automatically restart if it crashes!**

## 📞 Support

If you encounter issues:
1. Check the logs: `tail -f logs/enhanced_launcher.log`
2. Verify configuration: `python enhanced_24_7_deploy.py --check-only`
3. Restart the service: `sudo systemctl restart telegram-userbot-enhanced.service`
4. Check system resources: `python enhanced_monitor.py`
