from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from app.schemas.district import DistrictSchema

class GrievanceCreateSchema(BaseModel):
    booking_id: Optional[int] = None
    district_id: Optional[int] = None
    provider_name: Optional[str] = None
    service_type: Optional[str] = "property" # 'property', 'guide', 'transport', 'facility', 'other'
    category: str
    description: str

class GrievanceActionSchema(BaseModel):
    status: str # 'investigating', 'resolved', 'escalated', 'other_action'
    dto_decision: str # 'resolved', 'escalate', 'other_action'
    dto_investigation_notes: str
    tourist_notified: bool = True

class GrievanceSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    grievance_number: str
    booking_id: Optional[int] = None
    complainant_id: int
    provider_id: Optional[int] = None
    provider_name: str
    district_id: int
    assigned_dto_id: Optional[int] = None
    category: str
    description: str
    status: str
    dto_investigation_notes: Optional[str] = None
    dto_decision: Optional[str] = None
    tourist_notified: bool
    created_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    district: Optional[DistrictSchema] = None

