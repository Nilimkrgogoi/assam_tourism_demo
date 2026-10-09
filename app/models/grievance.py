from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.base import Base

class Grievance(Base):
    __tablename__ = "grievances"

    id = Column(Integer, primary_key=True, index=True)
    grievance_number = Column(String(50), unique=True, index=True, nullable=False)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False)
    complainant_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Automatic Provider & District Identification
    provider_id = Column(Integer, nullable=False)
    provider_name = Column(String(150), nullable=False)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=False) # Identified District
    assigned_dto_id = Column(Integer, ForeignKey("officers.id"), nullable=True) # Find DTO

    # Grievance Details
    category = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)

    # DTO Statutory Investigation (Under Sections 8 & 9 of Assam Tourism Act 2024)
    status = Column(String(50), default="investigating") # 'investigating', 'resolved', 'escalated', 'other_action'
    dto_investigation_notes = Column(Text, nullable=True)
    dto_decision = Column(String(50), nullable=True) # 'resolved', 'escalate', 'other_action'
    tourist_notified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    resolved_at = Column(DateTime, nullable=True)

    # Relationships
    booking = relationship("Booking", back_populates="grievances")
    complainant = relationship("User", back_populates="grievances_filed", foreign_keys=[complainant_id])
    district = relationship("District", back_populates="grievances")
    assigned_officer = relationship("Officer", back_populates="grievances_assigned", foreign_keys=[assigned_dto_id])
