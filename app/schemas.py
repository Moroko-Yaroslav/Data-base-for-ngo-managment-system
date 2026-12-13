from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, model_validator, field_validator

class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class ProjectIn(BaseModel):
    project_name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: str = Field(default="planned", max_length=30)
    budget: Decimal | None = Field(default=None, ge=0)
    @model_validator(mode="after")
    def dates_ok(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("Дата завершення не може бути раніше дати початку")
        return self

class VeteranIn(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    middle_name: str | None = Field(default=None, max_length=100)
    contact_info: str | None = None
    birth_date: date | None = None
    phone: str | None = Field(default=None, max_length=30)
    address: str | None = None
    veteran_status: str = Field(default="registered", max_length=50)

class MemberIn(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    middle_name: str | None = None
    position: str | None = None
    login: str = Field(min_length=3, max_length=100)
    password: str | None = Field(default=None, min_length=8)
    role: str = "viewer"
    email: str | None = None
    phone: str | None = None

class AssistanceIn(BaseModel):
    project_id: int = Field(gt=0)
    veteran_id: int = Field(gt=0)
    assistance_type: str = Field(min_length=2, max_length=150)
    description: str | None = None
    provider_id: int | None = None
    notes: str | None = None
    amount: Decimal | None = Field(default=None, ge=0)
    status: str = "provided"

class PermissionIn(BaseModel):
    permission_name: str = Field(min_length=2, max_length=100)
    description: str | None = None
