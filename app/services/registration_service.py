from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional
from app.models.guide import Guide
from app.models.property import Property
from app.models.district import District
from app.models.user import User
from app.schemas.guide import GuideCreateSchema
from app.schemas.property import PropertyCreateSchema
from app.utils.helpers import generate_property_reg_no, generate_guide_reg_no
from app.services.notification_service import create_notification

def register_guide_profile(db: Session, user: User, data: GuideCreateSchema) -> Guide:
    """
    Submits Guide Registration Form under Assam Tourism (Development and Registration) Act, 2024.
    """
    # Check if guide already has a profile
    existing = db.query(Guide).filter(Guide.user_id == user.id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A guide profile already exists for this account."
        )

    district = db.query(District).filter(District.id == data.district_id).first()
    if not district:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Selected district ID {data.district_id} was not found."
        )

    # Generate provisional registration ref
    provisional_reg = generate_guide_reg_no(district.code)

    guide = Guide(
        user_id=user.id,
        district_id=district.id,
        full_name=data.full_name or user.full_name,
        dob=data.dob,
        gender=data.gender,
        address=data.address,
        pin_code=data.pin_code,
        identity_type=data.identity_type,
        identity_doc_url=data.identity_doc_url,
        profile_photo_url=data.profile_photo_url,
        registration_number=provisional_reg,
        certificate_doc_url=data.certificate_doc_url,
        validity_date=data.validity_date,
        issuing_authority=data.issuing_authority or "Department of Tourism, Government of Assam",
        languages=data.languages,
        experience_years=data.experience_years,
        areas_covered=data.areas_covered,
        specialization=data.specialization,
        status="pending_dto", # Awaiting DTO verification
        is_verified=False
    )
    db.add(guide)
    db.commit()
    db.refresh(guide)

    # Notify guide
    create_notification(
        db=db,
        user_id=user.id,
        title="Guide Application Submitted",
        message=f"Your tourist guide registration ({provisional_reg}) has been submitted and routed to the {district.dto_office_name} for statutory verification.",
        notification_type="registration"
    )

    return guide

def register_new_property(db: Session, user: User, data: PropertyCreateSchema) -> Property:
    """
    Submits Property / Homestay Registration Form under Assam Tourism Act, 2024.
    """
    district = db.query(District).filter(District.id == data.district_id).first()
    if not district:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Selected district ID {data.district_id} was not found."
        )

    provisional_reg = generate_property_reg_no(district.code)

    prop = Property(
        owner_id=user.id,
        district_id=district.id,
        father_spouse_name=data.father_spouse_name,
        identity_type=data.identity_type,
        identity_number=data.identity_number,
        identity_doc_url=data.identity_doc_url,
        owner_photo_url=data.owner_photo_url,
        property_name=data.property_name,
        property_type=data.property_type,
        property_description=data.property_description,
        address=data.address,
        pin_code=data.pin_code,
        gps_coordinates=data.gps_coordinates,
        google_maps_link=data.google_maps_link,
        year_established=data.year_established,
        theme=data.theme or "culture",
        total_rooms=data.total_rooms,
        room_types=data.room_types,
        number_of_beds=data.number_of_beds,
        max_guest_capacity=data.max_guest_capacity,
        facilities=data.facilities,
        price_per_night=data.price_per_night,
        taxes_charges=data.taxes_charges,
        extra_person_charge=data.extra_person_charge,
        check_in_time=data.check_in_time,
        check_out_time=data.check_out_time,
        cancellation_policy=data.cancellation_policy,
        ownership_doc_url=data.ownership_doc_url,
        address_proof_url=data.address_proof_url,
        existing_registration_url=data.existing_registration_url,
        other_permissions_url=data.other_permissions_url,
        front_image_url=data.front_image_url,
        registration_number=provisional_reg,
        status="pending_dto", # Submitted for DTO review
        rating=5.0,
        reviews_count=0
    )
    db.add(prop)
    db.commit()
    db.refresh(prop)

    # Notify owner
    create_notification(
        db=db,
        user_id=user.id,
        title="Homestay Application Submitted",
        message=f"Your homestay application for '{prop.property_name}' ({provisional_reg}) has been forwarded to {district.dto_office_name} for inspection & approval.",
        notification_type="registration"
    )

    return prop
