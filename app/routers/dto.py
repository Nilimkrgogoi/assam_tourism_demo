from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.session import get_db
from app.models.user import User
from app.models.property import Property
from app.models.guide import Guide
from app.models.guide_package import GuidePackage
from app.models.grievance import Grievance
from app.models.officer import Officer
from app.schemas.property import PropertySchema
from app.schemas.guide_package import GuidePackageSchema
from app.schemas.grievance import GrievanceSchema, GrievanceActionSchema
from app.core.dependencies import require_role
from app.services.property_service import review_property_by_dto
from app.services.guide_service import review_package_by_dto
from app.services.grievance_service import dto_investigate_and_decide, get_dto_grievances
from app.services.notification_service import create_notification
from app.services.event_service import (
    create_event as svc_create_event,
    delete_event as svc_delete_event,
    get_events as svc_get_events,
    get_event_by_id as svc_get_event_by_id
)

router = APIRouter(prefix="/api/dto", tags=["DTO - District Tourism Office"])

def get_dto_officer(db: Session, user: User) -> Officer:
    officer = db.query(Officer).filter(Officer.user_id == user.id).first()
    if not officer:
        # Auto-create officer profile if user has role 'dto' or 'admin'
        officer = Officer(
            user_id=user.id,
            district_id=user.district_id or 15, # Default Golaghat
            designation="District Tourism Officer (DTO)",
            office_phone=user.phone or "+91-361-2547102",
            jurisdiction="Assam Tourism Statutory Jurisdiction"
        )
        db.add(officer)
        db.commit()
        db.refresh(officer)
    return officer

@router.get("/dashboard")
def get_dto_dashboard(
    current_user: User = Depends(require_role(["dto", "admin"])),
    db: Session = Depends(get_db)
):
    district_id = current_user.district_id

    prop_query = db.query(Property)
    pkg_query = db.query(GuidePackage)
    grv_query = db.query(Grievance)

    if district_id and current_user.role != "admin":
        prop_query = prop_query.filter(Property.district_id == district_id)
        pkg_query = pkg_query.filter(GuidePackage.district_id == district_id)
        grv_query = grv_query.filter(Grievance.district_id == district_id)

    pending_props = prop_query.filter(Property.status == "pending_dto").all()
    pending_pkgs = pkg_query.filter(GuidePackage.status == "pending_dto").all()
    active_grievances = grv_query.filter(Grievance.status.in_(["investigating", "escalated"])).all()
    approved_props = prop_query.filter(Property.status == "approved").count()
    approved_pkgs = pkg_query.filter(GuidePackage.status == "approved").count()

    district_name = current_user.district.name if current_user.district else "All Districts (State DTO / Admin)"

    return {
        "district": district_name,
        "officer_name": current_user.full_name,
        "stats": {
            "pending_properties": len(pending_props),
            "pending_packages": len(pending_pkgs),
            "active_grievances": len(active_grievances),
            "approved_properties": approved_props,
            "approved_packages": approved_pkgs
        },
        "pending_property_list": [
            {
                "id": p.id,
                "property_name": p.property_name,
                "property_type": p.property_type,
                "owner_name": p.owner.full_name if p.owner else "Owner",
                "district_name": p.district.name if p.district else "Assam",
                "price_per_night": p.price_per_night,
                "created_at": p.created_at.strftime("%Y-%m-%d") if p.created_at else None
            } for p in pending_props[:10]
        ],
        "pending_package_list": [
            {
                "id": p.id,
                "package_name": p.package_name,
                "guide_name": p.guide.full_name if p.guide else "Guide",
                "destination": p.destination,
                "price_per_person": p.price_per_person,
                "created_at": p.created_at.strftime("%Y-%m-%d") if p.created_at else None
            } for p in pending_pkgs[:10]
        ],
        "grievance_list": [
            {
                "id": g.id,
                "grievance_number": g.grievance_number,
                "complainant": g.complainant.full_name if g.complainant else "Tourist",
                "provider_name": g.provider_name,
                "category": g.category,
                "status": g.status,
                "created_at": g.created_at.strftime("%Y-%m-%d") if g.created_at else None
            } for g in active_grievances[:10]
        ]
    }

@router.get("/property-requests", response_model=List[PropertySchema])
def list_property_requests(
    status_filter: Optional[str] = "pending_dto",
    current_user: User = Depends(require_role(["dto", "admin"])),
    db: Session = Depends(get_db)
):
    query = db.query(Property)
    if current_user.district_id and current_user.role != "admin":
        query = query.filter(Property.district_id == current_user.district_id)
    if status_filter and status_filter != "all":
        query = query.filter(Property.status == status_filter)
    return query.order_by(Property.created_at.desc()).all()

