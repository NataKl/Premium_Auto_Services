from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.schemas.admin_config import AdminConfigCreate, AdminConfigUpdate


class AdminConfig(Base):
    """Админ-настройки: тип сервиса, размер бюджета, метки времени.

    SQL:
    CREATE TABLE admin_config (
        id SERIAL PRIMARY KEY,
        services VARCHAR(512) NOT NULL DEFAULT '',
        budget VARCHAR(255) NOT NULL DEFAULT '',
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """

    __tablename__ = "admin_config"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    services: Mapped[str] = mapped_column(String(512), nullable=False, server_default="")
    budget: Mapped[str] = mapped_column(String(255), nullable=False, server_default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class AdminConfigCRUD:
    """CRUD для таблицы админ-конфигурации."""

    @staticmethod
    def create(db, payload: AdminConfigCreate) -> AdminConfig:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        obj = AdminConfig(**payload.model_dump())
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def get_by_id(db, config_id: int) -> AdminConfig | None:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        return db.query(AdminConfig).filter(AdminConfig.id == config_id).first()

    @staticmethod
    def list_all(db, skip: int = 0, limit: int = 100) -> list[AdminConfig]:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        return db.query(AdminConfig).order_by(AdminConfig.id.asc()).offset(skip).limit(limit).all()

    @staticmethod
    def update(db, config_id: int, payload: AdminConfigUpdate) -> AdminConfig | None:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        obj = AdminConfigCRUD.get_by_id(db, config_id)
        if obj is None:
            return None
        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def delete(db, config_id: int) -> bool:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        obj = AdminConfigCRUD.get_by_id(db, config_id)
        if obj is None:
            return False
        db.delete(obj)
        db.commit()
        return True
