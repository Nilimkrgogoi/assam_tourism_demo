from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.user import User
from app.schemas.grievance import GrievanceCreateSchema, GrievanceSchema
from app.core.dependencies import require_role, require_auth
from app.services.grievance_service import file_grievance, get_tourist_grievances, get_grievance_by_id

router = APIRouter(prefix="/api/grievances", tags=["Grievances"])

@router.post("", response_model=GrievanceSchema, status_code=status.HTTP_201_CREATED)
def api_file_grievance(
    data: GrievanceCreateSchema,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """
    Submits a statutory grievance.
    Workflow: Booking / Incident -> Identify Provider -> Identify District -> Find DTO -> Investigation initiated -> Complainant notified.
    """
    return file_grievance(db, current_user, data)

@router.get("/my", response_model=List[GrievanceSchema])
def api_list_my_grievances(
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db)
):
    return get_tourist_grievances(db, current_user.id)

@router.get("/{grievance_id}", response_model=GrievanceSchema)
def api_get_grievance(
    grievance_id: int,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db)
):
    g = get_grievance_by_id(db, grievance_id)
    if not g:
        raise HTTPException(status_code=404, detail="Grievance record not found")
    if g.complainant_id != current_user.id and g.provider_id != current_user.id and current_user.role not in ("dto", "admin"):
        raise HTTPException(status_code=403, detail="Unauthorized")
    return g
