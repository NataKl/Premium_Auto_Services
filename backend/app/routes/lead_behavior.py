from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.lead_application import LeadApplicationCRUD
from app.models.lead_behavior import LeadBehaviorCRUD
from app.schemas.lead_behavior import LeadBehaviorCreate, LeadBehaviorRead, LeadBehaviorUpdate

router = APIRouter()


@router.post("/", response_model=LeadBehaviorRead, status_code=status.HTTP_201_CREATED)
def create_behavior(payload: LeadBehaviorCreate, db: Session = Depends(get_db)):
    if LeadApplicationCRUD.get_by_id(db, payload.lead_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead application not found for lead_id",
        )
    if LeadBehaviorCRUD.get_by_lead_id(db, payload.lead_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Behavior row already exists for this lead_id",
        )
    return LeadBehaviorCRUD.create(db, payload)


@router.get("/{lead_id}", response_model=LeadBehaviorRead)
def get_behavior(lead_id: int, db: Session = Depends(get_db)):
    obj = LeadBehaviorCRUD.get_by_lead_id(db, lead_id)
    if obj is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Behavior not found")
    return obj


@router.get("/", response_model=list[LeadBehaviorRead])
def list_behavior(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return LeadBehaviorCRUD.list_all(db, skip=skip, limit=limit)


@router.patch("/{lead_id}", response_model=LeadBehaviorRead)
def update_behavior(lead_id: int, payload: LeadBehaviorUpdate, db: Session = Depends(get_db)):
    obj = LeadBehaviorCRUD.update(db, lead_id, payload)
    if obj is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Behavior not found")
    return obj


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_behavior(lead_id: int, db: Session = Depends(get_db)):
    if not LeadBehaviorCRUD.delete(db, lead_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Behavior not found")
