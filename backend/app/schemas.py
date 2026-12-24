import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MemberCreate(BaseModel):
    membership_number: str = Field(min_length=1, max_length=50, pattern=r"^[A-Za-z0-9._-]+$")
    circle_id: uuid.UUID | None = None


class MemberStatusUpdate(BaseModel):
    status: Literal["pending", "active", "suspended", "resigned"]


class MemberCircleUpdate(BaseModel):
    circle_id: uuid.UUID | None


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


class DocumentCreate(BaseModel):
    document_type: Literal["incoming", "outgoing", "decision", "meeting_minutes", "other"]
    title: str = Field(min_length=1, max_length=180)
    counterparty: str | None = Field(default=None, max_length=180)
    document_date: date
    responsible_unit: str | None = Field(default=None, max_length=120)
    due_date: date | None = None
    summary: str | None = Field(default=None, max_length=4000)

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Title cannot be blank")
        return normalized


class DocumentStatusUpdate(BaseModel):
    status: Literal["draft", "registered", "awaiting_response", "resolved", "archived"]


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    document_number: str
    document_type: str
    title: str
    counterparty: str | None
    document_date: date
    responsible_unit: str | None
    due_date: date | None
    summary: str | None
    status: str
    created_by: str
    created_at: datetime
    updated_at: datetime


class DocumentAssignmentCreate(BaseModel):
    assignee_subject: str = Field(min_length=1, max_length=255)
    responsible_unit: str | None = Field(default=None, max_length=120)
    due_date: date | None = None
    note: str | None = Field(default=None, max_length=2000)


class DocumentAssignmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    document_id: uuid.UUID
    assignee_subject: str
    assigned_by: str
    responsible_unit: str | None
    due_date: date | None
    note: str | None
    status: str
    created_at: datetime


class DocumentAssignmentStatusUpdate(BaseModel):
    status: Literal["open", "in_progress", "completed", "cancelled"]


class DocumentVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    document_id: uuid.UUID
    version_number: int
    title: str
    status: str
    summary: str | None
    changed_by: str
    change_note: str | None
    created_at: datetime


class DocumentAttachmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    document_id: uuid.UUID
    original_filename: str
    media_type: str
    byte_size: int
    sha256: str
    uploaded_by: str
    created_at: datetime
