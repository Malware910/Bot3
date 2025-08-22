import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram API Configuration
    API_ID = os.getenv('API_ID')
    API_HASH = os.getenv('API_HASH')
    BOT_TOKEN = os.getenv('BOT_TOKEN', '')
    SESSION_NAME = os.getenv('SESSION_NAME', 'userbot_session')
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///userbot.db')
    
    # Web Dashboard Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-this')
    WEB_PORT = int(os.getenv('WEB_PORT', 5000))
    WEB_HOST = os.getenv('WEB_HOST', '127.0.0.1')
    
    # Privacy & Security Settings
    AUTO_DELETE_DELAY = int(os.getenv('AUTO_DELETE_DELAY', 300))  # 5 minutes
    GHOST_MODE = os.getenv('GHOST_MODE', 'true').lower() == 'true'
    STEALTH_SAVE = os.getenv('STEALTH_SAVE', 'true').lower() == 'true'
    SESSION_LOCK_ENABLED = os.getenv('SESSION_LOCK_ENABLED', 'true').lower() == 'true'
    SESSION_PASSWORD = os.getenv('SESSION_PASSWORD', '')
    
    # Spam Detection Settings
    SPAM_KEYWORDS = [
        'buy now', 'click here', 'free money', 'lottery', 'winner',
        'urgent', 'limited time', 'act now', 'guaranteed', 'make money fast'
    ]
    SPAM_SCORE_THRESHOLD = float(os.getenv('SPAM_SCORE_THRESHOLD', 5.0))  # More sensitive
    RATE_LIMIT_MESSAGES = int(os.getenv('RATE_LIMIT_MESSAGES', 3))        # More strict
    RATE_LIMIT_WINDOW = int(os.getenv('RATE_LIMIT_WINDOW', 30))           # Shorter window
    
    # Auto-Restrict Settings
    RESTRICT_KEYWORDS = [
        'spam', 'scam', 'hate', 'violence', 'nsfw'
    ]
    AUTO_BLOCK_ENABLED = os.getenv('AUTO_BLOCK_ENABLED', 'true').lower() == 'true'
    
    # Cloud Sync Settings
    GOOGLE_DRIVE_CREDENTIALS = os.getenv('GOOGLE_DRIVE_CREDENTIALS', '')
    NOTION_TOKEN = os.getenv('NOTION_TOKEN', '')
    NOTION_DATABASE_ID = os.getenv('NOTION_DATABASE_ID', '')
    
    # Quick Notes Settings
    NOTES_CHANNEL_ID = int(os.getenv('NOTES_CHANNEL_ID', 0))
    
    # AFK Mode Settings
    AFK_MESSAGE = os.getenv('AFK_MESSAGE', 'I am currently away. I will respond when I return.')
    AFK_ENABLED = os.getenv('AFK_ENABLED', 'false').lower() == 'true'
    
    # Profile Auto-Changer Settings
    PROFILE_AUTO_CHANGE = os.getenv('PROFILE_AUTO_CHANGE', 'false').lower() == 'true'
    PROFILE_SCHEDULES = {
        'work': {'bio': 'At work', 'time': '09:00-17:00'},
        'sleep': {'bio': 'Sleeping', 'time': '23:00-07:00'},
        'gym': {'bio': 'At the gym', 'time': '18:00-19:00'}
    }
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'userbot.log')
    
    # Offline Message Recovery Settings
    CHECK_MISSED_MESSAGES = os.getenv('CHECK_MISSED_MESSAGES', 'true').lower() == 'true'
    MISSED_MESSAGES_LIMIT = int(os.getenv('MISSED_MESSAGES_LIMIT', 100))
    OFFLINE_RECOVERY_DELAY = float(os.getenv('OFFLINE_RECOVERY_DELAY', 0.1))  # seconds
    
    # File Paths
    DOWNLOADS_DIR = os.getenv('DOWNLOADS_DIR', 'downloads')
    EXPORTS_DIR = os.getenv('EXPORTS_DIR', 'exports')
    
    # Scare Sequences for Spammers
    SCARE_SEQUENCES = [
        "I've reported you for spam.",
        "Your message has been flagged as suspicious.",
        "This conversation is being monitored.",
        "Spam detected. Action will be taken.",
        "Your account has been flagged."
    ]

# Custom Response Messages
CUSTOM_RESPONSES = {
    'welcome': "🎉 Welcome! I'm your personal Telegram assistant. Use /help to see what I can do!",
    'goodbye': "👋 Goodbye! Have a great day!",
    'busy': "🤖 I'm currently busy processing requests. Please wait a moment.",
    'error': "❌ Oops! Something went wrong. Please try again.",
    'success': "✅ Operation completed successfully!",
    'permission_denied': "🚫 You don't have permission to use this command.",
    'maintenance': "🔧 System is under maintenance. Please try again later."
}

