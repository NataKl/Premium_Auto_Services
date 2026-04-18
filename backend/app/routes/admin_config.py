from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.admin_config import AdminConfigCRUD
from app.schemas.admin_config import AdminConfigCreate, AdminConfigRead, AdminConfigUpdate

router = APIRouter()


@router.post("/", response_model=AdminConfigRead, status_code=status.HTTP_201_CREATED)
def create_admin_config(payload: AdminConfigCreate, db: Session = Depends(get_db)):
    return AdminConfigCRUD.create(db, payload)


@router.get("/{config_id}", response_model=AdminConfigRead)
def get_admin_config(config_id: int, db: Session = Depends(get_db)):
    obj = AdminConfigCRUD.get_by_id(db, config_id)
    if obj is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin config not found")
    return obj


@router.get("/", response_model=list[AdminConfigRead])
def list_admin_configs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return AdminConfigCRUD.list_all(db, skip=skip, limit=limit)


@router.patch("/{config_id}", response_model=AdminConfigRead)
def update_admin_config(
    config_id: int, payload: AdminConfigUpdate, db: Session = Depends(get_db)
):
    obj = AdminConfigCRUD.update(db, config_id, payload)
    if obj is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin config not found")
    return obj


@router.delete("/{config_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_admin_config(config_id: int, db: Session = Depends(get_db)):
    if not AdminConfigCRUD.delete(db, config_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin config not found")
