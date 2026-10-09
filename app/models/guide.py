from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.base import Base

class Guide(Base):
    __tablename__ = "guides"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=False)

    # Section 2.A: Guide Personal & Contact Information
    full_name = Column(String(150), nullable=False)
    dob = Column(String(50), nullable=True)
    gender = Column(String(20), nullable=True)
    address = Column(String(255), nullable=True)
    pin_code = Column(String(20), nullable=True)
    identity_type = Column(String(50), nullable=True) # Aadhaar, Passport, Voter ID
    identity_doc_url = Column(String(255), nullable=True)
    profile_photo_url = Column(String(255), nullable=True)

    # Section 2.B: Guide Registration Information
    registration_number = Column(String(100), unique=True, nullable=True) # e.g. ASM-GUIDE-2024-GLG-008
    certificate_doc_url = Column(String(255), nullable=True)
    validity_date = Column(String(50), nullable=True)
    issuing_authority = Column(String(100), default="Department of Tourism, Government of Assam")

    # Section 2.C: Professional Guide Profile
    languages = Column(String(200), nullable=False) # e.g. English, Assamese, Hindi, German
    experience_years = Column(Integer, default=1)
    areas_covered = Column(String(255), nullable=True) # e.g. Kaziranga, Majuli, Tezpur
    specialization = Column(String(100), nullable=False) # wildlife, heritage, culture, adventure, nature, photography

    # Statutory Status & Verification
    status = Column(String(50), default="pending_dto") # 'pending_dto', 'approved', 'rejected'
    rejection_reason = Column(Text, nullable=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", back_populates="guide_profile")
    district = relationship("District", back_populates="guides")
    packages = relationship("GuidePackage", back_populates="guide", cascade="all, delete-orphan")
