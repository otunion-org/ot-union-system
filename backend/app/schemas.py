import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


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
    document_id: str = Field(min_length=1, max_length=40, pattern=r"^[A-Za-z0-9._/-]+$")
    direction: Literal["incoming", "outgoing", "internal"]
    subject: str = Field(min_length=1, max_length=300)
    organization: str | None = Field(default=None, max_length=180)
    owner_subject: str | None = Field(default=None, max_length=255)
    due_at: datetime | None = None
    notes: str | None = Field(default=None, max_length=2000)


class DocumentStatusUpdate(BaseModel):
    status: Literal["registered", "in_progress", "waiting_reply", "closed"]


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: str
    direction: str
    subject: str
    organization: str | None
    owner_subject: str | None
    due_at: datetime | None
    status: str
    notes: str | None
    created_by: str
    created_at: datetime
    updated_at: datetime
