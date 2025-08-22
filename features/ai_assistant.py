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
                "Hey! ✨ Ready to help with anything you need."
            ],
            'farewell': [
                "See you later! 👋 Take care!",
                "Goodbye! 😊 Have a great day!",
                "Until next time! 🤖 Stay awesome!",
                "Bye! ✨ Don't hesitate to ask if you need help!"
            ],
            'confused': [
                "I'm not quite sure what you mean. 🤔 Could you rephrase that?",
                "Hmm, I didn't understand that. 😅 Can you explain differently?",
                "I'm a bit confused. 🤖 Could you clarify what you need?",
                "Not sure I follow. 🤷‍♂️ Mind explaining in another way?"
            ],
            'thinking': [
                "Let me think about that... 🤔",
                "Processing your request... ⚙️",
                "Analyzing the situation... 🔍",
                "Working on it... 💭"
            ],
            'success': [
                "Perfect! ✅ All done!",
                "Excellent! 🎉 Task completed successfully!",
                "Great! ✨ Everything is working as expected!",
                "Awesome! 🚀 Mission accomplished!"
            ],
            'error': [
                "Oops! 😅 Something went wrong. Let me try again.",
                "Uh-oh! 🤖 There was an issue. Can you try again?",
                "Sorry! 😔 I encountered an error. Let's fix this.",
                "Darn! 😤 Something didn't work. Let me help you troubleshoot."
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
        """Get greeting based on current time"""
        hour = datetime.now().hour
        
        if 5 <= hour < 12:
            return self.context_responses['time_based']['morning']
        elif 12 <= hour < 17:
            return self.context_responses['time_based']['afternoon']
        elif 17 <= hour < 22:
            return self.context_responses['time_based']['evening']
        else:
            return self.context_responses['time_based']['night']

    def analyze_user_mood(self, message_text: str) -> str:
        """Analyze user mood from message text"""
        message_lower = message_text.lower()
        
        happy_words = ['happy', 'great', 'awesome', 'excellent', 'wonderful', 'amazing', 'love', 'like', 'good']
        sad_words = ['sad', 'bad', 'terrible', 'awful', 'hate', 'dislike', 'upset', 'angry', 'frustrated']
        stressed_words = ['stress', 'busy', 'overwhelmed', 'tired', 'exhausted', 'worried', 'anxious']
        
        if any(word in message_lower for word in happy_words):
            return 'happy'
        elif any(word in message_lower for word in sad_words):
            return 'sad'
        elif any(word in message_lower for word in stressed_words):
            return 'stressed'
        else:
            return 'neutral'

    def get_context_response(self, context_type: str, context_value: str) -> str:
        """Get context-aware response"""
        if context_type in self.context_responses and context_value in self.context_responses[context_type]:
            return self.context_responses[context_type][context_value]
        return ""

    def generate_smart_response(self, message_text: str, user_id: int, context: Dict = None) -> str:
        """Generate intelligent response based on message and context"""
        message_lower = message_text.lower()
        
        # Analyze mood
        mood = self.analyze_user_mood(message_text)
        
        # Check for greetings
        if any(word in message_lower for word in ['hello', 'hi', 'hey', 'greetings']):
            if self.automation_rules['time_based_responses']:
                return self.get_time_based_greeting()
            else:
                return random.choice(self.response_templates['greeting'])
        
        # Check for farewells
        if any(word in message_lower for word in ['bye', 'goodbye', 'see you', 'later']):
            return random.choice(self.response_templates['farewell'])
        
        # Check for questions
        if '?' in message_text:
            return self.handle_question(message_text, user_id, context)
        
        # Check for commands
        if message_text.startswith('/'):
            return self.handle_command(message_text, user_id, context)
        
        # Mood-based response
        if mood != 'neutral' and self.automation_rules['mood_tracking']:
            mood_response = self.get_context_response('mood_based', mood)
            if mood_response:
                return mood_response
        
        # Generate contextual response
        if context and self.automation_rules['context_aware']:
            context_response = self.generate_contextual_response(message_text, context)
            if context_response:
                return context_response
        
        # Default response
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
        """Generate response based on context"""
        # Check for time context
        if 'time_of_day' in context:
            time_response = self.get_context_response('time_based', context['time_of_day'])
            if time_response:
                return time_response
        
        # Check for activity context
        if 'activity' in context:
            activity_response = self.get_context_response('activity_based', context['activity'])
            if activity_response:
                return activity_response
        
        return ""

    def generate_default_response(self, message_text: str, user_id: int) -> str:
        """Generate default response when no specific pattern is matched"""
        responses = [
            "That's interesting! Tell me more about that. 🤔",
            "I see what you mean. How can I help you with that? 😊",
            "Thanks for sharing! Is there anything specific you'd like to discuss? 💭",
            "I'm here to help! What would you like to do next? ✨",
            "That sounds great! Let me know if you need any assistance. 🚀",
            "I appreciate you chatting with me! How can I be useful? 🤖",
            "Interesting point! What's on your mind? 💡",
            "I'm listening! What would you like to explore? 🎯"
        ]
        return random.choice(responses)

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
