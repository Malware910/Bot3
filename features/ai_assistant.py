#!/usr/bin/env python3
"""
AI Assistant Feature
Provides intelligent responses, automation, and smart features
"""

import asyncio
import random
import re
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json

logger = logging.getLogger(__name__)

class AIAssistant:
    def __init__(self):
        self.conversation_history = {}
        self.user_preferences = {}
        self.smart_responses = {}
        self.automation_rules = {}
        self.context_memory = {}
        
        # AI personality settings
        self.ai_personality = {
            'name': 'Claude',
            'tone': 'helpful',
            'style': 'professional',
            'response_length': 'medium',
            'emoji_usage': True,
            'formality_level': 'casual'
        }
        
        # Smart response templates
        self.response_templates = {
            'greeting': [
                "Hello! 👋 How can I help you today?",
                "Hi there! 😊 What would you like to do?",
                "Greetings! 🤖 I'm here to assist you.",
                "Hey! ✨ Ready to help with anything you need.",
                "Hello! 🌟 How may I be of service?",
                "Hi! 🎉 Great to see you! What can I do for you?",
                "Hey there! 🚀 Ready to tackle some tasks together?",
                "Hello! 💫 I'm your personal assistant, how can I help?"
            ],
            'farewell': [
                "See you later! 👋 Take care!",
                "Goodbye! 😊 Have a great day!",
                "Until next time! 🤖 Stay awesome!",
                "Bye! ✨ Don't hesitate to ask if you need help!",
                "Take care! 🌟 Looking forward to our next chat!",
                "See you soon! 💫 Have a great time!",
                "Farewell! 🎉 Until we meet again!",
                "Take it easy! 🤗 Come back anytime!"
            ],
            'confused': [
                "I'm not quite sure what you mean. 🤔 Could you rephrase that?",
                "Hmm, I didn't understand that. 😅 Can you explain differently?",
                "I'm a bit confused. 🤖 Could you clarify what you need?",
                "Not sure I follow. 🤷‍♂️ Mind explaining in another way?",
                "I'm puzzled. 🤔 Could you give me more context?",
                "That went over my head. 😅 Can you break it down?",
                "I'm lost. 🤖 Could you help me understand?",
                "Not clear to me. 🤷‍♂️ Can you elaborate?"
            ],
            'thinking': [
                "Let me think about that... 🤔",
                "Processing your request... ⚙️",
                "Analyzing the situation... 🔍",
                "Working on it... 💭",
                "Crunching the numbers... 🧮",
                "Evaluating options... 📊",
                "Computing solution... 💻",
                "Brainstorming ideas... 💡"
            ],
            'success': [
                "Perfect! ✅ All done!",
                "Excellent! 🎉 Task completed successfully!",
                "Great! ✨ Everything is working as expected!",
                "Awesome! 🚀 Mission accomplished!",
                "Fantastic! 🌟 Operation successful!",
                "Brilliant! 💫 Job well done!",
                "Outstanding! 🎯 Task completed!",
                "Superb! 🏆 Everything is perfect!"
            ],
            'error': [
                "Oops! 😅 Something went wrong. Let me try again.",
                "Uh-oh! 🤖 There was an issue. Can you try again?",
                "Sorry! 😔 I encountered an error. Let's fix this.",
                "Darn! 😤 Something didn't work. Let me help you troubleshoot.",
                "Yikes! 😱 There's a glitch. Let me figure this out.",
                "Oh no! 😰 Something's not working. Let me investigate.",
                "Bummer! 😞 There was a problem. Let me fix it.",
                "Argh! 😤 Technical difficulties. Let me resolve this."
            ],
            'encouragement': [
                "You've got this! 💪 Every step forward is progress!",
                "Believe in yourself! 🌟 You're capable of amazing things!",
                "Keep going! 🚀 Your future self will thank you!",
                "You're stronger than you think! 💫 Don't give up!",
                "Success is just around the corner! 🎯 Keep pushing!",
                "You're doing great! ✨ Every challenge makes you stronger!",
                "Stay focused! 🎯 Your goals are within reach!",
                "You're unstoppable! 💪 Keep that momentum going!"
            ],
            'celebration': [
                "Congratulations! 🎉 That's fantastic news!",
                "Well done! 👏 You deserve this success!",
                "Bravo! 🌟 Amazing achievement!",
                "Congratulations! 🎊 You did it!",
                "Excellent! ✨ You should be proud!",
                "Fantastic! 🚀 Keep up the great work!",
                "Amazing! 💫 You're absolutely crushing it!",
                "Congratulations! 🎯 You've earned this!"
            ],
            'comfort': [
                "I'm here for you! 🤗 Things will get better!",
                "Sending you virtual hugs! 💕 You're not alone!",
                "It's okay to feel this way. 🌟 Brighter days are ahead!",
                "I'm here for you! 💫 You're stronger than you know!",
                "Hang in there! 🤗 This too shall pass!",
                "You're not alone! 💕 Better times are coming!",
                "I believe in you! 🌟 You'll get through this!",
                "Sending positive vibes! ✨ You've got this!"
            ],
            'motivation': [
                "Let's make today amazing! 🌟 What's your goal?",
                "Time to crush your goals! 💪 What's the plan?",
                "Ready to be unstoppable? 🚀 Let's do this!",
                "Today is your day! ✨ What will you accomplish?",
                "Let's turn dreams into reality! 💫 What's next?",
                "Time to shine! 🌟 What's your focus today?",
                "Let's make things happen! 🚀 What's your priority?",
                "Ready to conquer the world? 💪 Let's start!"
            ],
            'humor': [
                "Why don't scientists trust atoms? Because they make up everything! 😄",
                "What do you call a fake noodle? An impasta! 🍝",
                "Why did the scarecrow win an award? He was outstanding in his field! 🌾",
                "What do you call a bear with no teeth? A gummy bear! 🐻",
                "Why don't eggs tell jokes? They'd crack each other up! 🥚",
                "What do you call a dinosaur that crashes his car? Tyrannosaurus wrecks! 🦖",
                "Why did the math book look so sad? Because it had too many problems! 📚",
                "What do you call a fish wearing a bowtie? So-fish-ticated! 🐟"
            ],
            'wisdom': [
                "The only way to do great work is to love what you do. 💫",
                "Success is not final, failure is not fatal. 🌟",
                "The journey of a thousand miles begins with one step. 🚶‍♂️",
                "What you get by achieving your goals is not as important as what you become. 🎯",
                "The future belongs to those who believe in the beauty of their dreams. ✨",
                "Don't watch the clock; do what it does. Keep going. ⏰",
                "The only limit to our realization of tomorrow is our doubts of today. 🌅",
                "Believe you can and you're halfway there. 💪"
            ],
            'productivity': [
                "Let's get organized! 📋 What's your priority today?",
                "Time to boost productivity! ⚡ What's your focus?",
                "Let's make every minute count! ⏰ What's the plan?",
                "Ready to be super productive? 🚀 Let's tackle this!",
                "Time to crush your to-do list! 📝 What's first?",
                "Let's maximize your efficiency! 💪 What's your goal?",
                "Ready to get things done? ✨ What's your priority?",
                "Let's make today count! 🎯 What will you accomplish?"
            ],
            'learning': [
                "Knowledge is power! 📚 What are you learning today?",
                "Every day is a chance to learn something new! 🧠",
                "Let's expand your mind! 📖 What interests you?",
                "Learning never stops! 🎓 What's your focus?",
                "Ready to grow? 🌱 What will you discover today?",
                "Let's explore new ideas! 💡 What's on your mind?",
                "Time to learn and grow! 📚 What's your curiosity?",
                "Let's feed your brain! 🧠 What will you learn?"
            ],
            'creativity': [
                "Let's unleash your creativity! 🎨 What inspires you?",
                "Time to think outside the box! 💭 What's your idea?",
                "Let's create something amazing! ✨ What's your vision?",
                "Ready to innovate? 💡 What will you create?",
                "Let's explore your imagination! 🌈 What's possible?",
                "Time to be creative! 🎭 What's your inspiration?",
                "Let's make something beautiful! 🎨 What's your passion?",
                "Ready to create magic? ✨ What's your dream?"
            ]
        }
        
        # Context-aware responses
        self.context_responses = {
            'time_based': {
                'morning': "Good morning! ☀️ Ready to start the day?",
                'afternoon': "Good afternoon! 🌤️ How's your day going?",
                'evening': "Good evening! 🌙 Winding down for the day?",
                'night': "Good night! 🌙 Time to rest and recharge!"
            },
            'mood_based': {
                'happy': "I'm glad you're in a good mood! 😊",
                'sad': "I'm here if you need someone to talk to. 🤗",
                'stressed': "Take a deep breath. Everything will be okay. 🧘‍♂️",
                'excited': "Your enthusiasm is contagious! 🎉"
            },
            'activity_based': {
                'working': "Working hard! 💪 Keep up the great work!",
                'studying': "Learning is awesome! 📚 You've got this!",
                'relaxing': "Enjoy your relaxation time! 😌",
                'exercising': "Stay active and healthy! 💪"
            }
        }
        
        # Automation rules
        self.automation_rules = {
            'auto_greeting': True,
            'time_based_responses': True,
            'context_aware': True,
            'smart_suggestions': True,
            'mood_tracking': True,
            'conversation_summary': True
        }
        
        # Smart suggestions
        self.smart_suggestions = {
            'productivity': [
                "📝 Need help organizing your tasks?",
                "⏰ Want to set a reminder?",
                "📋 Looking to create a to-do list?",
                "🎯 Need to track your goals?"
            ],
            'communication': [
                "💬 Want to schedule a message?",
                "📤 Need to auto-forward something?",
                "👥 Looking to manage group chats?",
                "🔔 Want to set up notifications?"
            ],
            'entertainment': [
                "🎮 Want to play a game?",
                "🎵 Need music recommendations?",
                "📺 Looking for entertainment?",
                "😄 Want to hear a joke?"
            ],
            'utility': [
                "🌤️ Need weather info?",
                "📊 Want to check your stats?",
                "🔍 Looking to search something?",
                "📱 Need device info?"
            ]
        }

    def get_time_based_greeting(self) -> str:
        """Get time-based greeting"""
        hour = datetime.now().hour
        
        if 5 <= hour < 12:
            return random.choice([
                "Good morning! ☀️ Rise and shine! How can I help you today?",
                "Morning! 🌅 Hope you have a fantastic day ahead! What's on your agenda?",
                "Good morning! 🌟 Ready to conquer the day? Let's make it amazing!",
                "Morning! ✨ Let's make today productive and wonderful!"
            ])
        elif 12 <= hour < 17:
            return random.choice([
                "Good afternoon! 🌤️ How's your day going so far?",
                "Afternoon! 🌅 Hope you're having a productive day!",
                "Good afternoon! 🌟 How can I assist you this afternoon?",
                "Afternoon! ✨ Let's keep the momentum going!"
            ])
        elif 17 <= hour < 22:
            return random.choice([
                "Good evening! 🌆 How was your day?",
                "Evening! 🌅 Hope you had a productive day!",
                "Good evening! 🌟 Time to wind down? How can I help?",
                "Evening! ✨ How's everything going?"
            ])
        else:
            return random.choice([
                "Good night! 🌙 Still up? How can I help you?",
                "Late night! 🌙 Burning the midnight oil?",
                "Good night! 🌟 Can't sleep? I'm here to help!",
                "Night! ✨ What's keeping you up?"
            ])

    def get_time_based_response(self, time_of_day: str) -> str:
        """Get time-based contextual response"""
        if time_of_day == 'morning':
            return random.choice([
                "Good morning! ☀️ Perfect time to start fresh and tackle your goals!",
                "Morning! 🌅 Let's make today count! What's your priority?",
                "Good morning! 🌟 Ready to be productive? Let's get organized!",
                "Morning! ✨ Time to shine and make things happen!"
            ])
        elif time_of_day == 'afternoon':
            return random.choice([
                "Afternoon! 🌤️ How's your day progressing? Need a productivity boost?",
                "Good afternoon! 🌅 Perfect time to review and plan!",
                "Afternoon! 🌟 Let's keep the momentum going!",
                "Good afternoon! ✨ Time to check in on your goals!"
            ])
        elif time_of_day == 'evening':
            return random.choice([
                "Evening! 🌆 Time to reflect on your day! How did it go?",
                "Good evening! 🌅 Perfect time to plan for tomorrow!",
                "Evening! 🌟 Let's wind down and prepare for tomorrow!",
                "Good evening! ✨ Time to relax and recharge!"
            ])
        elif time_of_day == 'night':
            return random.choice([
                "Night! 🌙 Time to rest and recharge for tomorrow!",
                "Good night! 🌙 Sweet dreams and rest well!",
                "Night! 🌟 Tomorrow is a new day with new opportunities!",
                "Good night! ✨ Rest well and wake up refreshed!"
            ])
        return None

    def analyze_user_mood(self, message_text: str) -> str:
        """Analyze user mood from message text"""
        message_lower = message_text.lower()
        
        # Happy/Positive indicators
        happy_words = ['happy', 'joy', 'excited', 'great', 'awesome', 'fantastic', 'wonderful', 'amazing', 'love', '❤️', '😊', '😄', '🎉', '✨']
        if any(word in message_lower for word in happy_words):
            return 'happy'
        
        # Sad/Negative indicators
        sad_words = ['sad', 'depressed', 'unhappy', 'down', 'blue', 'melancholy', 'sorrow', '😢', '😭', '😔', '💔']
        if any(word in message_lower for word in sad_words):
            return 'sad'
        
        # Angry indicators
        angry_words = ['angry', 'mad', 'furious', 'irritated', 'annoyed', 'frustrated', '😤', '😠', '😡', '🤬']
        if any(word in message_lower for word in angry_words):
            return 'angry'
        
        # Tired indicators
        tired_words = ['tired', 'exhausted', 'sleepy', 'fatigued', 'drained', 'worn out', '😴', '💤', '😪']
        if any(word in message_lower for word in tired_words):
            return 'tired'
        
        # Motivated indicators
        motivated_words = ['motivated', 'inspired', 'energetic', 'ready', 'excited', 'pumped', '💪', '🚀', '🔥']
        if any(word in message_lower for word in motivated_words):
            return 'motivated'
        
        return 'neutral'

    def get_context_response(self, context_type: str, context_value: str) -> str:
        """Get context-aware response"""
        if context_type == 'time_based':
            return self.get_time_based_response(context_value)
        elif context_type == 'mood_based':
            if context_value in ['happy', 'excited', 'joyful']:
                return random.choice(self.response_templates['celebration'])
            elif context_value in ['sad', 'depressed', 'melancholy']:
                return random.choice(self.response_templates['comfort'])
            elif context_value in ['angry', 'frustrated', 'irritated']:
                return random.choice(self.response_templates['comfort'])
            elif context_value in ['tired', 'exhausted', 'sleepy']:
                return random.choice(self.response_templates['comfort'])
            elif context_value in ['motivated', 'inspired', 'energetic']:
                return random.choice(self.response_templates['motivation'])
        return ""

    def generate_smart_response(self, message_text: str, user_id: int, context: Dict = None) -> str:
        """Generate intelligent response based on message and context"""
        message_lower = message_text.lower()
        
        # Analyze mood
        mood = self.analyze_user_mood(message_text)
        
        # Check for greetings
        if any(word in message_lower for word in ['hello', 'hi', 'hey', 'greetings', 'sup', 'yo']):
            if self.automation_rules['time_based_responses']:
                return self.get_time_based_greeting()
            else:
                return random.choice(self.response_templates['greeting'])
        
        # Check for farewells
        if any(word in message_lower for word in ['bye', 'goodbye', 'see you', 'later', 'take care', 'farewell']):
            return random.choice(self.response_templates['farewell'])
        
        # Check for questions
        if '?' in message_text:
            return self.handle_question(message_text, user_id, context)
        
        # Check for commands
        if message_text.startswith('/'):
            return self.handle_command(message_text, user_id, context)
        
        # Check for emotional states and provide appropriate responses
        if any(word in message_lower for word in ['sad', 'depressed', 'unhappy', 'down', 'blue', 'melancholy']):
            return random.choice(self.response_templates['comfort'])
        
        if any(word in message_lower for word in ['angry', 'mad', 'furious', 'irritated', 'annoyed', 'frustrated']):
            return random.choice(self.response_templates['comfort'])
        
        if any(word in message_lower for word in ['tired', 'exhausted', 'sleepy', 'fatigued', 'drained']):
            return random.choice(self.response_templates['comfort'])
        
        if any(word in message_lower for word in ['congrats', 'congratulations', 'well done', 'bravo', 'excellent']):
            return random.choice(self.response_templates['celebration'])
        
        if any(word in message_lower for word in ['motivate', 'inspiration', 'encourage', 'boost']):
            return random.choice(self.response_templates['motivation'])
        
        if any(word in message_lower for word in ['joke', 'funny', 'humor', 'laugh', 'comedy']):
            return random.choice(self.response_templates['humor'])
        
        if any(word in message_lower for word in ['work', 'job', 'office', 'busy', 'meeting', 'project']):
            return random.choice(self.response_templates['productivity'])
        
        if any(word in message_lower for word in ['study', 'exam', 'test', 'homework', 'learning', 'education']):
            return random.choice(self.response_templates['learning'])
        
        if any(word in message_lower for word in ['creative', 'art', 'design', 'imagine', 'create']):
            return random.choice(self.response_templates['creativity'])
        
        if any(word in message_lower for word in ['hungry', 'food', 'eat', 'meal', 'dinner', 'lunch']):
            return "Time for some delicious food! 🍕 What are you craving? I can help you find recipes or suggest restaurants!"
        
        if any(word in message_lower for word in ['music', 'song', 'playlist', 'artist', 'band']):
            return "Music time! 🎵 What's your favorite genre? I can help you discover new artists or create playlists!"
        
        if any(word in message_lower for word in ['movie', 'film', 'cinema', 'watch', 'entertainment']):
            return "Movie time! 🎬 What genre do you like? I can recommend films or help you find what to watch!"
        
        if any(word in message_lower for word in ['book', 'read', 'novel', 'story', 'literature']):
            return "Reading time! 📚 What's your favorite book? I can recommend new reads or discuss literature!"
        
        if any(word in message_lower for word in ['travel', 'trip', 'vacation', 'holiday', 'journey']):
            return "Adventure time! ✈️ Where would you love to go? I can help you plan trips or explore destinations!"
        
        if any(word in message_lower for word in ['weather', 'temperature', 'hot', 'cold', 'rain', 'sunny']):
            return "Want to know the weather? Try /weather [location] for current conditions and forecasts! 🌤️"
        
        if any(word in message_lower for word in ['time', 'clock', 'hour', 'minute']):
            return "Need the current time? I can help you with that! ⏰ Just let me know what timezone you're in!"
        
        if any(word in message_lower for word in ['date', 'today', 'calendar', 'day']):
            return "Need today's date? I can help you with that! 📅 What format would you prefer?"
        
        if any(word in message_lower for word in ['love', 'heart', '❤️', '💕', '💖']):
            return "Aww, that's sweet! 💕 You're amazing too! I'm here to help make your day better!"
        
        if any(word in message_lower for word in ['miss', 'missing', 'can\'t wait', 'wish']):
            return "I miss you too! 💕 I'm always here when you need me. Let's catch up soon!"
        
        if any(word in message_lower for word in ['sorry', 'apologize', 'apologies', 'my bad']):
            return "No worries! 😊 We all make mistakes. What can I help you with?"
        
        if any(word in message_lower for word in ['thanks', 'thank you', 'thx', 'ty', 'appreciate']):
            return random.choice(self.response_templates['success']) # Changed from 'thanks' to 'success'
        
        # Mood-based response
        if mood != 'neutral' and self.automation_rules['mood_tracking']:
            mood_response = self.get_context_response('mood_based', mood)
            if mood_response:
                return mood_response
        
        # Context-aware response based on time of day
        if context and 'time_of_day' in context:
            time_response = self.get_context_response('time_based', context['time_of_day'])
            if time_response:
                return time_response
        
        # Generate contextual response
        if context and self.automation_rules['context_aware']:
            context_response = self.generate_contextual_response(message_text, context)
            if context_response:
                return context_response
        
        # Default response with variety
        return self.generate_default_response(message_text, user_id)

    def handle_question(self, question: str, user_id: int, context: Dict = None) -> str:
        """Handle user questions intelligently"""
        question_lower = question.lower()
        
        # Common question patterns
        if any(word in question_lower for word in ['how are you', 'how do you do']):
            return "I'm doing great! 🤖 Thanks for asking. How about you?"
        
        elif any(word in question_lower for word in ['what can you do', 'help', 'commands']):
            return self.get_help_response()
        
        elif any(word in question_lower for word in ['weather', 'temperature']):
            return "🌤️ I can help you check the weather! Just let me know your location."
        
        elif any(word in question_lower for word in ['time', 'date']):
            current_time = datetime.now().strftime("%H:%M")
            current_date = datetime.now().strftime("%B %d, %Y")
            return f"🕐 Current time: {current_time}\n📅 Today is {current_date}"
        
        elif any(word in question_lower for word in ['joke', 'funny']):
            return self.get_random_joke()
        
        else:
            return random.choice(self.response_templates['confused'])

    def handle_command(self, command: str, user_id: int, context: Dict = None) -> str:
        """Handle AI-specific commands"""
        command_lower = command.lower()
        
        if '/ai_help' in command_lower:
            return self.get_help_response()
        
        elif '/ai_personality' in command_lower:
            return self.get_personality_info()
        
        elif '/ai_suggestions' in command_lower:
            return self.get_smart_suggestions(user_id)
        
        elif '/ai_mood' in command_lower:
            return self.get_mood_analysis(user_id)
        
        elif '/ai_stats' in command_lower:
            return self.get_ai_stats(user_id)
        
        else:
            return "🤖 I don't recognize that AI command. Try /ai_help for available options."

    def get_help_response(self) -> str:
        """Get AI assistant help information"""
        help_text = """
🤖 **AI Assistant Help**

**Commands:**
• `/ai_help` - Show this help message
• `/ai_personality` - Show AI personality info
• `/ai_suggestions` - Get smart suggestions
• `/ai_mood` - Check your mood analysis
• `/ai_stats` - View AI interaction stats

**Features:**
• 🕐 Time-based greetings
• 😊 Mood analysis
• 🧠 Context-aware responses
• 💡 Smart suggestions
• 📊 Conversation tracking
• 🎯 Personalized responses

**Just chat naturally and I'll respond intelligently!**
        """
        return help_text.strip()

    def get_personality_info(self) -> str:
        """Get AI personality information"""
        personality = self.ai_personality
        info = f"""
🤖 **AI Personality Profile**

**Name:** {personality['name']}
**Tone:** {personality['tone'].title()}
**Style:** {personality['style'].title()}
**Response Length:** {personality['response_length'].title()}
**Emoji Usage:** {'Yes' if personality['emoji_usage'] else 'No'}
**Formality:** {personality['formality_level'].title()}

I'm designed to be helpful, friendly, and context-aware! 😊
        """
        return info.strip()

    def get_smart_suggestions(self, user_id: int) -> str:
        """Get personalized smart suggestions"""
        suggestions = []
        
        # Add suggestions from different categories
        for category, category_suggestions in self.smart_suggestions.items():
            suggestions.extend(category_suggestions[:2])  # Take 2 from each category
        
        # Randomize and take top 4
        random.shuffle(suggestions)
        selected_suggestions = suggestions[:4]
        
        response = "💡 **Smart Suggestions for You:**\n\n"
        for i, suggestion in enumerate(selected_suggestions, 1):
            response += f"{i}. {suggestion}\n"
        
        response += "\nJust let me know what interests you!"
        return response

    def get_mood_analysis(self, user_id: int) -> str:
        """Get user mood analysis"""
        if user_id in self.context_memory:
            recent_messages = self.context_memory[user_id].get('recent_messages', [])
            if recent_messages:
                moods = [msg.get('mood', 'neutral') for msg in recent_messages[-5:]]
                mood_counts = {}
                for mood in moods:
                    mood_counts[mood] = mood_counts.get(mood, 0) + 1
                
                dominant_mood = max(mood_counts.items(), key=lambda x: x[1])[0]
                
                mood_emojis = {
                    'happy': '😊',
                    'sad': '😔',
                    'stressed': '😰',
                    'neutral': '😐'
                }
                
                return f"📊 **Your Mood Analysis:**\n\n{mood_emojis.get(dominant_mood, '😐')} **Dominant Mood:** {dominant_mood.title()}\n📈 **Based on:** Last 5 messages\n💭 **Suggestion:** Keep being awesome!"
        
        return "📊 **Mood Analysis:**\n\nNot enough data yet. Keep chatting and I'll analyze your mood patterns! 😊"

    def get_ai_stats(self, user_id: int) -> str:
        """Get AI interaction statistics"""
        if user_id in self.context_memory:
            memory = self.context_memory[user_id]
            total_interactions = memory.get('total_interactions', 0)
            first_interaction = memory.get('first_interaction', 'Unknown')
            favorite_topics = memory.get('favorite_topics', [])
            
            stats = f"""
📊 **AI Interaction Stats**

**Total Interactions:** {total_interactions}
**First Interaction:** {first_interaction}
**Favorite Topics:** {', '.join(favorite_topics[:3]) if favorite_topics else 'None yet'}
**AI Personality:** {self.ai_personality['name']}
**Response Style:** {self.ai_personality['style'].title()}
            """
            return stats.strip()
        
        return "📊 **AI Stats:**\n\nNo interaction data yet. Start chatting to build your stats! 🤖"

    def get_random_joke(self) -> str:
        """Get a random joke"""
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything! 😄",
            "Why did the scarecrow win an award? Because he was outstanding in his field! 🌾",
            "Why don't eggs tell jokes? They'd crack each other up! 🥚",
            "Why did the math book look so sad? Because it had too many problems! 📚",
            "What do you call a fake noodle? An impasta! 🍝",
            "Why did the AI go to therapy? It had too many processing issues! 🤖",
            "What do you call a bear with no teeth? A gummy bear! 🐻",
            "Why don't skeletons fight each other? They don't have the guts! 💀"
        ]
        return random.choice(jokes)

    def generate_contextual_response(self, message_text: str, context: Dict) -> str:
        """Generate contextual response based on conversation history and context"""
        # Check for repeated topics
        if 'recent_messages' in context:
            recent_topics = self.extract_topics(context['recent_messages'])
            if recent_topics:
                # If user keeps talking about the same topic, provide deeper engagement
                if len(recent_topics) == 1:
                    topic = recent_topics[0]
                    if topic == 'work':
                        return random.choice(self.response_templates['productivity'])
                    elif topic == 'study':
                        return random.choice(self.response_templates['learning'])
                    elif topic == 'creative':
                        return random.choice(self.response_templates['creativity'])
        
        # Check for user preferences
        if 'user_preferences' in context:
            preferences = context['user_preferences']
            if 'favorite_topics' in preferences:
                for topic in preferences['favorite_topics']:
                    if topic.lower() in message_text.lower():
                        return f"I know you love talking about {topic}! Tell me more! 😊"
        
        return None

    def generate_default_response(self, message_text: str, user_id: int) -> str:
        """Generate default response when no specific pattern is matched"""
        # Check message length for appropriate response
        if len(message_text) < 10:
            return random.choice([
                "I see! 👀 Tell me more about that!",
                "Interesting! 🤔 What's on your mind?",
                "Got it! 👍 What else would you like to discuss?",
                "I understand! 💭 How can I help you further?",
                "Noted! 📝 What's next on your agenda?",
                "Cool! 😎 What's your next move?",
                "Alright! ✨ What should we tackle next?",
                "Perfect! 🌟 What's your priority right now?"
            ])
        elif len(message_text) < 50:
            return random.choice([
                "That sounds interesting! 🤔 Tell me more about your thoughts on this.",
                "I'm listening! 👂 What's your perspective on this?",
                "That's a good point! 💡 How do you feel about it?",
                "Interesting perspective! 🤓 What made you think about this?",
                "I see what you mean! 👀 What's your take on this?",
                "That's worth exploring! 🔍 What's your experience with this?",
                "Good insight! 💭 How does this relate to your goals?",
                "That's thoughtful! 🤔 What's your next step with this?"
            ])
        else:
            return random.choice([
                "That's quite detailed! 📝 I appreciate you sharing this with me. What's your main takeaway?",
                "Thank you for sharing! 🤗 That's a lot to process. What's the key point you'd like to focus on?",
                "I'm following along! 👂 This is comprehensive. What's your priority here?",
                "That's thorough! 📊 I can see you've put thought into this. What's your next action?",
                "Great explanation! 💡 I understand your perspective. What would you like to do next?",
                "That's well thought out! 🧠 I see your reasoning. What's your plan moving forward?",
                "Excellent detail! 📋 I appreciate the context. What's your immediate focus?",
                "That's comprehensive! 📚 I understand the full picture. What's your next step?"
            ])

    def update_user_context(self, user_id: int, message_text: str, response: str, context: Dict = None):
        """Update user context and conversation history"""
        if user_id not in self.context_memory:
            self.context_memory[user_id] = {
                'total_interactions': 0,
                'first_interaction': datetime.now().strftime("%Y-%m-%d %H:%M"),
                'recent_messages': [],
                'favorite_topics': [],
                'mood_history': []
            }
        
        memory = self.context_memory[user_id]
        memory['total_interactions'] += 1
        
        # Add message to recent history
        message_data = {
            'text': message_text,
            'response': response,
            'timestamp': datetime.now(),
            'mood': self.analyze_user_mood(message_text),
            'context': context or {}
        }
        
        memory['recent_messages'].append(message_data)
        
        # Keep only last 10 messages
        if len(memory['recent_messages']) > 10:
            memory['recent_messages'] = memory['recent_messages'][-10:]
        
        # Update mood history
        memory['mood_history'].append(message_data['mood'])
        if len(memory['mood_history']) > 20:
            memory['mood_history'] = memory['mood_history'][-20:]

    async def process_message(self, message_text: str, user_id: int, context: Dict = None) -> str:
        """Process user message and generate AI response"""
        try:
            # Generate smart response
            response = self.generate_smart_response(message_text, user_id, context)
            
            # Update user context
            self.update_user_context(user_id, message_text, response, context)
            
            return response
            
        except Exception as e:
            logger.error(f"Error in AI assistant: {e}")
            return random.choice(self.response_templates['error'])

    def get_conversation_summary(self, user_id: int) -> Dict:
        """Get conversation summary for user"""
        if user_id not in self.context_memory:
            return {}
        
        memory = self.context_memory[user_id]
        
        # Analyze recent conversations
        recent_messages = memory.get('recent_messages', [])
        mood_history = memory.get('mood_history', [])
        
        summary = {
            'total_interactions': memory.get('total_interactions', 0),
            'first_interaction': memory.get('first_interaction', 'Unknown'),
            'recent_activity': len(recent_messages),
            'dominant_mood': self.get_dominant_mood(mood_history),
            'conversation_topics': self.extract_topics(recent_messages),
            'interaction_frequency': self.calculate_frequency(recent_messages)
        }
        
        return summary

    def get_dominant_mood(self, mood_history: List[str]) -> str:
        """Get dominant mood from history"""
        if not mood_history:
            return 'neutral'
        
        mood_counts = {}
        for mood in mood_history:
            mood_counts[mood] = mood_counts.get(mood, 0) + 1
        
        return max(mood_counts.items(), key=lambda x: x[1])[0]

    def extract_topics(self, messages: List[Dict]) -> List[str]:
        """Extract conversation topics from messages"""
        topics = []
        topic_keywords = {
            'productivity': ['work', 'task', 'project', 'deadline', 'meeting'],
            'technology': ['computer', 'phone', 'app', 'software', 'tech'],
            'entertainment': ['movie', 'music', 'game', 'fun', 'entertainment'],
            'health': ['exercise', 'health', 'fitness', 'wellness', 'diet'],
            'social': ['friend', 'family', 'social', 'party', 'event']
        }
        
        for message in messages:
            text = message.get('text', '').lower()
            for topic, keywords in topic_keywords.items():
                if any(keyword in text for keyword in keywords):
                    if topic not in topics:
                        topics.append(topic)
        
        return topics[:3]  # Return top 3 topics

    def calculate_frequency(self, messages: List[Dict]) -> str:
        """Calculate interaction frequency"""
        if len(messages) < 2:
            return 'new_user'
        
        # Calculate average time between messages
        timestamps = [msg.get('timestamp') for msg in messages if msg.get('timestamp')]
        if len(timestamps) < 2:
            return 'moderate'
        
        # Calculate average interval
        intervals = []
        for i in range(1, len(timestamps)):
            interval = (timestamps[i] - timestamps[i-1]).total_seconds() / 3600  # hours
            intervals.append(interval)
        
        avg_interval = sum(intervals) / len(intervals)
        
        if avg_interval < 1:  # Less than 1 hour
            return 'frequent'
        elif avg_interval < 24:  # Less than 1 day
            return 'moderate'
        else:
            return 'occasional'
