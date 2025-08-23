@echo off
title Telegram Userbot 24/7 Deployment
color 0A

echo.
echo ========================================
echo    TELEGRAM USERBOT 24/7 DEPLOYMENT
echo ========================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

:: Check if we're in the right directory
if not exist "main.py" (
    echo ERROR: main.py not found!
    echo Please run this script from the project directory
    pause
    exit /b 1
)

:: Check if .env exists
if not exist ".env" (
    echo WARNING: .env file not found
    echo Creating default .env file...
    echo # Telegram API Configuration > .env
    echo API_ID=your_api_id_here >> .env
    echo API_HASH=your_api_hash_here >> .env
    echo DATABASE_URL=sqlite:///userbot.db >> .env
    echo SECRET_KEY=your-secret-key-change-this-in-production >> .env
    echo LOG_LEVEL=INFO >> .env
    echo LOG_FILE=userbot.log >> .env
    echo SESSION_NAME=userbot_session >> .env
    echo CHECK_MISSED_MESSAGES=true >> .env
    echo MISSED_MESSAGES_LIMIT=100 >> .env
    echo OFFLINE_RECOVERY_DELAY=0.1 >> .env
    echo WEB_DASHBOARD_HOST=127.0.0.1 >> .env
    echo WEB_DASHBOARD_PORT=5000 >> .env
    echo WEB_DASHBOARD_DEBUG=false >> .env
    echo SPAM_SCORE_THRESHOLD=2.5 >> .env
    echo RATE_LIMIT_MESSAGES=3 >> .env
    echo RATE_LIMIT_WINDOW=30 >> .env
    echo AUTO_RESTRICT_ENABLED=true >> .env
    echo AUTO_RESTRICT_DURATION=3600 >> .env
    echo.
    echo Please configure your API credentials in .env file before continuing
    echo.
    pause
)

:: Create logs directory
if not exist "logs" mkdir logs

:: Install dependencies if needed
echo Checking dependencies...
python -c "import telethon, flask, sqlalchemy, cryptography, requests, psutil, dotenv" >nul 2>&1
if errorlevel 1 (
    echo Installing missing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

:: Check if enhanced deployment script exists
if not exist "enhanced_24_7_deploy.py" (
    echo Creating enhanced deployment script...
    python -c "
import sys
sys.path.append('.')
try:
    from enhanced_24_7_deploy import EnhancedDeployer
    deployer = EnhancedDeployer()
    deployer.create_enhanced_launcher()
    print('Enhanced launcher created successfully')
except Exception as e:
    print(f'Error creating enhanced launcher: {e}')
"
)

echo.
echo Starting 24/7 deployment...
echo.
echo Press Ctrl+C to stop the deployment
echo.

:: Start the enhanced launcher
python enhanced_launcher.py

echo.
echo Deployment stopped.
pause
