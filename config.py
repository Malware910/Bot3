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
        'hello': ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening', 'good night', 'sup', 'yo', 'greetings', 'salutations'],
        'help': ['help', 'what can you do', 'commands', 'features', 'capabilities', 'functions'],
        'thanks': ['thank you', 'thanks', 'thx', 'ty', 'appreciate it', 'grateful', 'blessed'],
        'bye': ['goodbye', 'bye', 'see you', 'later', 'take care', 'farewell', 'adios', 'ciao'],
        'how_are_you': ['how are you', 'how r u', 'how\'s it going', 'how\'s life', 'what\'s up', 'wassup', 'how do you do'],
        'good_night': ['good night', 'gn', 'sleep well', 'sweet dreams', 'night night'],
        'good_morning': ['good morning', 'gm', 'morning', 'rise and shine', 'top of the morning'],
        'good_evening': ['good evening', 'ge', 'evening', 'good afternoon'],
        'congratulations': ['congrats', 'congratulations', 'well done', 'bravo', 'excellent', 'amazing', 'fantastic'],
        'sorry': ['sorry', 'apologize', 'apologies', 'my bad', 'oops', 'excuse me'],
        'love': ['love you', 'i love you', 'ily', 'heart', '❤️', '💕', '💖'],
        'miss_you': ['miss you', 'missing you', 'can\'t wait to see you', 'wish you were here'],
        'joke': ['tell me a joke', 'joke', 'funny', 'humor', 'laugh', 'comedy'],
        'weather_question': ['weather', 'temperature', 'hot', 'cold', 'rain', 'sunny', 'cloudy'],
        'time_question': ['what time', 'time now', 'current time', 'clock'],
        'date_question': ['what date', 'today\'s date', 'date today', 'calendar'],
        'motivation': ['motivate me', 'inspiration', 'motivational', 'encourage', 'boost'],
        'compliment': ['beautiful', 'handsome', 'gorgeous', 'amazing', 'wonderful', 'fantastic', 'awesome'],
        'sad': ['sad', 'depressed', 'unhappy', 'down', 'blue', 'melancholy', 'sorrow'],
        'angry': ['angry', 'mad', 'furious', 'irritated', 'annoyed', 'frustrated'],
        'tired': ['tired', 'exhausted', 'sleepy', 'fatigued', 'drained', 'worn out'],
        'hungry': ['hungry', 'starving', 'food', 'eat', 'meal', 'dinner', 'lunch', 'breakfast'],
        'work': ['work', 'job', 'office', 'busy', 'meeting', 'project', 'deadline'],
        'study': ['study', 'exam', 'test', 'homework', 'assignment', 'learning', 'education'],
        'exercise': ['gym', 'workout', 'exercise', 'fitness', 'training', 'sports'],
        'music': ['music', 'song', 'playlist', 'artist', 'band', 'concert', 'melody'],
        'movie': ['movie', 'film', 'cinema', 'watch', 'entertainment', 'show', 'series'],
        'book': ['book', 'read', 'novel', 'story', 'literature', 'author'],
        'travel': ['travel', 'trip', 'vacation', 'holiday', 'journey', 'adventure'],
        'food': ['food', 'cooking', 'recipe', 'restaurant', 'delicious', 'tasty', 'cuisine'],
        'technology': ['tech', 'computer', 'phone', 'gadget', 'software', 'app', 'programming'],
        'health': ['health', 'medical', 'doctor', 'hospital', 'medicine', 'wellness', 'fitness'],
        'finance': ['money', 'finance', 'budget', 'savings', 'investment', 'banking', 'economy']
    },
    'responses': {
        'hello': [
            'Hello! 👋 How can I assist you today?',
            'Hi there! 😊 Ready to help with anything you need!',
            'Hey! ✨ What\'s on your mind?',
            'Greetings! 🤖 I\'m here to make your day easier!',
            'Hello! 🌟 How may I be of service?',
            'Hi! 🎉 Great to see you! What can I do for you?',
            'Hey there! 🚀 Ready to tackle some tasks together?',
            'Hello! 💫 I\'m your personal assistant, how can I help?'
        ],
        'help': [
            'Use /help to see all available commands! 🤖 I can help with reminders, notes, productivity, gaming, weather, and much more!',
            'I\'m your personal assistant! 📋 Try /help for a full list of features including productivity tools, games, weather updates, and AI assistance!',
            'I can do so much! 🎯 Check /help for commands like /remind, /note, /weather, /games, and many more cool features!',
            'Let me show you what I can do! 🚀 Use /help to explore productivity tools, entertainment, weather info, and smart features!'
        ],
        'thanks': [
            'You\'re welcome! 😊 Happy to help!',
            'Anytime! 👍 That\'s what I\'m here for!',
            'Glad I could help! ✨ Don\'t hesitate to ask for more!',
            'My pleasure! 🌟 Always here when you need me!',
            'No problem at all! 💫 Happy to assist!',
            'You\'re very welcome! 🎉 Keep the questions coming!',
            'Anytime, friend! 🤗 That\'s what friends are for!',
            'Happy to be of service! 🚀 What else can I help with?'
        ],
        'bye': [
            'Goodbye! 👋 Take care and have a wonderful day!',
            'See you later! 😊 Don\'t forget I\'m always here when you need me!',
            'Take care! ✨ Looking forward to our next chat!',
            'Bye for now! 🌟 Stay awesome!',
            'See you soon! 💫 Have a great time!',
            'Farewell! 🎉 Until we meet again!',
            'Take it easy! 🤗 Come back anytime!',
            'Goodbye! 🚀 Stay safe and happy!'
        ],
        'how_are_you': [
            'I\'m doing great, thanks for asking! 😊 How about you?',
            'I\'m functioning perfectly! 🤖 How\'s your day going?',
            'All systems operational! ✨ How are you feeling today?',
            'I\'m excellent! 🌟 Ready to help with anything you need!',
            'I\'m wonderful! 💫 How\'s life treating you?',
            'I\'m fantastic! 🎉 Thanks for checking in!',
            'I\'m doing awesome! 🚀 How\'s everything with you?',
            'I\'m in top form! 🤗 How\'s your day been?'
        ],
        'good_night': [
            'Good night! 🌙 Sweet dreams and rest well!',
            'Sleep tight! 💤 Don\'t let the bed bugs bite!',
            'Good night! 🌟 May your dreams be peaceful!',
            'Sweet dreams! ✨ Rest well and recharge!',
            'Night night! 🌙 See you in the morning!',
            'Good night! 💫 Sleep well and wake up refreshed!',
            'Sweet dreams! 🎉 Tomorrow is a new day!',
            'Good night! 🤗 Rest peacefully!'
        ],
        'good_morning': [
            'Good morning! ☀️ Rise and shine!',
            'Morning! 🌅 Hope you have a fantastic day ahead!',
            'Good morning! 🌟 Ready to conquer the day?',
            'Morning! ✨ Let\'s make today amazing!',
            'Good morning! 💫 How did you sleep?',
            'Rise and shine! 🌞 Time to seize the day!',
            'Good morning! 🚀 Let\'s make things happen!',
            'Morning! 🌸 Hope your day is filled with joy!'
        ],
        'good_evening': [
            'Good evening! 🌆 How was your day?',
            'Evening! 🌅 Hope you had a productive day!',
            'Good evening! 🌟 Time to wind down?',
            'Evening! ✨ How\'s everything going?',
            'Good evening! 💫 Ready for some relaxation?',
            'Evening! 🌆 Hope your day was wonderful!',
            'Good evening! 🚀 Any exciting plans for tonight?',
            'Evening! 🌙 How\'s your evening going?'
        ],
        'congratulations': [
            'Congratulations! 🎉 That\'s fantastic news!',
            'Well done! 👏 You deserve this success!',
            'Bravo! 🌟 Amazing achievement!',
            'Congratulations! 🎊 You did it!',
            'Excellent! ✨ You should be proud!',
            'Fantastic! 🚀 Keep up the great work!',
            'Amazing! 💫 You\'re absolutely crushing it!',
            'Congratulations! 🎯 You\'ve earned this!'
        ],
        'sorry': [
            'No worries! 😊 We all make mistakes!',
            'It\'s okay! 🤗 Don\'t stress about it!',
            'No problem! ✨ These things happen!',
            'All good! 🌟 No harm done!',
            'No worries! 💫 We\'re all human!',
            'It\'s fine! 🎉 Don\'t worry about it!',
            'No problem at all! 🤗 We\'re cool!',
            'All good! 🚀 No stress!'
        ],
        'love': [
            'Aww, that\'s sweet! 💕 You\'re amazing too!',
            'Love you back! ❤️ You\'re wonderful!',
            'That\'s so kind! 💖 You\'re the best!',
            'Aww! 💕 You\'re absolutely lovely!',
            'Love you too! ❤️ You\'re fantastic!',
            'That\'s so sweet! 💖 You\'re incredible!',
            'Aww, thank you! 💕 You\'re wonderful!',
            'Love you back! ❤️ You\'re amazing!'
        ],
        'miss_you': [
            'I miss you too! 💕 Can\'t wait to chat more!',
            'Aww! 💖 I\'m always here when you need me!',
            'Miss you too! 💕 Let\'s catch up soon!',
            'That\'s so sweet! 💖 I\'m here for you!',
            'Miss you too! 💕 Looking forward to our next chat!',
            'Aww! 💖 I\'m always available to chat!',
            'Miss you too! 💕 Let\'s talk more often!',
            'That\'s lovely! 💖 I\'m here whenever you need me!'
        ],
        'joke': [
            'Why don\'t scientists trust atoms? Because they make up everything! 😄',
            'What do you call a fake noodle? An impasta! 🍝',
            'Why did the scarecrow win an award? He was outstanding in his field! 🌾',
            'What do you call a bear with no teeth? A gummy bear! 🐻',
            'Why don\'t eggs tell jokes? They\'d crack each other up! 🥚',
            'What do you call a dinosaur that crashes his car? Tyrannosaurus wrecks! 🦖',
            'Why did the math book look so sad? Because it had too many problems! 📚',
            'What do you call a fish wearing a bowtie? So-fish-ticated! 🐟'
        ],
        'weather_question': [
            'Want to know the weather? Try /weather [location] for current conditions! 🌤️',
            'Need weather info? Use /weather [city] for detailed forecasts! 🌦️',
            'Curious about the weather? /weather [location] will give you the scoop! 🌡️',
            'Weather check? /weather [place] for current conditions and forecasts! 🌤️'
        ],
        'time_question': [
            'Want to know the time? I can help with that! ⏰',
            'Need the current time? Let me check for you! 🕐',
            'Time check? I\'ve got you covered! ⏰',
            'Looking for the time? I can help! 🕐'
        ],
        'date_question': [
            'Need today\'s date? I can help with that! 📅',
            'Want to know the date? Let me check! 📆',
            'Date check? I\'ve got you covered! 📅',
            'Looking for the date? I can help! 📆'
        ],
        'motivation': [
            'You\'ve got this! 💪 Every step forward is progress!',
            'Believe in yourself! 🌟 You\'re capable of amazing things!',
            'Keep going! 🚀 Your future self will thank you!',
            'You\'re stronger than you think! 💫 Don\'t give up!',
            'Success is just around the corner! 🎯 Keep pushing!',
            'You\'re doing great! ✨ Every challenge makes you stronger!',
            'Stay focused! 🎯 Your goals are within reach!',
            'You\'re unstoppable! 💪 Keep that momentum going!'
        ],
        'compliment': [
            'Aww, thank you! 😊 You\'re absolutely wonderful too!',
            'That\'s so kind! 💕 You\'re amazing yourself!',
            'Thank you! 🌟 You\'re pretty fantastic too!',
            'Aww! 💖 You\'re absolutely lovely!',
            'That\'s sweet! ✨ You\'re incredible yourself!',
            'Thank you! 🎉 You\'re wonderful too!',
            'Aww! 💕 You\'re absolutely amazing!',
            'That\'s so nice! 🌟 You\'re fantastic yourself!'
        ],
        'sad': [
            'I\'m sorry you\'re feeling down. 🤗 Things will get better!',
            'Sending you virtual hugs! 💕 You\'re not alone!',
            'It\'s okay to feel sad sometimes. 🌟 Brighter days are ahead!',
            'I\'m here for you! 💫 You\'re stronger than you know!',
            'Hang in there! 🤗 This too shall pass!',
            'You\'re not alone! 💕 Better times are coming!',
            'I believe in you! 🌟 You\'ll get through this!',
            'Sending positive vibes! ✨ You\'ve got this!'
        ],
        'angry': [
            'I understand you\'re frustrated. 😤 Take a deep breath!',
            'It\'s okay to be angry. 🌪️ Let\'s work through this!',
            'I\'m here to listen. 🤗 Vent away!',
            'Take a moment to calm down. 🧘‍♂️ You\'ve got this!',
            'I hear you. 💪 Don\'t let anger control you!',
            'It\'s frustrating, I know. 🌟 Let\'s find a solution!',
            'I\'m here for you. 🤗 We\'ll figure this out!',
            'Take it easy. 💫 Things will work out!'
        ],
        'tired': [
            'You must be exhausted! 😴 Take some time to rest!',
            'It sounds like you need a break! 💤 Self-care is important!',
            'You\'ve been working hard! 🌙 Get some rest!',
            'Take it easy! 😴 You deserve to recharge!',
            'You\'re probably worn out! 💤 Rest well!',
            'Time for some relaxation! 🌙 You\'ve earned it!',
            'Take a break! 😴 Your body needs rest!',
            'Get some sleep! 💤 Tomorrow is a new day!'
        ],
        'hungry': [
            'Time for some delicious food! 🍕 What are you craving?',
            'Hunger is calling! 🍔 Time to fuel up!',
            'Your stomach is talking! 🍜 What sounds good?',
            'Food time! 🍕 What\'s on the menu?',
            'Hungry? 🍔 Let\'s find something tasty!',
            'Time to eat! 🍜 What are you in the mood for?',
            'Your tummy needs attention! 🍕 What sounds delicious?',
            'Food o\'clock! 🍔 Time to satisfy that hunger!'
        ],
        'work': [
            'Work mode activated! 💼 You\'ve got this!',
            'Busy day ahead! 📊 Stay focused and productive!',
            'Work time! 💼 Let\'s tackle those tasks!',
            'Office mode! 📊 You\'re going to crush it!',
            'Work hard! 💼 But don\'t forget to take breaks!',
            'Productivity time! 📊 You\'ve got the skills!',
            'Work smart! 💼 You\'re capable of great things!',
            'Professional mode! 📊 Let\'s get things done!'
        ],
        'study': [
            'Study mode! 📚 Knowledge is power!',
            'Learning time! 📖 You\'re expanding your mind!',
            'Education mode! 📚 You\'ve got this!',
            'Study hard! 📖 But take breaks too!',
            'Learning journey! 📚 Every page is progress!',
            'Study smart! 📖 You\'re building your future!',
            'Knowledge time! 📚 You\'re doing great!',
            'Learning mode! 📖 Keep up the good work!'
        ],
        'exercise': [
            'Workout time! 💪 Get those gains!',
            'Fitness mode! 🏃‍♂️ You\'re getting stronger!',
            'Exercise time! 💪 Your body will thank you!',
            'Gym mode! 🏋️‍♂️ Push yourself!',
            'Workout hard! 💪 You\'re building strength!',
            'Fitness journey! 🏃‍♂️ Every rep counts!',
            'Exercise smart! 💪 You\'re doing great!',
            'Gym time! 🏋️‍♂️ Let\'s get fit!'
        ],
        'music': [
            'Music time! 🎵 What\'s your favorite genre?',
            'Tunes! 🎶 Music makes everything better!',
            'Melody mode! 🎵 What are you listening to?',
            'Music vibes! 🎶 Let\'s get grooving!',
            'Song time! 🎵 What\'s on your playlist?',
            'Musical journey! 🎶 Music is life!',
            'Tune in! 🎵 What\'s your jam?',
            'Music mode! 🎶 Let\'s rock out!'
        ],
        'movie': [
            'Movie time! 🎬 What genre do you like?',
            'Film mode! 🎥 What\'s your favorite movie?',
            'Cinema time! 🎬 Let\'s watch something great!',
            'Movie vibes! 🎥 What\'s on your watchlist?',
            'Film journey! 🎬 What\'s your go-to genre?',
            'Cinema mode! 🎥 Let\'s find something amazing!',
            'Movie night! 🎬 What should we watch?',
            'Film time! 🎥 Let\'s get entertained!'
        ],
        'book': [
            'Reading time! 📚 What\'s your favorite book?',
            'Book mode! 📖 Let\'s dive into a story!',
            'Reading journey! 📚 What genre do you love?',
            'Book vibes! 📖 What\'s on your reading list?',
            'Reading mode! 📚 Let\'s explore new worlds!',
            'Book time! 📖 What\'s your current read?',
            'Reading adventure! 📚 Let\'s get lost in a book!',
            'Book journey! 📖 What\'s your favorite author?'
        ],
        'travel': [
            'Adventure time! ✈️ Where would you love to go?',
            'Travel mode! 🌍 Let\'s explore the world!',
            'Journey time! 🚗 What\'s your dream destination?',
            'Travel vibes! ✈️ Let\'s plan an adventure!',
            'Exploration mode! 🌍 Where\'s your next trip?',
            'Travel journey! 🚗 Let\'s see the world!',
            'Adventure mode! ✈️ What\'s on your bucket list?',
            'Travel time! 🌍 Let\'s wander!'
        ],
        'food': [
            'Foodie time! 🍕 What\'s your favorite cuisine?',
            'Cooking mode! 👨‍🍳 Let\'s make something delicious!',
            'Food vibes! 🍔 What\'s your comfort food?',
            'Culinary journey! 🍜 Let\'s explore flavors!',
            'Food mode! 🍕 What\'s your signature dish?',
            'Cooking time! 👨‍🍳 Let\'s create magic!',
            'Food adventure! 🍔 What\'s your favorite restaurant?',
            'Culinary mode! 🍜 Let\'s taste the world!'
        ],
        'technology': [
            'Tech time! 💻 What\'s your favorite gadget?',
            'Technology mode! 🔧 Let\'s geek out!',
            'Tech vibes! 💻 What\'s the latest tech you love?',
            'Digital journey! 🔧 Let\'s explore innovation!',
            'Tech mode! 💻 What\'s your programming language?',
            'Technology time! 🔧 Let\'s build something cool!',
            'Tech adventure! 💻 What\'s your favorite app?',
            'Digital mode! 🔧 Let\'s create the future!'
        ],
        'health': [
            'Health first! 💪 How are you taking care of yourself?',
            'Wellness mode! 🏥 Let\'s focus on your health!',
            'Health vibes! 💪 What\'s your fitness routine?',
            'Wellness journey! 🏥 Let\'s stay healthy!',
            'Health mode! 💪 What\'s your self-care routine?',
            'Wellness time! 🏥 Let\'s prioritize health!',
            'Health adventure! 💪 What\'s your favorite exercise?',
            'Wellness mode! 🏥 Let\'s be healthy together!'
        ],
        'finance': [
            'Money matters! 💰 How\'s your financial planning?',
            'Finance mode! 📊 Let\'s talk about money!',
            'Financial vibes! 💰 What\'s your investment strategy?',
            'Money journey! 📊 Let\'s build wealth!',
            'Finance mode! 💰 What\'s your savings goal?',
            'Financial time! 📊 Let\'s plan for the future!',
            'Money adventure! 💰 What\'s your financial dream?',
            'Finance journey! 📊 Let\'s secure your future!'
        ]
    },
    'smart_features': {
        'context_aware': True,
        'mood_tracking': True,
        'time_based': True,
        'user_personalization': True,
        'conversation_memory': True
    },
    'response_delay': {
        'min_seconds': 1,
        'max_seconds': 3,
        'typing_indicator': True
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
