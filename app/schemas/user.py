from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserRegisterSchema(BaseModel):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    password: Optional[str] = "Assam@2024"
    role: str = "tourist" # 'tourist', 'guide', 'property_owner', 'dto'
    district_code: Optional[str] = None # Hidden/ignored for tourists, required for guide/owner

class UserResponseSchema(BaseModel):
    id: int
    full_name: str
    email: str
    phone: Optional[str] = None
    role: str
    district_id: Optional[int] = None
    is_active: bool
    is_verified: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
