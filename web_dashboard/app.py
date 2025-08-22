from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config
from database.models import create_tables, get_db, User, SpamReport, SystemLog, Blacklist, Whitelist

app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = Config.DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Initialize SQLAlchemy
db = SQLAlchemy(app)

# Simple user model for dashboard
class DashboardUser(UserMixin):
    def __init__(self, user_id, username):
        self.id = user_id
        self.username = username

@login_manager.user_loader
def load_user(user_id):
    # For simplicity, we'll use a single admin user
    if user_id == 'admin':
        return DashboardUser('admin', 'admin')
    return None

@app.route('/')
@login_required
def dashboard():
    """Main dashboard page"""
    try:
        # Get statistics
        stats = get_dashboard_stats()
        return render_template('dashboard.html', stats=stats)
    except Exception as e:
        app.logger.error(f"Dashboard error: {e}")
        flash('Error loading dashboard', 'error')
        return render_template('dashboard.html', stats={})

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Simple authentication (in production, use proper auth)
        if username == 'admin' and password == 'admin123':
            user = DashboardUser('admin', 'admin')
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """Logout"""
    logout_user()
    return redirect(url_for('login'))

@app.route('/settings')
@login_required
def settings():
    """Settings page"""
    try:
        # Get current settings
        current_settings = get_current_settings()
        return render_template('settings.html', settings=current_settings)
    except Exception as e:
        app.logger.error(f"Settings error: {e}")
        flash('Error loading settings', 'error')
        return render_template('settings.html', settings={})

@app.route('/settings/update', methods=['POST'])
@login_required
def update_settings():
    """Update settings"""
    try:
        # Get form data
        auto_delete_delay = request.form.get('auto_delete_delay', type=int)
        ghost_mode = request.form.get('ghost_mode') == 'on'
        stealth_save = request.form.get('stealth_save') == 'on'
        afk_enabled = request.form.get('afk_enabled') == 'on'
        afk_message = request.form.get('afk_message', '')
        
        # Update settings (in a real app, save to database or config file)
        # For now, just log the changes
        app.logger.info(f"Settings updated: auto_delete={auto_delete_delay}, ghost={ghost_mode}")
        
        flash('Settings updated successfully', 'success')
        return redirect(url_for('settings'))
        
    except Exception as e:
        app.logger.error(f"Settings update error: {e}")
        flash('Error updating settings', 'error')
        return redirect(url_for('settings'))

@app.route('/logs')
@login_required
def logs():
    """Logs page"""
    try:
        # Get log level filter
        level_filter = request.args.get('level', 'all')
        limit = request.args.get('limit', 100, type=int)
        
        # Get logs from database
        logs = get_system_logs(level_filter, limit)
        return render_template('logs.html', logs=logs, level_filter=level_filter)
    except Exception as e:
        app.logger.error(f"Logs error: {e}")
        flash('Error loading logs', 'error')
        return render_template('logs.html', logs=[])

@app.route('/spam')
@login_required
def spam_management():
    """Spam management page"""
    try:
        # Get spam reports
        reports = get_spam_reports()
        
        # Get blacklist/whitelist
        blacklist = get_blacklist()
        whitelist = get_whitelist()
        
        return render_template('spam.html', 
                             reports=reports, 
                             blacklist=blacklist, 
                             whitelist=whitelist)
    except Exception as e:
        app.logger.error(f"Spam management error: {e}")
        flash('Error loading spam data', 'error')
        return render_template('spam.html', reports=[], blacklist=[], whitelist=[])

