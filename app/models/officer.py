from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.base import Base

class Officer(Base):
    __tablename__ = "officers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=False)
    designation = Column(String(100), default="District Tourism Officer (DTO)")
    office_phone = Column(String(50), nullable=True)
    jurisdiction = Column(String(150), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", back_populates="officer_profile")
    district = relationship("District", back_populates="officers")
    grievances_assigned = relationship("Grievance", back_populates="assigned_officer", foreign_keys="Grievance.assigned_dto_id")
