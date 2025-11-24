"""Pydantic schemas for notifications."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class NotificationBase(BaseModel):
    """Base notification schema."""
    name: str = Field(..., min_length=1, max_length=100)
    symbol: str = Field(..., min_length=1, max_length=10)
    interval: str = Field(default="5m", pattern="^(1m|5m|15m|60m|1d)$")
    chat_id: str = Field(..., min_length=1)

    schedule_type: str = Field(default="interval", pattern="^(interval|cron)$")
    schedule_value: str = Field(default="5")

    use_rsi: bool = True
    use_macd: bool = True
    use_sma: bool = True
    use_bb: bool = True
    use_volume: bool = True
    use_atr: bool = True

    min_score: Optional[int] = None
    directions: List[str] = ["BULLISH", "BEARISH", "NEUTRAL"]

    active: bool = True


class NotificationCreate(NotificationBase):
    """Schema for creating a notification."""
    pass


class NotificationUpdate(BaseModel):
    """Schema for updating a notification."""
    name: Optional[str] = None
    symbol: Optional[str] = None
    interval: Optional[str] = None
    chat_id: Optional[str] = None
    schedule_type: Optional[str] = None
    schedule_value: Optional[str] = None
    use_rsi: Optional[bool] = None
    use_macd: Optional[bool] = None
    use_sma: Optional[bool] = None
    use_bb: Optional[bool] = None
    use_volume: Optional[bool] = None
    use_atr: Optional[bool] = None
    min_score: Optional[int] = None
    directions: Optional[List[str]] = None
    active: Optional[bool] = None


class NotificationResponse(NotificationBase):
    """Schema for notification response."""
    id: int
    created_at: datetime
    updated_at: datetime
    last_run: Optional[datetime] = None
    last_status: Optional[str] = None
    last_error: Optional[str] = None

    class Config:
        from_attributes = True
