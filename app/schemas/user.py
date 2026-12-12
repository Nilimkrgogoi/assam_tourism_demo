from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, Literal
from datetime import datetime

class UserRegisterSchema(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=24)
    password: str = Field(..., min_length=6, max_length=72)
    role: Literal["tourist", "guide", "property_owner"] = "tourist"
    district_code: Optional[str] = None # Ignored for tourists, required for guide/owner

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

    model_config = ConfigDict(from_attributes=True)
