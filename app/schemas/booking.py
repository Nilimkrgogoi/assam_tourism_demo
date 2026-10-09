from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.schemas.district import DistrictSchema

class BookingCreateSchema(BaseModel):
    booking_type: str # 'property' or 'guide_package'
    service_id: int
    start_date: str
    end_date: str
    guests_count: int = 1

class BookingSchema(BaseModel):
    id: int
    booking_reference: str
    user_id: int
    booking_type: str
    service_id: int
    service_title: str
    provider_id: int
    provider_name: str
    district_id: int
    start_date: str
    end_date: str
    guests_count: int
    total_amount: int
    status: str
    is_reviewed: bool
    created_at: Optional[datetime] = None
    district: Optional[DistrictSchema] = None

    class Config:
        from_attributes = True
