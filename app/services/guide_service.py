from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from app.models.guide import Guide
from app.models.guide_package import GuidePackage
from app.models.district import District
from app.schemas.guide_package import GuidePackageCreateSchema, GuidePackageUpdateSchema
from app.utils.helpers import generate_guide_reg_no
from app.services.notification_service import create_notification

def get_guide_by_user_id(db: Session, user_id: int) -> Optional[Guide]:
    return db.query(Guide).filter(Guide.user_id == user_id).first()

def get_guide_by_id(db: Session, guide_id: int) -> Optional[Guide]:
    return db.query(Guide).filter(Guide.id == guide_id).first()

def create_guide_package(db: Session, guide: Guide, data: GuidePackageCreateSchema) -> GuidePackage:
    district = db.query(District).filter(District.id == data.district_id).first()
    if not district:
        district_id = guide.district_id
    else:
        district_id = district.id

    pkg = GuidePackage(
        guide_id=guide.id,
        district_id=district_id,
        package_name=data.package_name,
        destination=data.destination,
        duration=data.duration,
        start_point=data.start_point,
        end_point=data.end_point,
        min_tourists=data.min_tourists,
        max_tourists=data.max_tourists,
        description=data.description,
        activities_included=data.activities_included,
        places_covered=data.places_covered,
        price_per_person=data.price_per_person,
        additional_charges=data.additional_charges,
        available_dates=data.available_dates,
        available_time=data.available_time,
        inclusions=data.inclusions,
        exclusions=data.exclusions,
        cancellation_policy=data.cancellation_policy,
        activity_type=data.activity_type,
        required_age=data.required_age,
        physical_requirements=data.physical_requirements,
        safety_instructions=data.safety_instructions,
        required_equipment=data.required_equipment,
        emergency_contact=data.emergency_contact,
        safety_certificate_url=data.safety_certificate_url,
        image_url=data.image_url,
        status="pending_dto", # Under DTO review per statutory workflow
        rating=5.0,
        reviews_count=0
    )
    db.add(pkg)
    db.commit()
    db.refresh(pkg)

    # Notify guide
    dist = db.query(District).filter(District.id == district_id).first()
    create_notification(
        db=db,
        user_id=guide.user_id,
        title="Package Submitted to DTO",
        message=f"Guide package '{pkg.package_name}' has been routed to {dist.dto_office_name if dist else 'DTO'} for statutory approval.",
        notification_type="package"
    )

    return pkg

def get_guide_packages(db: Session, guide_id: int, status_filter: Optional[str] = None) -> List[GuidePackage]:
    query = db.query(GuidePackage).filter(GuidePackage.guide_id == guide_id)
    if status_filter:
        query = query.filter(GuidePackage.status == status_filter)
    return query.order_by(GuidePackage.created_at.desc()).all()

def get_package_by_id(db: Session, package_id: int) -> Optional[GuidePackage]:
    return db.query(GuidePackage).filter(GuidePackage.id == package_id).first()

def get_approved_packages(
    db: Session,
    district_id: Optional[int] = None,
    query_str: Optional[str] = None
) -> List[GuidePackage]:
    query = db.query(GuidePackage).filter(GuidePackage.status == "approved")
    if district_id:
        query = query.filter(GuidePackage.district_id == district_id)
    if query_str:
        q = f"%{query_str.strip()}%"
        query = query.filter(
            (GuidePackage.package_name.ilike(q)) |
            (GuidePackage.destination.ilike(q)) |
            (GuidePackage.description.ilike(q)) |
            (GuidePackage.places_covered.ilike(q))
        )
    return query.all()

def review_package_by_dto(
    db: Session,
    package_id: int,
    action: str, # 'approve' or 'reject'
    rejection_reason: Optional[str] = None
) -> GuidePackage:
    pkg = get_package_by_id(db, package_id)
    if not pkg:
        raise HTTPException(status_code=404, detail="Package not found")

    dist = db.query(District).filter(District.id == pkg.district_id).first()
    if action == "approve":
        pkg.status = "approved"
        pkg.rejection_reason = None
        if not pkg.official_license_number:
            pkg.official_license_number = generate_guide_reg_no(dist.code if dist else "ASM")
        msg = f"Your guide package '{pkg.package_name}' has been APPROVED by {dist.dto_office_name if dist else 'DTO'} and is now PUBLISHED for tourists."
    else:
        pkg.status = "rejected"
        pkg.rejection_reason = rejection_reason or "Does not meet statutory safety or verification requirements."
        msg = f"Your guide package '{pkg.package_name}' was REJECTED by {dist.dto_office_name if dist else 'DTO'}. Reason: {pkg.rejection_reason}. You may modify and resubmit."

    db.commit()
    db.refresh(pkg)

    create_notification(
        db=db,
        user_id=pkg.guide.user_id,
        title=f"Package {pkg.status.upper()}",
        message=msg,
        notification_type="approval" if action == "approve" else "rejection"
    )

    return pkg
