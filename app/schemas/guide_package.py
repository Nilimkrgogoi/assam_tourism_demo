from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.schemas.district import DistrictSchema

class GuidePackageBase(BaseModel):
    package_name: str
    destination: str
    duration: str
    start_point: Optional[str] = None
    end_point: Optional[str] = None
    min_tourists: int = 1
    max_tourists: int = 10
    description: str
    activities_included: Optional[str] = None
    places_covered: Optional[str] = None
    price_per_person: int
    additional_charges: int = 0
    available_dates: Optional[str] = None
    available_time: Optional[str] = None
    inclusions: Optional[str] = None
    exclusions: Optional[str] = None
    cancellation_policy: Optional[str] = "Cancellation allowed up to 24 hours prior to departure."
    
    # Safety info
    activity_type: Optional[str] = "Cultural / Wildlife Sightseeing"
    required_age: Optional[str] = "All ages"
    physical_requirements: Optional[str] = "Moderate walking capability"
    safety_instructions: Optional[str] = None
    required_equipment: Optional[str] = None
    emergency_contact: Optional[str] = None
    safety_certificate_url: Optional[str] = None
    image_url: Optional[str] = None

class GuidePackageCreateSchema(GuidePackageBase):
    guide_id: Optional[int] = None
    district_id: int

class GuidePackageUpdateSchema(BaseModel):
    package_name: Optional[str] = None
    destination: Optional[str] = None
    duration: Optional[str] = None
    start_point: Optional[str] = None
    end_point: Optional[str] = None
    min_tourists: Optional[int] = None
    max_tourists: Optional[int] = None
    description: Optional[str] = None
    activities_included: Optional[str] = None
    places_covered: Optional[str] = None
    price_per_person: Optional[int] = None
    additional_charges: Optional[int] = None
    available_dates: Optional[str] = None
    available_time: Optional[str] = None
    inclusions: Optional[str] = None
    exclusions: Optional[str] = None
    cancellation_policy: Optional[str] = None
    activity_type: Optional[str] = None
    safety_instructions: Optional[str] = None
    image_url: Optional[str] = None

class GuidePackageStatusUpdateSchema(BaseModel):
    status: str # 'approved', 'rejected', 'pending_dto'
    rejection_reason: Optional[str] = None
    official_license_number: Optional[str] = None

class GuidePackageSchema(GuidePackageBase):
    id: int
    guide_id: int
    district_id: int
    status: str
    rejection_reason: Optional[str] = None
    official_license_number: Optional[str] = None
    rating: float = 5.0
    reviews_count: int = 0
    created_at: Optional[datetime] = None
    district: Optional[DistrictSchema] = None

    class Config:
        from_attributes = True
