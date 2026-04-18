from pydantic import BaseModel, Field


class PublicLeadUiOptions(BaseModel):
    """Опции для клиентской формы: из admin_config + значения по умолчанию."""

    service_types: list[str] = Field(description="Виды услуг (поле services, разделители ; | , перевод строки)")
    budget_options: list[str] = Field(description="Варианты бюджета (поле budget)")
    company_size_options: list[str] = Field(default_factory=list)
    business_size_options: list[str] = Field(default_factory=list)
    need_volume_options: list[str] = Field(default_factory=list)
