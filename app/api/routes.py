"""API routes for the application."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.models.notification import Notification
from app.schemas.notification import NotificationCreate, NotificationUpdate, NotificationResponse
from app.services.scheduler import get_scheduler
from app.services.candlestick_analyzer import CandlestickAnalyzer
from app.services.telegram_service import get_telegram_service

router = APIRouter()


@router.get("/notifications", response_model=List[NotificationResponse])
def get_notifications(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all notifications."""
    notifications = db.query(Notification).offset(skip).limit(limit).all()
    return notifications


@router.get("/notifications/{notification_id}", response_model=NotificationResponse)
def get_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific notification."""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    return notification


@router.post("/notifications", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
def create_notification(
    notification: NotificationCreate,
    db: Session = Depends(get_db)
):
    """Create a new notification."""
    # Create notification
    db_notification = Notification(**notification.model_dump())
    db.add(db_notification)
    db.commit()
    db.refresh(db_notification)

    # Schedule it
    scheduler = get_scheduler()
    scheduler.schedule_notification(db_notification)

    return db_notification


@router.put("/notifications/{notification_id}", response_model=NotificationResponse)
def update_notification(
    notification_id: int,
    notification_update: NotificationUpdate,
    db: Session = Depends(get_db)
):
    """Update a notification."""
    # Get existing notification
    db_notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not db_notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    # Update fields
    update_data = notification_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_notification, field, value)

    db_notification.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_notification)

    # Reschedule
    scheduler = get_scheduler()
    scheduler.schedule_notification(db_notification)

    return db_notification


@router.delete("/notifications/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """Delete a notification."""
    db_notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not db_notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    # Remove from scheduler
    scheduler = get_scheduler()
    scheduler.remove_notification(notification_id)

    # Delete from database
    db.delete(db_notification)
    db.commit()

    return None


@router.post("/notifications/{notification_id}/test")
async def test_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """Test a notification immediately."""
    db_notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not db_notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    # Execute notification
    scheduler = get_scheduler()
    await scheduler.execute_notification(notification_id)

    # Refresh to get updated status
    db.refresh(db_notification)

    return {
        "message": "Notification executed",
        "status": db_notification.last_status,
        "error": db_notification.last_error
    }


@router.post("/notifications/{notification_id}/toggle")
def toggle_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """Toggle notification active status."""
    db_notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not db_notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    # Toggle active status
    db_notification.active = not db_notification.active
    db_notification.updated_at = datetime.utcnow()
    db.commit()

    # Update scheduler
    scheduler = get_scheduler()
    if db_notification.active:
        scheduler.schedule_notification(db_notification)
    else:
        scheduler.remove_notification(notification_id)

    return {"active": db_notification.active}


@router.get("/analyze/{symbol}")
def analyze_symbol(
    symbol: str,
    interval: str = "5m",
    use_rsi: bool = True,
    use_macd: bool = True,
    use_sma: bool = True,
    use_bb: bool = True,
    use_volume: bool = True,
    use_atr: bool = True
):
    """Analyze a symbol and return live signal."""
    analyzer = CandlestickAnalyzer()
    result = analyzer.analyze(
        symbol=symbol,
        interval=interval,
        use_rsi=use_rsi,
        use_macd=use_macd,
        use_sma=use_sma,
        use_bb=use_bb,
        use_volume=use_volume,
        use_atr=use_atr
    )

    if not result.get('success'):
        raise HTTPException(status_code=400, detail=result.get('error', 'Analysis failed'))

    return result


@router.get("/scheduler/status")
def get_scheduler_status():
    """Get scheduler status."""
    scheduler = get_scheduler()
    jobs = scheduler.get_scheduled_jobs()

    return {
        "running": scheduler.scheduler.running,
        "jobs_count": len(jobs),
        "jobs": jobs
    }


@router.post("/scheduler/reload")
def reload_scheduler():
    """Reload all notifications in scheduler."""
    scheduler = get_scheduler()
    scheduler.reload_all_notifications()

    return {"message": "Scheduler reloaded"}
