"""Публичные данные для UI без авторизации."""

from fastapi import APIRouter, Depends, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.admin_config import AdminConfig
from app.schemas.public_options import PublicLeadUiOptions

router = APIRouter()

DEFAULT_SERVICE_TYPES = [
    "Стратегия и позиционирование",
    "Маркетинг и лиды",
    "Продажи и воронка",
    "Аналитика и отчёты",
]

DEFAULT_BUDGET_OPTIONS = [
    "до 50 000 ₽",
    "50 000 – 150 000 ₽",
    "150 000 – 300 000 ₽",
    "свыше 300 000 ₽",
]

DEFAULT_COMPANY_SIZE = [
    "до 10 человек",
    "10–50 человек",
    "50–200 человек",
    "свыше 200 человек",
]

DEFAULT_BUSINESS_SIZE = [
    "микробизнес",
    "малый бизнес",
    "средний бизнес",
    "крупный бизнес",
]

DEFAULT_NEED_VOLUME = [
    "точечная задача",
    "средний объём",
    "масштабный проект",
    "стратегический уровень",
]


def _split_cell_services(raw: str | None) -> list[str]:
    """Одна или несколько услуг в ячейке: разделители ; | перевод строки. Запятая не режет строку (названия с запятой)."""
    if raw is None:
        return []
    if not str(raw).strip():
        return []
    s = str(raw).strip()
    for sep in (";", "|", "\n", "\r"):
        if sep in s:
            return [x.strip() for x in s.replace("\r\n", "\n").split(sep) if x.strip()]
    return [s]


def _split_cell_budget(raw: str | None) -> list[str]:
    """Бюджет: те же разделители; для длинных строк допускается разбиение по запятым."""
    if raw is None:
        return []
    if not str(raw).strip():
        return []
    s = str(raw).strip()
    for sep in (";", "|", "\n", "\r"):
        if sep in s:
            return [x.strip() for x in s.replace("\r\n", "\n").split(sep) if x.strip()]
    if "," in s and len(s) > 40:
        return [x.strip() for x in s.split(",") if x.strip()]
    return [s]


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


@router.get("/lead-ui-options", response_model=PublicLeadUiOptions)
def get_lead_ui_options(
    response: Response,
    db: Session = Depends(get_db),
) -> PublicLeadUiOptions:
    """Собирает услуги и бюджеты со всех строк admin_config (каждая строка — отдельная запись в таблице)."""
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"

    rows = db.scalars(select(AdminConfig).order_by(AdminConfig.id.asc())).all()
    services: list[str] = []
    budgets: list[str] = []
    for row in rows:
        services.extend(_split_cell_services(row.services))
        budgets.extend(_split_cell_budget(row.budget))

    service_types = _dedupe(services) if services else list(DEFAULT_SERVICE_TYPES)
    budget_options = _dedupe(budgets) if budgets else list(DEFAULT_BUDGET_OPTIONS)

    return PublicLeadUiOptions(
        service_types=service_types,
        budget_options=budget_options,
        company_size_options=list(DEFAULT_COMPANY_SIZE),
        business_size_options=list(DEFAULT_BUSINESS_SIZE),
        need_volume_options=list(DEFAULT_NEED_VOLUME),
    )
