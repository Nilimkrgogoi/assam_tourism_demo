from sqlalchemy.orm import Session
from typing import Optional, Tuple
from app.models.district import District
from app.models.officer import Officer
from app.models.user import User
from app.models.booking import Booking
from app.models.property import Property
from app.models.guide import Guide
from app.models.guide_package import GuidePackage

def get_district_by_id(db: Session, district_id: int) -> Optional[District]:
    return db.query(District).filter(District.id == district_id).first()

def get_district_by_code(db: Session, code: str) -> Optional[District]:
    return db.query(District).filter(District.code == code.strip().lower()).first()

def find_dto_officer_for_district(db: Session, district_id: int) -> Optional[Officer]:
    """
    Finds the active District Tourism Officer (DTO) appointed for this district.
    """
    officer = db.query(Officer).filter(Officer.district_id == district_id).first()
    if officer:
        return officer
    
    # Fallback: check if a user with role 'dto' is assigned to this district
    dto_user = db.query(User).filter(User.role == "dto", User.district_id == district_id).first()
    if dto_user:
        # Create officer record if missing
        officer = Officer(
            user_id=dto_user.id,
            district_id=district_id,
            designation="District Tourism Officer (DTO)",
            office_phone=dto_user.phone or "0361-2540900",
            jurisdiction=f"District jurisdiction for ID {district_id}"
        )
        db.add(officer)
        db.commit()
        db.refresh(officer)
        return officer
    
    # Global fallback: Kamrup Metro DTO (HQ Guwahati)
    guwahati_dist = db.query(District).filter(District.code == "kamrup-metro").first()
    if guwahati_dist and guwahati_dist.id != district_id:
        return db.query(Officer).filter(Officer.district_id == guwahati_dist.id).first()
    return None

def resolve_booking_provider_and_district(db: Session, booking: Booking) -> Tuple[int, str, int]:
    """
    Identifies the provider (id, name) and statutory district ID for a given booking.
    Returns: (provider_id, provider_name, district_id)
    """
    return (booking.provider_id, booking.provider_name, booking.district_id)
