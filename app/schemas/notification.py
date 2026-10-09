from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class NotificationCreateSchema(BaseModel):
    user_id: int
    title: str
    message: str
    notification_type: Optional[str] = "general"

class NotificationSchema(BaseModel):
    id: int
    user_id: int
    title: str
    message: str
    notification_type: str
    is_read: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
