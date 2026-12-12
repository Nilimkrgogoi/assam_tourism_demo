from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from contextlib import asynccontextmanager

from app.core.config import settings
from app.database.database import init_db
from app.routers import (
    auth_router,
    tourist_router,
    guide_router,
    property_owner_router,
    booking_router,
    review_router,
    grievance_router,
    dto_router,
    admin_router,
    public_router
)

# Root directory
BASE_DIR = Path(__file__).resolve().parent.parent

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB and seed demo data on startup
    init_db()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Demonstration tourism portal modeled on the Assam Tourism (Development and Registration) Act, 2024.",
    version="2.0.0",
    lifespan=lifespan
)

# HTTP Security Headers Middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(self)"
    return response

# CORS Middleware (restricted to configured origins)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

# Mount Static & Public Image Upload Directories (private document folders are intentionally not mounted)
static_dir = BASE_DIR / "app" / "static"
uploads_dir = BASE_DIR / "uploads"
templates_dir = BASE_DIR / "templates"

static_dir.mkdir(parents=True, exist_ok=True)
uploads_dir.mkdir(parents=True, exist_ok=True)
for public_cat in ("property_images", "guide_images", "event_images"):
    (uploads_dir / public_cat).mkdir(parents=True, exist_ok=True)
    app.mount(f"/uploads/{public_cat}", StaticFiles(directory=str(uploads_dir / public_cat)), name=f"uploads_{public_cat}")

app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Setup Jinja2 Templates
templates = Jinja2Templates(directory=str(templates_dir))

# Include API Routers
app.include_router(public_router)
app.include_router(auth_router)
app.include_router(tourist_router)
app.include_router(guide_router)
app.include_router(property_owner_router)
app.include_router(booking_router)
app.include_router(review_router)
app.include_router(grievance_router)
app.include_router(dto_router)
app.include_router(admin_router)

# HTML Frontend Routes
@app.get("/")
def home_page(request: Request):
    return templates.TemplateResponse(request=request, name="public/index.html")

@app.get("/destinations")
def destinations_page(request: Request):
    return templates.TemplateResponse(request=request, name="public/destinations.html")

@app.get("/events")
def events_page(request: Request):
    return templates.TemplateResponse(request=request, name="public/events.html")

@app.get("/properties")
def properties_page(request: Request):
    return templates.TemplateResponse(request=request, name="public/properties.html")

@app.get("/guides")
def guides_page(request: Request):
    return templates.TemplateResponse(request=request, name="public/guides.html")

@app.get("/auth/login")
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="auth/login.html")

@app.get("/auth/register")
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="auth/register.html")

@app.get("/tourist/dashboard")
def tourist_dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="tourist/dashboard.html")

@app.get("/tourist/grievances")
@app.get("/grievances")
def tourist_grievances_page(request: Request):
    return templates.TemplateResponse(request=request, name="tourist/grievances.html")

@app.get("/guide/dashboard")
def guide_dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="guide/dashboard.html")

@app.get("/guide/profile")
def guide_profile_page(request: Request):
    return templates.TemplateResponse(request=request, name="guide/profile.html")

@app.get("/guide/add-service")
def guide_add_service_page(request: Request):
    return templates.TemplateResponse(request=request, name="guide/add_service.html")

@app.get("/property-owner/dashboard")
def property_owner_dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="property_owner/dashboard.html")

@app.get("/property-owner/register-property")
def property_owner_register_page(request: Request):
    return templates.TemplateResponse(request=request, name="property_owner/register_property.html")

@app.get("/dto/dashboard")
def dto_dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="dto/dashboard.html")

@app.get("/tourist/bookings")
def tourist_bookings_page(request: Request):
    return templates.TemplateResponse(request=request, name="tourist/bookings.html")

@app.get("/tourist/reviews")
def tourist_reviews_page(request: Request):
    return templates.TemplateResponse(request=request, name="tourist/reviews.html")

@app.get("/guide/packages")
def guide_packages_page(request: Request):
    return templates.TemplateResponse(request=request, name="guide/packages.html")

@app.get("/guide/bookings")
def guide_bookings_page(request: Request):
    return templates.TemplateResponse(request=request, name="guide/bookings.html")

@app.get("/property-owner/properties")
def property_owner_properties_page(request: Request):
    return templates.TemplateResponse(request=request, name="property_owner/properties.html")

@app.get("/property-owner/bookings")
def property_owner_bookings_page(request: Request):
    return templates.TemplateResponse(request=request, name="property_owner/bookings.html")

@app.get("/property-owner/profile")
def property_owner_profile_page(request: Request):
    return templates.TemplateResponse(request=request, name="property_owner/profile.html")

@app.get("/dto/property-requests")
def dto_property_requests_page(request: Request):
    return templates.TemplateResponse(request=request, name="dto/property_requests.html")

@app.get("/dto/guide-requests")
def dto_guide_requests_page(request: Request):
    return templates.TemplateResponse(request=request, name="dto/guide_requests.html")

@app.get("/dto/grievances")
def dto_grievances_page(request: Request):
    return templates.TemplateResponse(request=request, name="dto/grievances.html")

@app.get("/dto/reports")
def dto_reports_page(request: Request):
    return templates.TemplateResponse(request=request, name="dto/reports.html")

@app.get("/admin/dashboard")
def admin_dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="admin/dashboard.html")

@app.get("/health")
def health_check():
    return {"status": "ok", "portal": "Awesome Assam Tourism Demo Portal", "act": "Assam Tourism (Development and Registration) Act, 2024"}
