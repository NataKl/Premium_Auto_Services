from pydantic import BaseModel, ConfigDict, Field


class LeadBehaviorBase(BaseModel):
    time_on_page_seconds: float | None = None
    button_clicks: str | None = None
    cursor_hover: str | None = None
    return_visits_count: int = 0
    aggregated_metrics: str | None = None
    tech_info: str | None = None


class LeadBehaviorCreate(LeadBehaviorBase):
    lead_id: int


class LeadBehaviorUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    time_on_page_seconds: float | None = None
    button_clicks: str | None = None
    cursor_hover: str | None = None
    return_visits_count: int | None = Field(None, ge=0)
    aggregated_metrics: str | None = None
    tech_info: str | None = None


class LeadBehaviorRead(LeadBehaviorBase):
    model_config = ConfigDict(from_attributes=True)

    lead_id: int
