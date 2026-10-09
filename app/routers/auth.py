from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import UserRegisterSchema, UserResponseSchema
from app.services.auth_service import register_user, authenticate_user, create_user_token
from app.core.dependencies import get_current_user, require_auth

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponseSchema, status_code=status.HTTP_201_CREATED)
def api_register(data: UserRegisterSchema, db: Session = Depends(get_db)):
    user = register_user(db, data)
    return user

@router.post("/login", response_model=TokenResponse)
def api_login(
    data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    user = authenticate_user(db, data.email, data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    token_dict = create_user_token(user)

    # Set HTTP-only cookie for browser navigation
    response.set_cookie(
        key="access_token",
        value=f"Bearer {token_dict['access_token']}",
        httponly=True,
        samesite="lax",
        max_age=86400 * 7
    )
    return token_dict

@router.get("/me", response_model=UserResponseSchema)
def api_me(current_user: User = Depends(require_auth)):
    return current_user

@router.post("/logout")
def api_logout(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Successfully logged out"}
