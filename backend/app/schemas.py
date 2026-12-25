import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MemberRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    membership_number: str
    status: str
    circle_id: uuid.UUID | None
    created_at: datetime


class CircleCreate(BaseModel):
    code: str = Field(min_length=1, max_length=40, pattern=r"^[A-Za-z0-9._-]+$")
    name: str = Field(min_length=1, max_length=160)


class CircleUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=40, pattern=r"^[A-Za-z0-9._-]+$")
    name: str | None = Field(default=None, min_length=1, max_length=160)
    is_active: bool | None = None


class CircleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    name: str
    is_active: bool
    created_at: datetime


class AuditEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    actor_subject: str
    action: str
    target_type: str
    target_id: str
    occurred_at: datetime


class CircleSummaryRead(BaseModel):
    circle_id: uuid.UUID
    code: str
    name: str
    is_active: bool
    members_total: int
    members_active: int
    members_pending: int


class LegalRecordCreate(BaseModel):
    form_code: str = Field(min_length=8, max_length=24, pattern=r"^(LEG-MEM-00[1-3]|LEG-CASE-00[1-7]|LEG-REP-001|LEG-AUD-001|LEG-COM-001)$")
    form_name: str = Field(min_length=3, max_length=200)
    case_number: str | None = Field(default=None, max_length=80)
    status: str = Field(default="new", max_length=40)
    payload: dict = Field(default_factory=dict)
    due_date: datetime | None = None


class LegalRecordRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    form_code: str
    form_name: str
    case_number: str | None
    status: str
    payload: dict
    due_date: datetime | None
    deadline_approval: str
    approved_by: str | None
    approved_at: datetime | None
    created_by: str
    created_at: datetime
    updated_at: datetime


class LegalDeadlineApproval(BaseModel):
    due_date: datetime
    note: str = Field(min_length=5, max_length=2000)


INNOVATION_MODULES = {
    "command", "compliance", "disputes", "safetyhub", "tasks", "insights",
    "signatures", "transparency", "newsroom", "performance", "knowledge", "circlepulse",
    "documents", "meetings", "minutes", "task_reports",
}


class InnovationRecordCreate(BaseModel):
    module_key: str = Field(min_length=3, max_length=40)
    title: str = Field(min_length=2, max_length=240)
    status: str = Field(default="new", min_length=1, max_length=40)
    due_date: datetime | None = None
    payload: dict = Field(default_factory=dict)


class InnovationRecordUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=240)
    status: str | None = Field(default=None, min_length=1, max_length=40)
    due_date: datetime | None = None
    payload: dict | None = None


class InnovationRecordRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    module_key: str
    title: str
    status: str
    due_date: datetime | None
    payload: dict
    created_by: str
    updated_by: str
    created_at: datetime
    updated_at: datetime
