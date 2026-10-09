from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.base import Base

class District(Base):
    __tablename__ = "districts"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False) # e.g. 'golaghat', 'majuli', 'kamrup-metro'
    name = Column(String(100), nullable=False) # e.g. 'Golaghat'
    headquarters = Column(String(100), nullable=True) # e.g. 'Golaghat'
    dto_office_name = Column(String(150), nullable=False) # e.g. 'District Tourism Office, Golaghat'
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    users = relationship("User", back_populates="district")
    officers = relationship("Officer", back_populates="district")
    properties = relationship("Property", back_populates="district")
    guides = relationship("Guide", back_populates="district")
    guide_packages = relationship("GuidePackage", back_populates="district")
    grievances = relationship("Grievance", back_populates="district")
