from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.user import User
from app.models.review import Review
from app.models.booking import Booking
from app.models.property import Property
from app.models.guide_package import GuidePackage
from app.schemas.review import ReviewCreateSchema, ReviewSchema
from app.core.dependencies import require_auth
from app.services.notification_service import create_notification

router = APIRouter(prefix="/api/reviews", tags=["Reviews"])

@router.post("", response_model=ReviewSchema, status_code=status.HTTP_201_CREATED)
def api_submit_review(
    data: ReviewCreateSchema,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db)
):
    booking = db.query(Booking).filter(Booking.id == data.booking_id, Booking.user_id == current_user.id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found or not owned by you.")

    if booking.is_reviewed:
        raise HTTPException(status_code=400, detail="This booking has already been reviewed.")

    review = Review(
        booking_id=booking.id,
        user_id=current_user.id,
        service_type=booking.booking_type,
        service_id=booking.service_id,
        rating=data.rating,
        comment=data.comment
    )
    db.add(review)
    booking.is_reviewed = True

    # Update average rating on target service
    if booking.booking_type == "property":
        prop = db.query(Property).filter(Property.id == booking.service_id).first()
        if prop:
            all_revs = db.query(Review).filter(Review.service_type == "property", Review.service_id == prop.id).all()
            total_stars = sum(r.rating for r in all_revs) + data.rating
            prop.reviews_count = len(all_revs) + 1
            prop.rating = round(total_stars / prop.reviews_count, 1)
    elif booking.booking_type == "guide_package":
        pkg = db.query(GuidePackage).filter(GuidePackage.id == booking.service_id).first()
        if pkg:
            all_revs = db.query(Review).filter(Review.service_type == "guide_package", Review.service_id == pkg.id).all()
            total_stars = sum(r.rating for r in all_revs) + data.rating
            pkg.reviews_count = len(all_revs) + 1
            pkg.rating = round(total_stars / pkg.reviews_count, 1)

    db.commit()
    db.refresh(review)

    # Notify provider
    create_notification(
        db=db,
        user_id=booking.provider_id,
        title="New Review Received",
        message=f"{current_user.full_name} left a {data.rating}-star review for '{booking.service_title}'.",
        notification_type="review"
    )

    return review

@router.get("/service/{service_type}/{service_id}", response_model=List[ReviewSchema])
def list_service_reviews(
    service_type: str,
    service_id: int,
    db: Session = Depends(get_db)
):
    return db.query(Review).filter(
        Review.service_type == service_type,
        Review.service_id == service_id
    ).order_by(Review.created_at.desc()).all()
