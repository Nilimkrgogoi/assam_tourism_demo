from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.schemas.district import DistrictSchema

class OfficerBase(BaseModel):
    designation: Optional[str] = "District Tourism Officer (DTO)"
    office_phone: Optional[str] = None
    jurisdiction: Optional[str] = None

class OfficerCreateSchema(OfficerBase):
    user_id: int
    district_id: int

class OfficerUpdateSchema(BaseModel):
    designation: Optional[str] = None
    office_phone: Optional[str] = None
    jurisdiction: Optional[str] = None

class OfficerSchema(OfficerBase):
    id: int
    user_id: int
    district_id: int
    created_at: Optional[datetime] = None
    district: Optional[DistrictSchema] = None

    class Config:
        from_attributes = True
