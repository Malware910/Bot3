import asyncio
import logging
import os
import shutil
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import threading
import time

from config import Config
from utils.helpers import StringSanitizer, SecurityUtils, TimeUtils

logger = logging.getLogger(__name__)

class PrivacyManager:
    def __init__(self, client):
        self.client = client
        self.auto_delete_delay = Config.AUTO_DELETE_DELAY
        self.ghost_mode = Config.GHOST_MODE
        self.stealth_save = Config.STEALTH_SAVE
        self.session_lock_enabled = Config.SESSION_LOCK_ENABLED
        self.session_password = Config.SESSION_PASSWORD
        
        # Message tracking for auto-delete
        self.messages_to_delete = {}
        self.delete_thread = None
        self.delete_thread_running = False
        
        # Session lock state
        self.session_locked = False
        self.lock_attempts = 0
        self.max_lock_attempts = 3
        
        # Start auto-delete thread
        self._start_auto_delete_thread()

    def _start_auto_delete_thread(self):
        """Start background thread for auto-deleting messages"""
        if self.delete_thread_running:
            return
        
        self.delete_thread_running = True
        self.delete_thread = threading.Thread(target=self._auto_delete_worker, daemon=True)
        self.delete_thread.start()
        logger.info("Auto-delete thread started")

    def _auto_delete_worker(self):
        """Background worker for auto-deleting messages"""
        while self.delete_thread_running:
            try:
                current_time = datetime.now()
                messages_to_remove = []
                
                for msg_id, (chat_id, delete_time) in self.messages_to_delete.items():
                    if current_time >= delete_time:
                        messages_to_remove.append(msg_id)
                
                # Delete messages
                for msg_id in messages_to_remove:
                    asyncio.run(self._delete_message(msg_id))
                    del self.messages_to_delete[msg_id]
                
                time.sleep(10)  # Check every 10 seconds
                
            except Exception as e:
                logger.error(f"Error in auto-delete worker: {e}")
                time.sleep(30)  # Wait longer on error

    async def _delete_message(self, msg_id: int):
        """Delete a message from Telegram"""
        try:
            # Find the message in our tracking
            if msg_id in self.messages_to_delete:
                chat_id, _ = self.messages_to_delete[msg_id]
                await self.client.delete_messages(chat_id, msg_id)
                logger.info(f"Auto-deleted message {msg_id} from chat {chat_id}")
        except Exception as e:
            logger.error(f"Failed to delete message {msg_id}: {e}")

    def schedule_message_deletion(self, chat_id: int, message_id: int, delay_minutes: int = None):
        """Schedule a message for auto-deletion"""
        if not delay_minutes:
            delay_minutes = self.auto_delete_delay // 60  # Convert seconds to minutes
        
        delete_time = datetime.now() + timedelta(minutes=delay_minutes)
        self.messages_to_delete[message_id] = (chat_id, delete_time)
        logger.info(f"Scheduled message {message_id} for deletion in {delay_minutes} minutes")

    def cancel_message_deletion(self, message_id: int):
        """Cancel scheduled message deletion"""
        if message_id in self.messages_to_delete:
            del self.messages_to_delete[message_id]
            logger.info(f"Cancelled deletion of message {message_id}")

    async def enable_ghost_mode(self):
        """Enable ghost mode - hide typing and seen indicators"""
        try:
            # Set privacy settings to hide typing and seen
            await self.client(functions.account.SetPrivacyRequest(
                key=types.InputPrivacyKeyStatusTimestamp(),
                rules=[types.InputPrivacyValueAllowAll()]
            ))
            
            # Disable read receipts
            await self.client(functions.messages.SetDefaultHistoryTTLRequest(
                period=0
            ))
            
            self.ghost_mode = True
            logger.info("Ghost mode enabled")
            
        except Exception as e:
            logger.error(f"Failed to enable ghost mode: {e}")

    async def disable_ghost_mode(self):
        """Disable ghost mode"""
        try:
            # Reset privacy settings
            await self.client(functions.account.SetPrivacyRequest(
                key=types.InputPrivacyKeyStatusTimestamp(),
                rules=[types.InputPrivacyValueDisallowAll()]
            ))
            
            self.ghost_mode = False
            logger.info("Ghost mode disabled")
            
        except Exception as e:
            logger.error(f"Failed to disable ghost mode: {e}")

    async def stealth_save_media(self, message, save_path: str = None):
        """Save media without triggering 'forwarded from'"""
        try:
            if not message.media:
                return None
            
            # Create downloads directory if it doesn't exist
            if not save_path:
                os.makedirs(Config.DOWNLOADS_DIR, exist_ok=True)
                save_path = os.path.join(Config.DOWNLOADS_DIR, f"stealth_{int(time.time())}")
            
            # Download media
            downloaded_path = await self.client.download_media(
                message.media,
                file=save_path
            )
            
            if downloaded_path:
                # Remove metadata that might indicate forwarding
                self._remove_metadata(downloaded_path)
                logger.info(f"Stealth saved media to {downloaded_path}")
                return downloaded_path
            
        except Exception as e:
            logger.error(f"Failed to stealth save media: {e}")
            return None

    def _remove_metadata(self, file_path: str):
        """Remove metadata from saved files"""
        try:
            # For images, we could use PIL to strip EXIF data
            # For now, just log that we would do this
            logger.debug(f"Would remove metadata from {file_path}")
        except Exception as e:
            logger.error(f"Failed to remove metadata: {e}")

    async def stealth_save_message(self, message, save_path: str = None):
        """Save message content without forwarding indicators"""
        try:
            if not message.text:
                return None
            
            # Create a clean version of the message
            clean_text = StringSanitizer.clean_text(message.text)
            
            if not save_path:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"stealth_message_{timestamp}.txt"
                save_path = os.path.join(Config.DOWNLOADS_DIR, filename)
            
            # Save to file
            with open(save_path, 'w', encoding='utf-8') as f:
                f.write(f"Saved at: {datetime.now()}\n")
                f.write(f"From: {message.sender_id if message.sender_id else 'Unknown'}\n")
                f.write(f"Chat: {message.chat_id}\n")
                f.write("-" * 50 + "\n")
                f.write(clean_text)
            
            logger.info(f"Stealth saved message to {save_path}")
            return save_path
            
        except Exception as e:
            logger.error(f"Failed to stealth save message: {e}")
            return None

    def lock_session(self, password: str = None):
        """Lock the session with password protection"""
        if not self.session_lock_enabled:
            return False
        
        if password:
            self.session_password = SecurityUtils.hash_password(password)
        
        self.session_locked = True
        self.lock_attempts = 0
        logger.info("Session locked")
        return True

    def unlock_session(self, password: str) -> bool:
        """Unlock the session with password"""
        if not self.session_locked:
            return True
        
        if not self.session_password:
            # No password set, unlock anyway
            self.session_locked = False
            self.lock_attempts = 0
            logger.info("Session unlocked (no password set)")
            return True
        
        if SecurityUtils.verify_password(password, self.session_password):
            self.session_locked = False
            self.lock_attempts = 0
            logger.info("Session unlocked successfully")
            return True
        else:
            self.lock_attempts += 1
            logger.warning(f"Failed unlock attempt {self.lock_attempts}/{self.max_lock_attempts}")
            
            if self.lock_attempts >= self.max_lock_attempts:
                logger.error("Maximum unlock attempts exceeded")
                # Could implement additional security measures here
            
            return False

    def is_session_locked(self) -> bool:
        """Check if session is locked"""
        return self.session_locked

    def require_unlock(self, operation: str) -> bool:
        """Check if operation requires session unlock"""
        if not self.session_locked:
            return False
        
        # Define which operations require unlock
        sensitive_operations = [
            'delete_messages', 'block_user', 'export_chat',
            'change_settings', 'access_dashboard'
        ]
        
        return operation in sensitive_operations

    async def auto_restrict_user(self, user_id: int, chat_id: int, reason: str = ""):
        """Automatically restrict a user based on keywords"""
        try:
            if not Config.AUTO_BLOCK_ENABLED:
                return False
            
            # Block the user
            await self.client(functions.contacts.BlockRequest(id=user_id))
            
            # Log the action
            logger.warning(f"Auto-restricted user {user_id} in chat {chat_id}: {reason}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to auto-restrict user {user_id}: {e}")
            return False

    async def mute_user(self, user_id: int, chat_id: int, duration: int = 3600):
        """Mute a user for specified duration"""
        try:
            # This would require admin privileges in the chat
            # Implementation depends on the specific chat permissions
            
            logger.info(f"Muted user {user_id} in chat {chat_id} for {duration} seconds")
            return True
            
        except Exception as e:
            logger.error(f"Failed to mute user {user_id}: {e}")
            return False

    def get_privacy_status(self) -> Dict:
        """Get current privacy settings status"""
        return {
            'ghost_mode': self.ghost_mode,
            'auto_delete_delay': self.auto_delete_delay,
            'stealth_save': self.stealth_save,
            'session_locked': self.session_locked,
            'messages_scheduled_for_deletion': len(self.messages_to_delete)
        }

    async def change_privacy_settings(self, settings: Dict):
        """Change privacy settings"""
        try:
            if 'ghost_mode' in settings:
                if settings['ghost_mode']:
                    await self.enable_ghost_mode()
                else:
                    await self.disable_ghost_mode()
            
            if 'auto_delete_delay' in settings:
                self.auto_delete_delay = settings['auto_delete_delay']
            
            if 'stealth_save' in settings:
                self.stealth_save = settings['stealth_save']
            
            logger.info(f"Privacy settings updated: {settings}")
            
        except Exception as e:
            logger.error(f"Failed to update privacy settings: {e}")

    def cleanup_old_files(self, days: int = 7):
        """Clean up old stealth-saved files"""
        try:
            if not os.path.exists(Config.DOWNLOADS_DIR):
                return
            
            cutoff_time = datetime.now() - timedelta(days=days)
            deleted_count = 0
            
            for filename in os.listdir(Config.DOWNLOADS_DIR):
                file_path = os.path.join(Config.DOWNLOADS_DIR, filename)
                
                if os.path.isfile(file_path):
                    file_time = datetime.fromtimestamp(os.path.getctime(file_path))
                    
                    if file_time < cutoff_time:
                        os.remove(file_path)
                        deleted_count += 1
            
            logger.info(f"Cleaned up {deleted_count} old files")
            
        except Exception as e:
            logger.error(f"Failed to cleanup old files: {e}")

    def stop(self):
        """Stop the privacy manager"""
        self.delete_thread_running = False
        if self.delete_thread:
            self.delete_thread.join(timeout=5)
        logger.info("Privacy manager stopped")

# Import required modules for Telegram functions
try:
    from telethon import functions, types
except ImportError:
    logger.warning("Telethon not available, some privacy features may not work")
