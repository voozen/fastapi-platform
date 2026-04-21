from datetime import datetime

from pydantic import BaseModel, Field

from app.notifications.model.notification_channel import NotificationChannel
from app.notifications.model.notification_status import NotificationStatus


class NotificationCreate(BaseModel):
    content: str = Field(..., min_length=1, examples=["Treść powiadomienia"])
    channel: NotificationChannel
    recipient: str = Field(
        ...,
        min_length=1,
        description="PUSH: nazwa topicu ntfy (np. 'test' -> http://localhost:8088/test). EMAIL: adres e-mail.",
        examples=["test"],
    )
    scheduled_at: datetime = Field(..., examples=["2026-12-31T15:00:00"])
    timezone: str = Field(..., min_length=1, examples=["Europe/Warsaw"])


class NotificationStatusUpdate(BaseModel):
    status: NotificationStatus


class NotificationResponse(BaseModel):
    id: int
    content: str
    channel: NotificationChannel
    recipient: str
    scheduled_at: datetime
    timezone: str
    status: NotificationStatus
    created_at: datetime
    idempotency_key: str

    model_config = {
        "from_attributes": True
    }
