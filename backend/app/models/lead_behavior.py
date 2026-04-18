from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.schemas.lead_behavior import LeadBehaviorCreate, LeadBehaviorUpdate


class LeadBehavior(Base):
    """Поведенческие и технические метрики по заявке (1:1 с lead_application).

    SQL:
    CREATE TABLE lead_behavior (
        lead_id INTEGER PRIMARY KEY REFERENCES lead_application(id) ON DELETE CASCADE,
        time_on_page_seconds DOUBLE PRECISION,
        button_clicks TEXT,
        cursor_hover TEXT,
        return_visits_count INTEGER NOT NULL DEFAULT 0,
        aggregated_metrics TEXT,
        tech_info TEXT,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """

    __tablename__ = "lead_behavior"

    lead_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("lead_application.id", ondelete="CASCADE"),
        primary_key=True,
    )
    time_on_page_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)
    button_clicks: Mapped[str | None] = mapped_column(Text, nullable=True)
    cursor_hover: Mapped[str | None] = mapped_column(Text, nullable=True)
    return_visits_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    aggregated_metrics: Mapped[str | None] = mapped_column(Text, nullable=True)
    tech_info: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    lead: Mapped["LeadApplication"] = relationship("LeadApplication", back_populates="behavior")


class LeadBehaviorCRUD:
    """CRUD для таблицы поведенческих метрик."""

    @staticmethod
    def create(db, payload: LeadBehaviorCreate) -> LeadBehavior:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        data = payload.model_dump()
        obj = LeadBehavior(**data)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def get_by_lead_id(db, lead_id: int) -> LeadBehavior | None:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        return db.query(LeadBehavior).filter(LeadBehavior.lead_id == lead_id).first()

    @staticmethod
    def list_all(db, skip: int = 0, limit: int = 100) -> list[LeadBehavior]:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        return db.query(LeadBehavior).offset(skip).limit(limit).all()

    @staticmethod
    def update(db, lead_id: int, payload: LeadBehaviorUpdate) -> LeadBehavior | None:
        from sqlalchemy.orm import Session

        assert isinstance(db, Session)
        obj = LeadBehaviorCRUD.get_by_lead_id(db, lead_id)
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
        obj = LeadBehaviorCRUD.get_by_lead_id(db, lead_id)
        if obj is None:
            return False
        db.delete(obj)
        db.commit()
        return True
