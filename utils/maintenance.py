#!/usr/bin/env python3
"""
Background Maintenance System
Handles database cleanup, system health monitoring, and maintenance tasks
"""

import os
import sys
import time
import logging
import threading
from datetime import datetime, timedelta
from pathlib import Path

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import get_db, create_tables
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('maintenance.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class MaintenanceManager:
    def __init__(self):
        self.running = False
        self.db_session = None
        self.cleanup_interval = 3600  # 1 hour
        self.health_check_interval = 300  # 5 minutes
        
    def init_database(self):
        """Initialize database connection"""
        try:
            create_tables()
            self.db_session = next(get_db())
            logger.info("✅ Database connection established")
            return True
        except Exception as e:
            logger.error(f"❌ Database connection failed: {e}")
            return False
    
    def cleanup_old_data(self):
        """Clean up old data from database"""
        try:
            from database.models import Message, SpamReport, SystemEvent
            
            # Clean up old messages (older than 30 days)
            cutoff_date = datetime.now() - timedelta(days=30)
            old_messages = self.db_session.query(Message).filter(
                Message.created_at < cutoff_date
            ).delete()
            
            # Clean up old spam reports (older than 7 days)
            cutoff_date = datetime.now() - timedelta(days=7)
            old_spam_reports = self.db_session.query(SpamReport).filter(
                SpamReport.created_at < cutoff_date
            ).delete()
            
            # Clean up old system events (older than 14 days)
            cutoff_date = datetime.now() - timedelta(days=14)
            old_events = self.db_session.query(SystemEvent).filter(
                SystemEvent.created_at < cutoff_date
            ).delete()
            
            self.db_session.commit()
            
            if old_messages > 0 or old_spam_reports > 0 or old_events > 0:
                logger.info(f"🧹 Cleaned up: {old_messages} messages, {old_spam_reports} spam reports, {old_events} events")
            
        except Exception as e:
            logger.error(f"❌ Cleanup error: {e}")
    
    def check_system_health(self):
        """Check system health and performance"""
        try:
            from database.models import User, Message, SpamReport
            
            # Check database size
            total_users = self.db_session.query(User).count()
            total_messages = self.db_session.query(Message).count()
            total_spam_reports = self.db_session.query(SpamReport).count()
            
            # Check for recent activity
            recent_messages = self.db_session.query(Message).filter(
                Message.created_at > datetime.now() - timedelta(hours=1)
            ).count()
            
            # Log health status
            logger.info(f"📊 System Health: {total_users} users, {total_messages} messages, {total_spam_reports} spam reports")
            logger.info(f"📈 Recent activity: {recent_messages} messages in last hour")
            
            # Check for potential issues
            if total_messages > 100000:
                logger.warning("⚠️ Large message database detected, consider archiving")
            
            if total_spam_reports > 1000:
                logger.warning("⚠️ High spam report count, consider cleanup")
            
        except Exception as e:
            logger.error(f"❌ Health check error: {e}")
    
    def optimize_database(self):
        """Optimize database performance"""
        try:
            # SQLite optimization
            self.db_session.execute("VACUUM")
            self.db_session.execute("ANALYZE")
            self.db_session.commit()
            logger.info("🔧 Database optimized")
        except Exception as e:
            logger.error(f"❌ Database optimization error: {e}")
    
    def backup_database(self):
        """Create database backup"""
        try:
            from shutil import copy2
            from datetime import datetime
            
            backup_dir = Path("backups")
            backup_dir.mkdir(exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = backup_dir / f"userbot_backup_{timestamp}.db"
            
            copy2("userbot.db", backup_file)
            logger.info(f"💾 Database backed up: {backup_file}")
            
            # Clean up old backups (keep last 5)
            backup_files = sorted(backup_dir.glob("userbot_backup_*.db"))
            if len(backup_files) > 5:
                for old_backup in backup_files[:-5]:
                    old_backup.unlink()
                    logger.info(f"🗑️ Removed old backup: {old_backup}")
                    
        except Exception as e:
            logger.error(f"❌ Backup error: {e}")
    
    def cleanup_logs(self):
        """Clean up old log files"""
        try:
            log_files = ["userbot.log", "maintenance.log", "system.log"]
            
            for log_file in log_files:
                if os.path.exists(log_file):
                    # Check file size
                    file_size = os.path.getsize(log_file)
                    if file_size > 10 * 1024 * 1024:  # 10MB
                        # Rotate log file
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        rotated_file = f"{log_file}.{timestamp}"
                        os.rename(log_file, rotated_file)
                        logger.info(f"📄 Rotated log file: {log_file} -> {rotated_file}")
                        
                        # Clean up old rotated logs
                        for old_log in Path(".").glob(f"{log_file}.*"):
                            if old_log.stat().st_mtime < time.time() - 7 * 24 * 3600:  # 7 days
                                old_log.unlink()
                                logger.info(f"🗑️ Removed old log: {old_log}")
                                
        except Exception as e:
            logger.error(f"❌ Log cleanup error: {e}")
    
    def run_maintenance_cycle(self):
        """Run a complete maintenance cycle"""
        logger.info("🔧 Starting maintenance cycle...")
        
        # Cleanup old data
        self.cleanup_old_data()
        
        # Check system health
        self.check_system_health()
        
        # Optimize database
        self.optimize_database()
        
        # Cleanup logs
        self.cleanup_logs()
        
        logger.info("✅ Maintenance cycle completed")
    
    def run_backup_cycle(self):
        """Run backup cycle"""
        logger.info("💾 Starting backup cycle...")
        self.backup_database()
        logger.info("✅ Backup cycle completed")
    
    def maintenance_worker(self):
        """Maintenance worker thread"""
        while self.running:
            try:
                self.run_maintenance_cycle()
                time.sleep(self.cleanup_interval)
            except Exception as e:
                logger.error(f"❌ Maintenance worker error: {e}")
                time.sleep(60)  # Wait 1 minute before retrying
    
    def health_check_worker(self):
        """Health check worker thread"""
        while self.running:
            try:
                self.check_system_health()
                time.sleep(self.health_check_interval)
            except Exception as e:
                logger.error(f"❌ Health check worker error: {e}")
                time.sleep(60)  # Wait 1 minute before retrying
    
    def backup_worker(self):
        """Backup worker thread (runs daily)"""
        while self.running:
            try:
                self.run_backup_cycle()
                time.sleep(24 * 3600)  # 24 hours
            except Exception as e:
                logger.error(f"❌ Backup worker error: {e}")
                time.sleep(3600)  # Wait 1 hour before retrying
    
    def start(self):
        """Start maintenance system"""
        logger.info("🚀 Starting Maintenance System...")
        
        if not self.init_database():
            logger.error("❌ Failed to initialize database")
            return False
        
        self.running = True
        
        # Start worker threads
        maintenance_thread = threading.Thread(target=self.maintenance_worker, daemon=True)
        health_thread = threading.Thread(target=self.health_check_worker, daemon=True)
        backup_thread = threading.Thread(target=self.backup_worker, daemon=True)
        
        maintenance_thread.start()
        health_thread.start()
        backup_thread.start()
        
        logger.info("✅ Maintenance system started")
        
        # Run initial maintenance
        self.run_maintenance_cycle()
        
        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("🛑 Maintenance system shutdown requested")
        finally:
            self.stop()
        
        return True
    
    def stop(self):
        """Stop maintenance system"""
        logger.info("🛑 Stopping Maintenance System...")
        self.running = False
        
        if self.db_session:
            self.db_session.close()
        
        logger.info("✅ Maintenance system stopped")

def main():
    """Main function"""
    maintenance = MaintenanceManager()
    maintenance.start()

if __name__ == "__main__":
    main()
