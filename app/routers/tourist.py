from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.session import get_db
from app.models.user import User
from app.models.booking import Booking
from app.models.property import Property
from app.models.guide_package import GuidePackage
from app.schemas.booking import BookingSchema
from app.schemas.grievance import GrievanceSchema
from app.schemas.notification import NotificationSchema
from app.core.dependencies import require_role
from app.services.booking_service import get_user_bookings
from app.services.grievance_service import get_tourist_grievances
from app.services.notification_service import get_user_notifications

router = APIRouter(prefix="/api/tourist", tags=["Tourist"])

@router.get("/dashboard")
def get_tourist_dashboard(
    current_user: User = Depends(require_role(["tourist", "admin"])),
    db: Session = Depends(get_db)
):
    bookings = get_user_bookings(db, current_user.id)
    grievances = get_tourist_grievances(db, current_user.id)
    notifications = get_user_notifications(db, current_user.id)

    return {
        "user": {
            "id": current_user.id,
            "full_name": current_user.full_name,
            "email": current_user.email,
            "role": current_user.role
        },
        "stats": {
            "total_bookings": len(bookings),
            "total_grievances": len(grievances),
            "unread_notifications": len([n for n in notifications if not n.is_read])
        },
        "recent_bookings": [
            {
                "id": b.id,
                "booking_reference": b.booking_reference,
                "service_title": b.service_title,
                "booking_type": b.booking_type,
                "provider_name": b.provider_name,
                "start_date": b.start_date,
                "end_date": b.end_date,
                "total_amount": b.total_amount,
                "status": b.status,
                "is_reviewed": b.is_reviewed
            } for b in bookings[:5]
        ],
        "grievances": [
            {
                "id": g.id,
                "grievance_number": g.grievance_number,
                "category": g.category,
                "provider_name": g.provider_name,
                "status": g.status,
                "dto_decision": g.dto_decision,
                "tourist_notified": g.tourist_notified
            } for g in grievances
        ]
    }

@router.get("/bookings", response_model=List[BookingSchema])
def list_tourist_bookings(
    current_user: User = Depends(require_role(["tourist", "admin"])),
    db: Session = Depends(get_db)
):
    return get_user_bookings(db, current_user.id)

@router.get("/grievances", response_model=List[GrievanceSchema])
def list_tourist_grievances(
    current_user: User = Depends(require_role(["tourist", "admin"])),
    db: Session = Depends(get_db)
):
    return get_tourist_grievances(db, current_user.id)

@router.get("/notifications", response_model=List[NotificationSchema])
def list_tourist_notifications(
    current_user: User = Depends(require_role(["tourist", "admin"])),
    db: Session = Depends(get_db)
):
    return get_user_notifications(db, current_user.id)