# Auto-Response Settings
AUTO_RESPONSES = {
    'enabled': True,
    'keywords': {
        'hello': ['hi', 'hello', 'hey', 'good morning', 'good afternoon'],
        'help': ['help', 'what can you do', 'commands'],
        'thanks': ['thank you', 'thanks', 'thx', 'ty'],
        'bye': ['goodbye', 'bye', 'see you', 'later']
    },
    'responses': {
        'hello': ['Hello! 👋', 'Hi there! 😊', 'Hey! How can I help?'],
        'help': ['Use /help to see all available commands! 🤖', 'I can help with reminders, notes, and more!'],
        'thanks': ['You\'re welcome! 😊', 'Anytime! 👍', 'Glad I could help!'],
        'bye': ['Goodbye! 👋', 'See you later! 😊', 'Take care! 👋']
    }
}

# Notification Settings
NOTIFICATIONS = {
    'enabled': True,
    'types': {
        'reminder': True,
        'spam_detected': True,
        'user_blocked': True,
        'system_error': True
    },
    'channels': {
        'admin_chat_id': None,  # Set to your admin chat ID for notifications
        'log_channel_id': None   # Set to a channel ID for logging
    }
}

# Theme and Appearance Settings
THEME = {
    'name': 'default',
    'colors': {
        'primary': '#007bff',
        'success': '#28a745',
        'warning': '#ffc107',
        'danger': '#dc3545',
        'info': '#17a2b8'
    },
    'emojis': {
        'enabled': True,
        'style': 'modern',  # 'modern', 'classic', 'minimal'
        'custom': {
            'success': '✅',
            'error': '❌',
            'warning': '⚠️',
            'info': 'ℹ️',
            'loading': '⏳',
            'done': '✅',
            'spam': '🚨',
            'user': '👤',
            'time': '⏰',
            'note': '📝',
            'todo': '📋',
            'reminder': '🔔',
            'stats': '📊',
            'help': '🤖',
            'settings': '⚙️'
        }
    },
    'language': 'en',  # 'en', 'es', 'fr', 'de', etc.
    'date_format': '%Y-%m-%d %H:%M:%S',
    'timezone': 'UTC'
}

# Personalization Settings
PERSONALIZATION = {
    'bot_name': 'My Assistant',
    'bot_personality': 'friendly',  # 'friendly', 'professional', 'casual', 'formal'
    'response_style': 'helpful',     # 'helpful', 'concise', 'detailed', 'funny'
    'custom_greetings': [
        "Hello! How can I help you today? 😊",
        "Hi there! Ready to assist! 🤖",
        "Hey! What can I do for you? 👋",
        "Greetings! I'm here to help! ✨"
    ],
    'custom_farewells': [
        "Take care! 👋",
        "See you later! 😊",
        "Have a great day! ✨",
        "Bye for now! 👋"
    ]
}

# Advanced Features
ADVANCED_FEATURES = {
    'ai_integration': {
        'enabled': False,
        'provider': 'openai',  # 'openai', 'anthropic', 'local'
        'api_key': None,
        'model': 'gpt-3.5-turbo',
        'max_tokens': 150,
        'temperature': 0.7
    },
    'webhooks': {
        'enabled': False,
        'url': None,
        'events': ['message', 'command', 'spam_detected'],
        'secret': None
    },
    'automation': {
        'enabled': True,
        'rules': [
            {
                'name': 'auto_greet_new_users',
                'enabled': True,
                'trigger': 'user_joined',
                'action': 'send_message',
                'message': 'Welcome to the group! 👋'
            },
            {
                'name': 'auto_backup_notes',
                'enabled': True,
                'trigger': 'daily',
                'action': 'backup_notes',
                'time': '02:00'
            }
        ]
    },
    'analytics': {
        'enabled': True,
        'track_commands': True,
        'track_messages': True,
        'track_users': True,
        'export_format': 'json'  # 'json', 'csv', 'excel'
    },
    'backup': {
        'enabled': True,
        'auto_backup': True,
        'backup_interval': 'daily',  # 'hourly', 'daily', 'weekly'
        'backup_location': './backups/',
        'retention_days': 30
    }
}

# Integration Settings
INTEGRATIONS = {
    'google_calendar': {
        'enabled': False,
        'credentials_file': None,
        'calendar_id': 'primary'
    },
    'notion': {
        'enabled': False,
        'token': None,
        'database_id': None
    },
    'discord': {
        'enabled': False,
        'webhook_url': None,
        'sync_messages': False
    },
    'slack': {
        'enabled': False,
        'webhook_url': None,
        'channel': None
    },
    'email': {
        'enabled': False,
        'smtp_server': None,
        'smtp_port': 587,
        'username': None,
        'password': None,
        'from_email': None
    }
}
