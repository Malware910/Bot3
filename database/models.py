from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from config import Config

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    first_name = Column(String(100))
    last_name = Column(String(100))
    is_blocked = Column(Boolean, default=False)
    is_whitelisted = Column(Boolean, default=False)
    spam_score = Column(Float, default=0.0)
    message_count = Column(Integer, default=0)
    last_message_time = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    messages = relationship("Message", back_populates="user")
    spam_reports = relationship("SpamReport", back_populates="user")

class Message(Base):
    __tablename__ = 'messages'
    
    id = Column(Integer, primary_key=True)
    telegram_message_id = Column(Integer, nullable=False)
    chat_id = Column(Integer, nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'))
    text = Column(Text)
    message_type = Column(String(50))  # text, photo, video, etc.
    file_path = Column(String(500))
    is_deleted = Column(Boolean, default=False)
    auto_delete_time = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="messages")

class SpamReport(Base):
    __tablename__ = 'spam_reports'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    message_text = Column(Text)
    spam_score = Column(Float, nullable=False)
    keywords_found = Column(Text)  # JSON string of keywords
    action_taken = Column(String(100))  # blocked, warned, ignored
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="spam_reports")

class Blacklist(Base):
    __tablename__ = 'blacklist'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    reason = Column(Text)
    added_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

class Whitelist(Base):
    __tablename__ = 'whitelist'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    reason = Column(Text)
    added_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

class Reminder(Base):
    __tablename__ = 'reminders'
    
    id = Column(Integer, primary_key=True)
    chat_id = Column(Integer, nullable=False)
    user_id = Column(Integer, nullable=False)
    message = Column(Text, nullable=False)
    reminder_time = Column(DateTime, nullable=False)
    is_sent = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Todo(Base):
    __tablename__ = 'todos'
    
    id = Column(Integer, primary_key=True)
    chat_id = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    due_date = Column(DateTime)
    is_completed = Column(Boolean, default=False)
    priority = Column(String(20), default='medium')  # low, medium, high
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class QuickNote(Base):
    __tablename__ = 'quick_notes'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    content = Column(Text, nullable=False)
    note_type = Column(String(50))  # text, photo, video, file
    file_path = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)

class AutoForward(Base):
    __tablename__ = 'auto_forwards'
    
    id = Column(Integer, primary_key=True)
    source_chat_id = Column(Integer, nullable=False)
    destination_chat_id = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    forward_media = Column(Boolean, default=True)
    forward_text = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class SystemLog(Base):
    __tablename__ = 'system_logs'
    
    id = Column(Integer, primary_key=True)
    level = Column(String(20), nullable=False)  # INFO, WARNING, ERROR, DEBUG
    message = Column(Text, nullable=False)
    module = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

class UserActivity(Base):
    __tablename__ = 'user_activities'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    activity_type = Column(String(50), nullable=False)  # message, reply, mention, view
    chat_id = Column(Integer)
    message_id = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

class OfflineRecovery(Base):
    __tablename__ = 'offline_recoveries'
    
    id = Column(Integer, primary_key=True)
    recovery_session_id = Column(String(100), unique=True, nullable=False)
    messages_processed = Column(Integer, default=0)
    dialogs_checked = Column(Integer, default=0)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime)
    status = Column(String(50), default='running')  # running, completed, failed
    error_message = Column(Text)
    last_message_id = Column(Integer, default=0)

# Database setup
engine = create_engine(Config.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
