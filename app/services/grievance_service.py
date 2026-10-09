from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime, timezone
from app.models.grievance import Grievance
from app.models.booking import Booking
from app.models.officer import Officer
from app.models.district import District
from app.models.user import User
from app.schemas.grievance import GrievanceCreateSchema, GrievanceActionSchema
from app.utils.helpers import generate_grievance_no
from app.services.routing_service import find_dto_officer_for_district
from app.services.notification_service import create_notification

def file_grievance(db: Session, tourist: User, data: GrievanceCreateSchema) -> Grievance:
    """
    Files a grievance following the statutory workflow:
    Booking / Incident -> Identify Provider -> Identify District -> Find DTO -> DTO Investigation
    """
    booking = None
    if data.booking_id:
        booking = db.query(Booking).filter(
            Booking.id == data.booking_id,
            Booking.user_id == tourist.id
        ).first()

        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking record not found or does not belong to your account."
            )
        provider_id = booking.provider_id
        provider_name = booking.provider_name
        district_id = booking.district_id
    else:
        # Direct Grievance without prior portal booking
        if not data.district_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="District must be selected when filing a direct grievance."
            )
        district = db.query(District).filter(District.id == data.district_id).first()
        if not district:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Selected district was not found."
            )

        provider_name = data.provider_name.strip() if data.provider_name else "Tourism Service Provider"
        district_id = district.id
        provider_id = 0

        # Create incident booking record to satisfy statutory schema & foreign key
        from app.utils.helpers import generate_booking_ref
        booking = Booking(
            booking_reference=generate_booking_ref(),
            user_id=tourist.id,
            booking_type=data.service_type or "property",
            service_id=0,
            service_title=f"{provider_name} - {data.category}",
            provider_id=0,
            provider_name=provider_name,
            district_id=district_id,
            start_date=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            end_date=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            guests_count=1,
            total_amount=0,
            status="service_dispute",
            is_reviewed=False
        )
        db.add(booking)
        db.commit()
        db.refresh(booking)

    # 1. IDENTIFY DISTRICT
    district = db.query(District).filter(District.id == district_id).first()
    district_code = district.code if district else "ASM"

    # 2. FIND DTO
    officer = find_dto_officer_for_district(db, district_id)
    assigned_dto_id = officer.id if officer else None

    # 3. Generate Grievance Reference (Section 8 Act 2024 format)
    grievance_num = generate_grievance_no(district_code)

    grievance = Grievance(
        grievance_number=grievance_num,
        booking_id=booking.id,
        complainant_id=tourist.id,
        provider_id=provider_id,
        provider_name=provider_name,
        district_id=district_id,
        assigned_dto_id=assigned_dto_id,
        category=data.category,
        description=data.description,
        status="investigating",
        tourist_notified=False
    )
    db.add(grievance)
    db.commit()
    db.refresh(grievance)

    # Step: NOTIFY TOURIST OF GRIEVANCE REGISTRATION & STATUTORY ROUTING
    dto_title = district.dto_office_name if district else "District Tourism Office"
    create_notification(
        db=db,
        user_id=tourist.id,
        title=f"Grievance Lodged: {grievance_num}",
        message=f"Your grievance against '{provider_name}' has been routed to {dto_title} for investigation under Section 8 of the Assam Tourism Act.",
        notification_type="grievance"
    )

    # Step: NOTIFY ASSIGNED DTO
    if officer and officer.user_id:
        create_notification(
            db=db,
            user_id=officer.user_id,
            title=f"New Grievance Escalated: {grievance_num}",
            message=f"New complaint filed by {tourist.full_name} regarding '{booking.service_title}' ({provider_name}). Investigation required under Act 2024.",
            notification_type="grievance"
        )

    return grievance


def dto_investigate_and_decide(
    db: Session,
    grievance_id: int,
    officer: Officer,
    action_data: GrievanceActionSchema
) -> Grievance:
    """
    DTO statutory investigation:
    DTO Investigation -> (Resolved / Escalate / Other action) -> Tourist Notified
    """
    grv = db.query(Grievance).filter(Grievance.id == grievance_id).first()
    if not grv:
        raise HTTPException(status_code=404, detail="Grievance record not found.")

    decision = action_data.dto_decision.lower()
    if decision not in ("resolved", "escalate", "other_action"):
        decision = "resolved"

    status_mapping = {
        "resolved": "resolved",
        "escalate": "escalated",
        "other_action": "other_action"
    }

    grv.status = status_mapping.get(decision, "resolved")
    grv.dto_decision = decision
    grv.dto_investigation_notes = action_data.dto_investigation_notes
    grv.tourist_notified = True
    grv.resolved_at = datetime.now(timezone.utc)
    if not grv.assigned_dto_id:
        grv.assigned_dto_id = officer.id

    db.commit()
    db.refresh(grv)

    # Step: TOURIST NOTIFIED OF OUTCOME
    decision_labels = {
        "resolved": "RESOLVED by DTO",
        "escalate": "ESCALATED to Directorate of Tourism",
        "other_action": "STATUTORY ENFORCEMENT ACTION Initiated"
    }
    label = decision_labels.get(decision, "RESOLVED")

    create_notification(
        db=db,
        user_id=grv.complainant_id,
        title=f"Grievance {grv.grievance_number} - {label}",
        message=f"DTO Determination: {grv.dto_investigation_notes}. Grievance status has been updated to '{grv.status.upper()}'.",
        notification_type="grievance"
    )

    # Also notify the provider
    create_notification(
        db=db,
        user_id=grv.provider_id,
        title=f"Grievance Notice {grv.grievance_number} - {label}",
        message=f"DTO Determination regarding service: {grv.dto_investigation_notes}.",
        notification_type="grievance"
    )

    return grv

def get_tourist_grievances(db: Session, tourist_id: int) -> List[Grievance]:
    return db.query(Grievance).filter(Grievance.complainant_id == tourist_id).order_by(Grievance.created_at.desc()).all()

def get_dto_grievances(db: Session, district_id: Optional[int] = None) -> List[Grievance]:
    query = db.query(Grievance)
    if district_id:
        query = query.filter(Grievance.district_id == district_id)
    return query.order_by(Grievance.created_at.desc()).all()

def get_grievance_by_id(db: Session, grievance_id: int) -> Optional[Grievance]:
    return db.query(Grievance).filter(Grievance.id == grievance_id).first()
