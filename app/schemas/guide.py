from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.schemas.district import DistrictSchema

class GuideBase(BaseModel):
    full_name: str
    dob: Optional[str] = None
    gender: Optional[str] = None
    address: Optional[str] = None
    pin_code: Optional[str] = None
    identity_type: Optional[str] = "Aadhaar"
    identity_doc_url: Optional[str] = None
    profile_photo_url: Optional[str] = None
    
    # Registration info
    registration_number: Optional[str] = None
    certificate_doc_url: Optional[str] = None
    validity_date: Optional[str] = None
    issuing_authority: Optional[str] = "Department of Tourism, Government of Assam"
    
    # Professional profile
    languages: str
    experience_years: int = 1
    areas_covered: Optional[str] = None
    specialization: str = "wildlife"

class GuideCreateSchema(GuideBase):
    district_id: int

class GuideUpdateSchema(BaseModel):
    full_name: Optional[str] = None
    dob: Optional[str] = None
    gender: Optional[str] = None
    address: Optional[str] = None
    pin_code: Optional[str] = None
    identity_type: Optional[str] = None
    languages: Optional[str] = None
    experience_years: Optional[int] = None
    areas_covered: Optional[str] = None
    specialization: Optional[str] = None
    profile_photo_url: Optional[str] = None
    certificate_doc_url: Optional[str] = None
    identity_doc_url: Optional[str] = None

class GuideStatusUpdateSchema(BaseModel):
    status: str # 'approved', 'rejected', 'pending_dto'
    rejection_reason: Optional[str] = None

class GuideSchema(GuideBase):
    id: int
    user_id: int
    district_id: int
    status: str
    rejection_reason: Optional[str] = None
    is_verified: bool
    created_at: Optional[datetime] = None
    district: Optional[DistrictSchema] = None

    class Config:
        from_attributes = True
