from app.routers.auth import router as auth_router
from app.routers.tourist import router as tourist_router
from app.routers.guide import router as guide_router
from app.routers.property_owner import router as property_owner_router
from app.routers.booking import router as booking_router
from app.routers.review import router as review_router
from app.routers.grievance import router as grievance_router
from app.routers.dto import router as dto_router
from app.routers.admin import router as admin_router
from app.routers.public import router as public_router

__all__ = [
    "auth_router", "tourist_router", "guide_router", "property_owner_router",
    "booking_router", "review_router", "grievance_router", "dto_router",
    "admin_router", "public_router"
]
