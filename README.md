# 🤖 Advanced Telegram Userbot

A comprehensive, AI-powered Telegram userbot with advanced features including spam protection, gaming, weather integration, and intelligent automation.

## ✨ Features

### 🛡️ **Advanced Spam Protection**
- **Multi-layered Detection**: Keyword analysis, pattern recognition, rate limiting
- **Psychological Warfare**: Advanced scare tactics with realistic hacker-style messages
- **AI-Powered Analysis**: Machine learning-based spam detection
- **Real-time Processing**: Instant threat assessment and response
- **Persistent Tracking**: Cross-session spammer monitoring

### 🧠 **AI Assistant**
- **Intelligent Responses**: Context-aware conversation handling
- **Mood Analysis**: User sentiment detection and appropriate responses
- **Time-based Greetings**: Dynamic greetings based on time of day
- **Smart Suggestions**: Personalized recommendations and tips
- **Conversation Memory**: Persistent user interaction history

### 🎮 **Gaming System**
- **Rock Paper Scissors**: Classic game with AI opponent
- **Number Guessing**: Interactive number guessing game
- **Word Association**: Creative word association games
- **Trivia Quiz**: Educational trivia with multiple categories
- **Hangman**: Classic word guessing game
- **Dice Rolling**: Virtual dice with customizable sides
- **Statistics Tracking**: Personal gaming statistics and leaderboards

### 🌤️ **Weather Integration**
- **Current Weather**: Real-time weather data for any location
- **Weather Forecasts**: Multi-day weather predictions
- **Weather Alerts**: Severe weather notifications
- **Location Management**: Personal location settings
- **Weather Tips**: Personalized weather advice
- **Weather Comparison**: Compare weather between locations

### 📊 **Enhanced Web Dashboard**
- **Modern UI**: Beautiful, responsive design with animations
- **Real-time Monitoring**: Live system status and statistics
- **Interactive Charts**: Visual data representation
- **Activity Tracking**: Comprehensive activity logs
- **Feature Overview**: Complete feature showcase
- **Mobile Responsive**: Works perfectly on all devices

### 🔧 **Productivity Tools**
- **Smart Reminders**: Time-based reminder system
- **Quick Notes**: Instant note-taking capabilities
- **Todo Management**: Task organization and tracking
- **Auto-forwarding**: Automated message forwarding
- **Export Tools**: Chat export in multiple formats

