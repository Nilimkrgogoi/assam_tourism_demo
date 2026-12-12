from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.dependencies import require_role
from app.models.user import User
from app.utils.file_upload import save_uploaded_file_sync
from app.database.session import get_db
from app.models.district import District
from app.models.property import Property
from app.models.guide import Guide
from app.models.guide_package import GuidePackage
from app.schemas.district import DistrictSchema
from app.schemas.property import PropertySchema
from app.schemas.guide_package import GuidePackageSchema
from app.services.property_service import get_approved_properties, get_property_by_id
from app.services.guide_service import get_approved_packages, get_package_by_id

router = APIRouter(prefix="/api/public", tags=["Public Search & Exploration"])

@router.get("/districts", response_model=List[DistrictSchema])
def list_districts(db: Session = Depends(get_db)):
    return db.query(District).order_by(District.name.asc()).all()

@router.get("/properties", response_model=List[PropertySchema])
def search_properties(
    district_id: Optional[int] = Query(None),
    property_type: Optional[str] = Query(None),
    theme: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    return get_approved_properties(db, district_id=district_id, property_type=property_type, theme=theme, query_str=q)

@router.get("/properties/{property_id}", response_model=PropertySchema)
def get_property_detail(property_id: int, db: Session = Depends(get_db)):
    prop = get_property_by_id(db, property_id)
    if not prop or prop.status != "approved":
        raise HTTPException(status_code=404, detail="Property not found or not published.")
    return prop

@router.get("/packages", response_model=List[GuidePackageSchema])
def search_guide_packages(
    district_id: Optional[int] = Query(None),
    q: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    return get_approved_packages(db, district_id=district_id, query_str=q)

@router.get("/packages/{package_id}", response_model=GuidePackageSchema)
def get_package_detail(package_id: int, db: Session = Depends(get_db)):
    pkg = get_package_by_id(db, package_id)
    if not pkg or pkg.status != "approved":
        raise HTTPException(status_code=404, detail="Guide package not found or not published.")
    return pkg

# Destinations & Assam Tourist Map Endpoints
from app.services.destination_service import (
    get_destinations,
    get_destination_by_id,
    get_districts_places_summary
)

@router.get("/destinations")
def list_tourist_destinations(
    district_id: Optional[int] = Query(None),
    category: Optional[str] = Query(None),
    q: Optional[str] = Query(None)
):
    return get_destinations(district_id=district_id, category=category, query_str=q)

@router.get("/destinations/summary")
def get_destinations_summary():
    return get_districts_places_summary()

@router.get("/destinations/{place_id}")
def get_tourist_destination_detail(place_id: int):
    dest = get_destination_by_id(place_id)
    if not dest:
        raise HTTPException(status_code=404, detail="Tourist destination not found.")
    return dest

# Official Events & Concerts Endpoints
from app.services.event_service import (
    get_events,
    get_event_by_id
)

@router.get("/events")
def list_official_events(
    event_type: Optional[str] = Query(None),
    district_id: Optional[int] = Query(None),
    q: Optional[str] = Query(None)
):
    return get_events(event_type=event_type, district_id=district_id, query_str=q)

@router.get("/events/{event_id}")
def get_event_detail(event_id: int):
    event = get_event_by_id(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found.")
    return event

@router.post("/upload-image")
def upload_public_image(
    file: UploadFile = File(...),
    category: str = "guide_images",
    current_user: User = Depends(require_role(["guide", "property_owner", "dto", "admin", "super_admin"]))
):
    if category not in ("guide_images", "property_images", "event_images"):
        category = "guide_images"
    try:
        url = save_uploaded_file_sync(file, category=category)
        return {"url": url, "filename": file.filename}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=500, detail="Image upload failed.")


