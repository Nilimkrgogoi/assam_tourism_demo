from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.user import User
from app.models.booking import Booking
from app.schemas.booking import BookingCreateSchema, BookingSchema
from app.core.dependencies import require_auth
from app.services.booking_service import create_booking, get_user_bookings, get_booking_by_id

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])

@router.post("", response_model=BookingSchema, status_code=status.HTTP_201_CREATED)
def api_create_booking(
    data: BookingCreateSchema,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db)
):
    return create_booking(db, current_user, data)

@router.get("/my", response_model=List[BookingSchema])
def api_get_my_bookings(
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db)
):
    return get_user_bookings(db, current_user.id)

@router.get("/{booking_id}", response_model=BookingSchema)
def api_get_booking(
    booking_id: int,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db)
):
    b = get_booking_by_id(db, booking_id)
    if not b:
        raise HTTPException(status_code=404, detail="Booking not found")
    if b.user_id != current_user.id and b.provider_id != current_user.id and current_user.role not in ("admin", "dto"):
        raise HTTPException(status_code=403, detail="Unauthorized to view this booking")
    return b
