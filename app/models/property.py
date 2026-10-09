from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.base import Base

class Property(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=False)

    # Section 1.A: Owner Additional Information
    father_spouse_name = Column(String(150), nullable=True)
    identity_type = Column(String(50), nullable=True) # Aadhaar, Passport, Voter ID
    identity_number = Column(String(100), nullable=True)
    identity_doc_url = Column(String(255), nullable=True)
    owner_photo_url = Column(String(255), nullable=True)

    # Section 1.B: Property Information
    property_name = Column(String(200), nullable=False)
    property_type = Column(String(50), nullable=False, default="homestay") # hotel, resort, homestay, guest_house, cottage, lodge, other
    property_description = Column(Text, nullable=False)
    address = Column(String(255), nullable=False)
    pin_code = Column(String(20), nullable=False)
    gps_coordinates = Column(String(100), nullable=True)
    google_maps_link = Column(String(255), nullable=True)
    year_established = Column(Integer, nullable=True)
    theme = Column(String(50), default="culture") # wildlife, tea, river, culture

    # Section 1.C: Accommodation Details
    total_rooms = Column(Integer, nullable=False, default=4)
    room_types = Column(String(150), default="Double Deluxe, Standard Stilt") # single, double, deluxe, suite
    number_of_beds = Column(Integer, default=8)
    max_guest_capacity = Column(Integer, nullable=False, default=8)
    facilities = Column(String(255), default="Wi-Fi, Parking, Restaurant, Hot Water, Power Backup")

    # Section 1.D: Pricing & Booking Rules
    price_per_night = Column(Integer, nullable=False) # Base price
    taxes_charges = Column(Integer, default=0)
    extra_person_charge = Column(Integer, default=500)
    check_in_time = Column(String(20), default="12:00 PM")
    check_out_time = Column(String(20), default="11:00 AM")
    cancellation_policy = Column(Text, default="Free cancellation up to 48 hours before check-in.")

    # Section 1.E: Documents & Evidence
    ownership_doc_url = Column(String(255), nullable=True)
    address_proof_url = Column(String(255), nullable=True)
    existing_registration_url = Column(String(255), nullable=True)
    other_permissions_url = Column(String(255), nullable=True)

    # Section 1.F: Property Photographs
    front_image_url = Column(String(255), nullable=True)

    # Statutory Status & DTO Review (Under Assam Tourism Act 2024)
    registration_number = Column(String(100), unique=True, nullable=True) # e.g. ASM-TOUR-2024-GLG-0001
    status = Column(String(50), default="pending_dto") # 'pending_dto', 'approved', 'rejected'
    rejection_reason = Column(Text, nullable=True)
    rating = Column(Float, default=4.9)
    reviews_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    owner = relationship("User", back_populates="properties")
    district = relationship("District", back_populates="properties")
