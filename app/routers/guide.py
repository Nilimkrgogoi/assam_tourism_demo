from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from app.utils.file_upload import save_uploaded_file_sync
from app.database.session import get_db
from app.models.user import User
from app.models.guide import Guide
from app.models.guide_package import GuidePackage
from app.schemas.guide import GuideCreateSchema, GuideSchema, GuideUpdateSchema
from app.schemas.guide_package import GuidePackageCreateSchema, GuidePackageSchema
from app.schemas.booking import BookingSchema
from app.core.dependencies import require_role
from app.services.registration_service import register_guide_profile
from app.services.guide_service import (
    get_guide_by_user_id, create_guide_package, get_guide_packages
)
from app.services.booking_service import get_provider_bookings
from app.services.notification_service import get_user_notifications

router = APIRouter(prefix="/api/guide", tags=["Guide"])

@router.get("/profile")
def get_my_guide_profile(
    current_user: User = Depends(require_role(["guide", "admin"])),
    db: Session = Depends(get_db)
):
    guide = get_guide_by_user_id(db, current_user.id)
    if not guide:
        return {"has_profile": False, "user": current_user.full_name, "email": current_user.email}
    return {
        "has_profile": True,
        "guide": {
            "id": guide.id,
            "registration_number": guide.registration_number,
            "full_name": guide.full_name,
            "district_id": guide.district_id,
            "district_name": guide.district.name if guide.district else None,
            "languages": guide.languages,
            "experience_years": guide.experience_years,
            "specialization": guide.specialization,
            "areas_covered": guide.areas_covered,
            "status": guide.status,
            "is_verified": guide.is_verified,
            "rejection_reason": guide.rejection_reason
        }
    }

@router.post("/register-profile", response_model=GuideSchema, status_code=status.HTTP_201_CREATED)
def submit_guide_profile(
    data: GuideCreateSchema,
    current_user: User = Depends(require_role(["guide", "admin"])),
    db: Session = Depends(get_db)
):
    return register_guide_profile(db, current_user, data)

@router.get("/packages", response_model=List[GuidePackageSchema])
def list_my_packages(
    current_user: User = Depends(require_role(["guide", "admin"])),
    db: Session = Depends(get_db)
):
    guide = get_guide_by_user_id(db, current_user.id)
    if not guide:
        return []
    return get_guide_packages(db, guide.id)

@router.post("/packages", response_model=GuidePackageSchema, status_code=status.HTTP_201_CREATED)
def add_guide_package(
    data: GuidePackageCreateSchema,
    current_user: User = Depends(require_role(["guide", "admin"])),
    db: Session = Depends(get_db)
):
    guide = get_guide_by_user_id(db, current_user.id)
    if not guide:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please complete your official guide profile before adding packages."
        )
    return create_guide_package(db, guide, data)

@router.get("/dashboard")
def get_guide_dashboard(
    current_user: User = Depends(require_role(["guide", "admin"])),
    db: Session = Depends(get_db)
):
    guide = get_guide_by_user_id(db, current_user.id)
    packages = get_guide_packages(db, guide.id) if guide else []
    bookings = get_provider_bookings(db, current_user.id)
    notifications = get_user_notifications(db, current_user.id)

    approved_pkgs = [p for p in packages if p.status == "approved"]
    pending_pkgs = [p for p in packages if p.status == "pending_dto"]

    return {
        "guide": {
            "id": guide.id if guide else None,
            "full_name": current_user.full_name,
            "registration_number": guide.registration_number if guide else "Not Registered",
            "status": guide.status if guide else "none",
            "district": guide.district.name if guide and guide.district else None
        },
        "stats": {
            "total_packages": len(packages),
            "approved_packages": len(approved_pkgs),
            "pending_packages": len(pending_pkgs),
            "total_bookings": len(bookings),
            "unread_notifications": len([n for n in notifications if not n.is_read])
        },
        "packages": [
            {
                "id": p.id,
                "package_name": p.package_name,
                "destination": p.destination,
                "duration": p.duration,
                "price_per_person": p.price_per_person,
                "status": p.status,
                "rejection_reason": p.rejection_reason
            } for p in packages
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
def upload_guide_package_image(
    file: UploadFile = File(...),
    current_user: User = Depends(require_role(["guide", "admin"]))
):
    """Allows guides to manually upload custom package showcase photos."""
    try:
        url = save_uploaded_file_sync(file, category="guide_images")
        return {"url": url, "filename": file.filename}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image upload failed: {str(e)}")

