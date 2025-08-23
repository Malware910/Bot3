import asyncio
import logging
import os
import json
import schedule
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import requests

from config import Config
from utils.helpers import TimeUtils, StringSanitizer, FileUtils
from database.models import Reminder, Todo, QuickNote, AutoForward

logger = logging.getLogger(__name__)

class ProductivityManager:
    def __init__(self, client, db_session):
        self.client = client
        self.db_session = db_session
        self.notes_channel_id = Config.NOTES_CHANNEL_ID
        self.reminder_thread = None
        self.reminder_thread_running = False
        
        # Cloud sync clients
        self.google_drive_client = None
        self.notion_client = None
        
        # Initialize cloud sync
        self._init_cloud_sync()
        
        # Start reminder thread
        self._start_reminder_thread()

        # Productivity responses and messages
        self.productivity_responses = {
            'reminder': {
                'created': [
                    "⏰ **Reminder Set!** I'll remind you about '{text}' in {duration}.",
                    "🔔 **Reminder Created!** '{text}' scheduled for {duration} from now.",
                    "📅 **Reminder Added!** I'll notify you about '{text}' in {duration}.",
                    "⏰ **Scheduled!** Reminder set for '{text}' in {duration}.",
                    "🔔 **Noted!** I'll remind you about '{text}' in {duration}.",
                    "📅 **Reminder Set!** '{text}' scheduled for {duration} from now."
                ],
                'triggered': [
                    "⏰ **REMINDER:** {text}",
                    "🔔 **Time's up!** {text}",
                    "📅 **Reminder:** {text}",
                    "⏰ **Don't forget:** {text}",
                    "🔔 **Reminder:** {text}",
                    "📅 **Time to:** {text}"
                ],
                'list': [
                    "📋 **Your Reminders:**\n{reminders}",
                    "⏰ **Active Reminders:**\n{reminders}",
                    "🔔 **Scheduled Reminders:**\n{reminders}",
                    "📅 **Your Reminder List:**\n{reminders}",
                    "⏰ **Pending Reminders:**\n{reminders}",
                    "🔔 **Reminder Summary:**\n{reminders}"
                ]
            },
            'note': {
                'created': [
                    "📝 **Note Saved!** '{title}' has been added to your notes.",
                    "📋 **Note Created!** '{title}' is now in your collection.",
                    "📄 **Note Added!** '{title}' has been saved successfully.",
                    "📝 **Saved!** '{title}' is now in your notes.",
                    "📋 **Note Stored!** '{title}' has been added to your collection.",
                    "📄 **Note Created!** '{title}' saved successfully."
                ],
                'list': [
                    "📋 **Your Notes:**\n{notes}",
                    "📝 **Note Collection:**\n{notes}",
                    "📄 **Your Notes:**\n{notes}",
                    "📋 **Note Summary:**\n{notes}",
                    "📝 **All Notes:**\n{notes}",
                    "📄 **Note List:**\n{notes}"
                ]
            },
            'todo': {
                'created': [
                    "✅ **Todo Added!** '{title}' is now on your list.",
                    "📋 **Task Created!** '{title}' added to your todos.",
                    "✅ **Todo Saved!** '{title}' is now in your task list.",
                    "📋 **Task Added!** '{title}' is now on your todo list.",
                    "✅ **Todo Created!** '{title}' added to your tasks.",
                    "📋 **Task Saved!** '{title}' is now in your todos."
                ],
                'completed': [
                    "🎉 **Task Completed!** '{title}' is done! Great job!",
                    "✅ **Todo Finished!** '{title}' completed successfully!",
                    "🏆 **Task Done!** '{title}' is now complete!",
                    "🎊 **Todo Completed!** '{title}' finished! Excellent!",
                    "✅ **Task Finished!** '{title}' is done! Well done!",
                    "🎉 **Todo Done!** '{title}' completed! Fantastic!"
                ],
                'list': [
                    "📋 **Your Todos:**\n{todos}",
                    "✅ **Task List:**\n{todos}",
                    "📋 **Todo Summary:**\n{todos}",
                    "✅ **Your Tasks:**\n{todos}",
                    "📋 **Todo Collection:**\n{todos}",
                    "✅ **Task Overview:**\n{todos}"
                ]
            },
            'stats': {
                'summary': [
                    "📊 **Productivity Summary:**\n{stats}",
                    "📈 **Your Stats:**\n{stats}",
                    "📊 **Progress Report:**\n{stats}",
                    "📈 **Productivity Overview:**\n{stats}",
                    "📊 **Your Progress:**\n{stats}",
                    "📈 **Stats Summary:**\n{stats}"
                ]
            },
            'organization': {
                'category_created': [
                    "📁 **Category Created!** '{name}' is now available for organization.",
                    "🗂️ **Folder Added!** '{name}' created for better organization.",
                    "📁 **Category Added!** '{name}' is ready for your items.",
                    "🗂️ **Folder Created!** '{name}' added to your organization.",
                    "📁 **Category Ready!** '{name}' is now available.",
                    "🗂️ **Folder Set!** '{name}' created for organization."
                ],
                'item_moved': [
                    "📁 **Item Moved!** '{item}' moved to '{category}'.",
                    "🗂️ **Reorganized!** '{item}' is now in '{category}'.",
                    "📁 **Relocated!** '{item}' moved to '{category}'.",
                    "🗂️ **Sorted!** '{item}' is now in '{category}'.",
                    "📁 **Moved!** '{item}' relocated to '{category}'.",
                    "🗂️ **Organized!** '{item}' is now in '{category}'."
                ]
            },
            'focus': {
                'session_started': [
                    "🎯 **Focus Session Started!** {duration} minutes of focused work.",
                    "⏰ **Focus Mode Active!** {duration} minutes of productivity.",
                    "🎯 **Deep Work Started!** {duration} minutes of concentration.",
                    "⏰ **Focus Session:** {duration} minutes of dedicated work.",
                    "🎯 **Productivity Mode:** {duration} minutes of focus.",
                    "⏰ **Work Session:** {duration} minutes of concentrated effort."
                ],
                'session_completed': [
                    "🎉 **Focus Session Complete!** Great work! Take a break.",
                    "✅ **Session Finished!** Excellent productivity! Rest now.",
                    "🎊 **Focus Complete!** Well done! Time to recharge.",
                    "✅ **Session Done!** Great focus! Take a moment.",
                    "🎉 **Work Complete!** Excellent session! Rest up.",
                    "✅ **Focus Finished!** Great job! Take a break."
                ],
                'break_started': [
                    "☕ **Break Time!** {duration} minutes to recharge.",
                    "🛋️ **Break Started!** {duration} minutes of rest.",
                    "☕ **Rest Period:** {duration} minutes to relax.",
                    "🛋️ **Break Time:** {duration} minutes to recharge.",
                    "☕ **Rest Started:** {duration} minutes of relaxation.",
                    "🛋️ **Break Period:** {duration} minutes to rest."
                ]
            },
            'goals': {
                'created': [
                    "🎯 **Goal Set!** '{goal}' is now your target.",
                    "🏆 **Goal Created!** '{goal}' is your new objective.",
                    "🎯 **Target Set!** '{goal}' is now your focus.",
                    "🏆 **Goal Added!** '{goal}' is your new target.",
                    "🎯 **Objective Set!** '{goal}' is now your goal.",
                    "🏆 **Goal Established!** '{goal}' is your target."
                ],
                'progress': [
                    "📈 **Goal Progress:** {goal} - {progress}% complete!",
                    "🎯 **Progress Update:** {goal} - {progress}% done!",
                    "📊 **Goal Status:** {goal} - {progress}% achieved!",
                    "📈 **Progress Report:** {goal} - {progress}% complete!",
                    "🎯 **Goal Update:** {goal} - {progress}% finished!",
                    "📊 **Status Update:** {goal} - {progress}% done!"
                ],
                'completed': [
                    "🎉 **GOAL ACHIEVED!** '{goal}' is complete! Congratulations!",
                    "🏆 **GOAL COMPLETED!** '{goal}' is done! Amazing work!",
                    "🎊 **TARGET REACHED!** '{goal}' achieved! Fantastic!",
                    "🎉 **OBJECTIVE COMPLETE!** '{goal}' finished! Outstanding!",
                    "🏆 **GOAL FINISHED!** '{goal}' completed! Brilliant!",
                    "🎊 **TARGET ACHIEVED!** '{goal}' done! Incredible!"
                ]
            },
            'habits': {
                'tracked': [
                    "✅ **Habit Tracked!** '{habit}' recorded for today.",
                    "📊 **Habit Logged!** '{habit}' marked as complete.",
                    "✅ **Habit Recorded!** '{habit}' tracked for today.",
                    "📊 **Habit Updated!** '{habit}' logged successfully.",
                    "✅ **Habit Marked!** '{habit}' completed today.",
                    "📊 **Habit Tracked!** '{habit}' recorded for today."
                ],
                'streak': [
                    "🔥 **Streak Update!** '{habit}' - {days} day streak!",
                    "📈 **Streak Report!** '{habit}' - {days} days in a row!",
                    "🔥 **Streak Status!** '{habit}' - {days} day streak!",
                    "📈 **Streak Update!** '{habit}' - {days} consecutive days!",
                    "🔥 **Streak Report!** '{habit}' - {days} days strong!",
                    "📈 **Streak Status!** '{habit}' - {days} day streak!"
                ]
            }
        }

    def _init_cloud_sync(self):
        """Initialize cloud sync services"""
        try:
            # Initialize Google Drive
            if Config.GOOGLE_DRIVE_CREDENTIALS:
                self._init_google_drive()
            
            # Initialize Notion
            if Config.NOTION_TOKEN:
                self._init_notion()
                
        except Exception as e:
            logger.error(f"Failed to initialize cloud sync: {e}")

    def _init_google_drive(self):
        """Initialize Google Drive client"""
        try:
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from google.auth.transport.requests import Request
            from googleapiclient.discovery import build
            import pickle
            
            SCOPES = ['https://www.googleapis.com/auth/drive.file']
            
            creds = None
            if os.path.exists('token.pickle'):
                with open('token.pickle', 'rb') as token:
                    creds = pickle.load(token)
            
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        Config.GOOGLE_DRIVE_CREDENTIALS, SCOPES)
                    creds = flow.run_local_server(port=0)
                
                with open('token.pickle', 'wb') as token:
                    pickle.dump(creds, token)
            
            self.google_drive_client = build('drive', 'v3', credentials=creds)
            logger.info("Google Drive client initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize Google Drive: {e}")

    def _init_notion(self):
        """Initialize Notion client"""
        try:
            from notion_client import Client
            
            self.notion_client = Client(auth=Config.NOTION_TOKEN)
            logger.info("Notion client initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize Notion: {e}")

    def _start_reminder_thread(self):
        """Start background thread for handling reminders"""
        if self.reminder_thread_running:
            return
        
        self.reminder_thread_running = True
        self.reminder_thread = threading.Thread(target=self._reminder_worker, daemon=True)
        self.reminder_thread.start()
        logger.info("Reminder thread started")

    def _reminder_worker(self):
        """Background worker for processing reminders"""
        while self.reminder_thread_running:
            try:
                # Check for due reminders
                due_reminders = self.db_session.query(Reminder).filter(
                    Reminder.reminder_time <= datetime.now(),
                    Reminder.is_sent == False
                ).all()
                
                for reminder in due_reminders:
                    asyncio.run(self._send_reminder(reminder))
                
                time.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"Error in reminder worker: {e}")
                time.sleep(60)

    async def _send_reminder(self, reminder: Reminder):
        """Send a reminder message"""
        try:
            message = f"⏰ **REMINDER**\n\n{reminder.message}"
            
            await self.client.send_message(
                reminder.chat_id,
                message,
                parse_mode='markdown'
            )
            
            reminder.is_sent = True
            self.db_session.commit()
            
            logger.info(f"Sent reminder to chat {reminder.chat_id}")
            
        except Exception as e:
            logger.error(f"Failed to send reminder: {e}")

    async def create_reminder(self, chat_id: int, user_id: int, duration_str: str, message: str) -> bool:
        """Create a new reminder"""
        try:
            # Parse duration
            duration = TimeUtils.parse_time_duration(duration_str)
            if not duration:
                return False
            
            reminder_time = datetime.now() + duration
            
            # Create reminder
            reminder = Reminder(
                chat_id=chat_id,
                user_id=user_id,
                message=message,
                reminder_time=reminder_time
            )
            
            self.db_session.add(reminder)
            self.db_session.commit()
            
            # Send confirmation
            duration_text = TimeUtils.format_duration(duration)
            await self.client.send_message(
                chat_id,
                f"✅ Reminder set for {duration_text} from now:\n\n{message}"
            )
            
            logger.info(f"Created reminder for {duration_text}: {message}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create reminder: {e}")
            return False

    async def create_quick_note(self, chat_id: int, content: str, note_type: str = "text", 
                               file_path: str = None) -> bool:
        """Create a quick note"""
        try:
            # Save to database
            note = QuickNote(
                title=f"Note from {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                content=content,
                note_type=note_type,
                file_path=file_path
            )
            
            self.db_session.add(note)
            self.db_session.commit()
            
            # Send to notes channel if configured
            if self.notes_channel_id:
                await self._send_to_notes_channel(note)
            
            # Send confirmation
            await self.client.send_message(
                chat_id,
                f"📝 Quick note saved!\n\n{content[:100]}{'...' if len(content) > 100 else ''}"
            )
            
            logger.info(f"Quick note created: {content[:50]}...")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create quick note: {e}")
            return False

    async def _send_to_notes_channel(self, note: QuickNote):
        """Send note to the configured notes channel"""
        try:
            message = f"📝 **Quick Note**\n\n{note.content}"
            
            if note.file_path and os.path.exists(note.file_path):
                await self.client.send_file(
                    self.notes_channel_id,
                    note.file_path,
                    caption=message,
                    parse_mode='markdown'
                )
            else:
                await self.client.send_message(
                    self.notes_channel_id,
                    message,
                    parse_mode='markdown'
                )
                
        except Exception as e:
            logger.error(f"Failed to send to notes channel: {e}")

    async def create_todo(self, chat_id: int, title: str, description: str = None, 
                         due_date: str = None, priority: str = "medium") -> bool:
        """Create a new todo item"""
        try:
            # Parse due date if provided
            parsed_due_date = None
            if due_date:
                try:
                    # Try different date formats
                    for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y']:
                        try:
                            parsed_due_date = datetime.strptime(due_date, fmt)
                            break
                        except ValueError:
                            continue
                except:
                    pass
            
            # Create todo
            todo = Todo(
                chat_id=chat_id,
                title=title,
                description=description,
                due_date=parsed_due_date,
                priority=priority
            )
            
            self.db_session.add(todo)
            self.db_session.commit()
            
            # Send confirmation
            due_text = f" (Due: {parsed_due_date.strftime('%Y-%m-%d')})" if parsed_due_date else ""
            await self.client.send_message(
                chat_id,
                f"✅ Todo created: **{title}**{due_text}\nPriority: {priority.upper()}"
            )
            
            logger.info(f"Todo created: {title}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create todo: {e}")
            return False

    async def list_todos(self, chat_id: int, show_completed: bool = False) -> str:
        """List todos for a chat"""
        try:
            query = self.db_session.query(Todo).filter(Todo.chat_id == chat_id)
            
            if not show_completed:
                query = query.filter(Todo.is_completed == False)
            
            todos = query.order_by(Todo.priority.desc(), Todo.due_date.asc()).all()
            
            if not todos:
                return "No todos found."
            
            result = "📋 **Your Todos:**\n\n"
            
            for i, todo in enumerate(todos, 1):
                status = "✅" if todo.is_completed else "⏳"
                priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(todo.priority, "🟡")
                due_text = f" (Due: {todo.due_date.strftime('%Y-%m-%d')})" if todo.due_date else ""
                
                result += f"{i}. {status} **{todo.title}**{due_text}\n"
                result += f"   {priority_emoji} Priority: {todo.priority.upper()}\n"
                if todo.description:
                    result += f"   📝 {todo.description}\n"
                result += "\n"
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to list todos: {e}")
            return "Error listing todos."

    async def complete_todo(self, chat_id: int, todo_id: int) -> bool:
        """Mark a todo as completed"""
        try:
            todo = self.db_session.query(Todo).filter(
                Todo.id == todo_id,
                Todo.chat_id == chat_id
            ).first()
            
            if not todo:
                return False
            
            todo.is_completed = True
            todo.updated_at = datetime.now()
            self.db_session.commit()
            
            await self.client.send_message(
                chat_id,
                f"✅ Todo completed: **{todo.title}**"
            )
            
            logger.info(f"Todo completed: {todo.title}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to complete todo: {e}")
            return False

    async def setup_auto_forward(self, source_chat_id: int, destination_chat_id: int, 
                                forward_media: bool = True, forward_text: bool = True) -> bool:
        """Setup auto-forwarding between chats"""
        try:
            # Check if auto-forward already exists
            existing = self.db_session.query(AutoForward).filter(
                AutoForward.source_chat_id == source_chat_id,
                AutoForward.destination_chat_id == destination_chat_id
            ).first()
            
            if existing:
                existing.is_active = True
                existing.forward_media = forward_media
                existing.forward_text = forward_text
            else:
                auto_forward = AutoForward(
                    source_chat_id=source_chat_id,
                    destination_chat_id=destination_chat_id,
                    forward_media=forward_media,
                    forward_text=forward_text
                )
                self.db_session.add(auto_forward)
            
            self.db_session.commit()
            
            await self.client.send_message(
                source_chat_id,
                f"🔄 Auto-forwarding setup complete!\nFrom: {source_chat_id}\nTo: {destination_chat_id}"
            )
            
            logger.info(f"Auto-forward setup: {source_chat_id} -> {destination_chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup auto-forward: {e}")
            return False

    async def process_auto_forward(self, message) -> bool:
        """Process auto-forwarding for a message"""
        try:
            # Get active auto-forwards for this chat
            auto_forwards = self.db_session.query(AutoForward).filter(
                AutoForward.source_chat_id == message.chat_id,
                AutoForward.is_active == True
            ).all()
            
            for auto_forward in auto_forwards:
                try:
                    # Check if we should forward this type of message
                    should_forward = False
                    
                    if message.text and auto_forward.forward_text:
                        should_forward = True
                    elif message.media and auto_forward.forward_media:
                        should_forward = True
                    
                    if should_forward:
                        await self.client.forward_messages(
                            auto_forward.destination_chat_id,
                            message
                        )
                        
                        logger.info(f"Auto-forwarded message from {message.chat_id} to {auto_forward.destination_chat_id}")
                
                except Exception as e:
                    logger.error(f"Failed to auto-forward message: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to process auto-forward: {e}")
            return False

    async def sync_to_google_drive(self, file_path: str, folder_name: str = "TelegramBot") -> bool:
        """Sync file to Google Drive"""
        try:
            if not self.google_drive_client:
                return False
            
            # Create folder if it doesn't exist
            folder_id = await self._get_or_create_folder(folder_name)
            
            # Upload file
            file_metadata = {
                'name': os.path.basename(file_path),
                'parents': [folder_id]
            }
            
            media = self.google_drive_client.files().create(
                body=file_metadata,
                media_body=file_path,
                fields='id'
            ).execute()
            
            logger.info(f"File synced to Google Drive: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to sync to Google Drive: {e}")
            return False

    async def _get_or_create_folder(self, folder_name: str) -> str:
        """Get or create folder in Google Drive"""
        try:
            # Check if folder exists
            results = self.google_drive_client.files().list(
                q=f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder'",
                spaces='drive',
                fields='files(id, name)'
            ).execute()
            
            if results['files']:
                return results['files'][0]['id']
            
            # Create folder
            folder_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            
            folder = self.google_drive_client.files().create(
                body=folder_metadata,
                fields='id'
            ).execute()
            
            return folder['id']
            
        except Exception as e:
            logger.error(f"Failed to get/create folder: {e}")
            return None

    async def sync_to_notion(self, content: str, title: str = None, 
                           database_id: str = None) -> bool:
        """Sync content to Notion"""
        try:
            if not self.notion_client:
                return False
            
            if not database_id:
                database_id = Config.NOTION_DATABASE_ID
            
            if not title:
                title = f"Note from {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            
            # Create page in database
            new_page = {
                "parent": {"database_id": database_id},
                "properties": {
                    "Title": {
                        "title": [
                            {
                                "text": {
                                    "content": title
                                }
                            }
                        ]
                    },
                    "Date": {
                        "date": {
                            "start": datetime.now().isoformat()
                        }
                    }
                },
                "children": [
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": content
                                    }
                                }
                            ]
                        }
                    }
                ]
            }
            
            self.notion_client.pages.create(**new_page)
            
            logger.info(f"Content synced to Notion: {title}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to sync to Notion: {e}")
            return False

    def get_productivity_stats(self) -> Dict:
        """Get productivity statistics"""
        try:
            total_reminders = self.db_session.query(Reminder).count()
            pending_reminders = self.db_session.query(Reminder).filter(Reminder.is_sent == False).count()
            
            total_todos = self.db_session.query(Todo).count()
            completed_todos = self.db_session.query(Todo).filter(Todo.is_completed == True).count()
            
            total_notes = self.db_session.query(QuickNote).count()
            
            active_forwards = self.db_session.query(AutoForward).filter(AutoForward.is_active == True).count()
            
            return {
                'reminders': {
                    'total': total_reminders,
                    'pending': pending_reminders
                },
                'todos': {
                    'total': total_todos,
                    'completed': completed_todos,
                    'pending': total_todos - completed_todos
                },
                'notes': total_notes,
                'auto_forwards': active_forwards
            }
            
        except Exception as e:
            logger.error(f"Failed to get productivity stats: {e}")
            return {}

    def stop(self):
        """Stop the productivity manager"""
        self.reminder_thread_running = False
        if self.reminder_thread:
            self.reminder_thread.join(timeout=5)
        logger.info("Productivity manager stopped")
