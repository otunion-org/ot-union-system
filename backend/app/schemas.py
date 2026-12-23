import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


_SECURE_REF_PATTERN = r"^[A-Za-z0-9._:-]+$"


class MemberCreate(BaseModel):
    """Registration input; membership_number is server-generated and never client supplied."""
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


class DisputeCaseCreate(BaseModel):
    case_number: str = Field(min_length=1, max_length=60, pattern=r"^[A-Za-z0-9._/-]+$")
    case_type: Literal["individual", "collective", "other"]
    issue_category: Literal[
        "dismissal", "wages", "working_conditions", "collective_agreement",
        "disciplinary_action", "other"
    ]
    deadline_at: datetime | None = None
    assigned_to_subject: str | None = Field(default=None, max_length=255)
    secure_record_ref: str | None = Field(
        default=None, max_length=255, pattern=_SECURE_REF_PATTERN
    )


class DisputeCaseStatusUpdate(BaseModel):
    status: Literal[
        "received", "jurisdiction_review", "accepted_for_review",
        "hearing_scheduled", "under_review", "decision_recorded",
        "referred", "withdrawn", "closed"
    ]


class DisputeCaseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    case_number: str
    case_type: str
    issue_category: str
    status: str
    received_at: datetime
    deadline_at: datetime | None
    assigned_to_subject: str | None
    secure_record_ref: str | None


class DisputeHearingCreate(BaseModel):
    hearing_type: Literal[
        "regular", "special", "evidence_review", "party_hearing",
        "follow_up", "reporting"
    ]
    scheduled_at: datetime
    location_code: str | None = Field(default=None, max_length=80)
    notice_sent_at: datetime | None = None
    agenda_document_ref: str | None = Field(
        default=None, max_length=255, pattern=_SECURE_REF_PATTERN
    )


class DisputeHearingUpdate(BaseModel):
    status: Literal["held", "postponed", "cancelled"] | None = None
    minutes_document_ref: str | None = Field(
        default=None, max_length=255, pattern=_SECURE_REF_PATTERN
    )
    decision_document_ref: str | None = Field(
        default=None, max_length=255, pattern=_SECURE_REF_PATTERN
    )


class DisputeHearingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    case_id: uuid.UUID
    hearing_type: str
    scheduled_at: datetime
    location_code: str | None
    status: str
    notice_sent_at: datetime | None
    agenda_document_ref: str | None
    minutes_document_ref: str | None
    decision_document_ref: str | None


class GovernanceMeetingCreate(BaseModel):
    meeting_number: str = Field(min_length=1, max_length=60, pattern=r"^[A-Za-z0-9._/-]+$")
    meeting_type: Literal["governing_body", "circle", "working_group"]
    convening_body: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=240)
    scheduled_at: datetime
    authority_basis_ref: str | None = Field(default=None, max_length=255, pattern=_SECURE_REF_PATTERN)
    agenda_document_ref: str | None = Field(default=None, max_length=255, pattern=_SECURE_REF_PATTERN)


class GovernanceMeetingStatusUpdate(BaseModel):
    status: Literal["held", "postponed", "cancelled"]


class GovernanceMeetingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    meeting_number: str
    meeting_type: str
    convening_body: str
    title: str
    scheduled_at: datetime
    held_at: datetime | None
    status: str
    authority_basis_ref: str | None
    agenda_document_ref: str | None
    minutes_document_ref: str | None


class GovernanceDecisionCreate(BaseModel):
    decision_number: str = Field(min_length=1, max_length=60, pattern=r"^[A-Za-z0-9._/-]+$")
    decision_type: Literal["resolution", "recommendation", "assignment", "information"]
    title: str = Field(min_length=1, max_length=240)
    resolution_summary: str = Field(min_length=1, max_length=1200)
    authority_basis_ref: str | None = Field(default=None, max_length=255, pattern=_SECURE_REF_PATTERN)
    effect_scope: Literal["committee", "circle", "working_group", "members", "external_party"]
    responsible_subject: str | None = Field(default=None, max_length=255)
    due_at: datetime | None = None
    decision_document_ref: str | None = Field(default=None, max_length=255, pattern=_SECURE_REF_PATTERN)


class GovernanceDecisionStatusUpdate(BaseModel):
    status: Literal["in_progress", "implemented", "overdue", "cancelled"]


class GovernanceDecisionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    meeting_id: uuid.UUID
    decision_number: str
    decision_type: str
    title: str
    resolution_summary: str
    authority_basis_ref: str | None
    effect_scope: str
    responsible_subject: str | None
    due_at: datetime | None
    status: str
    decision_document_ref: str | None


