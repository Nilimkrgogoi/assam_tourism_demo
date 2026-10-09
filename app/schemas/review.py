from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ReviewCreateSchema(BaseModel):
    booking_id: int
    rating: int = Field(..., ge=1, le=5)
    comment: str

class ReviewSchema(BaseModel):
    id: int
    booking_id: int
    user_id: int
    service_type: str
    service_id: int
    rating: int
    comment: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