### 🔒 **Privacy & Security**
- **Ghost Mode**: Invisible operation mode
- **Stealth Saving**: Silent message saving
- **AFK Management**: Automatic away responses
- **User Management**: Whitelist/blacklist system
- **Access Control**: Permission-based features

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Telegram account
- API credentials from [my.telegram.org](https://my.telegram.org)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd telegram-userbot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

4. **Run the system**
   ```bash
   python launch.py
   ```

## 📋 Commands

### 🤖 AI Assistant Commands
- `/ai_help` - Show AI assistant help
- `/ai_personality` - Show AI personality info
- `/ai_suggestions` - Get smart suggestions
- `/ai_mood` - Check your mood analysis
- `/ai_stats` - View AI interaction stats

### 🎮 Gaming Commands
- `/games` - Show available games
- `/rps <choice>` - Play Rock Paper Scissors
- `/dice [sides]` - Roll virtual dice
- `/guess [number]` - Number guessing game
- `/word [word]` - Word association game
- `/trivia [answer]` - Trivia quiz
- `/hangman [guess]` - Hangman word game
- `/game_stats` - Show gaming statistics
- `/end_game` - End current game

### 🌤️ Weather Commands
- `/weather [location]` - Get current weather
- `/weather_forecast <location> <days>` - Get weather forecast
- `/weather_set <location>` - Set default location
- `/weather_alerts [location]` - Get weather alerts
- `/weather_tips [location]` - Get weather with tips
- `/weather_cities` - Show supported cities
- `/weather_compare <loc1> <loc2>` - Compare weather

### 🛡️ Spam Management
- `/whitelist <user_id>` - Add user to whitelist
- `/blacklist <user_id>` - Add user to blacklist
- `/spam` - View spam reports
- `/scare <user_id>` - Execute scare tactics (admin only)

### 📊 Productivity Commands
- `/remind <duration> <message>` - Set a reminder
- `/note <content>` - Create a quick note
- `/todo <title> [description]` - Create a todo
- `/todos` - List your todos
- `/stats` - Show productivity stats

### 🔒 Privacy & Security
- `/afk [message]` - Toggle AFK mode
- `/ghost` - Toggle ghost mode
- `/export <chat_id> <format> [limit]` - Export chat

### 🛠️ Utility Commands
- `/clean <number>` - Delete last N messages
- `/who` - Check who viewed your profile
- `/ping` - Test bot response time
- `/check_missed` - Check for missed messages
- `/recovery_history` - Show offline recovery history
- `/help` - Show all available commands

## 🌐 Web Dashboard

Access the web dashboard at `http://localhost:5000`

**Features:**
- Real-time system monitoring
- Interactive statistics and charts
- User activity tracking
- System configuration
- Log management
- Feature overview

**Default Login:**
- Username: `admin`
- Password: `admin123`

## 🔧 Configuration

### Environment Variables
```env
# Telegram API
API_ID=your_api_id
API_HASH=your_api_hash

# Database
DATABASE_URL=sqlite:///userbot.db

# Security
SECRET_KEY=your_secret_key

# Features
GHOST_MODE=false
AFK_ENABLED=false
AUTO_DELETE_DELAY=30
SPAM_SCORE_THRESHOLD=1.5
RATE_LIMIT_MESSAGES=5
RATE_LIMIT_WINDOW=60

# Web Dashboard
WEB_DASHBOARD_PORT=5000
WEB_DASHBOARD_HOST=127.0.0.1
```

### Feature Configuration
```python
# config.py
AUTO_RESPONSES = {
    'enabled': True,
    'keywords': {
        'greeting': ['hello', 'hi', 'hey'],
        'farewell': ['bye', 'goodbye', 'see you'],
        'thanks': ['thank you', 'thanks', 'thx']
    },
    'responses': {
        'greeting': ['Hello!', 'Hi there!', 'Hey!'],
        'farewell': ['Goodbye!', 'See you!', 'Bye!'],
        'thanks': ['You\'re welcome!', 'No problem!', 'Anytime!']
    }
}
```

## 🏗️ Architecture

### Core Components
- **Main Application** (`main.py`): Central userbot logic
- **Spam Detection** (`features/spam_detection.py`): Advanced spam protection
- **AI Assistant** (`features/ai_assistant.py`): Intelligent responses
- **Gaming System** (`features/gaming.py`): Entertainment features
- **Weather Manager** (`features/weather.py`): Weather integration
- **Web Dashboard** (`web_dashboard/`): Management interface

### Database Models
- **User**: User information and statistics
- **SpamReport**: Spam detection reports
- **SystemLog**: System activity logs
- **Blacklist/Whitelist**: User management
- **OfflineRecovery**: Offline message recovery

## 🔒 Security Features

### Spam Protection
- **Multi-stage Detection**: Progressive threat assessment
- **Psychological Warfare**: Realistic scare tactics
- **Persistent Tracking**: Cross-session monitoring
- **Automatic Actions**: Immediate response to threats

### Privacy Protection
- **Ghost Mode**: Invisible operation
- **Stealth Operations**: Silent background processing
- **Access Control**: Permission-based features
- **Data Encryption**: Secure data storage

## 📈 Performance

### Optimization Features
- **Asynchronous Processing**: Non-blocking operations
- **Database Caching**: Optimized data access
- **Memory Management**: Efficient resource usage
- **Rate Limiting**: API protection

### Monitoring
- **Real-time Statistics**: Live performance metrics
- **Activity Logging**: Comprehensive audit trails
- **Error Tracking**: Automatic error reporting
- **Health Checks**: System status monitoring

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Telegram for the API
- Python community for excellent libraries
- Contributors and testers

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the configuration examples

---

**⚠️ Disclaimer**: This userbot is for educational and personal use. Please respect Telegram's terms of service and use responsibly.
