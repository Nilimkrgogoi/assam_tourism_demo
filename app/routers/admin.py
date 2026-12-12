from fastapi import APIRouter, Depends, HTTPException, Body, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, EmailStr

from app.database.session import get_db
from app.models.district import District
from app.models.user import User
from app.models.officer import Officer
from app.models.property import Property
from app.models.guide import Guide
from app.models.guide_package import GuidePackage
from app.models.booking import Booking
from app.models.grievance import Grievance
from app.models.review import Review
from app.models.notification import Notification

from app.schemas.district import DistrictSchema
from app.schemas.user import UserResponseSchema
from app.core.dependencies import require_role
from app.core.security import get_password_hash

router = APIRouter(prefix="/api/admin", tags=["Admin & Super Admin"])

class CreateDTOOfficerRequest(BaseModel):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    district_id: int
    password: str
    designation: Optional[str] = "District Tourism Officer (DTO)"
    jurisdiction: Optional[str] = None

@router.get("/districts", response_model=List[DistrictSchema])
def list_all_districts(db: Session = Depends(get_db)):
    return db.query(District).order_by(District.name.asc()).all()

@router.get("/users", response_model=List[UserResponseSchema])
def list_all_users(
    current_user: User = Depends(require_role(["admin", "super_admin"])),
    db: Session = Depends(get_db)
):
    return db.query(User).order_by(User.id.asc()).all()

