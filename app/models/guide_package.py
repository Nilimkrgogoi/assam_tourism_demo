from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.base import Base

class GuidePackage(Base):
    __tablename__ = "guide_packages"

    id = Column(Integer, primary_key=True, index=True)
    guide_id = Column(Integer, ForeignKey("guides.id"), nullable=False)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=False)

    # Section 2.D: Package / Service Details
    package_name = Column(String(200), nullable=False)
    destination = Column(String(150), nullable=False)
    duration = Column(String(100), nullable=False) # e.g. "2 Days / 1 Night"
    start_point = Column(String(150), nullable=True)
    end_point = Column(String(150), nullable=True)
    min_tourists = Column(Integer, default=1)
    max_tourists = Column(Integer, default=10)
    description = Column(Text, nullable=False)
    activities_included = Column(Text, nullable=True)
    places_covered = Column(Text, nullable=True)
    price_per_person = Column(Integer, nullable=False) # Published price
    additional_charges = Column(Integer, default=0)
    available_dates = Column(String(150), nullable=True)
    available_time = Column(String(100), nullable=True)
    inclusions = Column(Text, nullable=True)
    exclusions = Column(Text, nullable=True)
    cancellation_policy = Column(Text, nullable=True)

    # Section 2.E: Adventure & General Safety Information
    activity_type = Column(String(100), default="Cultural / Wildlife Sightseeing")
    required_age = Column(String(50), nullable=True)
    physical_requirements = Column(String(200), nullable=True)
    safety_instructions = Column(Text, nullable=True)
    required_equipment = Column(String(200), nullable=True)
    emergency_contact = Column(String(100), nullable=True)
    safety_certificate_url = Column(String(255), nullable=True)

    # Section 2.F: Photos
    image_url = Column(String(255), nullable=True) # Primary showcase photo

    # DTO Approval Workflow
    status = Column(String(50), default="pending_dto") # 'pending_dto', 'approved', 'rejected'
    rejection_reason = Column(Text, nullable=True)
    official_license_number = Column(String(100), nullable=True)
    rating = Column(Float, default=5.0)
    reviews_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    guide = relationship("Guide", back_populates="packages")
    district = relationship("District", back_populates="guide_packages")