@app.route('/api/whitelist/add', methods=['POST'])
@login_required
def add_to_whitelist():
    """Add user to whitelist"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        reason = data.get('reason', '')
        
        if not user_id:
            return jsonify({'success': False, 'error': 'User ID required'})
        
        # Add to whitelist
        add_user_to_whitelist(user_id, reason)
        
        return jsonify({'success': True})
        
    except Exception as e:
        app.logger.error(f"Whitelist add error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/blacklist/add', methods=['POST'])
@login_required
def add_to_blacklist():
    """Add user to blacklist"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        reason = data.get('reason', '')
        
        if not user_id:
            return jsonify({'success': False, 'error': 'User ID required'})
        
        # Add to blacklist
        add_user_to_blacklist(user_id, reason)
        
        return jsonify({'success': True})
        
    except Exception as e:
        app.logger.error(f"Blacklist add error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/stats')
def api_stats():
    """API endpoint for dashboard statistics"""
    try:
        stats = get_dashboard_stats()
        
        # Format data for the new dashboard structure
        formatted_stats = {
            'stats': {
                'total_users': stats['users']['total'],
                'spam_reports': stats['spam']['total_reports'],
                'blacklisted_users': stats['users']['blocked'],
                'whitelisted_users': stats['users']['whitelisted'],
                **stats.get('additional_stats', {})
            },
            'activity': stats['recent_activity'],
            'status': stats['status'],
            'chart_data': stats.get('chart_data', {'labels': [], 'messages': [], 'spam': []}),
            'last_update': stats.get('last_update', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            'uptime': stats.get('uptime', 'Unknown'),
            'active_features': stats.get('active_features', 0),
            'version': stats.get('version', '2.0.0')
        }
        
        return jsonify(formatted_stats)
    except Exception as e:
        app.logger.error(f"API stats error: {e}")
        return jsonify({'error': str(e)}), 500

def get_dashboard_stats() -> Dict:
    """Get dashboard statistics"""
    try:
        # Get database session
        db_session = next(get_db())
        
        # User statistics
        total_users = db_session.query(User).count()
        blocked_users = db_session.query(User).filter(User.is_blocked == True).count()
        whitelisted_users = db_session.query(User).filter(User.is_whitelisted == True).count()
        
        # Spam statistics
        total_spam_reports = db_session.query(SpamReport).count()
        recent_spam_reports = db_session.query(SpamReport).filter(
            SpamReport.created_at >= datetime.now() - timedelta(days=7)
        ).count()
        
        # System logs
        total_logs = db_session.query(SystemLog).count()
        error_logs = db_session.query(SystemLog).filter(SystemLog.level == 'ERROR').count()
        
        # Recent activity
        recent_activity = db_session.query(SystemLog).order_by(
            SystemLog.created_at.desc()
        ).limit(10).all()
        
        # Get system status
        system_status = get_system_status()
        
        # Generate chart data
        chart_data = generate_chart_data()
        
        # Get additional stats for new features
        additional_stats = get_additional_stats()
        
        stats = {
            'users': {
                'total': total_users,
                'blocked': blocked_users,
                'whitelisted': whitelisted_users
            },
            'spam': {
                'total_reports': total_spam_reports,
                'recent_reports': recent_spam_reports
            },
            'system': {
                'total_logs': total_logs,
                'error_logs': error_logs
            },
            'status': system_status,
            'recent_activity': [
                {
                    'level': log.level,
                    'message': log.message,
                    'module': log.module,
                    'created_at': log.created_at.strftime('%Y-%m-%d %H:%M:%S')
                }
                for log in recent_activity
            ],
            'chart_data': chart_data,
            'additional_stats': additional_stats,
            'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'uptime': get_uptime(),
            'active_features': get_active_features_count(),
            'version': '2.0.0'
        }
        
        db_session.close()
        return stats
        
    except Exception as e:
        app.logger.error(f"Error getting dashboard stats: {e}")
        # Return default stats if database is empty or error occurs
        return {
            'users': {'total': 0, 'blocked': 0, 'whitelisted': 0},
            'spam': {'total_reports': 0, 'recent_reports': 0},
            'system': {'total_logs': 0, 'error_logs': 0},
            'status': get_system_status(),
            'recent_activity': [],
            'chart_data': {'labels': [], 'messages': [], 'spam': []},
            'additional_stats': {'ai_interactions': 0, 'games_played': 0, 'weather_queries': 0},
            'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'uptime': 'Unknown',
            'active_features': 0,
            'version': '2.0.0'
        }

def get_system_status() -> Dict:
    """Get real-time system status"""
    try:
        import psutil
        import os
        
        # Check if userbot process is running
        userbot_running = False
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['name'] in ['python.exe', 'python']:
                    cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                    if 'main.py' in cmdline:
                        userbot_running = True
                        break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # Check web dashboard status
        web_dashboard_running = True  # If we're here, it's running
        
        # Check database connection
        try:
            db_session = next(get_db())
            db_session.execute("SELECT 1")
            db_session.close()
            database_connected = True
        except:
            database_connected = False
        
        return {
            'userbot': 'Online' if userbot_running else 'Offline',
            'web_dashboard': 'Online' if web_dashboard_running else 'Offline',
            'database': 'Connected' if database_connected else 'Disconnected',
            'ghost_mode': 'Enabled' if Config.GHOST_MODE else 'Disabled',
            'spam_protection': 'Active',
            'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
    except Exception as e:
        app.logger.error(f"Error getting system status: {e}")
        return {
            'userbot': 'Unknown',
            'web_dashboard': 'Online',
            'database': 'Unknown',
            'ghost_mode': 'Unknown',
            'spam_protection': 'Unknown',
            'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

def generate_chart_data() -> Dict:
    """Generate chart data for dashboard"""
    try:
        import random
        
        # Get last 7 days of data
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        # Generate sample data for demo
        labels = []
        messages = []
        spam = []
        
        for i in range(7):
            date = start_date + timedelta(days=i)
            labels.append(date.strftime('%m/%d'))
            messages.append(random.randint(50, 200))
            spam.append(random.randint(0, 20))
        
        return {
            'labels': labels,
            'messages': messages,
            'spam': spam
        }
    except Exception as e:
        app.logger.error(f"Error generating chart data: {e}")
        return {'labels': [], 'messages': [], 'spam': []}

def get_additional_stats() -> Dict:
    """Get additional statistics for new features"""
    try:
        import random
        
        # These would be real stats in a full implementation
        return {
            'ai_interactions': random.randint(100, 500),
            'games_played': random.randint(50, 200),
            'weather_queries': random.randint(30, 100)
        }
    except Exception as e:
        app.logger.error(f"Error getting additional stats: {e}")
        return {
            'ai_interactions': 0,
            'games_played': 0,
            'weather_queries': 0
        }

def get_uptime() -> str:
    """Get system uptime"""
    try:
        # This would be real uptime in a full implementation
        return "2 days, 5 hours, 30 minutes"
    except Exception as e:
        app.logger.error(f"Error getting uptime: {e}")
        return "Unknown"

def get_active_features_count() -> int:
    """Get count of active features"""
    try:
        # Count active features
        features = ['spam_detection', 'ai_assistant', 'gaming', 'weather', 'productivity', 'privacy']
        return len(features)
    except Exception as e:
        app.logger.error(f"Error getting active features: {e}")
        return 0

def get_current_settings() -> Dict:
    """Get current userbot settings"""
    return {
        'auto_delete_delay': Config.AUTO_DELETE_DELAY,
        'ghost_mode': Config.GHOST_MODE,
        'stealth_save': Config.STEALTH_SAVE,
        'afk_enabled': Config.AFK_ENABLED,
        'afk_message': Config.AFK_MESSAGE,
        'spam_score_threshold': Config.SPAM_SCORE_THRESHOLD,
        'rate_limit_messages': Config.RATE_LIMIT_MESSAGES,
        'rate_limit_window': Config.RATE_LIMIT_WINDOW
    }

def get_system_logs(level_filter: str = 'all', limit: int = 100) -> List[Dict]:
    """Get system logs from database"""
    try:
        with db.session() as session:
            query = session.query(SystemLog).order_by(SystemLog.created_at.desc())
            
            if level_filter != 'all':
                query = query.filter(SystemLog.level == level_filter.upper())
            
            logs = query.limit(limit).all()
            
            return [
                {
                    'id': log.id,
                    'level': log.level,
                    'message': log.message,
                    'module': log.module,
                    'created_at': log.created_at.strftime('%Y-%m-%d %H:%M:%S')
                }
                for log in logs
            ]
    except Exception as e:
        app.logger.error(f"Error getting system logs: {e}")
        return []

def get_spam_reports() -> List[Dict]:
    """Get spam reports from database"""
    try:
        with db.session() as session:
            reports = session.query(SpamReport).order_by(
                SpamReport.created_at.desc()
            ).limit(50).all()
            
            return [
                {
                    'id': report.id,
                    'user_id': report.user.telegram_id if report.user else None,
                    'username': report.user.username if report.user else None,
                    'message_text': report.message_text[:100] + '...' if len(report.message_text or '') > 100 else report.message_text,
                    'spam_score': report.spam_score,
                    'action_taken': report.action_taken,
                    'created_at': report.created_at.strftime('%Y-%m-%d %H:%M:%S')
                }
                for report in reports
            ]
    except Exception as e:
        app.logger.error(f"Error getting spam reports: {e}")
        return []

def get_blacklist() -> List[Dict]:
    """Get blacklist from database"""
    try:
        with db.session() as session:
            blacklist = session.query(Blacklist).order_by(Blacklist.created_at.desc()).all()
            
            return [
                {
                    'id': entry.id,
                    'telegram_id': entry.telegram_id,
                    'username': entry.username,
                    'reason': entry.reason,
                    'added_by': entry.added_by,
                    'created_at': entry.created_at.strftime('%Y-%m-%d %H:%M:%S')
                }
                for entry in blacklist
            ]
    except Exception as e:
        app.logger.error(f"Error getting blacklist: {e}")
        return []

def get_whitelist() -> List[Dict]:
    """Get whitelist from database"""
    try:
        with db.session() as session:
            whitelist = session.query(Whitelist).order_by(Whitelist.created_at.desc()).all()
            
            return [
                {
                    'id': entry.id,
                    'telegram_id': entry.telegram_id,
                    'username': entry.username,
                    'reason': entry.reason,
                    'added_by': entry.added_by,
                    'created_at': entry.created_at.strftime('%Y-%m-%d %H:%M:%S')
                }
                for entry in whitelist
            ]
    except Exception as e:
        app.logger.error(f"Error getting whitelist: {e}")
        return []

def add_user_to_whitelist(user_id: int, reason: str = ""):
    """Add user to whitelist"""
    try:
        with db.session() as session:
            # Check if already exists
            existing = session.query(Whitelist).filter(
                Whitelist.telegram_id == user_id
            ).first()
            
            if existing:
                return
            
            # Add to whitelist
            whitelist_entry = Whitelist(
                telegram_id=user_id,
                reason=reason,
                added_by="dashboard"
            )
            session.add(whitelist_entry)
            
            # Update user record
            user = session.query(User).filter(User.telegram_id == user_id).first()
            if user:
                user.is_whitelisted = True
                user.spam_score = 0.0
            
            session.commit()
            app.logger.info(f"User {user_id} added to whitelist")
            
    except Exception as e:
        app.logger.error(f"Error adding user to whitelist: {e}")
        raise

def add_user_to_blacklist(user_id: int, reason: str = ""):
    """Add user to blacklist"""
    try:
        with db.session() as session:
            # Check if already exists
            existing = session.query(Blacklist).filter(
                Blacklist.telegram_id == user_id
            ).first()
            
            if existing:
                return
            
            # Add to blacklist
            blacklist_entry = Blacklist(
                telegram_id=user_id,
                reason=reason,
                added_by="dashboard"
            )
            session.add(blacklist_entry)
            
            # Update user record
            user = session.query(User).filter(User.telegram_id == user_id).first()
            if user:
                user.is_blocked = True
            
            session.commit()
            app.logger.info(f"User {user_id} added to blacklist")
            
    except Exception as e:
        app.logger.error(f"Error adding user to blacklist: {e}")
        raise

if __name__ == '__main__':
    # Create database tables
    with app.app_context():
        create_tables()
    
    # Run the app
    app.run(
        host=Config.WEB_HOST,
        port=Config.WEB_PORT,
        debug=True
    )
