from pydantic import BaseModel, ConfigDict, Field


class LeadApplicationBase(BaseModel):
    first_name: str = Field(..., max_length=255)
    last_name: str = Field(..., max_length=255)
    patronymic: str | None = Field(None, max_length=255)
    business_info: str | None = None
    business_niche: str | None = Field(None, max_length=512)
    company_size: str | None = Field(None, max_length=255)
    business_size: str | None = Field(None, max_length=255)
    task_volume: str | None = Field(None, max_length=255)
    need_volume: str | None = Field(None, max_length=255)
    role: str | None = Field(None, max_length=100)
    task_type: str | None = Field(None, max_length=255)
    product_interest: str | None = Field(None, max_length=255)
    deadline_result: str | None = Field(None, max_length=255)
    budget: str | None = Field(None, max_length=255)
    preferred_contact_method: str | None = Field(None, max_length=255)
    convenient_time: str | None = Field(None, max_length=255)
    comments: str | None = None


class LeadApplicationCreate(LeadApplicationBase):
    pass


class LeadApplicationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    first_name: str | None = Field(None, max_length=255)
    last_name: str | None = Field(None, max_length=255)
    patronymic: str | None = Field(None, max_length=255)
    business_info: str | None = None
    business_niche: str | None = Field(None, max_length=512)
    company_size: str | None = Field(None, max_length=255)
    business_size: str | None = Field(None, max_length=255)
    task_volume: str | None = Field(None, max_length=255)
    need_volume: str | None = Field(None, max_length=255)
    role: str | None = Field(None, max_length=100)
    task_type: str | None = Field(None, max_length=255)
    product_interest: str | None = Field(None, max_length=255)
    deadline_result: str | None = Field(None, max_length=255)
    budget: str | None = Field(None, max_length=255)
    preferred_contact_method: str | None = Field(None, max_length=255)
    convenient_time: str | None = Field(None, max_length=255)
    comments: str | None = None


class LeadApplicationRead(LeadApplicationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
