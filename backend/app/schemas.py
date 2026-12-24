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
    document_number: str = Field(min_length=1, max_length=60, pattern=r"^[A-Za-zА-Яа-яӨөҮүЁё0-9._/-]+$")
    title: str = Field(min_length=1, max_length=240)
    direction: Literal["incoming", "outgoing", "internal"]
    document_type: Literal["letter", "decision", "minutes", "agreement", "report", "other"]
    classification: Literal["internal", "confidential", "restricted"] = "internal"


class DocumentVersionCreate(BaseModel):
    change_note: str = Field(min_length=1, max_length=500)
    file_object_key: str | None = Field(default=None, max_length=500)
    checksum_sha256: str | None = Field(default=None, min_length=64, max_length=64, pattern=r"^[a-fA-F0-9]{64}$")


class DocumentVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    version_number: int
    change_note: str
    checksum_sha256: str | None
    created_by: str
    created_at: datetime


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    document_number: str
    title: str
    direction: str
    document_type: str
    classification: str
    status: str
    created_by: str
    created_at: datetime
    updated_at: datetime
