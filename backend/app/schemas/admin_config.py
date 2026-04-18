from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AdminConfigBase(BaseModel):
    services: str = Field(default="", max_length=512, description="Тип / перечень оказываемых сервисов")
    budget: str = Field(default="", max_length=255, description="Размер бюджета")


class AdminConfigCreate(AdminConfigBase):
    pass


class AdminConfigUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    services: str | None = Field(None, max_length=512)
    budget: str | None = Field(None, max_length=255)


class AdminConfigRead(AdminConfigBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
