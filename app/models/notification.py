"""Database models for notifications."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from datetime import datetime
from app.core.database import Base


class Notification(Base):
    """Notification configuration model."""

    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    symbol = Column(String, nullable=False, index=True)
    interval = Column(String, default="5m")  # 1m, 5m, 15m, 60m, 1d
    chat_id = Column(String, nullable=False)

    # Schedule settings
    schedule_type = Column(String, default="interval")  # interval, cron
    schedule_value = Column(String, default="5")  # minutes for interval, cron expression for cron

    # Indicator flags
    use_rsi = Column(Boolean, default=True)
    use_macd = Column(Boolean, default=True)
    use_sma = Column(Boolean, default=True)
    use_bb = Column(Boolean, default=True)
    use_volume = Column(Boolean, default=True)
    use_atr = Column(Boolean, default=True)

    # Filtering
    min_score = Column(Integer, default=None, nullable=True)  # Only notify if score >= this
    directions = Column(JSON, default=["BULLISH", "BEARISH", "NEUTRAL"])  # Which directions to notify

    # Status
    active = Column(Boolean, default=True)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_run = Column(DateTime, nullable=True)
    last_status = Column(String, nullable=True)  # success, error
    last_error = Column(String, nullable=True)

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "symbol": self.symbol,
            "interval": self.interval,
            "chat_id": self.chat_id,
            "schedule_type": self.schedule_type,
            "schedule_value": self.schedule_value,
            "use_rsi": self.use_rsi,
            "use_macd": self.use_macd,
            "use_sma": self.use_sma,
            "use_bb": self.use_bb,
            "use_volume": self.use_volume,
            "use_atr": self.use_atr,
            "min_score": self.min_score,
            "directions": self.directions,
            "active": self.active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "last_status": self.last_status,
            "last_error": self.last_error
        }
