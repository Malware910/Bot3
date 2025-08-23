#!/usr/bin/env python3
"""
Telegram Userbot - Main Application
A comprehensive Telegram userbot with privacy, productivity, and automation features.
"""

import asyncio
import logging
import os
import sys
import signal
from datetime import datetime
from typing import Optional

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from telethon import TelegramClient, events
from telethon.tl.types import Message, User, Chat, Channel
from telethon.errors import SessionPasswordNeededError

from config import Config
from database.models import create_tables, get_db, User as DBUser, Message as DBMessage, OfflineRecovery
from features.spam_detection import SpamDetector
from features.privacy_security import PrivacyManager
from features.productivity import ProductivityManager
from features.social_management import SocialManager
from features.ai_assistant import AIAssistant
from features.gaming import GamingManager
from features.weather import WeatherManager
from utils.helpers import LogUtils, StringSanitizer, MessageParser

# Configure logging
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class TelegramUserbot:
    def __init__(self):
        self.client = None
        self.db_session = None
        self.spam_detector = None
        self.privacy_manager = None
        self.productivity_manager = None
        self.social_manager = None
        self.ai_assistant = None
        self.gaming_manager = None
        self.weather_manager = None
        self.running = False
        
        # Initialize components
        self._init_database()
        self._init_client()
        self._init_managers()
        self._setup_event_handlers()

    def _init_database(self):
        """Initialize database and create tables"""
        try:
            create_tables()
            self.db_session = next(get_db())
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            sys.exit(1)

    def _init_client(self):
        """Initialize Telegram client"""
        try:
            if not Config.API_ID or not Config.API_HASH:
                logger.error("API_ID and API_HASH must be set in environment variables")
                sys.exit(1)
            
            self.client = TelegramClient(
                Config.SESSION_NAME,
                Config.API_ID,
                Config.API_HASH,
                device_model="Telegram Userbot",
                system_version="Python 3.8+",
                app_version="1.0.0"
            )
            logger.info("Telegram client initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Telegram client: {e}")
            sys.exit(1)

    def _init_managers(self):
        """Initialize feature managers"""
        try:
            self.spam_detector = SpamDetector()
            self.privacy_manager = PrivacyManager(self.client)
            self.productivity_manager = ProductivityManager(self.client, self.db_session)
            self.social_manager = SocialManager(self.client, self.db_session)
            self.ai_assistant = AIAssistant()
            self.gaming_manager = GamingManager()
            self.weather_manager = WeatherManager()
            logger.info("Feature managers initialized")
        except Exception as e:
            logger.error(f"Failed to initialize managers: {e}")

    def _setup_event_handlers(self):
        """Setup event handlers for the client"""
        
        @self.client.on(events.NewMessage)
        async def handle_new_message(event):
            """Handle new messages"""
            try:
                await self._process_message(event.message)
            except Exception as e:
                logger.error(f"Error handling new message: {e}")

        @self.client.on(events.MessageEdited)
        async def handle_message_edited(event):
            """Handle edited messages"""
            try:
                await self._process_message(event.message, is_edited=True)
            except Exception as e:
                logger.error(f"Error handling edited message: {e}")

        @self.client.on(events.UserUpdate)
        async def handle_user_update(event):
            """Handle user updates (status changes, etc.)"""
            try:
                await self._process_user_update(event)
            except Exception as e:
                logger.error(f"Error handling user update: {e}")

        @self.client.on(events.ChatAction)
        async def handle_chat_action(event):
            """Handle chat actions (user joined, left, etc.)"""
            try:
                await self._process_chat_action(event)
            except Exception as e:
                logger.error(f"Error handling chat action: {e}")

        logger.info("Event handlers configured")

    async def _process_message(self, message: Message, is_edited: bool = False, is_offline_recovery: bool = False):
        """Process incoming messages"""
        try:
            # Skip messages from self
            if message.from_id == (await self.client.get_me()).id:
                return
            
            # Get message info
            chat_id = message.chat_id
            user_id = message.sender_id
            message_text = message.text or ""
            message_id = message.id
            
            # Log message
            logger.debug(f"Processing message from {user_id} in {chat_id}: {message_text[:50]}...")
            
            # Check if user is blacklisted
            if self.spam_detector.is_user_blacklisted(self.db_session, user_id):
                logger.info(f"Skipping message from blacklisted user {user_id}")
                return
            
            # Check if user is whitelisted
            if self.spam_detector.is_user_whitelisted(self.db_session, user_id):
                logger.debug(f"User {user_id} is whitelisted, skipping spam check")
            else:
                # Analyze for spam
                spam_analysis = self.spam_detector.analyze_message(message_text, user_id, chat_id)
                
                # Debug logging
                logger.info(f"Spam analysis for message '{message_text}': {spam_analysis}")
                
                if spam_analysis['is_spam']:
                    logger.warning(f"SPAM DETECTED! Score: {spam_analysis['spam_score']}, Keywords: {spam_analysis['keywords_found']}")
                    await self._handle_spam_message(message, spam_analysis)
                    return
            
            # Handle AFK responses
            if self.social_manager.afk_enabled:
                await self.social_manager.handle_afk_response(message)
            
            # Process auto-forwarding
            await self.productivity_manager.process_auto_forward(message)
            
            # Track user activity
            await self.social_manager.track_user_activity(user_id, 'message', chat_id, message_id)
            
            # Save message to database
            await self._save_message_to_db(message)
            
            # Handle commands (both / and . prefixes)
            if message_text.startswith('/') or message_text.startswith('.'):
                await self._handle_command(message)
            else:
                # Handle auto-responses for non-command messages
                await self._handle_auto_response(message)
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")

    async def _handle_spam_message(self, message: Message, spam_analysis: dict):
        """Handle spam messages"""
        try:
            user_id = message.sender_id
            chat_id = message.chat_id
            message_text = message.text or ""
            
            logger.warning(f"Spam detected from user {user_id}: {spam_analysis}")
            
            # Update user spam score
            self.spam_detector.update_user_spam_score(self.db_session, user_id, spam_analysis['spam_score'])
            
            # Log spam report
            self.spam_detector.log_spam_report(
                self.db_session, user_id, message_text,
                spam_analysis['spam_score'], spam_analysis['keywords_found'],
                spam_analysis['action_taken']
            )
            
            # Take action based on spam score
            if spam_analysis['action_taken'] == 'block':
                await self.privacy_manager.auto_restrict_user(user_id, chat_id, "Spam detected")
                await self.client.send_message(chat_id, "User blocked for spam.")
            
            elif spam_analysis['action_taken'] == 'warn':
                # Track violation and check for continuous spammer
                should_auto_block = self.spam_detector.track_spam_violation(user_id)
                violation_count = self.spam_detector.get_violation_count(user_id)
                
                if should_auto_block:
                    # Auto-block continuous spammer
                    logger.warning(f"Auto-blocking continuous spammer {user_id} after {violation_count} violations")
                    await self.privacy_manager.auto_restrict_user(user_id, chat_id, "Continuous spammer - Auto-blocked")
                    
                    # Send dramatic auto-block message
                    block_message = f"🚫 **AUTO-BLOCK ACTIVATED**\n\n`USER {user_id} BLOCKED`\n`VIOLATIONS: {violation_count}`\n`REASON: CONTINUOUS SPAMMING`\n`STATUS: PERMANENT BAN`"
                    await self.client.send_message(chat_id, block_message, parse_mode='markdown')
                else:
                    # Execute comprehensive scare sequence with violation count and username
                    username = message.sender.username if message.sender.username else None
                    await self.spam_detector.execute_scare_sequence(self.client, chat_id, user_id, message_text, username)
                    
                    # Send violation warning
                    warning_message = f"⚠️ **VIOLATION #{violation_count}**\n\n`WARNING: {3 - violation_count} MORE VIOLATIONS = AUTO-BLOCK`\n`TIME WINDOW: 5 MINUTES`"
                    await self.client.send_message(chat_id, warning_message, parse_mode='markdown')
            
            # Log system event
            LogUtils.log_system_event(
                self.db_session, 'WARNING',
                f'Spam detected from user {user_id}: {spam_analysis["action_taken"]}',
                'spam_detection'
            )
            
        except Exception as e:
            logger.error(f"Error handling spam message: {e}")

    async def _handle_command(self, message: Message):
        """Handle bot commands"""
        try:
            command = message.text.split()[0].lower()
            args = message.text.split()[1:] if len(message.text.split()) > 1 else []
            chat_id = message.chat_id
            user_id = message.sender_id
            
            logger.info(f"Command received: {command} with args: {args}")
            
            if command == '/remind':
                if len(args) >= 2:
                    duration = args[0]
                    reminder_text = ' '.join(args[1:])
                    await self.productivity_manager.create_reminder(chat_id, user_id, duration, reminder_text)
                else:
                    await self.client.send_message(chat_id, "Usage: /remind <duration> <message>\nExample: /remind 10m Call boss")
            
            elif command == '/note':
                if args:
                    note_content = ' '.join(args)
                    await self.productivity_manager.create_quick_note(chat_id, note_content)
                else:
                    await self.client.send_message(chat_id, "Usage: /note <content>")
            
            elif command == '/todo':
                if len(args) >= 1:
                    title = args[0]
                    description = ' '.join(args[1:]) if len(args) > 1 else None
                    await self.productivity_manager.create_todo(chat_id, title, description)
                else:
                    await self.client.send_message(chat_id, "Usage: /todo <title> [description]")
            
            elif command == '/todos':
                todos_list = await self.productivity_manager.list_todos(chat_id)
                await self.client.send_message(chat_id, todos_list)
            
            elif command == '/afk':
                if args:
                    afk_message = ' '.join(args)
                    await self.social_manager.enable_afk_mode(afk_message)
                    await self.client.send_message(chat_id, f"AFK mode enabled: {afk_message}")
                else:
                    await self.social_manager.disable_afk_mode()
                    await self.client.send_message(chat_id, "AFK mode disabled")
            
            elif command == '/ghost':
                if self.privacy_manager.ghost_mode:
                    await self.privacy_manager.disable_ghost_mode()
                    await self.client.send_message(chat_id, "Ghost mode disabled")
                else:
                    await self.privacy_manager.enable_ghost_mode()
                    await self.client.send_message(chat_id, "Ghost mode enabled")
            
            elif command == '/export':
                if len(args) >= 2:
                    target_chat_id = int(args[0])
                    format_type = args[1]
                    limit = int(args[2]) if len(args) > 2 else 1000
                    result = await self.social_manager.export_chat(target_chat_id, format_type, limit)
                    await self.client.send_message(chat_id, f"Export result: {result}")
                else:
                    await self.client.send_message(chat_id, "Usage: /export <chat_id> <format> [limit]")
            
            elif command == '/stats':
                stats = self.productivity_manager.get_productivity_stats()
                stats_text = f"📊 **Productivity Stats**\n\n"
                stats_text += f"📝 Notes: {stats.get('notes', 0)}\n"
                stats_text += f"⏰ Reminders: {stats.get('reminders', {}).get('pending', 0)} pending\n"
                stats_text += f"📋 Todos: {stats.get('todos', {}).get('pending', 0)} pending\n"
                stats_text += f"🔄 Auto-forwards: {stats.get('auto_forwards', 0)}"
                await self.client.send_message(chat_id, stats_text, parse_mode='markdown')
            
            elif command == '/help':
                help_text = """
🤖 **Telegram Userbot Commands**

**Productivity:**
• `/remind <duration> <message>` - Set a reminder
• `/note <content>` - Create a quick note
• `/todo <title> [description]` - Create a todo
• `/todos` - List your todos
• `/stats` - Show productivity stats

**Privacy & Security:**
• `/afk [message]` - Toggle AFK mode
• `/ghost` - Toggle ghost mode
• `/export <chat_id> <format> [limit]` - Export chat

**Spam Management:**
• `/whitelist <user_id>` - Add user to whitelist
• `/blacklist <user_id>` - Add user to blacklist
• `/spam` - View spam reports

**AI Assistant:**
• `/ai_help` - Show AI assistant help
• `/ai_personality` - Show AI personality info
• `/ai_suggestions` - Get smart suggestions
• `/ai_mood` - Check your mood analysis
• `/ai_stats` - View AI interaction stats

**Gaming:**
• `/games` - Show available games
• `/rps <choice>` - Play Rock Paper Scissors
• `/dice [sides]` - Roll virtual dice
• `/guess [number]` - Number guessing game
• `/word [word]` - Word association game
• `/trivia [answer]` - Trivia quiz
• `/hangman [guess]` - Hangman word game
• `/game_stats` - Show gaming statistics
• `/end_game` - End current game

 **Weather:**
 • `/weather [location]` - Get current weather
 • `/weather_forecast <location> <days>` - Get weather forecast
 • `/weather_set <location>` - Set default location
 • `/weather_alerts [location]` - Get weather alerts
 • `/weather_tips [location]` - Get weather with tips
 • `/weather_cities` - Show supported cities
 • `/weather_compare <loc1> <loc2>` - Compare weather
 
 **Sri Lankan Weather:**
 • `/weather_srilanka [city/village]` - Get Sri Lankan weather info
 • `/weather_srilanka_cities` - List Western Province cities & villages
 • `/weather_monsoon` - Get monsoon season information
 • `/weather_festival [festival]` - Get festival weather guide
 • `/weather_agriculture` - Get agricultural season info
 • `/weather_tips_sl [type]` - Get Sri Lankan weather tips

**Utility:**
• `/clean <number>` - Delete last N messages
• `/who` - Check who viewed your profile
• `/ping` - Test bot response time
• `/scare <user_id>` - Execute scare tactics (admin only)
• `/check_missed` - Check for missed messages while offline
• `/recovery_history` - Show offline recovery history

 **Examples:**
 • `/remind 10m Call boss`
 • `/note Meeting notes from today`
 • `/todo Buy groceries`
 • `/rps rock`
 • `/weather london`
 • `/weather_srilanka colombo`
 • `/weather_srilanka moratuwa`
 • `/weather_monsoon`
 • `/weather_festival vesak`
 • `/guess 50`
 • `/ai_suggestions`
                """
                await self.client.send_message(chat_id, help_text, parse_mode='markdown')
            
            elif command == '/whitelist':
                if args:
                    try:
                        user_id = int(args[0])
                        reason = ' '.join(args[1:]) if len(args) > 1 else "Added via command"
                        self.spam_detector.add_user_to_whitelist(self.db_session, user_id, reason)
                        await self.client.send_message(chat_id, f"✅ User {user_id} added to whitelist")
                    except ValueError:
                        await self.client.send_message(chat_id, "❌ Invalid user ID. Use a number.")
                else:
                    await self.client.send_message(chat_id, "Usage: /whitelist <user_id> [reason]")
            
            elif command == '/blacklist':
                if args:
                    try:
                        user_id = int(args[0])
                        reason = ' '.join(args[1:]) if len(args) > 1 else "Added via command"
                        self.spam_detector.add_user_to_blacklist(self.db_session, user_id, reason)
                        await self.client.send_message(chat_id, f"🚫 User {user_id} added to blacklist")
                    except ValueError:
                        await self.client.send_message(chat_id, "❌ Invalid user ID. Use a number.")
                else:
                    await self.client.send_message(chat_id, "Usage: /blacklist <user_id> [reason]")
            
            elif command == '/spam':
                reports = self.spam_detector.get_recent_spam_reports(self.db_session, limit=10)
                if reports:
                    spam_text = "🚨 **Recent Spam Reports**\n\n"
                    for report in reports:
                        spam_text += f"👤 User: {report['user_id']}\n"
                        spam_text += f"📝 Score: {report['spam_score']}\n"
                        spam_text += f"⏰ Time: {report['created_at']}\n"
                        spam_text += f"🔧 Action: {report['action_taken']}\n\n"
                else:
                    spam_text = "✅ No recent spam reports"
                await self.client.send_message(chat_id, spam_text, parse_mode='markdown')
            
            elif command == '/clean':
                if args:
                    try:
                        count = int(args[0])
                        if count > 0 and count <= 100:
                            await self.social_manager.bulk_delete_messages(chat_id, count)
                            await self.client.send_message(chat_id, f"🧹 Deleted last {count} messages")
                        else:
                            await self.client.send_message(chat_id, "❌ Please specify a number between 1-100")
                    except ValueError:
                        await self.client.send_message(chat_id, "❌ Invalid number")
                else:
                    await self.client.send_message(chat_id, "Usage: /clean <number>")
            
            elif command == '/who':
                viewers = await self.social_manager.get_profile_viewers()
                if viewers:
                    who_text = "👀 **Recent Profile Viewers**\n\n"
                    for viewer in viewers[:10]:
                        who_text += f"• {viewer['name']} (@{viewer['username']})\n"
                        who_text += f"  📅 {viewer['viewed_at']}\n\n"
                else:
                    who_text = "👤 No recent profile viewers"
                await self.client.send_message(chat_id, who_text, parse_mode='markdown')
            
            elif command == '/ping':
                import time
                start_time = time.time()
                await self.client.send_message(chat_id, "🏓 Pong!")
                end_time = time.time()
                response_time = round((end_time - start_time) * 1000, 2)
                await self.client.send_message(chat_id, f"⚡ Response time: {response_time}ms")
            
            elif command == '/scare':
                # Manual scare tactic trigger (for testing)
                if args:
                    target_user_id = int(args[0])
                    await self.spam_detector.execute_scare_sequence(self.client, chat_id, target_user_id, "Manual scare trigger", None)
                    await self.client.send_message(chat_id, f"🎭 Scare sequence executed on user {target_user_id}")
                else:
                    await self.client.send_message(chat_id, "Usage: /scare <user_id>")
            
            elif command == '/check_missed':
                # Manually check for missed messages
                await self.client.send_message(chat_id, "🔍 Checking for missed messages...")
                await self._check_missed_messages()
                await self.client.send_message(chat_id, "✅ Missed messages check completed")
            
            elif command == '/recovery_history':
                # Show offline recovery history
                recoveries = self.db_session.query(OfflineRecovery).order_by(
                    OfflineRecovery.start_time.desc()
                ).limit(10).all()
                
                if recoveries:
                    history_text = "📱 **Offline Recovery History**\n\n"
                    for recovery in recoveries:
                        status_emoji = "✅" if recovery.status == 'completed' else "❌" if recovery.status == 'failed' else "⏳"
                        duration = (recovery.end_time - recovery.start_time).total_seconds() if recovery.end_time else 0
                        history_text += f"{status_emoji} **Session:** {recovery.recovery_session_id[:8]}...\n"
                        history_text += f"📊 Messages: {recovery.messages_processed} | Dialogs: {recovery.dialogs_checked}\n"
                        history_text += f"⏱️ Duration: {duration:.1f}s | Status: {recovery.status}\n"
                        history_text += f"🕐 {recovery.start_time.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                else:
                    history_text = "📱 No offline recovery sessions found"
                
                await self.client.send_message(chat_id, history_text, parse_mode='markdown')
            
            # AI Assistant Commands
            elif command == '/ai_help':
                response = self.ai_assistant.get_help_response()
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/ai_personality':
                response = self.ai_assistant.get_personality_info()
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/ai_suggestions':
                response = self.ai_assistant.get_smart_suggestions(user_id)
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/ai_mood':
                response = self.ai_assistant.get_mood_analysis(user_id)
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/ai_stats':
                response = self.ai_assistant.get_ai_stats(user_id)
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            # Gaming Commands
            elif command == '/games':
                games = self.gaming_manager.get_available_games()
                games_text = "🎮 **Available Games**\n\n"
                for game_id, game_info in games.items():
                    games_text += f"🎯 **{game_info['name']}**\n"
                    games_text += f"📝 {game_info['description']}\n"
                    games_text += f"🎮 Commands: {', '.join(game_info['commands'])}\n\n"
                await self.client.send_message(chat_id, games_text, parse_mode='markdown')
            
            elif command == '/rps':
                if args:
                    response = await self.gaming_manager.play_rps(user_id, args[0])
                else:
                    response = "🎮 **Rock Paper Scissors**\n\nUse: /rps <rock|paper|scissors>"
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/dice':
                sides = int(args[0]) if args else 6
                response = await self.gaming_manager.roll_dice(user_id, sides)
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/guess':
                if args:
                    response = await self.gaming_manager.play_number_guess(user_id, args[0])
                else:
                    response = await self.gaming_manager.start_game('number_guess', user_id, chat_id)
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/word':
                word = ' '.join(args) if args else None
                response = await self.gaming_manager.play_word_association(user_id, word)
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/trivia':
                answer = ' '.join(args) if args else None
                response = await self.gaming_manager.play_trivia(user_id, answer)
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/hangman':
                if args:
                    response = await self.gaming_manager.play_hangman(user_id, args[0])
                else:
                    response = await self.gaming_manager.start_game('hangman', user_id, chat_id)
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/game_stats':
                stats = self.gaming_manager.get_user_stats(user_id)
                stats_text = f"🎮 **Gaming Statistics**\n\n"
                stats_text += f"🎯 Total Games: {stats['total_games']}\n"
                stats_text += f"🏆 Wins: {stats['wins']}\n"
                stats_text += f"💔 Losses: {stats['losses']}\n"
                stats_text += f"📊 Win Rate: {stats['win_rate']}%\n\n"
                
                if stats['games']:
                    stats_text += "🎮 **Game Breakdown:**\n"
                    for game, game_stats in stats['games'].items():
                        stats_text += f"• {game.title()}: {game_stats['won']}/{game_stats['played']} ({game_stats['won']/game_stats['played']*100:.1f}%)\n"
                
                await self.client.send_message(chat_id, stats_text, parse_mode='markdown')
            
            elif command == '/end_game':
                response = self.gaming_manager.end_game(user_id)
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            # Weather Commands
            elif command == '/weather':
                if args:
                    location = ' '.join(args)
                    response = await self.weather_manager.get_current_weather(location, user_id)
                else:
                    response = await self.weather_manager.get_user_weather(user_id)
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/weather_forecast':
                if len(args) >= 2:
                    location = args[0]
                    days = int(args[1])
                    response = await self.weather_manager.get_weather_forecast(location, days)
                else:
                    response = "🌤️ **Weather Forecast**\n\nUse: /weather_forecast <location> <days>"
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/weather_set':
                if args:
                    location = ' '.join(args)
                    response = await self.weather_manager.set_user_location(user_id, location)
                else:
                    response = "🌍 **Set Weather Location**\n\nUse: /weather_set <location>"
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/weather_alerts':
                if args:
                    location = ' '.join(args)
                    response = await self.weather_manager.get_weather_alerts(location)
                else:
                    response = "⚠️ **Weather Alerts**\n\nUse: /weather_alerts <location>"
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/weather_tips':
                if args:
                    location = ' '.join(args)
                    response = await self.weather_manager.get_weather_with_tips(location)
                else:
                    response = "💡 **Weather Tips**\n\nUse: /weather_tips <location>"
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/weather_cities':
                response = self.weather_manager.get_supported_cities()
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/weather_compare':
                if len(args) >= 2:
                    location1 = args[0]
                    location2 = args[1]
                    response = await self.weather_manager.get_weather_comparison(location1, location2)
                else:
                    response = "🌍 **Weather Comparison**\n\nUse: /weather_compare <location1> <location2>"
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            # Sri Lankan Weather Commands
            elif command == '/weather_srilanka':
                if args:
                    location = ' '.join(args)
                    response = self.weather_manager.get_sri_lanka_weather(location)
                else:
                    response = self.weather_manager.get_sri_lanka_weather('colombo')
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/weather_srilanka_cities':
                response = self.weather_manager.get_sri_lanka_cities_list()
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/weather_monsoon':
                response = self.weather_manager.get_sri_lanka_monsoon_info()
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/weather_festival':
                if args:
                    festival = ' '.join(args)
                    response = self.weather_manager.get_sri_lanka_festival_weather(festival)
                else:
                    response = self.weather_manager.get_sri_lanka_festival_weather()
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/weather_agriculture':
                response = self.weather_manager.get_sri_lanka_agricultural_weather()
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            elif command == '/weather_tips_sl':
                if args:
                    weather_type = ' '.join(args)
                    response = self.weather_manager.get_sri_lanka_weather_tips(weather_type)
                else:
                    response = self.weather_manager.get_sri_lanka_weather_tips()
                await self.client.send_message(chat_id, response, parse_mode='markdown')
            
            else:
                await self.client.send_message(chat_id, "Unknown command. Use /help for available commands.")
                
        except Exception as e:
            logger.error(f"Error handling command: {e}")
            await self.client.send_message(message.chat_id, "Error processing command.")

    async def _handle_auto_response(self, message: Message):
        """Handle automatic responses to common messages"""
        try:
            # Import AUTO_RESPONSES from config module
            from config import AUTO_RESPONSES
            
            message_text = message.text
            chat_id = message.chat_id
            user_id = message.sender_id
            
            # Check if message is from the bot itself - skip auto-responses
            if message.from_id == (await self.client.get_me()).id:
                logger.debug("Skipping auto-response for message from bot itself")
                return
            
            # First, try AI assistant for intelligent responses
            if self.ai_assistant:
                try:
                    # Create context for AI assistant
                    context = {
                        'time_of_day': self._get_time_of_day(),
                        'user_id': user_id,
                        'chat_id': chat_id
                    }
                    
                    # Get AI response
                    ai_response = await self.ai_assistant.process_message(message_text, user_id, context)
                    
                    # Only use AI response if it's not a default response
                    if ai_response and not any(default in ai_response.lower() for default in ['that\'s interesting', 'i see what you mean', 'thanks for sharing']):
                        await self.client.send_message(chat_id, ai_response)
                        return
                except Exception as e:
                    logger.error(f"Error in AI assistant: {e}")
            
            # Fallback to keyword-based auto-responses
            if AUTO_RESPONSES['enabled']:
                message_lower = message_text.lower()
                
                # Check for keyword matches
                for category, keywords in AUTO_RESPONSES['keywords'].items():
                    if any(keyword in message_lower for keyword in keywords):
                        responses = AUTO_RESPONSES['responses'].get(category, [])
                        if responses:
                            import random
                            response = random.choice(responses)
                            await self.client.send_message(chat_id, response)
                            break
                        
        except Exception as e:
            logger.error(f"Error handling auto-response: {e}")

    def _get_time_of_day(self) -> str:
        """Get current time of day for context"""
        hour = datetime.now().hour
        
        if 5 <= hour < 12:
            return 'morning'
        elif 12 <= hour < 17:
            return 'afternoon'
        elif 17 <= hour < 22:
            return 'evening'
        else:
            return 'night'

    async def _process_user_update(self, event):
        """Process user updates"""
        try:
            # Track user activity
            if hasattr(event, 'user_id'):
                await self.social_manager.track_user_activity(event.user_id, 'status_change')
        except Exception as e:
            logger.error(f"Error processing user update: {e}")

    async def _process_chat_action(self, event):
        """Process chat actions"""
        try:
            # Track user activity
            if hasattr(event, 'user_id') and event.user_id:
                action_type = 'joined' if event.user_joined else 'left' if event.user_left else 'action'
                await self.social_manager.track_user_activity(event.user_id, action_type, event.chat_id)
        except Exception as e:
            logger.error(f"Error processing chat action: {e}")

    async def _save_message_to_db(self, message: Message):
        """Save message to database"""
        try:
            # Get or create user
            user = self.db_session.query(DBUser).filter(DBUser.telegram_id == message.sender_id).first()
            if not user:
                user = DBUser(telegram_id=message.sender_id)
                self.db_session.add(user)
                self.db_session.commit()
            
            # Save message
            db_message = DBMessage(
                telegram_message_id=message.id,
                chat_id=message.chat_id,
                user_id=user.id,
                text=message.text,
                message_type='text' if not message.media else 'media'
            )
            
            self.db_session.add(db_message)
            self.db_session.commit()
            
        except Exception as e:
            logger.error(f"Error saving message to database: {e}")

    async def _check_missed_messages(self):
        """Check for missed messages while offline"""
        try:
            if not Config.CHECK_MISSED_MESSAGES:
                logger.info("Offline message checking is disabled")
                return
                
            logger.info("Checking for missed messages...")
            
            # Create recovery session
            import uuid
            session_id = str(uuid.uuid4())
            recovery_session = OfflineRecovery(
                recovery_session_id=session_id,
                start_time=datetime.now()
            )
            self.db_session.add(recovery_session)
            self.db_session.commit()
            
            # Get the last known message ID from database
            last_message = self.db_session.query(DBMessage).order_by(
                DBMessage.telegram_message_id.desc()
            ).first()
            
            last_known_id = last_message.telegram_message_id if last_message else 0
            
            # Get recent messages from all dialogs
            dialogs = await self.client.get_dialogs(limit=50)
            missed_messages_count = 0
            dialogs_checked = 0
            
            for dialog in dialogs:
                try:
                    # Get messages newer than the last known message
                    messages = await self.client.get_messages(
                        dialog.entity,
                        limit=Config.MISSED_MESSAGES_LIMIT,
                        min_id=last_known_id
                    )
                    
                    # Process missed messages in reverse order (oldest first)
                    for message in reversed(messages):
                        if message.id > last_known_id and message.sender_id != (await self.client.get_me()).id:
                            await self._process_message(message, is_offline_recovery=True)
                            missed_messages_count += 1
                            
                            # Add small delay to avoid rate limiting
                            await asyncio.sleep(Config.OFFLINE_RECOVERY_DELAY)
                            
                except Exception as e:
                    logger.error(f"Error checking missed messages in dialog {dialog.name}: {e}")
                    continue
                finally:
                    dialogs_checked += 1
            
            # Update recovery session
            recovery_session.messages_processed = missed_messages_count
            recovery_session.dialogs_checked = dialogs_checked
            recovery_session.end_time = datetime.now()
            recovery_session.status = 'completed'
            recovery_session.last_message_id = last_known_id
            self.db_session.commit()
            
            if missed_messages_count > 0:
                logger.info(f"Processed {missed_messages_count} missed messages while offline")
                
                # Send notification about missed messages
                me = await self.client.get_me()
                notification = f"📱 **Offline Recovery Complete**\n\n"
                notification += f"✅ Processed {missed_messages_count} missed messages\n"
                notification += f"📊 Checked {dialogs_checked} dialogs\n"
                notification += f"🕐 Recovery completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                notification += f"🤖 Userbot is now fully operational"
                
                # Send to saved messages (self)
                await self.client.send_message('me', notification, parse_mode='markdown')
                
                # Log system event
                LogUtils.log_system_event(
                    self.db_session, 'INFO',
                    f'Offline recovery completed - {missed_messages_count} messages processed from {dialogs_checked} dialogs',
                    'offline_recovery'
                )
            else:
                logger.info("No missed messages found")
                
        except Exception as e:
            logger.error(f"Error checking missed messages: {e}")
            
            # Update recovery session with error
            if 'recovery_session' in locals():
                recovery_session.end_time = datetime.now()
                recovery_session.status = 'failed'
                recovery_session.error_message = str(e)
                self.db_session.commit()

    async def _process_offline_message(self, message: Message):
        """Process a message that was received while offline"""
        try:
            # Get message info
            chat_id = message.chat_id
            user_id = message.sender_id
            message_text = message.text or ""
            message_id = message.id
            
            # Log offline message
            logger.info(f"Processing offline message from {user_id} in {chat_id}: {message_text[:50]}...")
            
            # Check if user is blacklisted
            if self.spam_detector.is_user_blacklisted(self.db_session, user_id):
                logger.info(f"Skipping offline message from blacklisted user {user_id}")
                return
            
            # Check if user is whitelisted
            if self.spam_detector.is_user_whitelisted(self.db_session, user_id):
                logger.debug(f"User {user_id} is whitelisted, skipping spam check")
            else:
                # Analyze for spam
                spam_analysis = self.spam_detector.analyze_message(message_text, user_id, chat_id)
                
                if spam_analysis['is_spam']:
                    await self._handle_spam_message(message, spam_analysis)
                    return
            
            # Handle AFK responses for offline messages
            if self.social_manager.afk_enabled:
                await self.social_manager.handle_afk_response(message)
            
            # Process auto-forwarding
            await self.productivity_manager.process_auto_forward(message)
            
            # Track user activity
            await self.social_manager.track_user_activity(user_id, 'offline_message', chat_id, message_id)
            
            # Save message to database
            await self._save_message_to_db(message)
            
            # Handle commands (both / and . prefixes)
            if message_text.startswith('/') or message_text.startswith('.'):
                await self._handle_command(message)
            else:
                # Handle auto-responses for non-command messages
                await self._handle_auto_response(message)
                
        except Exception as e:
            logger.error(f"Error processing offline message: {e}")

    async def start(self):
        """Start the userbot"""
        try:
            logger.info("Starting Telegram Userbot...")
            
            # Start the client
            await self.client.start()
            
            # Check if we need to sign in
            if not await self.client.is_user_authorized():
                logger.info("First time setup - phone number required")
                phone = input("Enter your phone number: ")
                await self.client.send_code_request(phone)
                
                code = input("Enter the code you received: ")
                try:
                    await self.client.sign_in(phone, code)
                except SessionPasswordNeededError:
                    password = input("Enter your 2FA password: ")
                    await self.client.sign_in(password=password)
            
            # Get user info
            me = await self.client.get_me()
            logger.info(f"Logged in as: {me.first_name} (@{me.username})")
            
            # Check for missed messages while offline
            await self._check_missed_messages()
            
            # Log system event
            LogUtils.log_system_event(
                self.db_session, 'INFO',
                f'Userbot started - Logged in as {me.first_name}',
                'main'
            )
            
            self.running = True
            logger.info("Userbot started successfully!")
            
            # Keep the client running
            await self.client.run_until_disconnected()
            
        except Exception as e:
            logger.error(f"Error starting userbot: {e}")
            raise

    async def stop(self):
        """Stop the userbot"""
        try:
            logger.info("Stopping Telegram Userbot...")
            
            self.running = False
            
            # Stop managers
            if self.privacy_manager:
                self.privacy_manager.stop()
            if self.productivity_manager:
                self.productivity_manager.stop()
            if self.social_manager:
                self.social_manager.stop()
            
            # Disconnect client
            if self.client:
                await self.client.disconnect()
            
            # Close database session
            if self.db_session:
                self.db_session.close()
            
            logger.info("Userbot stopped successfully!")
            
        except Exception as e:
            logger.error(f"Error stopping userbot: {e}")

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    logger.info(f"Received signal {signum}, shutting down...")
    asyncio.create_task(userbot.stop())

async def main():
    """Main function"""
    global userbot
    
    # Create userbot instance
    userbot = TelegramUserbot()
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Start the userbot
        await userbot.start()
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        # Stop the userbot
        await userbot.stop()

if __name__ == "__main__":
    # Run the main function
    asyncio.run(main())