class GovernanceAttendanceCreate(BaseModel):
    participant_subject: str = Field(min_length=1, max_length=255)
    participant_role: Literal["elected_leader", "circle_representative", "working_group_member", "secretary", "guest"]
    attendance_status: Literal["present", "absent", "excused", "remote"] = "present"


class GovernanceAttendanceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    meeting_id: uuid.UUID
    participant_subject: str
    participant_role: str
    attendance_status: str


class DisputeDeadlineEventCreate(BaseModel):
    event_type: Literal["unresolved_to_tripartite_10d", "resolved_record_court_confirmation_5d"]
    trigger_received_at: datetime
    due_at: datetime
    due_date_verified_by: str = Field(min_length=1, max_length=255)
    due_date_verification_ref: str | None = Field(default=None, max_length=255, pattern=_SECURE_REF_PATTERN)

    @model_validator(mode="after")
    def validate_due_date_order(self):
        if self.due_at <= self.trigger_received_at:
            raise ValueError("due_at must be after trigger_received_at")
        return self


class DisputeDeadlineFilingUpdate(BaseModel):
    filed_at: datetime
    filing_document_ref: str = Field(min_length=1, max_length=255, pattern=_SECURE_REF_PATTERN)


class DisputeDeadlineEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    case_id: uuid.UUID
    event_type: str
    legal_basis: str
    trigger_received_at: datetime
    due_at: datetime
    due_date_verified_by: str
    due_date_verification_ref: str | None
    status: str
    filed_at: datetime | None
    filing_document_ref: str | None
    created_at: datetime

class DocumentCreate(BaseModel):
    document_id: str = Field(min_length=1, max_length=40, pattern=r"^[A-Za-z0-9._/-]+$")
    direction: Literal["incoming", "outgoing", "internal"]
    document_type: Literal["general", "correspondence", "minutes", "resolution", "contract", "dispute", "evidence", "other"] = "general"
    classification: Literal["public", "internal", "confidential", "restricted"] = "internal"
    reply_to_document_id: uuid.UUID | None = None
    subject: str = Field(min_length=1, max_length=300)
    organization: str | None = Field(default=None, max_length=180)
    owner_subject: str | None = Field(default=None, max_length=255)
    due_at: datetime | None = None
    notes: str | None = Field(default=None, max_length=2000)


class DocumentDeadlineSummary(BaseModel):
    total_open: int
    overdue: int
    due_today: int
    due_within_7_days: int
    without_due_date: int


class DocumentOwnerUpdate(BaseModel):
    owner_subject: str | None = Field(default=None, min_length=1, max_length=255)


class DocumentStatusUpdate(BaseModel):
    status: Literal["registered", "in_progress", "waiting_reply", "closed"]


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: str
    reply_to_document_id: uuid.UUID | None
    direction: str
    document_type: str
    classification: str
    subject: str
    organization: str | None
    owner_subject: str | None
    due_at: datetime | None
    status: str
    notes: str | None
    created_by: str
    created_at: datetime
    updated_at: datetime


