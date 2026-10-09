from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.schemas.district import DistrictSchema

class PropertyBase(BaseModel):
    # Section 1.A: Owner Additional Info
    father_spouse_name: Optional[str] = None
    identity_type: Optional[str] = "Aadhaar"
    identity_number: Optional[str] = None
    identity_doc_url: Optional[str] = None
    owner_photo_url: Optional[str] = None

    # Section 1.B: Property Information
    property_name: str
    property_type: str = "homestay"
    property_description: str
    address: str
    pin_code: str
    gps_coordinates: Optional[str] = None
    google_maps_link: Optional[str] = None
    year_established: Optional[int] = None
    theme: Optional[str] = "culture"

    # Section 1.C: Accommodation Details
    total_rooms: int = 4
    room_types: Optional[str] = "Double Deluxe, Standard Stilt"
    number_of_beds: int = 8
    max_guest_capacity: int = 8
    facilities: Optional[str] = "Wi-Fi, Parking, Restaurant, Hot Water, Power Backup"

    # Section 1.D: Pricing & Booking Rules
    price_per_night: int
    taxes_charges: int = 0
    extra_person_charge: int = 500
    check_in_time: Optional[str] = "12:00 PM"
    check_out_time: Optional[str] = "11:00 AM"
    cancellation_policy: Optional[str] = "Free cancellation up to 48 hours before check-in."

    # Section 1.E: Documents & Evidence
    ownership_doc_url: Optional[str] = None
    address_proof_url: Optional[str] = None
    existing_registration_url: Optional[str] = None
    other_permissions_url: Optional[str] = None

    # Section 1.F: Photos
    front_image_url: Optional[str] = None

class PropertyCreateSchema(PropertyBase):
    owner_id: Optional[int] = None
    district_id: int

class PropertyUpdateSchema(BaseModel):
    property_name: Optional[str] = None
    property_type: Optional[str] = None
    property_description: Optional[str] = None
    address: Optional[str] = None
    pin_code: Optional[str] = None
    total_rooms: Optional[int] = None
    number_of_beds: Optional[int] = None
    max_guest_capacity: Optional[int] = None
    facilities: Optional[str] = None
    price_per_night: Optional[int] = None
    check_in_time: Optional[str] = None
    check_out_time: Optional[str] = None
    cancellation_policy: Optional[str] = None
    front_image_url: Optional[str] = None

class PropertyStatusUpdateSchema(BaseModel):
    status: str # 'approved', 'rejected', 'pending_dto'
    rejection_reason: Optional[str] = None
    registration_number: Optional[str] = None

class PropertySchema(PropertyBase):
    id: int
    owner_id: int
    district_id: int
    registration_number: Optional[str] = None
    status: str
    rejection_reason: Optional[str] = None
    rating: float = 4.9
    reviews_count: int = 0
    created_at: Optional[datetime] = None
    district: Optional[DistrictSchema] = None

    class Config:
        from_attributes = True
