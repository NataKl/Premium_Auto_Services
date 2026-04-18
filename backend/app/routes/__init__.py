from fastapi import APIRouter

from app.routes import admin_config, lead_application, lead_behavior, public_options

api_router = APIRouter(prefix="/api")
api_router.include_router(lead_application.router, prefix="/leads", tags=["leads"])
api_router.include_router(lead_behavior.router, prefix="/lead-behavior", tags=["lead-behavior"])
api_router.include_router(admin_config.router, prefix="/admin-config", tags=["admin-config"])
api_router.include_router(public_options.router, prefix="/public", tags=["public"])

__all__ = ["api_router"]
