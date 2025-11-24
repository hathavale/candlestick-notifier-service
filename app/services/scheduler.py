"""Notification scheduler service."""
import asyncio
from datetime import datetime
from typing import Dict
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.notification import Notification
from app.services.candlestick_analyzer import CandlestickAnalyzer
from app.services.telegram_service import get_telegram_service


class NotificationScheduler:
    """Manages scheduled notifications."""

    def __init__(self):
        """Initialize the scheduler."""
        self.scheduler = AsyncIOScheduler()
        self.analyzer = CandlestickAnalyzer()
        self.telegram_service = get_telegram_service()
        self.jobs = {}  # notification_id -> job

    def start(self):
        """Start the scheduler."""
        if not self.scheduler.running:
            self.scheduler.start()
            print("Notification scheduler started")

    def stop(self):
        """Stop the scheduler."""
        if self.scheduler.running:
            self.scheduler.shutdown()
            print("Notification scheduler stopped")

    async def execute_notification(self, notification_id: int):
        """
        Execute a notification job.

        Args:
            notification_id: ID of the notification to execute
        """
        db = SessionLocal()
        try:
            # Get notification
            notification = db.query(Notification).filter(
                Notification.id == notification_id,
                Notification.active == True
            ).first()

            if not notification:
                print(f"Notification {notification_id} not found or inactive")
                return

            print(f"Executing notification: {notification.name} ({notification.symbol})")

            # Perform analysis
            analysis = self.analyzer.analyze(
                symbol=notification.symbol,
                interval=notification.interval,
                use_rsi=notification.use_rsi,
                use_macd=notification.use_macd,
                use_sma=notification.use_sma,
                use_bb=notification.use_bb,
                use_volume=notification.use_volume,
                use_atr=notification.use_atr
            )

            # Check if we should send notification based on filters
            should_send = True

            if not analysis.get('success'):
                notification.last_status = "error"
                notification.last_error = analysis.get('error', 'Unknown error')
                notification.last_run = datetime.utcnow()
                db.commit()
                return

            # Check direction filter
            if analysis['direction'] not in notification.directions:
                should_send = False
                print(f"Direction {analysis['direction']} not in filter {notification.directions}")

            # Check minimum score
            if notification.min_score is not None and abs(analysis['score']) < abs(notification.min_score):
                should_send = False
                print(f"Score {analysis['score']} below minimum {notification.min_score}")

            # Send notification if conditions met
            if should_send:
                success = await self.telegram_service.send_analysis(
                    notification.chat_id,
                    analysis
                )

                if success:
                    notification.last_status = "success"
                    notification.last_error = None
                    print(f"Notification sent successfully for {notification.symbol}")
                else:
                    notification.last_status = "error"
                    notification.last_error = "Failed to send Telegram message"
                    print(f"Failed to send notification for {notification.symbol}")
            else:
                notification.last_status = "skipped"
                notification.last_error = "Filters not met"

            # Update last run time
            notification.last_run = datetime.utcnow()
            db.commit()

        except Exception as e:
            print(f"Error executing notification {notification_id}: {e}")
            try:
                notification = db.query(Notification).filter(
                    Notification.id == notification_id
                ).first()
                if notification:
                    notification.last_status = "error"
                    notification.last_error = str(e)
                    notification.last_run = datetime.utcnow()
                    db.commit()
            except:
                pass
        finally:
            db.close()

    def schedule_notification(self, notification: Notification):
        """
        Schedule a notification job.

        Args:
            notification: Notification model instance
        """
        # Remove existing job if any
        self.remove_notification(notification.id)

        if not notification.active:
            print(f"Notification {notification.id} is inactive, not scheduling")
            return

        # Create trigger based on schedule type
        if notification.schedule_type == "interval":
            try:
                minutes = int(notification.schedule_value)
                trigger = IntervalTrigger(minutes=minutes)
            except ValueError:
                print(f"Invalid interval value: {notification.schedule_value}")
                return
        elif notification.schedule_type == "cron":
            try:
                trigger = CronTrigger.from_crontab(notification.schedule_value)
            except ValueError as e:
                print(f"Invalid cron expression: {notification.schedule_value} - {e}")
                return
        else:
            print(f"Unknown schedule type: {notification.schedule_type}")
            return

        # Schedule the job
        job = self.scheduler.add_job(
            self.execute_notification,
            trigger=trigger,
            args=[notification.id],
            id=f"notification_{notification.id}",
            replace_existing=True,
            max_instances=1
        )

        self.jobs[notification.id] = job
        print(f"Scheduled notification {notification.id}: {notification.name} ({notification.schedule_type}={notification.schedule_value})")

    def remove_notification(self, notification_id: int):
        """
        Remove a scheduled notification.

        Args:
            notification_id: ID of notification to remove
        """
        job_id = f"notification_{notification_id}"
        if self.scheduler.get_job(job_id):
            self.scheduler.remove_job(job_id)
            if notification_id in self.jobs:
                del self.jobs[notification_id]
            print(f"Removed notification {notification_id}")

    def reload_all_notifications(self):
        """Reload all active notifications from database."""
        db = SessionLocal()
        try:
            notifications = db.query(Notification).filter(
                Notification.active == True
            ).all()

            # Remove all existing jobs
            for notification_id in list(self.jobs.keys()):
                self.remove_notification(notification_id)

            # Schedule all active notifications
            for notification in notifications:
                self.schedule_notification(notification)

            print(f"Reloaded {len(notifications)} active notifications")

        finally:
            db.close()

    def get_scheduled_jobs(self) -> Dict:
        """Get information about scheduled jobs."""
        jobs_info = {}
        for job in self.scheduler.get_jobs():
            jobs_info[job.id] = {
                "next_run": job.next_run_time.isoformat() if job.next_run_time else None,
                "trigger": str(job.trigger)
            }
        return jobs_info


# Singleton instance
_scheduler = None


def get_scheduler() -> NotificationScheduler:
    """Get singleton scheduler instance."""
    global _scheduler
    if _scheduler is None:
        _scheduler = NotificationScheduler()
    return _scheduler
