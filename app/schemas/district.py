from pydantic import BaseModel
from typing import Optional

class DistrictSchema(BaseModel):
    id: int
    code: str
    name: str
    headquarters: Optional[str] = None
    dto_office_name: str

    class Config:
        from_attributes = True
