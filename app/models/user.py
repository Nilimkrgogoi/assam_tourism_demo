from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(150), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(150), nullable=False)
    phone = Column(String(50), nullable=True)
    role = Column(String(50), nullable=False, default="tourist") # 'tourist', 'guide', 'property_owner', 'dto', 'admin'
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=True) # Nullable for tourists!
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    district = relationship("District", back_populates="users")
    officer_profile = relationship("Officer", back_populates="user", uselist=False)
    guide_profile = relationship("Guide", back_populates="user", uselist=False)
    properties = relationship("Property", back_populates="owner")
    bookings = relationship("Booking", back_populates="tourist")
    grievances_filed = relationship("Grievance", back_populates="complainant", foreign_keys="Grievance.complainant_id")
    reviews = relationship("Review", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
