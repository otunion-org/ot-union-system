import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class LegalSourceCreate(BaseModel):
    code: str = Field(min_length=1, max_length=60, pattern=r"^[A-Za-z0-9._-]+$")
    title: str = Field(min_length=1, max_length=240)
    source_url: HttpUrl | None = None
    jurisdiction: str = Field(default="Монгол Улс", max_length=80)
    effective_from: datetime | None = None
    effective_to: datetime | None = None


class LegalSourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    code: str
    title: str
    source_url: str | None
    jurisdiction: str
    effective_from: datetime | None
    effective_to: datetime | None
    is_verified: bool
    verified_at: datetime | None
    created_at: datetime


class LegalSourceVersionCreate(BaseModel):
    citation: str = Field(min_length=1, max_length=240)
    summary: str | None = Field(default=None, max_length=10000)
    effective_from: datetime | None = None
    effective_to: datetime | None = None


class ComplianceRuleCreate(BaseModel):
    source_id: uuid.UUID | None = None
    code: str = Field(min_length=1, max_length=60, pattern=r"^[A-Za-z0-9._-]+$")
    title: str = Field(min_length=1, max_length=240)
    article_reference: str | None = Field(default=None, max_length=160)
    description: str = Field(min_length=1, max_length=5000)
    severity: Literal["red", "yellow"] = "yellow"
    check_type: Literal["required_phrase", "forbidden_phrase"] = "required_phrase"
    patterns: list[str] = Field(min_length=1, max_length=30)
    remediation: str | None = Field(default=None, max_length=5000)


class ComplianceRuleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    source_id: uuid.UUID | None
    code: str
    title: str
    article_reference: str | None
    description: str
    severity: str
    check_type: str
    remediation: str | None
    is_active: bool


class ComplianceScanRequest(BaseModel):
    text: str = Field(min_length=1, max_length=100000)
    document_id: uuid.UUID | None = None
    document_version_id: uuid.UUID | None = None


class ComplianceFindingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    rule_id: uuid.UUID
    severity: str
    finding_code: str
    message: str
    evidence_excerpt: str | None
    remediation: str | None


class ComplianceScanRead(BaseModel):
    id: uuid.UUID
    status: str
    rules_checked: int
    findings: list[ComplianceFindingRead]
    disclaimer: str = "Энэ нь автомат урьдчилсан шалгалт бөгөөд хуульчийн дүгнэлт, хүчин төгөлдөр хуулийн баталгаажуулалтыг орлохгүй."


class LegalReviewCreate(BaseModel):
    decision: Literal["accepted", "changes_required", "escalated"]
    comment: str = Field(min_length=1, max_length=10000)
