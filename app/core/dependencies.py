from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database.session import get_db
from app.core.security import decode_access_token
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)

def get_current_user(
    request: Request,
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Optional[User]:
    # Check Header Authorization Bearer first
    auth_token = token

    # Check Cookie fallback
    if not auth_token:
        auth_token = request.cookies.get("access_token")
        if auth_token and auth_token.startswith("Bearer "):
            auth_token = auth_token.replace("Bearer ", "")

    # Check query param fallback
    if not auth_token:
        auth_token = request.query_params.get("token")

    # If no token at all, check if user_id passed in query for quick testing
    if not auth_token:
        user_id_param = request.query_params.get("userId")
        if user_id_param:
            if user_id_param.isdigit():
                return db.query(User).filter(User.id == int(user_id_param)).first()
            # Demo mapping
            demo_map = {
                "usr_tourist_1": "tourist@example.com",
                "usr_guide_1": "guide@example.com",
                "usr_owner_1": "owner@example.com",
                "usr_dto_glg": "dto.golaghat@assam.gov.in",
                "usr_dto_maj": "dto.majuli@assam.gov.in",
                "usr_dto_kmr": "dto.kamrup@assam.gov.in",
            }
            email = demo_map.get(user_id_param)
            if email:
                return db.query(User).filter(User.email == email).first()
        return None

    payload = decode_access_token(auth_token)
    if not payload:
        return None

    sub = payload.get("sub")
    email = payload.get("email") or sub
    if not sub and not email:
        return None

    if email and "@" in str(email):
        user = db.query(User).filter(User.email == email).first()
    elif str(sub).isdigit():
        user = db.query(User).filter(User.id == int(sub)).first()
    else:
        user = db.query(User).filter(User.email == str(sub)).first()
    return user

def require_auth(user: Optional[User] = Depends(get_current_user)) -> User:
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in to proceed.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

def require_role(roles: List[str]):
    def role_checker(user: User = Depends(require_auth)) -> User:
        if user.role not in roles and user.role not in ("admin", "super_admin"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access forbidden: requires one of {roles} privileges."
            )
        return user
    return role_checker