@router.post("/properties/{property_id}/review", response_model=PropertySchema)
def review_property(
    property_id: int,
    action: str = Body(..., embed=True), # 'approve' or 'reject'
    rejection_reason: Optional[str] = Body(None, embed=True),
    current_user: User = Depends(require_role(["dto", "admin"])),
    db: Session = Depends(get_db)
):
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    if current_user.role == "dto" and current_user.district_id and prop.district_id != current_user.district_id:
        raise HTTPException(status_code=403, detail="Access denied: property belongs to another district jurisdiction.")
    return review_property_by_dto(db, property_id, action, rejection_reason)

@router.get("/guide-requests", response_model=List[GuidePackageSchema])
def list_guide_requests(
    status_filter: Optional[str] = "pending_dto",
    current_user: User = Depends(require_role(["dto", "admin"])),
    db: Session = Depends(get_db)
):
    query = db.query(GuidePackage)
    if current_user.district_id and current_user.role != "admin":
        query = query.filter(GuidePackage.district_id == current_user.district_id)
    if status_filter and status_filter != "all":
        query = query.filter(GuidePackage.status == status_filter)
    return query.order_by(GuidePackage.created_at.desc()).all()

@router.post("/guide-packages/{package_id}/review", response_model=GuidePackageSchema)
def review_guide_package(
    package_id: int,
    action: str = Body(..., embed=True), # 'approve' or 'reject'
    rejection_reason: Optional[str] = Body(None, embed=True),
    current_user: User = Depends(require_role(["dto", "admin"])),
    db: Session = Depends(get_db)
):
    pkg = db.query(GuidePackage).filter(GuidePackage.id == package_id).first()
    if not pkg:
        raise HTTPException(status_code=404, detail="Package not found")
    if current_user.role == "dto" and current_user.district_id and pkg.district_id != current_user.district_id:
        raise HTTPException(status_code=403, detail="Access denied: guide package belongs to another district jurisdiction.")
    return review_package_by_dto(db, package_id, action, rejection_reason)

@router.get("/grievances", response_model=List[GrievanceSchema])
def list_dto_grievances(
    current_user: User = Depends(require_role(["dto", "admin"])),
    db: Session = Depends(get_db)
):
    dist_id = current_user.district_id if current_user.role != "admin" else None
    return get_dto_grievances(db, dist_id)

@router.post("/grievances/{grievance_id}/investigate", response_model=GrievanceSchema)
def investigate_grievance(
    grievance_id: int,
    data: GrievanceActionSchema,
    current_user: User = Depends(require_role(["dto", "admin"])),
    db: Session = Depends(get_db)
):
    grv = db.query(Grievance).filter(Grievance.id == grievance_id).first()
    if not grv:
        raise HTTPException(status_code=404, detail="Grievance record not found.")
    if current_user.role == "dto" and current_user.district_id and grv.district_id != current_user.district_id:
        raise HTTPException(status_code=403, detail="Access denied: grievance belongs to another district jurisdiction.")
    officer = get_dto_officer(db, current_user)
    return dto_investigate_and_decide(db, grievance_id, officer, data)

@router.get("/events")
def list_dto_events(
    current_user: User = Depends(require_role(["dto", "admin"])),
    db: Session = Depends(get_db)
):
    district_id = current_user.district_id if current_user.role != "admin" else None
    return svc_get_events(district_id=district_id)

@router.post("/events")
def create_dto_event(
    event_data: dict = Body(...),
    current_user: User = Depends(require_role(["dto", "admin"])),
    db: Session = Depends(get_db)
):
    district_id = event_data.get("district_id")
    if not district_id or current_user.role != "admin":
        district_id = current_user.district_id or 15

    dist = current_user.district
    district_name = dist.name if dist else event_data.get("district_name", "Assam")

    event_payload = {
        **event_data,
        "district_id": district_id,
        "district_name": district_name,
        "organizer": event_data.get("organizer") or f"District Tourism Office (DTO), {district_name}",
        "status": "Official DTO Event"
    }

    new_event = svc_create_event(event_payload)
    return {
        "status": "success",
        "message": f"Event '{new_event['title']}' created successfully for {district_name}.",
        "event": new_event
    }

@router.delete("/events/{event_id}")
def delete_dto_event(
    event_id: int,
    current_user: User = Depends(require_role(["dto", "admin"])),
    db: Session = Depends(get_db)
):
    event = svc_get_event_by_id(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    if current_user.role != "admin" and current_user.district_id and event.get("district_id") != current_user.district_id:
        raise HTTPException(status_code=403, detail="You do not have jurisdiction to delete events outside your district.")

    deleted = svc_delete_event(event_id)
    if not deleted:
        raise HTTPException(status_code=400, detail="Could not delete event")

    return {"status": "success", "message": f"Event #{event_id} removed successfully."}
