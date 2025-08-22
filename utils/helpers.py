import re
import json
import hashlib
import random
import string
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class MessageParser:
    @staticmethod
    def extract_links(text: str) -> List[str]:
        """Extract URLs from text"""
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        return re.findall(url_pattern, text)
    
    @staticmethod
    def extract_mentions(text: str) -> List[str]:
        """Extract @mentions from text"""
        mention_pattern = r'@(\w+)'
        return re.findall(mention_pattern, text)
    
    @staticmethod
    def extract_hashtags(text: str) -> List[str]:
        """Extract #hashtags from text"""
        hashtag_pattern = r'#(\w+)'
        return re.findall(hashtag_pattern, text)
    
    @staticmethod
    def extract_phone_numbers(text: str) -> List[str]:
        """Extract phone numbers from text"""
        phone_pattern = r'[\+]?[1-9][\d]{0,15}'
        return re.findall(phone_pattern, text)
    
    @staticmethod
    def extract_emails(text: str) -> List[str]:
        """Extract email addresses from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        return re.findall(email_pattern, text)

class StringSanitizer:
    @staticmethod
    def clean_text(text: str) -> str:
        """Remove special characters and normalize text"""
        if not text:
            return ""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        # Remove control characters
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
        return text
    
    @staticmethod
    def escape_html(text: str) -> str:
        """Escape HTML characters"""
        html_escape_table = {
            "&": "&amp;",
            '"': "&quot;",
            "'": "&apos;",
            ">": "&gt;",
            "<": "&lt;",
        }
        return "".join(html_escape_table.get(c, c) for c in text)
    
    @staticmethod
    def generate_filename(original_name: str, prefix: str = "") -> str:
        """Generate a safe filename"""
        # Remove special characters
        safe_name = re.sub(r'[^\w\-_\.]', '_', original_name)
        # Add timestamp to avoid conflicts
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{prefix}{timestamp}_{safe_name}"

class TimeUtils:
    @staticmethod
    def parse_time_duration(duration_str: str) -> Optional[timedelta]:
        """Parse time duration strings like '10m', '2h', '1d'"""
        try:
            duration_str = duration_str.lower().strip()
            if duration_str.endswith('m'):
                minutes = int(duration_str[:-1])
                return timedelta(minutes=minutes)
            elif duration_str.endswith('h'):
                hours = int(duration_str[:-1])
                return timedelta(hours=hours)
            elif duration_str.endswith('d'):
                days = int(duration_str[:-1])
                return timedelta(days=days)
            else:
                # Assume minutes if no unit specified
                minutes = int(duration_str)
                return timedelta(minutes=minutes)
        except (ValueError, AttributeError):
            return None
    
    @staticmethod
    def format_duration(td: timedelta) -> str:
        """Format timedelta to human readable string"""
        total_seconds = int(td.total_seconds())
        days = total_seconds // 86400
        hours = (total_seconds % 86400) // 3600
        minutes = (total_seconds % 3600) // 60
        
        if days > 0:
            return f"{days}d {hours}h {minutes}m"
        elif hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"
    
    @staticmethod
    def is_time_in_range(time_str: str, start_time: str, end_time: str) -> bool:
        """Check if current time is within specified range"""
        try:
            current_time = datetime.now().time()
            start = datetime.strptime(start_time, "%H:%M").time()
            end = datetime.strptime(end_time, "%H:%M").time()
            
            if start <= end:
                return start <= current_time <= end
            else:
                # Handle overnight ranges (e.g., 23:00-07:00)
                return current_time >= start or current_time <= end
        except ValueError:
            return False

class SecurityUtils:
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Verify password against hash"""
        return SecurityUtils.hash_password(password) == hashed
    
    @staticmethod
    def generate_random_string(length: int = 16) -> str:
        """Generate random string for tokens"""
        characters = string.ascii_letters + string.digits
        return ''.join(random.choice(characters) for _ in range(length))
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename for safe storage"""
        # Remove or replace dangerous characters
        dangerous_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
        for char in dangerous_chars:
            filename = filename.replace(char, '_')
        return filename

class ResponseGenerator:
    @staticmethod
    def get_random_response(responses: List[str]) -> str:
        """Get a random response from a list"""
        return random.choice(responses) if responses else ""
    
    @staticmethod
    def generate_afk_response(message: str) -> str:
        """Generate AFK response based on message content"""
        afk_responses = [
            "I'm currently away. I'll respond when I return.",
            "Not available right now. I'll get back to you later.",
            "Away from keyboard. Will reply soon.",
            "Currently unavailable. I'll respond when I'm back."
        ]
        return ResponseGenerator.get_random_response(afk_responses)
    
    @staticmethod
    def generate_spam_response() -> str:
        """Generate response for spam detection"""
        spam_responses = [
            "This message has been flagged as suspicious.",
            "Spam detected. Please refrain from sending such messages.",
            "Your message appears to be spam. It has been reported.",
            "This type of content is not allowed here."
        ]
        return ResponseGenerator.get_random_response(spam_responses)

class FileUtils:
    @staticmethod
    def get_file_extension(filename: str) -> str:
        """Get file extension from filename"""
        return filename.split('.')[-1].lower() if '.' in filename else ""
    
    @staticmethod
    def is_supported_media_type(filename: str) -> bool:
        """Check if file is a supported media type"""
        media_extensions = ['jpg', 'jpeg', 'png', 'gif', 'mp4', 'avi', 'mov', 'mp3', 'wav', 'pdf', 'doc', 'docx']
        return FileUtils.get_file_extension(filename) in media_extensions
    
    @staticmethod
    def get_file_size_mb(file_path: str) -> float:
        """Get file size in MB"""
        try:
            import os
            size_bytes = os.path.getsize(file_path)
            return size_bytes / (1024 * 1024)
        except OSError:
            return 0.0

class ValidationUtils:
    @staticmethod
    def is_valid_telegram_id(user_id: int) -> bool:
        """Validate Telegram user ID"""
        return isinstance(user_id, int) and user_id > 0
    
    @staticmethod
    def is_valid_chat_id(chat_id: int) -> bool:
        """Validate Telegram chat ID"""
        return isinstance(chat_id, int) and chat_id != 0
    
    @staticmethod
    def is_valid_username(username: str) -> bool:
        """Validate Telegram username"""
        if not username:
            return False
        # Username should be 5-32 characters, alphanumeric and underscores only
        pattern = r'^[a-zA-Z0-9_]{5,32}$'
        return bool(re.match(pattern, username))
    
    @staticmethod
    def is_valid_phone_number(phone: str) -> bool:
        """Validate phone number format"""
        # Basic phone number validation
        pattern = r'^[\+]?[1-9][\d]{0,15}$'
        return bool(re.match(pattern, phone))

class LogUtils:
    @staticmethod
    def log_user_activity(db_session, user_id: int, activity_type: str, chat_id: int = None, message_id: int = None):
        """Log user activity to database"""
        try:
            from database.models import UserActivity
            activity = UserActivity(
                user_id=user_id,
                activity_type=activity_type,
                chat_id=chat_id,
                message_id=message_id
            )
            db_session.add(activity)
            db_session.commit()
        except Exception as e:
            logger.error(f"Failed to log user activity: {e}")
    
    @staticmethod
    def log_system_event(db_session, level: str, message: str, module: str = None):
        """Log system event to database"""
        try:
            from database.models import SystemLog
            log_entry = SystemLog(
                level=level,
                message=message,
                module=module
            )
            db_session.add(log_entry)
            db_session.commit()
        except Exception as e:
            logger.error(f"Failed to log system event: {e}")

class ConfigUtils:
    @staticmethod
    def load_user_config(user_id: int) -> Dict[str, Any]:
        """Load user-specific configuration"""
        # This could be extended to load from database
        return {
            'auto_delete_delay': 300,
            'ghost_mode': True,
            'afk_enabled': False,
            'afk_message': "I'm currently away."
        }
    
    @staticmethod
    def save_user_config(user_id: int, config: Dict[str, Any]):
        """Save user-specific configuration"""
        # This could be extended to save to database
        logger.info(f"Config saved for user {user_id}: {config}")
