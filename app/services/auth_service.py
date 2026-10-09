from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional
from app.models.user import User
from app.models.district import District
from app.models.officer import Officer
from app.schemas.user import UserRegisterSchema
from app.core.security import verify_password, get_password_hash, create_access_token

def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email.strip().lower()).first()

def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

def register_user(db: Session, schema: UserRegisterSchema) -> User:
    email_clean = schema.email.strip().lower()
    existing = get_user_by_email(db, email_clean)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists."
        )

    district_id = None
    # For tourists: district is strictly not assigned or required
    if schema.role != "tourist" and schema.district_code:
        dist = db.query(District).filter(District.code == schema.district_code.strip().lower()).first()
        if dist:
            district_id = dist.id

    hashed_pw = get_password_hash(schema.password or "Assam@2024")

    new_user = User(
        email=email_clean,
        hashed_password=hashed_pw,
        full_name=schema.full_name.strip(),
        phone=schema.phone,
        role=schema.role,
        district_id=district_id,
        is_active=True,
        is_verified=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # If registering as DTO, automatically create an Officer profile
    if new_user.role == "dto" and district_id:
        officer = Officer(
            user_id=new_user.id,
            district_id=district_id,
            designation="District Tourism Officer (DTO)",
            office_phone=new_user.phone,
            jurisdiction=f"District of {dist.name if dist else 'Assam'}"
        )
        db.add(officer)
        db.commit()

    return new_user

def create_user_token(user: User) -> dict:
    district_code = user.district.code if user.district else None
    token_data = {
        "sub": str(user.id),
        "email": user.email,
        "role": user.role,
        "full_name": user.full_name,
        "district_id": user.district_id,
        "district_code": district_code
    }
    access_token = create_access_token(data=token_data)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "district_id": user.district_id,
        "district_code": district_code
    }
