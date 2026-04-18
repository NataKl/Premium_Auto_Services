# Порядок: сначала lead_application, затем lead_behavior (FK + relationship).
from app.models.lead_application import LeadApplication, LeadApplicationCRUD
from app.models.lead_behavior import LeadBehavior, LeadBehaviorCRUD
from app.models.admin_config import AdminConfig, AdminConfigCRUD

__all__ = [
    "AdminConfig",
    "AdminConfigCRUD",
    "LeadApplication",
    "LeadApplicationCRUD",
    "LeadBehavior",
    "LeadBehaviorCRUD",
]
