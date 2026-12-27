import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MemberCreate(BaseModel):
    membership_number: str = Field(min_length=1, max_length=50, pattern=r"^[A-Za-z0-9._-]+$")
    circle_id: uuid.UUID | None = None


class MemberStatusUpdate(BaseModel):
    status: Literal["pending", "active", "suspended", "resigned"]


class MemberStatusHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    previous_status: str | None
    new_status: str
    changed_by: str
    note: str | None
    changed_at: datetime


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
    document_number: str | None = Field(default=None, min_length=1, max_length=60, pattern=r"^[A-Za-zА-Яа-яӨөҮүЁё0-9._/-]+$")
    title: str = Field(min_length=1, max_length=240)
    direction: Literal["incoming", "outgoing", "internal"]
    document_type: Literal["letter", "decision", "minutes", "agreement", "report", "other"]
    category_code: Literal["GOV", "COR", "CBA", "MTG", "LEG", "HSE", "FIN", "MEM", "EVD", "MED", "TMP"] = "COR"
    counterparty: str | None = Field(default=None, max_length=180)
    document_date: date | None = None
    received_at: datetime | None = None
    sent_at: datetime | None = None
    responsible_unit: str | None = Field(default=None, max_length=160)
    due_date: date | None = None
    summary: str | None = Field(default=None, max_length=2000)
    classification: Literal["internal", "confidential", "restricted"] = "internal"


class DocumentVersionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Storage keys and checksums are server-managed only after private upload is implemented.
    change_note: str = Field(min_length=1, max_length=500)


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
    category_code: str
    counterparty: str | None
    document_date: date | None
    received_at: datetime | None
    sent_at: datetime | None
    responsible_unit: str | None
    due_date: date | None
    summary: str | None
    classification: str
    status: str
    created_by: str
    created_at: datetime
    updated_at: datetime



class DocumentStatusUpdate(BaseModel):
    status: Literal["registered", "in_review", "assigned", "responded", "closed", "archived"]


class DocumentAssignmentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    assignee_subject: str = Field(min_length=1, max_length=255)
    responsible_unit: str | None = Field(default=None, max_length=160)
    due_date: date | None = None
    note: str | None = Field(default=None, max_length=1000)


class DocumentAssignmentStatusUpdate(BaseModel):
    status: Literal["open", "in_progress", "completed", "cancelled"]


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
    updated_at: datetime

class DocumentDashboardSummary(BaseModel):
    as_of: date
    total_documents: int
    overdue_documents: int
    due_soon_documents: int
    open_assignments: int
    overdue_assignments: int
    documents_by_status: dict[str, int]
    documents_by_category: dict[str, int]

class DocumentDueItem(BaseModel):
    item_type: Literal["document", "assignment"]
    due_date: date
    days_until_due: int
    document_id: uuid.UUID
    document_number: str
    title: str
    document_status: str
    assignment_id: uuid.UUID | None = None
    assignee_subject: str | None = None
    responsible_unit: str | None = None
    assignment_status: str | None = None



class MeetingCreate(BaseModel):
    title: str = Field(min_length=1, max_length=240)
    meeting_type: Literal["board", "member", "committee", "negotiation", "other"] = "committee"
    starts_at: datetime
    location: str | None = Field(default=None, max_length=180)
    agenda: str = Field(min_length=1, max_length=5000)


class MeetingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    title: str
    meeting_type: str
    starts_at: datetime
    location: str | None
    agenda: str
    status: str
    created_by: str
    created_at: datetime


class MeetingDecisionCreate(BaseModel):
    decision_text: str = Field(min_length=1, max_length=3000)
    owner_subject: str = Field(min_length=1, max_length=255)
    responsible_unit: str | None = Field(default=None, max_length=160)
    due_date: date | None = None


class MeetingDecisionStatusUpdate(BaseModel):
    status: Literal["open", "in_progress", "completed", "cancelled"]


class MeetingDecisionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    meeting_id: uuid.UUID
    decision_text: str
    owner_subject: str
    responsible_unit: str | None
    due_date: date | None
    status: str
    created_by: str
    created_at: datetime
    updated_at: datetime


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=240)
    description: str | None = Field(default=None, max_length=3000)
    owner_subject: str = Field(min_length=1, max_length=255)
    responsible_unit: str | None = Field(default=None, max_length=160)
    due_date: date | None = None
    decision_id: uuid.UUID | None = None


class TaskStatusUpdate(BaseModel):
    status: Literal["open", "in_progress", "completed", "cancelled"]


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    decision_id: uuid.UUID | None
    title: str
    description: str | None
    owner_subject: str
    responsible_unit: str | None
    due_date: date | None
    status: str
    created_by: str
    created_at: datetime
    updated_at: datetime


class TaskDashboardSummary(BaseModel):
    as_of: date
    total_tasks: int
    active_tasks: int
    overdue_tasks: int
    due_soon_tasks: int
    completed_tasks: int
    tasks_by_status: dict[str, int]
    tasks_by_unit: dict[str, int]


class TaskCompletionReportCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    report_text: str = Field(min_length=1, max_length=5000)


class TaskCompletionReportReview(BaseModel):
    model_config = ConfigDict(extra="forbid")
    outcome: Literal["accepted", "revision_requested"]
    review_note: str | None = Field(default=None, max_length=2000)


class TaskCompletionReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    task_id: uuid.UUID
    report_text: str
    outcome: str
    submitted_by: str
    submitted_at: datetime
    reviewer_subject: str | None
    review_note: str | None
    reviewed_at: datetime | None


class MeetingAttendanceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    attendee_subject: str = Field(min_length=1, max_length=255)
    display_name: str = Field(min_length=1, max_length=180)
    responsible_unit: str | None = Field(default=None, max_length=160)
    status: Literal["present", "remote", "excused", "absent"] = "present"
    note: str | None = Field(default=None, max_length=500)


class MeetingAttendanceStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["present", "remote", "excused", "absent"]
    note: str | None = Field(default=None, max_length=500)


class MeetingAttendanceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    meeting_id: uuid.UUID
    attendee_subject: str
    display_name: str
    responsible_unit: str | None
    status: str
    note: str | None
    recorded_by: str
    recorded_at: datetime

class MeetingMinutesCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    chairperson: str = Field(min_length=1, max_length=180)
    secretary: str = Field(min_length=1, max_length=180)
    summary: str = Field(min_length=1, max_length=5000)
    discussion: str = Field(min_length=1, max_length=10000)
    voting_record: str | None = Field(default=None, max_length=5000)
    resolutions: str = Field(min_length=1, max_length=10000)
    attachments_note: str | None = Field(default=None, max_length=2000)
    status: Literal["draft", "final"] = "draft"
    change_note: str = Field(min_length=1, max_length=500)


class MeetingMinutesRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    meeting_id: uuid.UUID
    version_number: int
    chairperson: str
    secretary: str
    summary: str
    discussion: str
    voting_record: str | None
    resolutions: str
    attachments_note: str | None
    status: str
    change_note: str
    created_by: str
    created_at: datetime


class AgreementVersionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=240)
    term_start: date
    term_end: date
    signed_at: date | None = None
    source_document_id: uuid.UUID | None = None
    source_sha256: str | None = Field(default=None, min_length=64, max_length=64, pattern=r"^[a-fA-F0-9]{64}$")


class AgreementVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    title: str
    term_start: date
    term_end: date
    signed_at: date | None
    source_document_id: uuid.UUID | None
    source_sha256: str | None
    source_review_status: str
    created_by: str
    created_at: datetime


class AgreementChapterCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    chapter_number: int = Field(ge=1, le=20)
    title_mn: str = Field(min_length=1, max_length=300)


class AgreementChapterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    agreement_version_id: uuid.UUID
    chapter_number: int
    title_mn: str


class AgreementClauseCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    chapter_id: uuid.UUID
    clause_number: str = Field(min_length=1, max_length=20, pattern=r"^\d{1,2}\.\d{1,3}$")
    text_mn: str = Field(min_length=1, max_length=12000)
    source_page_start: int | None = Field(default=None, ge=1)
    source_page_end: int | None = Field(default=None, ge=1)


class AgreementClauseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    agreement_version_id: uuid.UUID
    chapter_id: uuid.UUID
    clause_number: str
    text_mn: str
    source_page_start: int | None
    source_page_end: int | None
    source_review_status: str
    approved_at: datetime | None
    approved_by: str | None


class ClauseObligationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    responsible_party: Literal["employer", "union", "joint", "employee", "other"]
    responsible_unit: str | None = Field(default=None, max_length=160)
    obligation_summary: str = Field(min_length=1, max_length=2000)
    deadline_type: Literal["fixed_date", "recurring", "event_triggered", "none"] = "none"
    due_date: date | None = None


class ClauseObligationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    clause_id: uuid.UUID
    responsible_party: str
    responsible_unit: str | None
    obligation_summary: str
    deadline_type: str
    due_date: date | None
    created_by: str
    created_at: datetime


class ClauseReviewCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    implementation_status: Literal["not_assessed", "in_progress", "implemented", "partially_implemented", "not_implemented", "disputed", "evidence_missing"]
    review_period_start: date | None = None
    review_period_end: date | None = None
    union_assessment: str = Field(min_length=1, max_length=5000)
    employer_response: str | None = Field(default=None, max_length=5000)


class ClauseReviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    clause_id: uuid.UUID
    implementation_status: str
    review_period_start: date | None
    review_period_end: date | None
    union_assessment: str
    employer_response: str | None
    reviewed_by: str
    reviewed_at: datetime


class ClauseEvidenceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    document_id: uuid.UUID
    evidence_type: Literal["letter", "minutes", "report", "decision", "other"]
    description: str | None = Field(default=None, max_length=1000)


class ClauseEvidenceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    clause_review_id: uuid.UUID
    document_id: uuid.UUID
    evidence_type: str
    description: str | None
    added_by: str
    added_at: datetime


class AgreementClauseApprove(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_sha256: str = Field(min_length=64, max_length=64, pattern=r"^[a-fA-F0-9]{64}$")
    confirmation: Literal["I_VISUALLY_VERIFIED_AGAINST_SIGNED_MONGOLIAN_SOURCE"]


class AgreementDraftClauseImport(BaseModel):
    model_config = ConfigDict(extra="forbid")
    number: str = Field(min_length=3, max_length=20, pattern=r"^\d{1,2}\.\d{1,3}$")
    chapter: int = Field(ge=1, le=10)
    text_mn: str = Field(min_length=1, max_length=12000)
    source_page_start: int = Field(ge=1, le=500)
    source_page_end: int = Field(ge=1, le=500)


class AgreementDraftImport(BaseModel):
    """Unapproved, source-checksum-bound bulk import of a Mongolian CBA draft."""
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=240)
    term_start: date
    term_end: date
    signed_at: date | None = None
    source_sha256: str = Field(min_length=64, max_length=64, pattern=r"^[a-fA-F0-9]{64}$")
    clauses: list[AgreementDraftClauseImport] = Field(min_length=1, max_length=100)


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
