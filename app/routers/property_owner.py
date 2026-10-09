from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from app.utils.file_upload import save_uploaded_file_sync
from app.database.session import get_db
from app.models.user import User
from app.models.property import Property
from app.schemas.property import PropertyCreateSchema, PropertySchema, PropertyUpdateSchema
from app.schemas.booking import BookingSchema
from app.core.dependencies import require_role
from app.services.registration_service import register_new_property
from app.services.property_service import (
    get_properties_by_owner, get_property_by_id, resubmit_property
)
from app.services.booking_service import get_provider_bookings
from app.services.notification_service import get_user_notifications

router = APIRouter(prefix="/api/property-owner", tags=["Property Owner"])

@router.get("/properties", response_model=List[PropertySchema])
def list_my_properties(
    current_user: User = Depends(require_role(["property_owner", "admin"])),
    db: Session = Depends(get_db)
):
    return get_properties_by_owner(db, current_user.id)

@router.post("/properties", response_model=PropertySchema, status_code=status.HTTP_201_CREATED)
def register_property(
    data: PropertyCreateSchema,
    current_user: User = Depends(require_role(["property_owner", "admin"])),
    db: Session = Depends(get_db)
):
    return register_new_property(db, current_user, data)

@router.post("/properties/{property_id}/resubmit", response_model=PropertySchema)
def api_resubmit_property(
    property_id: int,
    current_user: User = Depends(require_role(["property_owner", "admin"])),
    db: Session = Depends(get_db)
):
    return resubmit_property(db, property_id, current_user.id)

@router.get("/dashboard")
def get_owner_dashboard(
    current_user: User = Depends(require_role(["property_owner", "admin"])),
    db: Session = Depends(get_db)
):
    properties = get_properties_by_owner(db, current_user.id)
    bookings = get_provider_bookings(db, current_user.id)
    notifications = get_user_notifications(db, current_user.id)

    approved_props = [p for p in properties if p.status == "approved"]
    pending_props = [p for p in properties if p.status == "pending_dto"]
    rejected_props = [p for p in properties if p.status == "rejected"]

    return {
        "owner": {
            "id": current_user.id,
            "full_name": current_user.full_name,
            "email": current_user.email,
            "district": current_user.district.name if current_user.district else None
        },
        "stats": {
            "total_properties": len(properties),
            "approved_properties": len(approved_props),
            "pending_properties": len(pending_props),
            "rejected_properties": len(rejected_props),
            "total_bookings": len(bookings),
            "unread_notifications": len([n for n in notifications if not n.is_read])
        },
        "properties": [
            {
                "id": p.id,
                "property_name": p.property_name,
                "property_type": p.property_type,
                "registration_number": p.registration_number,
                "district_name": p.district.name if p.district else None,
                "price_per_night": p.price_per_night,
                "status": p.status,
                "rejection_reason": p.rejection_reason
            } for p in properties
        ],
        "bookings": [
            {
                "id": b.id,
                "booking_reference": b.booking_reference,
                "service_title": b.service_title,
                "guests_count": b.guests_count,
                "total_amount": b.total_amount,
                "status": b.status
            } for b in bookings[:5]
        ]
    }

@router.post("/upload-image")
def upload_property_image(
    file: UploadFile = File(...),
    current_user: User = Depends(require_role(["property_owner", "admin"]))
):
    """Allows property owners to manually upload homestay showcase photos."""
    try:
        url = save_uploaded_file_sync(file, category="property_images")
        return {"url": url, "filename": file.filename}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image upload failed: {str(e)}")

