from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.base import Base

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    booking_reference = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    booking_type = Column(String(50), nullable=False) # 'property' or 'guide_package'
    service_id = Column(Integer, nullable=False)
    service_title = Column(String(200), nullable=False)
    provider_id = Column(Integer, nullable=False)
    provider_name = Column(String(150), nullable=False)
    district_id = Column(Integer, ForeignKey("districts.id"), nullable=False)
    start_date = Column(String(50), nullable=False)
    end_date = Column(String(50), nullable=False)
    guests_count = Column(Integer, default=2)
    total_amount = Column(Integer, default=0)
    status = Column(String(50), default="service_used") # 'confirmed', 'service_used', 'cancelled'
    is_reviewed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    tourist = relationship("User", back_populates="bookings")
    district = relationship("District")
    grievances = relationship("Grievance", back_populates="booking")
    reviews = relationship("Review", back_populates="booking")