@router.post("/dto-officers")
def create_dto_officer(
    data: CreateDTOOfficerRequest,
    current_user: User = Depends(require_role(["super_admin", "admin"])),
    db: Session = Depends(get_db)
):
    email_clean = data.email.lower().strip()
    existing_user = db.query(User).filter(User.email == email_clean).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User account with email '{data.email}' already exists."
        )

    district = db.query(District).filter(District.id == data.district_id).first()
    if not district:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"District with ID {data.district_id} was not found."
        )

    if len(data.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 6 characters long."
        )

    # Create the user account with role dto
    user = User(
        email=email_clean,
        hashed_password=get_password_hash(data.password),
        full_name=data.full_name.strip(),
        phone=data.phone.strip() if data.phone else None,
        role="dto",
        district_id=district.id,
        is_active=True,
        is_verified=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Create statutory Officer profile
    officer = Officer(
        user_id=user.id,
        district_id=district.id,
        designation=data.designation.strip() if data.designation else "District Tourism Officer (DTO)",
        office_phone=data.phone.strip() if data.phone else district.dto_phone,
        jurisdiction=data.jurisdiction.strip() if data.jurisdiction else f"{district.name} District Tourism Jurisdiction",
    )
    db.add(officer)
    db.commit()
    db.refresh(officer)

    return {
        "message": f"DTO Officer credentials for {district.name} successfully created.",
        "user_id": user.id,
        "officer_id": officer.id,
        "email": user.email,
        "full_name": user.full_name,
        "district_id": district.id,
        "district_name": district.name,
        "district_code": district.code,
        "role": user.role
    }

@router.get("/dto-officers")
def list_dto_officers(
    current_user: User = Depends(require_role(["super_admin", "admin"])),
    db: Session = Depends(get_db)
):
    dto_users = db.query(User).filter(User.role == "dto").order_by(User.id.asc()).all()
    results = []
    for u in dto_users:
        officer = db.query(Officer).filter(Officer.user_id == u.id).first()
        dist = u.district
        
        # Pending workload counts for this district
        p_count = db.query(Property).filter(Property.district_id == u.district_id, Property.status == "pending_dto").count() if u.district_id else 0
        pkg_count = db.query(GuidePackage).filter(GuidePackage.district_id == u.district_id, GuidePackage.status == "pending_dto").count() if u.district_id else 0
        grv_count = db.query(Grievance).filter(Grievance.district_id == u.district_id, Grievance.status.in_(["investigating", "escalated"])).count() if u.district_id else 0
        
        results.append({
            "user_id": u.id,
            "officer_id": officer.id if officer else None,
            "full_name": u.full_name,
            "email": u.email,
            "phone": u.phone or (officer.office_phone if officer else ""),
            "district_id": u.district_id,
            "district_name": dist.name if dist else "Statewide / Unassigned",
            "district_code": dist.code if dist else "N/A",
            "designation": officer.designation if officer else "District Tourism Officer (DTO)",
            "jurisdiction": officer.jurisdiction if officer else (dist.name if dist else ""),
            "is_active": u.is_active,
            "pending_properties": p_count,
            "pending_packages": pkg_count,
            "active_grievances": grv_count,
            "created_at": u.created_at.strftime("%Y-%m-%d %H:%M") if u.created_at else None
        })
    return results

@router.post("/users/{user_id}/reset-password")
def reset_user_password(
    user_id: int,
    new_password: str = Body(..., embed=True),
    current_user: User = Depends(require_role(["super_admin"])),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if len(new_password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters long")
    user.hashed_password = get_password_hash(new_password)
    db.commit()
    return {"message": f"Password for user {user.email} was reset successfully"}

@router.post("/users/{user_id}/role", response_model=UserResponseSchema)
def update_user_role(
    user_id: int,
    new_role: str = Body(..., embed=True),
    current_user: User = Depends(require_role(["super_admin"])),
    db: Session = Depends(get_db)
):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    allowed_roles = {"tourist", "guide", "property_owner", "dto", "admin", "super_admin"}
    if new_role not in allowed_roles:
        raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of {allowed_roles}")
    target.role = new_role
    db.commit()
    db.refresh(target)
    return target

@router.post("/users/{user_id}/toggle-active", response_model=UserResponseSchema)
def toggle_user_active(
    user_id: int,
    current_user: User = Depends(require_role(["super_admin", "admin"])),
    db: Session = Depends(get_db)
):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    target.is_active = not target.is_active
    db.commit()
    db.refresh(target)
    return target

@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    current_user: User = Depends(require_role(["super_admin"])),
    db: Session = Depends(get_db)
):
    if current_user.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot delete your own super admin account")
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(target)
    db.commit()
    return {"message": f"User {user_id} deleted successfully"}

@router.get("/system-stats")
def get_system_stats(
    current_user: User = Depends(require_role(["admin", "super_admin"])),
    db: Session = Depends(get_db)
):
    return {
        "total_districts": db.query(District).count(),
        "total_users": db.query(User).count(),
        "super_admins": db.query(User).filter(User.role == "super_admin").count(),
        "dto_officers": db.query(User).filter(User.role == "dto").count(),
        "total_properties": db.query(Property).count(),
        "approved_properties": db.query(Property).filter(Property.status == "approved").count(),
        "pending_properties": db.query(Property).filter(Property.status == "pending_dto").count(),
        "total_guides": db.query(Guide).count(),
        "total_packages": db.query(GuidePackage).count(),
        "approved_packages": db.query(GuidePackage).filter(GuidePackage.status == "approved").count(),
        "total_bookings": db.query(Booking).count(),
        "total_grievances": db.query(Grievance).count(),
        "active_grievances": db.query(Grievance).filter(Grievance.status.in_(["investigating", "escalated"])).count(),
        "resolved_grievances": db.query(Grievance).filter(Grievance.status == "resolved").count()
    }

@router.get("/properties")
def list_all_properties(
    current_user: User = Depends(require_role(["super_admin", "admin"])),
    db: Session = Depends(get_db)
):
    props = db.query(Property).order_by(Property.id.desc()).all()
    return [
        {
            "id": p.id,
            "registration_number": p.registration_number or "PENDING",
            "property_name": p.property_name,
            "property_type": p.property_type,
            "owner_name": p.owner.full_name if p.owner else "N/A",
            "owner_email": p.owner.email if p.owner else "N/A",
            "district_name": p.district.name if p.district else "N/A",
            "address": p.address,
            "total_rooms": p.total_rooms,
            "price_per_night": p.price_per_night,
            "status": p.status,
            "rejection_reason": p.rejection_reason,
            "rating": p.rating,
            "created_at": p.created_at.strftime("%Y-%m-%d") if p.created_at else None
        }
        for p in props
    ]

@router.get("/guide-packages")
def list_all_guide_packages(
    current_user: User = Depends(require_role(["super_admin", "admin"])),
    db: Session = Depends(get_db)
):
    pkgs = db.query(GuidePackage).order_by(GuidePackage.id.desc()).all()
    return [
        {
            "id": p.id,
            "official_license_number": p.official_license_number or "PENDING",
            "package_name": p.package_name,
            "guide_name": p.guide.full_name if p.guide else "N/A",
            "district_name": p.district.name if p.district else "N/A",
            "destination": p.destination,
            "duration": p.duration,
            "price_per_person": p.price_per_person,
            "status": p.status,
            "rejection_reason": p.rejection_reason,
            "rating": p.rating,
            "created_at": p.created_at.strftime("%Y-%m-%d") if p.created_at else None
        }
        for p in pkgs
    ]

@router.get("/bookings")
def list_all_bookings(
    current_user: User = Depends(require_role(["super_admin", "admin"])),
    db: Session = Depends(get_db)
):
    bookings = db.query(Booking).order_by(Booking.id.desc()).all()
    return [
        {
            "id": b.id,
            "booking_reference": b.booking_reference,
            "tourist_name": b.tourist.full_name if b.tourist else "N/A",
            "tourist_email": b.tourist.email if b.tourist else "N/A",
            "booking_type": b.booking_type,
            "service_title": b.service_title,
            "provider_name": b.provider_name,
            "district_name": b.district.name if b.district else "N/A",
            "start_date": b.start_date,
            "end_date": b.end_date,
            "guests_count": b.guests_count,
            "total_amount": b.total_amount,
            "status": b.status,
            "is_reviewed": b.is_reviewed,
            "created_at": b.created_at.strftime("%Y-%m-%d") if b.created_at else None
        }
        for b in bookings
    ]

@router.get("/grievances")
def list_all_grievances(
    current_user: User = Depends(require_role(["super_admin", "admin"])),
    db: Session = Depends(get_db)
):
    grvs = db.query(Grievance).order_by(Grievance.id.desc()).all()
    return [
        {
            "id": g.id,
            "grievance_number": g.grievance_number,
            "booking_id": g.booking_id,
            "complainant_name": g.complainant.full_name if g.complainant else "N/A",
            "provider_name": g.provider_name,
            "district_name": g.district.name if g.district else "N/A",
            "assigned_dto": g.assigned_officer.designation if g.assigned_officer else "Unassigned",
            "category": g.category,
            "description": g.description,
            "status": g.status,
            "dto_decision": g.dto_decision,
            "dto_investigation_notes": g.dto_investigation_notes,
            "tourist_notified": g.tourist_notified,
            "created_at": g.created_at.strftime("%Y-%m-%d") if g.created_at else None
        }
        for g in grvs
    ]

@router.get("/reviews")
def list_all_reviews(
    current_user: User = Depends(require_role(["super_admin", "admin"])),
    db: Session = Depends(get_db)
):
    reviews = db.query(Review).order_by(Review.id.desc()).all()
    return [
        {
            "id": r.id,
            "user_name": r.user.full_name if r.user else "N/A",
            "booking_id": r.booking_id,
            "service_type": r.service_type,
            "service_id": r.service_id,
            "rating": r.rating,
            "comment": r.comment,
            "created_at": r.created_at.strftime("%Y-%m-%d") if r.created_at else None
        }
        for r in reviews
    ]

# Raw Database Explorer: view any table directly
@router.get("/db/tables")
def get_database_tables(
    current_user: User = Depends(require_role(["super_admin"])),
    db: Session = Depends(get_db)
):
    result = db.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;"))
    table_names = [r[0] for r in result.fetchall()]
    overview = []
    for tbl in table_names:
        quoted_tbl = f'"{tbl.replace(chr(34), "")}"'
        cnt = db.execute(text(f"SELECT COUNT(*) FROM {quoted_tbl}")).scalar()
        col_res = db.execute(text(f"PRAGMA table_info({quoted_tbl})")).fetchall()
        cols = [c[1] for c in col_res]
        overview.append({
            "name": tbl,
            "row_count": cnt,
            "columns": cols
        })
    return {"tables": overview}

@router.get("/db/table/{table_name}")
def get_table_data(
    table_name: str,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    search: Optional[str] = None,
    current_user: User = Depends(require_role(["super_admin"])),
    db: Session = Depends(get_db)
):
    result = db.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"))
    valid_tables = {r[0] for r in result.fetchall()}
    if table_name not in valid_tables:
        raise HTTPException(status_code=404, detail=f"Table '{table_name}' does not exist in database")

    quoted_tbl = f'"{table_name.replace(chr(34), "")}"'
    col_res = db.execute(text(f"PRAGMA table_info({quoted_tbl})")).fetchall()
    columns = [c[1] for c in col_res]
    total_count = db.execute(text(f"SELECT COUNT(*) FROM {quoted_tbl}")).scalar()

    query_str = f"SELECT * FROM {quoted_tbl}"
    params: Dict[str, Any] = {"limit": limit, "offset": offset}
    
    if search and search.strip():
        text_cols = [c[1] for c in col_res if "char" in str(c[2]).lower() or "text" in str(c[2]).lower() or str(c[2]).lower() == ""]
        if text_cols:
            clauses = [f'"{col.replace(chr(34), "")}" LIKE :search' for col in text_cols]
            query_str += " WHERE " + " OR ".join(clauses)
            params["search"] = f"%{search.strip()}%"

    query_str += " LIMIT :limit OFFSET :offset"
    rows_res = db.execute(text(query_str), params)
    
    rows = []
    for r in rows_res.fetchall():
        row_dict = {}
        for col, val in zip(columns, r):
            if col == "hashed_password":
                row_dict[col] = "[PROTECTED BCRYPT HASH]"
            else:
                row_dict[col] = str(val) if val is not None else None
        rows.append(row_dict)

    return {
        "table_name": table_name,
        "total_count": total_count,
        "limit": limit,
        "offset": offset,
        "columns": columns,
        "rows": rows
    }

