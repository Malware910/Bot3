import asyncio
import logging
import os
import json
import schedule
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import re

from config import Config
from utils.helpers import StringSanitizer, FileUtils, TimeUtils
from database.models import UserActivity, SystemLog

logger = logging.getLogger(__name__)

class SocialManager:
    def __init__(self, client, db_session):
        self.client = client
        self.db_session = db_session
        self.afk_enabled = Config.AFK_ENABLED
        self.afk_message = Config.AFK_MESSAGE
        self.profile_auto_change = Config.PROFILE_AUTO_CHANGE
        self.profile_schedules = Config.PROFILE_SCHEDULES
        
        # AFK tracking
        self.afk_start_time = None
        self.afk_responses_sent = {}
        
        # Profile change tracking
        self.profile_thread = None
        self.profile_thread_running = False
        
        # Start profile auto-change thread
        if self.profile_auto_change:
            self._start_profile_thread()

    def _start_profile_thread(self):
        """Start background thread for profile auto-changing"""
        if self.profile_thread_running:
            return
        
        self.profile_thread_running = True
        self.profile_thread = threading.Thread(target=self._profile_worker, daemon=True)
        self.profile_thread.start()
        logger.info("Profile auto-change thread started")

    def _profile_worker(self):
        """Background worker for profile auto-changing"""
        while self.profile_thread_running:
            try:
                current_time = datetime.now()
                
                # Check each schedule
                for schedule_name, schedule_config in self.profile_schedules.items():
                    time_range = schedule_config['time']
                    bio = schedule_config['bio']
                    
                    if self._is_time_in_schedule(current_time, time_range):
                        asyncio.run(self._change_profile_bio(bio, schedule_name))
                
                time.sleep(300)  # Check every 5 minutes
                
            except Exception as e:
                logger.error(f"Error in profile worker: {e}")
                time.sleep(600)

    def _is_time_in_schedule(self, current_time: datetime, time_range: str) -> bool:
        """Check if current time is within schedule range"""
        try:
            start_time, end_time = time_range.split('-')
            return TimeUtils.is_time_in_range(
                current_time.strftime("%H:%M"),
                start_time.strip(),
                end_time.strip()
            )
        except Exception as e:
            logger.error(f"Failed to parse time range {time_range}: {e}")
            return False

    async def _change_profile_bio(self, bio: str, schedule_name: str):
        """Change profile bio"""
        try:
            # Check if bio is already set
            me = await self.client.get_me()
            if me.about == bio:
                return
            
            # Update bio
            await self.client(functions.account.UpdateProfileRequest(about=bio))
            logger.info(f"Profile bio changed to '{bio}' (schedule: {schedule_name})")
            
        except Exception as e:
            logger.error(f"Failed to change profile bio: {e}")

    async def enable_afk_mode(self, custom_message: str = None):
        """Enable AFK mode"""
        try:
            self.afk_enabled = True
            self.afk_start_time = datetime.now()
            self.afk_responses_sent = {}
            
            if custom_message:
                self.afk_message = custom_message
            
            # Update status
            await self.client(functions.account.UpdateStatusRequest(offline=True))
            
            logger.info(f"AFK mode enabled with message: {self.afk_message}")
            
        except Exception as e:
            logger.error(f"Failed to enable AFK mode: {e}")

    async def disable_afk_mode(self):
        """Disable AFK mode"""
        try:
            self.afk_enabled = False
            self.afk_start_time = None
            self.afk_responses_sent = {}
            
            # Update status
            await self.client(functions.account.UpdateStatusRequest(online=True))
            
            logger.info("AFK mode disabled")
            
        except Exception as e:
            logger.error(f"Failed to disable AFK mode: {e}")

    async def handle_afk_response(self, message) -> bool:
        """Handle AFK response to incoming messages"""
        if not self.afk_enabled:
            return False
        
        try:
            sender_id = message.sender_id
            chat_id = message.chat_id
            
            # Check if message is from the bot itself - skip AFK response
            if message.from_id == (await self.client.get_me()).id:
                logger.debug("Skipping AFK response for message from bot itself")
                return False
            
            # Check if we've already responded to this user recently
            current_time = datetime.now()
            if sender_id in self.afk_responses_sent:
                last_response = self.afk_responses_sent[sender_id]
                if (current_time - last_response).total_seconds() < 3600:  # 1 hour cooldown
                    return False
            
            # Send AFK response
            afk_duration = ""
            if self.afk_start_time:
                duration = current_time - self.afk_start_time
                afk_duration = f"\n\nI've been away for {TimeUtils.format_duration(duration)}"
            
            response = f"{self.afk_message}{afk_duration}"
            
            await self.client.send_message(chat_id, response)
            
            # Track response
            self.afk_responses_sent[sender_id] = current_time
            
            logger.info(f"Sent AFK response to user {sender_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send AFK response: {e}")
            return False

    async def bulk_delete_messages(self, chat_id: int, limit: int = 100, 
                                 older_than_days: int = None) -> Dict:
        """Bulk delete your own messages"""
        try:
            if self.client.require_unlock('delete_messages'):
                return {'success': False, 'error': 'Session locked'}
            
            deleted_count = 0
            failed_count = 0
            
            # Get messages
            messages = []
            async for message in self.client.iter_messages(chat_id, limit=limit):
                if message.from_id == (await self.client.get_me()).id:
                    if older_than_days:
                        message_age = datetime.now() - message.date
                        if message_age.days < older_than_days:
                            continue
                    messages.append(message)
            
            # Delete messages
            for message in messages:
                try:
                    await message.delete()
                    deleted_count += 1
                    await asyncio.sleep(0.1)  # Rate limiting
                except Exception as e:
                    failed_count += 1
                    logger.error(f"Failed to delete message {message.id}: {e}")
            
            result = {
                'success': True,
                'deleted': deleted_count,
                'failed': failed_count,
                'total_processed': len(messages)
            }
            
            logger.info(f"Bulk delete completed: {deleted_count} deleted, {failed_count} failed")
            return result
            
        except Exception as e:
            logger.error(f"Failed to bulk delete messages: {e}")
            return {'success': False, 'error': str(e)}

    async def export_chat(self, chat_id: int, format_type: str = "json", 
                         limit: int = 1000) -> str:
        """Export chat to various formats"""
        try:
            if self.client.require_unlock('export_chat'):
                return "Session locked"
            
            # Create exports directory
            os.makedirs(Config.EXPORTS_DIR, exist_ok=True)
            
            # Get chat info
            chat = await self.client.get_entity(chat_id)
            chat_title = getattr(chat, 'title', f"Chat_{chat_id}")
            
            # Collect messages
            messages = []
            async for message in self.client.iter_messages(chat_id, limit=limit):
                msg_data = {
                    'id': message.id,
                    'date': message.date.isoformat() if message.date else None,
                    'text': message.text,
                    'sender_id': message.sender_id,
                    'sender_name': None,
                    'message_type': 'text'
                }
                
                # Get sender info
                if message.sender_id:
                    try:
                        sender = await self.client.get_entity(message.sender_id)
                        msg_data['sender_name'] = getattr(sender, 'first_name', 'Unknown')
                    except:
                        pass
                
                # Handle media
                if message.media:
                    msg_data['message_type'] = 'media'
                    msg_data['media_type'] = str(type(message.media).__name__)
                
                messages.append(msg_data)
            
            # Export based on format
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if format_type.lower() == "json":
                filename = f"{chat_title}_{timestamp}.json"
                filepath = os.path.join(Config.EXPORTS_DIR, filename)
                
                export_data = {
                    'chat_info': {
                        'id': chat_id,
                        'title': chat_title,
                        'export_date': datetime.now().isoformat()
                    },
                    'messages': messages
                }
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            elif format_type.lower() == "html":
                filename = f"{chat_title}_{timestamp}.html"
                filepath = os.path.join(Config.EXPORTS_DIR, filename)
                
                html_content = self._generate_html_export(chat_title, messages)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(html_content)
            
            elif format_type.lower() == "txt":
                filename = f"{chat_title}_{timestamp}.txt"
                filepath = os.path.join(Config.EXPORTS_DIR, filename)
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(f"Chat Export: {chat_title}\n")
                    f.write(f"Export Date: {datetime.now()}\n")
                    f.write("=" * 50 + "\n\n")
                    
                    for msg in messages:
                        f.write(f"[{msg['date']}] {msg['sender_name'] or 'Unknown'}: {msg['text']}\n\n")
            
            else:
                return f"Unsupported format: {format_type}"
            
            logger.info(f"Chat exported to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to export chat: {e}")
            return f"Export failed: {str(e)}"

    def _generate_html_export(self, chat_title: str, messages: List[Dict]) -> str:
        """Generate HTML export"""
        html_template = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Chat Export - {chat_title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .message {{ margin: 10px 0; padding: 10px; border-left: 3px solid #007bff; }}
        .sender {{ font-weight: bold; color: #007bff; }}
        .date {{ color: #666; font-size: 0.9em; }}
        .text {{ margin-top: 5px; }}
        .header {{ background: #f8f9fa; padding: 20px; margin-bottom: 20px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Chat Export: {chat_title}</h1>
        <p>Export Date: {export_date}</p>
        <p>Total Messages: {message_count}</p>
    </div>
    
    {messages_html}
</body>
</html>
"""
        
        messages_html = ""
        for msg in messages:
            messages_html += f"""
    <div class="message">
        <div class="sender">{msg['sender_name'] or 'Unknown'}</div>
        <div class="date">{msg['date']}</div>
        <div class="text">{msg['text'] or '[Media]'}</div>
    </div>
"""
        
        return html_template.format(
            chat_title=chat_title,
            export_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            message_count=len(messages),
            messages_html=messages_html
        )

    async def track_user_activity(self, user_id: int, activity_type: str, 
                                chat_id: int = None, message_id: int = None):
        """Track user activity"""
        try:
            from utils.helpers import LogUtils
            LogUtils.log_user_activity(
                self.db_session, user_id, activity_type, chat_id, message_id
            )
        except Exception as e:
            logger.error(f"Failed to track user activity: {e}")

    async def get_user_activity_summary(self, user_id: int, days: int = 7) -> Dict:
        """Get user activity summary"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            activities = self.db_session.query(UserActivity).filter(
                UserActivity.user_id == user_id,
                UserActivity.created_at >= cutoff_date
            ).all()
            
            summary = {
                'total_activities': len(activities),
                'message_count': 0,
                'reply_count': 0,
                'mention_count': 0,
                'view_count': 0
            }
            
            for activity in activities:
                if activity.activity_type == 'message':
                    summary['message_count'] += 1
                elif activity.activity_type == 'reply':
                    summary['reply_count'] += 1
                elif activity.activity_type == 'mention':
                    summary['mention_count'] += 1
                elif activity.activity_type == 'view':
                    summary['view_count'] += 1
            
            return summary
            
        except Exception as e:
            logger.error(f"Failed to get user activity summary: {e}")
            return {}

    async def who_viewed_profile(self, days: int = 7) -> List[Dict]:
        """Get users who viewed your profile (if available)"""
        try:
            # This is a placeholder - Telegram doesn't provide this data directly
            # You would need to track profile views through other means
            
            logger.info("Profile view tracking not available in Telegram API")
            return []
            
        except Exception as e:
            logger.error(f"Failed to get profile viewers: {e}")
            return []

    async def get_chat_statistics(self, chat_id: int, days: int = 7) -> Dict:
        """Get chat statistics"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            # Get activities in this chat
            activities = self.db_session.query(UserActivity).filter(
                UserActivity.chat_id == chat_id,
                UserActivity.created_at >= cutoff_date
            ).all()
            
            # Count by user
            user_stats = {}
            for activity in activities:
                if activity.user_id not in user_stats:
                    user_stats[activity.user_id] = {
                        'messages': 0,
                        'replies': 0,
                        'mentions': 0
                    }
                
                if activity.activity_type == 'message':
                    user_stats[activity.user_id]['messages'] += 1
                elif activity.activity_type == 'reply':
                    user_stats[activity.user_id]['replies'] += 1
                elif activity.activity_type == 'mention':
                    user_stats[activity.user_id]['mentions'] += 1
            
            # Get top users
            top_users = sorted(
                user_stats.items(),
                key=lambda x: x[1]['messages'],
                reverse=True
            )[:10]
            
            return {
                'total_activities': len(activities),
                'active_users': len(user_stats),
                'top_users': top_users,
                'period_days': days
            }
            
        except Exception as e:
            logger.error(f"Failed to get chat statistics: {e}")
            return {}

    def get_social_status(self) -> Dict:
        """Get current social management status"""
        return {
            'afk_enabled': self.afk_enabled,
            'afk_message': self.afk_message,
            'afk_start_time': self.afk_start_time.isoformat() if self.afk_start_time else None,
            'profile_auto_change': self.profile_auto_change,
            'profile_schedules': list(self.profile_schedules.keys())
        }

    def stop(self):
        """Stop the social manager"""
        self.profile_thread_running = False
        if self.profile_thread:
            self.profile_thread.join(timeout=5)
        logger.info("Social manager stopped")

# Import required modules for Telegram functions
try:
    from telethon import functions
except ImportError:
    logger.warning("Telethon not available, some social features may not work")
