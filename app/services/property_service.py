from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from app.models.property import Property
from app.models.district import District
from app.models.user import User
from app.schemas.property import PropertyCreateSchema, PropertyUpdateSchema
from app.utils.helpers import generate_property_reg_no
from app.services.notification_service import create_notification

def get_property_by_id(db: Session, property_id: int) -> Optional[Property]:
    return db.query(Property).filter(Property.id == property_id).first()

def get_properties_by_owner(db: Session, owner_id: int) -> List[Property]:
    return db.query(Property).filter(Property.owner_id == owner_id).order_by(Property.created_at.desc()).all()

def get_approved_properties(
    db: Session,
    district_id: Optional[int] = None,
    property_type: Optional[str] = None,
    theme: Optional[str] = None,
    query_str: Optional[str] = None
) -> List[Property]:
    query = db.query(Property).filter(Property.status == "approved")
    if district_id:
        query = query.filter(Property.district_id == district_id)
    if property_type and property_type != "all":
        query = query.filter(Property.property_type == property_type)
    if theme and theme != "all":
        query = query.filter(Property.theme == theme)
    if query_str:
        q = f"%{query_str.strip()}%"
        query = query.filter(
            (Property.property_name.ilike(q)) |
            (Property.address.ilike(q)) |
            (Property.property_description.ilike(q))
        )
    return query.order_by(Property.rating.desc()).all()

def review_property_by_dto(
    db: Session,
    property_id: int,
    action: str, # 'approve' or 'reject'
    rejection_reason: Optional[str] = None
) -> Property:
    prop = get_property_by_id(db, property_id)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")

    dist = db.query(District).filter(District.id == prop.district_id).first()
    if action == "approve":
        prop.status = "approved"
        prop.rejection_reason = None
        if not prop.registration_number:
            prop.registration_number = generate_property_reg_no(dist.code if dist else "ASM")
        msg = f"Your property '{prop.property_name}' has been APPROVED under the Assam Tourism Act 2024 and is now PUBLISHED."
    else:
        prop.status = "rejected"
        prop.rejection_reason = rejection_reason or "Statutory documents or accommodation inspection did not fulfill tourism criteria."
        msg = f"Your property '{prop.property_name}' was REJECTED by {dist.dto_office_name if dist else 'DTO'}. Reason: {prop.rejection_reason}. You can edit and resubmit."

    db.commit()
    db.refresh(prop)

    create_notification(
        db=db,
        user_id=prop.owner_id,
        title=f"Homestay Application {prop.status.upper()}",
        message=msg,
        notification_type="approval" if action == "approve" else "rejection"
    )

    return prop

def resubmit_property(db: Session, property_id: int, owner_id: int) -> Property:
    prop = get_property_by_id(db, property_id)
    if not prop or prop.owner_id != owner_id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    prop.status = "pending_dto"
    prop.rejection_reason = None
    db.commit()
    db.refresh(prop)
    return prop
