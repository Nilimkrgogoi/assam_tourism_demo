from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime
from app.models.booking import Booking
from app.models.property import Property
from app.models.guide_package import GuidePackage
from app.models.user import User
from app.schemas.booking import BookingCreateSchema
from app.utils.helpers import generate_booking_ref
from app.services.notification_service import create_notification

def create_booking(db: Session, user: User, data: BookingCreateSchema) -> Booking:
    booking_ref = generate_booking_ref()

    if data.booking_type == "property":
        prop = db.query(Property).filter(Property.id == data.service_id).first()
        if not prop:
            raise HTTPException(status_code=404, detail="Property not found")
        if prop.status != "approved":
            raise HTTPException(status_code=400, detail="This property is currently not approved for public booking.")

        provider_id = prop.owner_id
        provider_name = prop.owner.full_name if prop.owner else "Property Owner"
        service_title = prop.property_name
        district_id = prop.district_id
        total_amount = (prop.price_per_night + prop.taxes_charges) * max(1, data.guests_count)

    elif data.booking_type == "guide_package":
        pkg = db.query(GuidePackage).filter(GuidePackage.id == data.service_id).first()
        if not pkg:
            raise HTTPException(status_code=404, detail="Guide package not found")
        if pkg.status != "approved":
            raise HTTPException(status_code=400, detail="This guide package is currently not approved for booking.")

        provider_id = pkg.guide.user_id
        provider_name = pkg.guide.full_name
        service_title = pkg.package_name
        district_id = pkg.district_id
        total_amount = pkg.price_per_person * max(1, data.guests_count) + pkg.additional_charges

    else:
        raise HTTPException(status_code=400, detail="Invalid booking_type. Must be 'property' or 'guide_package'")

    booking = Booking(
        booking_reference=booking_ref,
        user_id=user.id,
        booking_type=data.booking_type,
        service_id=data.service_id,
        service_title=service_title,
        provider_id=provider_id,
        provider_name=provider_name,
        district_id=district_id,
        start_date=data.start_date,
        end_date=data.end_date,
        guests_count=data.guests_count,
        total_amount=total_amount,
        status="service_used", # Set ready for review / grievance simulation
        is_reviewed=False
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)

    # Notify tourist
    create_notification(
        db=db,
        user_id=user.id,
        title="Booking Confirmed",
        message=f"Your booking {booking_ref} for '{service_title}' has been confirmed! Total: ₹{total_amount:,}.",
        notification_type="booking"
    )

    # Notify provider
    create_notification(
        db=db,
        user_id=provider_id,
        title="New Booking Received",
        message=f"New booking {booking_ref} received for '{service_title}' by {user.full_name}.",
        notification_type="booking"
    )

    return booking

def get_user_bookings(db: Session, user_id: int) -> List[Booking]:
    return db.query(Booking).filter(Booking.user_id == user_id).order_by(Booking.created_at.desc()).all()

def get_provider_bookings(db: Session, provider_id: int) -> List[Booking]:
    return db.query(Booking).filter(Booking.provider_id == provider_id).order_by(Booking.created_at.desc()).all()

def get_booking_by_id(db: Session, booking_id: int) -> Optional[Booking]:
    return db.query(Booking).filter(Booking.id == booking_id).first()

def get_booking_by_ref(db: Session, ref: str) -> Optional[Booking]:
    return db.query(Booking).filter(Booking.booking_reference == ref).first()