class DocumentVersionRead(BaseModel):
    """Read-only metadata for an immutable stored document version."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: uuid.UUID
    version_number: int
    original_filename: str
    content_type: str
    byte_size: int
    sha256: str
    uploaded_by_subject: str
    created_at: datetime


class GovernanceTaskCreate(BaseModel):
    task_number: str = Field(min_length=1, max_length=60, pattern=r"^[A-Za-z0-9._/-]+$")
    title: str = Field(min_length=1, max_length=240)
    description: str | None = Field(default=None, max_length=2000)
    assigned_to_subject: str = Field(min_length=1, max_length=255)
    start_at: datetime | None = None
    due_at: datetime
    evidence_ref: str | None = Field(default=None, max_length=255, pattern=_SECURE_REF_PATTERN)

    @model_validator(mode="after")
    def validate_task_dates(self):
        if self.start_at is not None and self.due_at < self.start_at:
            raise ValueError("due_at must not be before start_at")
        return self


class GovernanceTaskProgressUpdate(BaseModel):
    progress_percent: int = Field(ge=0, le=100)
    status: Literal["open", "in_progress", "blocked", "completed", "cancelled"]
    completion_note: str | None = Field(default=None, max_length=2000)
    evidence_ref: str | None = Field(default=None, max_length=255, pattern=_SECURE_REF_PATTERN)


class GovernanceTaskReview(BaseModel):
    approved: bool
    review_note: str | None = Field(default=None, max_length=2000)


class GovernanceTaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    decision_id: uuid.UUID
    task_number: str
    title: str
    description: str | None
    assigned_to_subject: str
    start_at: datetime | None
    due_at: datetime
    progress_percent: int
    status: str
    completion_note: str | None
    evidence_ref: str | None
    reviewed_by_subject: str | None
    completed_at: datetime | None
    created_by_subject: str
    created_at: datetime
    updated_at: datetime


class DocumentPermissionCreate(BaseModel):
    subject: str = Field(min_length=1, max_length=255)
    permission: Literal["read", "write", "approve", "download"]
    expires_at: datetime | None = None

    @model_validator(mode="after")
    def validate_expiry(self):
        if self.expires_at is not None:
            from datetime import timezone
            expiry = self.expires_at
            if expiry.tzinfo is None:
                expiry = expiry.replace(tzinfo=timezone.utc)
            if expiry <= datetime.now(timezone.utc):
                raise ValueError("expires_at must be in the future")
        return self


class DocumentPermissionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: uuid.UUID
    subject: str
    permission: str
    granted_by_subject: str
    expires_at: datetime | None
    revoked_at: datetime | None
    created_at: datetime


class RoleAssignmentCreate(BaseModel):
    user_id: uuid.UUID
    role: str = Field(min_length=2, max_length=60, pattern=r"^[a-z][a-z0-9:_-]*$")
    authority_ref: str = Field(min_length=1, max_length=255, pattern=_SECURE_REF_PATTERN)
    valid_from: datetime | None = None
    valid_until: datetime | None = None

    @model_validator(mode="after")
    def validate_role_period(self):
        if self.valid_from and self.valid_until and self.valid_until <= self.valid_from:
            raise ValueError("valid_until must be after valid_from")
        for value in (self.valid_from, self.valid_until):
            if value is not None and value.tzinfo is None:
                raise ValueError("Role validity timestamps must include a timezone")
        return self


class RoleAssignmentRevoke(BaseModel):
    reason: str = Field(min_length=3, max_length=500)

    @model_validator(mode="after")
    def validate_reason(self):
        self.reason = self.reason.strip()
        if len(self.reason) < 3:
            raise ValueError("reason must contain at least 3 non-whitespace characters")
        return self


class RoleAssignmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    role: str
    granted_by_subject: str | None
    authority_ref: str | None
    valid_from: datetime
    valid_until: datetime | None
    revoked_at: datetime | None
    revoked_by_subject: str | None
    revocation_reason: str | None
    created_at: datetime


class SignatureRequestCreate(BaseModel):
    document_version_id: uuid.UUID
    workflow_mode: Literal["sequential", "parallel"] = "sequential"
    expires_at: datetime | None = None
    participant_subjects: list[str] = Field(min_length=1, max_length=20)

    @model_validator(mode="after")
    def validate_participants(self):
        if self.expires_at is not None:
            if self.expires_at.tzinfo is None:
                raise ValueError("expires_at must include a timezone")
            from datetime import timezone
            if self.expires_at <= datetime.now(timezone.utc):
                raise ValueError("expires_at must be in the future")
        cleaned = [subject.strip() for subject in self.participant_subjects]
        if any(not subject or len(subject) > 255 for subject in cleaned):
            raise ValueError("Participant subjects must be non-empty and at most 255 characters")
        if len(cleaned) != len(set(cleaned)):
            raise ValueError("Participant subjects must be unique")
        self.participant_subjects = cleaned
        return self


class SignatureParticipantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    subject: str
    sequence_number: int
    status: str
    declined_at: datetime | None


class SignatureRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    document_id: uuid.UUID
    document_version_id: uuid.UUID
    document_sha256: str
    workflow_mode: Literal["sequential", "parallel"]
    status: str
    created_by_subject: str
    created_at: datetime
    expires_at: datetime | None
    cancelled_at: datetime | None


class SignatureVerificationRead(BaseModel):
    request_id: uuid.UUID
    status: str
    document_sha256: str
    provider_configured: bool
    evidence_count: int
    message: str


class SignatureRequestDetail(SignatureRequestRead):
    participants: list[SignatureParticipantRead]


class CircleUserAssignmentCreate(BaseModel):
    user_id: uuid.UUID
    circle_id: uuid.UUID
    authority_ref: str = Field(min_length=1, max_length=255, pattern=_SECURE_REF_PATTERN)
    valid_from: datetime | None = None
    valid_until: datetime | None = None

    @model_validator(mode="after")
    def validate_assignment_period(self):
        if self.valid_from is not None and self.valid_from.tzinfo is None:
            raise ValueError("valid_from must include a timezone")
        if self.valid_until is not None and self.valid_until.tzinfo is None:
            raise ValueError("valid_until must include a timezone")
        if self.valid_from and self.valid_until and self.valid_until <= self.valid_from:
            raise ValueError("valid_until must be after valid_from")
        return self


class CircleUserAssignmentRevoke(BaseModel):
    reason: str = Field(min_length=3, max_length=500)

    @model_validator(mode="after")
    def validate_reason(self):
        self.reason = self.reason.strip()
        if len(self.reason) < 3:
            raise ValueError("reason must contain at least 3 non-whitespace characters")
        return self


class CircleUserAssignmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    circle_id: uuid.UUID
    assigned_by_subject: str
    authority_ref: str
    valid_from: datetime
    valid_until: datetime | None
    revoked_at: datetime | None
    revoked_by_subject: str | None
    revocation_reason: str | None
    created_at: datetime

class MembershipExitRequestCreate(BaseModel):
    reason: str = Field(min_length=3, max_length=1000)


class MembershipExitRequestReview(BaseModel):
    decision: Literal["approve", "reject"]
    note: str = Field(min_length=3, max_length=500)


class MembershipExitRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    member_id: uuid.UUID
    reason: str
    status: str
    requested_by_subject: str
    reviewed_by_subject: str | None
    reviewed_at: datetime | None
    review_note: str | None
    created_at: datetime


class EngagementEventCreate(BaseModel):
    member_id: uuid.UUID
    event_type: Literal["poll_participation", "information_acknowledged", "meeting_attendance", "training_attendance", "suggestion_accepted", "survey_completed", "volunteer_activity"]
    source: Literal["ot_union_hub", "management_portal", "verified_admin"]
    source_event_ref: str = Field(min_length=1, max_length=160, pattern=r"^[A-Za-z0-9._:-]+$")
    occurred_at: datetime
    evidence_ref: str | None = Field(default=None, max_length=255, pattern=_SECURE_REF_PATTERN)

    @model_validator(mode="after")
    def validate_event_time(self):
        if self.occurred_at.tzinfo is None:
            raise ValueError("occurred_at must include a timezone")
        return self


class EngagementEventReview(BaseModel):
    decision: Literal["approved", "rejected"]
    note: str = Field(min_length=3, max_length=500)


class EngagementEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    member_id: uuid.UUID
    event_type: str
    source: str
    source_event_ref: str
    occurred_at: datetime
    status: str
    points_awarded: int
    rule_version: str | None
    evidence_ref: str | None
    reviewed_by_subject: str | None
    reviewed_at: datetime | None
    review_note: str | None
    created_at: datetime


class EngagementSummary(BaseModel):
    approved_events: int
    pending_events: int
    total_points: int
    scoring_active: bool
    message: str


class EngagementPeriodReport(BaseModel):
    period_start: datetime
    period_end: datetime
    approved_events: int
    pending_events: int
    rejected_events: int
    total_points: int
    scoring_active: bool
    event_counts: dict[str, int]
    message: str


class EngagementCircleBreakdown(BaseModel):
    circle_id: uuid.UUID | None
    circle_name: str
    approved_events: int
    pending_events: int
    rejected_events: int


class EngagementManagementReport(EngagementPeriodReport):
    circle_breakdown: list[EngagementCircleBreakdown]


class SafetyIncidentCreate(BaseModel):
    occurred_at: datetime
    location: str = Field(min_length=2, max_length=180)
    category: Literal["slip_trip_fall", "vehicle", "equipment", "ergonomics", "chemical", "environment", "near_miss", "other"]
    severity: Literal["low", "medium", "high", "critical"]
    description: str = Field(min_length=5, max_length=2000)
    secure_evidence_ref: str | None = Field(default=None, max_length=255, pattern=_SECURE_REF_PATTERN)
    confidentiality: Literal["standard", "restricted"] = "standard"

    @model_validator(mode="after")
    def validate_incident_time(self):
        if self.occurred_at.tzinfo is None:
            raise ValueError("occurred_at must include a timezone")
        return self


class SafetyIncidentStatusUpdate(BaseModel):
    status: Literal["triage", "action_pending", "resolved", "closed"]


class SafetyIncidentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    occurred_at: datetime
    location: str
    category: str
    severity: str
    description: str
    secure_evidence_ref: str | None
    confidentiality: str
    status: str
    reported_by_subject: str
    reviewed_by_subject: str | None
    reviewed_at: datetime | None
    created_at: datetime
