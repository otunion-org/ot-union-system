import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CategoryCreate(BaseModel):
    code: str = Field(min_length=1, max_length=40, pattern=r"^[A-Za-z0-9._-]+$")
    name: str = Field(min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=500)


class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    code: str
    name: str
    description: str | None
    is_active: bool
    created_at: datetime


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=240)
    description: str | None = Field(default=None, max_length=5000)
    category_id: uuid.UUID | None = None
    classification: Literal["internal", "restricted", "confidential"] = "internal"
    retention_until: datetime | None = None


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    document_number: str
    title: str
    description: str | None
    category_id: uuid.UUID | None
    classification: str
    status: str
    created_by: str
    current_version: int
    retention_until: datetime | None
    archived_at: datetime | None
    created_at: datetime
    updated_at: datetime


class VersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    version_number: int
    original_filename: str
    media_type: str
    file_size: int
    sha256: str
    uploaded_by: str
    created_at: datetime


class WorkflowAction(BaseModel):
    action: Literal["approve", "reject", "request_changes", "assign"]
    comment: str | None = Field(default=None, max_length=4000)
    assigned_to: str | None = Field(default=None, max_length=255)
    due_at: datetime | None = None


class AccessGrantCreate(BaseModel):
    user_subject: str = Field(min_length=1, max_length=255)


class WorkflowEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    action: str
    actor_subject: str
    assigned_to: str | None
    comment: str | None
    due_at: datetime | None
    created_at: datetime
