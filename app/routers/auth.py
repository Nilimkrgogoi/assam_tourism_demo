from collections import defaultdict
import time
from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.orm import Session
from app.core.config import settings
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import UserRegisterSchema, UserResponseSchema
from app.services.auth_service import register_user, authenticate_user, create_user_token
from app.core.dependencies import require_auth

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

# Lightweight in-memory sliding-window rate limiter per client IP
_RATE_BUCKETS: dict[str, list[float]] = defaultdict(list)

def _check_rate_limit(request: Request, action: str, limit: int = 20, window_seconds: int = 60) -> None:
    if settings.APP_ENV == "test":
        return
    client_ip = request.client.host if request.client else "unknown"
    key = f"{action}:{client_ip}"
    now = time.monotonic()
    recent = [ts for ts in _RATE_BUCKETS[key] if now - ts < window_seconds]
    if len(recent) >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Please wait a minute before trying again."
        )
    recent.append(now)
    _RATE_BUCKETS[key] = recent

@router.post("/register", response_model=UserResponseSchema, status_code=status.HTTP_201_CREATED)
def api_register(request: Request, data: UserRegisterSchema, db: Session = Depends(get_db)):
    _check_rate_limit(request, "register", limit=15, window_seconds=60)
    user = register_user(db, data)
    return user

@router.post("/login", response_model=TokenResponse)
def api_login(
    request: Request,
    data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    _check_rate_limit(request, "login", limit=25, window_seconds=60)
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
        secure=(settings.APP_ENV == "production"),
        path="/",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    return token_dict

@router.get("/me", response_model=UserResponseSchema)
def api_me(current_user: User = Depends(require_auth)):
    return current_user

@router.post("/logout")
def api_logout(response: Response):
    response.delete_cookie("access_token", path="/")
    return {"message": "Successfully logged out"}
