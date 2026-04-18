from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.lead_application import LeadApplicationCRUD
from app.schemas.lead_application import (
    LeadApplicationCreate,
    LeadApplicationRead,
    LeadApplicationUpdate,
)

router = APIRouter()


@router.post("/", response_model=LeadApplicationRead, status_code=status.HTTP_201_CREATED)
def create_lead(payload: LeadApplicationCreate, db: Session = Depends(get_db)):
    return LeadApplicationCRUD.create(db, payload)


@router.get("/{lead_id}", response_model=LeadApplicationRead)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    obj = LeadApplicationCRUD.get_by_id(db, lead_id)
    if obj is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    return obj


@router.get("/", response_model=list[LeadApplicationRead])
def list_leads(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return LeadApplicationCRUD.list_all(db, skip=skip, limit=limit)


@router.patch("/{lead_id}", response_model=LeadApplicationRead)
def update_lead(lead_id: int, payload: LeadApplicationUpdate, db: Session = Depends(get_db)):
    obj = LeadApplicationCRUD.update(db, lead_id, payload)
    if obj is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    return obj


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead(lead_id: int, db: Session = Depends(get_db)):
    if not LeadApplicationCRUD.delete(db, lead_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
