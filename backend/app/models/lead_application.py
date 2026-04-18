from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.schemas.lead_application import (
    LeadApplicationCreate,
    LeadApplicationUpdate,
)


class LeadApplication(Base):
    """Заявка «тёплого» клиента (форма + контакты + бизнес-поля).

    SQL:
    CREATE TABLE lead_application (
        id SERIAL PRIMARY KEY,
        first_name VARCHAR(255) NOT NULL,
        last_name VARCHAR(255) NOT NULL,
        patronymic VARCHAR(255),
        business_info TEXT,
        business_niche VARCHAR(512),
        company_size VARCHAR(255),
        business_size VARCHAR(255),
        task_volume VARCHAR(255),
        need_volume VARCHAR(255),
        role VARCHAR(100),
        task_type VARCHAR(255),
        product_interest VARCHAR(255),
        deadline_result VARCHAR(255),
        budget VARCHAR(255),
        preferred_contact_method VARCHAR(255),
        convenient_time VARCHAR(255),
        comments TEXT,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    CREATE INDEX ix_lead_application_created_at ON lead_application (created_at DESC);
    """

    __tablename__ = "lead_application"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(255), nullable=False)
    last_name: Mapped[str] = mapped_column(String(255), nullable=False)
    patronymic: Mapped[str | None] = mapped_column(String(255), nullable=True)
    business_info: Mapped[str | None] = mapped_column(Text, nullable=True)
    business_niche: Mapped[str | None] = mapped_column(String(512), nullable=True)
    company_size: Mapped[str | None] = mapped_column(String(255), nullable=True)
    business_size: Mapped[str | None] = mapped_column(String(255), nullable=True)
    task_volume: Mapped[str | None] = mapped_column(String(255), nullable=True)
    need_volume: Mapped[str | None] = mapped_column(String(255), nullable=True)
    role: Mapped[str | None] = mapped_column(String(100), nullable=True)
    task_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    product_interest: Mapped[str | None] = mapped_column(String(255), nullable=True)
    deadline_result: Mapped[str | None] = mapped_column(String(255), nullable=True)
    budget: Mapped[str | None] = mapped_column(String(255), nullable=True)
    preferred_contact_method: Mapped[str | None] = mapped_column(String(255), nullable=True)
    convenient_time: Mapped[str | None] = mapped_column(String(255), nullable=True)
    comments: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    behavior: Mapped["LeadBehavior | None"] = relationship(
        "LeadBehavior",
        back_populates="lead",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class LeadApplicationCRUD:
    """CRUD для таблицы заявок."""

    @staticmethod
    def create(db, payload: LeadApplicationCreate) -> LeadApplication:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        data = payload.model_dump()
        obj = LeadApplication(**data)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def get_by_id(db, lead_id: int) -> LeadApplication | None:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        return db.query(LeadApplication).filter(LeadApplication.id == lead_id).first()

    @staticmethod
    def list_all(db, skip: int = 0, limit: int = 100) -> list[LeadApplication]:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        return (
            db.query(LeadApplication)
            .order_by(LeadApplication.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def update(db, lead_id: int, payload: LeadApplicationUpdate) -> LeadApplication | None:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        obj = LeadApplicationCRUD.get_by_id(db, lead_id)
        if obj is None:
            return None
        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def delete(db, lead_id: int) -> bool:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        obj = LeadApplicationCRUD.get_by_id(db, lead_id)
        if obj is None:
            return False
        db.delete(obj)
        db.commit()
        return True
