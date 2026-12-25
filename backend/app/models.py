import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Tenant(Base):
    """Organization boundary for future multi-tenant operation."""

    __tablename__ = "tenants"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    slug: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class Circle(Base):
    """Configurable union circle; circle count is intentionally not hard-coded."""

    __tablename__ = "circles"
    __table_args__ = (UniqueConstraint("tenant_id", "code", name="uq_circle_tenant_code"), UniqueConstraint("tenant_id", "id", name="uq_circle_tenant_id"))

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class Member(Base):
    """Minimal membership record. Add personal fields only after privacy controls exist."""

    __tablename__ = "members"
    __table_args__ = (
        UniqueConstraint("tenant_id", "membership_number", name="uq_member_tenant_number"),
        UniqueConstraint("tenant_id", "id", name="uq_member_tenant_id"),
        ForeignKeyConstraint(["tenant_id", "circle_id"], ["circles.tenant_id", "circles.id"], name="fk_member_circle_tenant"),
        Index("ix_member_tenant_status", "tenant_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    circle_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True, index=True)
    membership_number: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="pending", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class UserAccount(Base):
    """Authentication identity reference; passwords and tokens are never stored here."""

    __tablename__ = "user_accounts"
    __table_args__ = (
        UniqueConstraint("tenant_id", "issuer", "subject", name="uq_user_external_identity"),
        UniqueConstraint("tenant_id", "id", name="uq_user_account_tenant_id"),
        ForeignKeyConstraint(["tenant_id", "member_id"], ["members.tenant_id", "members.id"], name="fk_user_account_member_tenant"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    member_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True, index=True)
    issuer: Mapped[str] = mapped_column(String(255), nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class RoleAssignment(Base):
    """Tenant-scoped role grant with explicit authority and revocation metadata."""

    __tablename__ = "role_assignments"
    __table_args__ = (
        Index("uq_active_tenant_user_role", "tenant_id", "user_id", "role", unique=True, sqlite_where=__import__("sqlalchemy").text("revoked_at IS NULL"), postgresql_where=__import__("sqlalchemy").text("revoked_at IS NULL")),
        ForeignKeyConstraint(["tenant_id", "user_id"], ["user_accounts.tenant_id", "user_accounts.id"], name="fk_role_assignment_user_tenant"),
        CheckConstraint("valid_until IS NULL OR valid_until > valid_from", name="ck_role_assignment_validity_order"),
        CheckConstraint(
            "(revoked_at IS NULL AND revoked_by_subject IS NULL AND revocation_reason IS NULL) OR "
            "(revoked_at IS NOT NULL AND revoked_by_subject IS NOT NULL AND revocation_reason IS NOT NULL)",
            name="ck_role_assignment_revocation_complete",
        ),
        Index("ix_role_assignment_tenant_user_active", "tenant_id", "user_id", "revoked_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(60), nullable=False)
    granted_by_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    authority_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_by_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    revocation_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class AuditEvent(Base):
    """Append-only style security/audit metadata; never store sensitive payloads here."""

    __tablename__ = "audit_events"
    __table_args__ = (Index("ix_audit_tenant_time", "tenant_id", "occurred_at"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    actor_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    action: Mapped[str] = mapped_column(String(80), nullable=False)
    target_type: Mapped[str] = mapped_column(String(80), nullable=False)
    target_id: Mapped[str] = mapped_column(String(80), nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class DisputeCase(Base):
    """Minimal tenant-scoped dispute record; case documents stay in secure document storage."""

    __tablename__ = "dispute_cases"
    __table_args__ = (
        UniqueConstraint("tenant_id", "case_number", name="uq_dispute_tenant_case_number"),
        Index("ix_dispute_case_tenant_status", "tenant_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    case_number: Mapped[str] = mapped_column(String(60), nullable=False)
    case_type: Mapped[str] = mapped_column(String(24), nullable=False)
    issue_category: Mapped[str] = mapped_column(String(60), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="received", nullable=False)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    deadline_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    assigned_to_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    secure_record_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)


class DisputeHearing(Base):
    """A scheduled commission hearing; minutes and decisions are referenced securely."""

    __tablename__ = "dispute_hearings"
    __table_args__ = (Index("ix_dispute_hearing_tenant_time", "tenant_id", "scheduled_at"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    case_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("dispute_cases.id"), nullable=False, index=True)
    hearing_type: Mapped[str] = mapped_column(String(32), nullable=False)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    location_code: Mapped[str | None] = mapped_column(String(80), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="scheduled", nullable=False)
    notice_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    agenda_document_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    minutes_document_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    decision_document_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)


class GovernanceMeeting(Base):
    """Internal union governance meeting; legal authority is recorded, never inferred."""

    __tablename__ = "governance_meetings"
    __table_args__ = (
        UniqueConstraint("tenant_id", "meeting_number", name="uq_governance_meeting_number"),
        UniqueConstraint("tenant_id", "id", name="uq_governance_meeting_tenant_id"),
        Index("ix_governance_meeting_tenant_time", "tenant_id", "scheduled_at"),
        Index("ix_governance_meeting_tenant_type", "tenant_id", "meeting_type"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    meeting_number: Mapped[str] = mapped_column(String(60), nullable=False)
    meeting_type: Mapped[str] = mapped_column(String(32), nullable=False)
    convening_body: Mapped[str] = mapped_column(String(120), nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    held_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="planned", nullable=False)
    authority_basis_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    agenda_document_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    minutes_document_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)


class GovernanceDecision(Base):
    """Decision record with explicit scope/effect and source-of-authority reference."""

    __tablename__ = "governance_decisions"
    __table_args__ = (
        UniqueConstraint("tenant_id", "decision_number", name="uq_governance_decision_number"),
        UniqueConstraint("tenant_id", "id", name="uq_governance_decision_tenant_id"),
        ForeignKeyConstraint(
            ["tenant_id", "meeting_id"],
            ["governance_meetings.tenant_id", "governance_meetings.id"],
            name="fk_governance_decision_meeting_tenant",
        ),
        Index("ix_governance_decision_tenant_meeting", "tenant_id", "meeting_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    meeting_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    decision_number: Mapped[str] = mapped_column(String(60), nullable=False)
    decision_type: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    resolution_summary: Mapped[str] = mapped_column(String(1200), nullable=False)
    authority_basis_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    effect_scope: Mapped[str] = mapped_column(String(32), nullable=False)
    responsible_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="recorded", nullable=False)
    decision_document_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)


class GovernanceAttendance(Base):
    """Attendance metadata; it does not calculate quorum or voting eligibility."""

    __tablename__ = "governance_attendance"
    __table_args__ = (
        UniqueConstraint("tenant_id", "meeting_id", "participant_subject", name="uq_governance_attendance_person"),
        ForeignKeyConstraint(
            ["tenant_id", "meeting_id"],
            ["governance_meetings.tenant_id", "governance_meetings.id"],
            name="fk_governance_attendance_meeting_tenant",
        ),
        Index("ix_governance_attendance_meeting", "tenant_id", "meeting_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    meeting_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    participant_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    participant_role: Mapped[str] = mapped_column(String(80), nullable=False)
    attendance_status: Mapped[str] = mapped_column(String(24), default="present", nullable=False)
    recorded_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)


class DisputeDeadlineEvent(Base):
    """Separate statutory deadline trigger and completion record for a dispute case."""

    __tablename__ = "dispute_deadline_events"
    __table_args__ = (
        UniqueConstraint("tenant_id", "case_id", "event_type", name="uq_dispute_case_deadline_event"),
        Index("ix_dispute_deadline_tenant_due", "tenant_id", "due_at"),
        Index("ix_dispute_deadline_tenant_status", "tenant_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    case_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("dispute_cases.id"), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(48), nullable=False)
    legal_basis: Mapped[str] = mapped_column(String(120), nullable=False)
    trigger_received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    due_date_verified_by: Mapped[str] = mapped_column(String(255), nullable=False)
    due_date_verification_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="open", nullable=False)
    filed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    filing_document_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

class Document(Base):
    """Tenant-scoped document register. Attachments are intentionally out of scope here."""

    __tablename__ = "documents"
    __table_args__ = (
        UniqueConstraint("tenant_id", "document_id", name="uq_document_tenant_number"),
        UniqueConstraint("tenant_id", "id", name="uq_document_tenant_id"),
        ForeignKeyConstraint(["tenant_id", "reply_to_document_id"], ["documents.tenant_id", "documents.id"], name="fk_document_reply_same_tenant"),
        Index("ix_document_tenant_status_due", "tenant_id", "status", "due_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    document_id: Mapped[str] = mapped_column(String(40), nullable=False)
    reply_to_document_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    direction: Mapped[str] = mapped_column(String(16), nullable=False)
    document_type: Mapped[str] = mapped_column(String(40), default="general", nullable=False)
    classification: Mapped[str] = mapped_column(String(24), default="internal", nullable=False)
    subject: Mapped[str] = mapped_column(String(300), nullable=False)
    organization: Mapped[str | None] = mapped_column(String(180), nullable=True)
    owner_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="registered", nullable=False)
    notes: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)


class DocumentVersion(Base):
    """Immutable file-version metadata; file bytes live in private object storage."""

    __tablename__ = "document_versions"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "document_id"],
            ["documents.tenant_id", "documents.id"],
            name="fk_document_version_document_tenant",
        ),
        UniqueConstraint("tenant_id", "id", name="uq_document_version_tenant_id"),
        UniqueConstraint(
            "tenant_id", "document_id", "version_number",
            name="uq_document_version_number",
        ),
        UniqueConstraint("storage_key", name="uq_document_version_storage_key"),
        CheckConstraint("version_number >= 1", name="ck_document_version_positive_number"),
        CheckConstraint("byte_size > 0", name="ck_document_version_positive_size"),
        CheckConstraint("length(sha256) = 64", name="ck_document_version_sha256_length"),
        Index("ix_document_versions_tenant_document", "tenant_id", "document_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False)
    document_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    storage_key: Mapped[str] = mapped_column(String(512), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(127), nullable=False)
    byte_size: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    uploaded_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class DocumentPermission(Base):
    """Explicit document ACL grant; enforcement is added only with the secured API layer."""

    __tablename__ = "document_permissions"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "document_id"],
            ["documents.tenant_id", "documents.id"],
            name="fk_document_permission_document_tenant",
        ),
        CheckConstraint(
            "permission IN ('read', 'write', 'approve', 'download')",
            name="ck_document_permission_value",
        ),
        Index("ix_document_permission_subject", "tenant_id", "document_id", "subject"),
        Index("ix_document_permission_expiry", "tenant_id", "expires_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False)
    document_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    permission: Mapped[str] = mapped_column(String(24), nullable=False)
    granted_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class GovernanceTask(Base):
    """Action item linked to a decision within the same tenant."""

    __tablename__ = "governance_tasks"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "decision_id"],
            ["governance_decisions.tenant_id", "governance_decisions.id"],
            name="fk_governance_task_decision_tenant",
        ),
        UniqueConstraint("tenant_id", "task_number", name="uq_governance_task_number"),
        Index("ix_governance_task_tenant_status_due", "tenant_id", "status", "due_at"),
        Index("ix_governance_task_tenant_decision", "tenant_id", "decision_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    decision_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    task_number: Mapped[str] = mapped_column(String(60), nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    assigned_to_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    start_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    progress_percent: Mapped[int] = mapped_column(default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="open", nullable=False)
    completion_note: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    evidence_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reviewed_by_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)


class SignatureRequest(Base):
    """A request to sign one immutable document version; never stores signing secrets."""

    __tablename__ = "signature_requests"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "document_id"],
            ["documents.tenant_id", "documents.id"],
            name="fk_signature_request_document_tenant",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "document_version_id"],
            ["document_versions.tenant_id", "document_versions.id"],
            name="fk_signature_request_version_tenant",
        ),
        CheckConstraint("status IN ('pending', 'partially_signed', 'signed', 'declined', 'cancelled', 'expired')", name="ck_signature_request_status"),
        CheckConstraint("length(document_sha256) = 64", name="ck_signature_request_hash_length"),
        CheckConstraint("workflow_mode IN ('sequential', 'parallel')", name="ck_signature_request_workflow_mode"),
        Index("ix_signature_request_tenant_status", "tenant_id", "status", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    document_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    document_version_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    document_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    workflow_mode: Mapped[str] = mapped_column(String(16), default="sequential", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="pending", nullable=False)
    created_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SignatureParticipant(Base):
    """Named signer identity; signing authority is always rechecked at action time."""

    __tablename__ = "signature_participants"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "request_id"],
            ["signature_requests.tenant_id", "signature_requests.id"],
            name="fk_signature_participant_request_tenant",
        ),
        UniqueConstraint("tenant_id", "request_id", "subject", name="uq_signature_participant_subject"),
        CheckConstraint("status IN ('pending', 'declined', 'signed')", name="ck_signature_participant_status"),
        CheckConstraint("sequence_number >= 1", name="ck_signature_participant_sequence_positive"),
        Index("ix_signature_participant_subject", "tenant_id", "subject", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    request_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    sequence_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="pending", nullable=False)
    declined_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class SignatureEvidence(Base):
    """Provider-verified evidence only; records cannot be created by client signing claims."""

    __tablename__ = "signature_evidence"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "request_id"],
            ["signature_requests.tenant_id", "signature_requests.id"],
            name="fk_signature_evidence_request_tenant",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "request_id", "participant_subject"],
            ["signature_participants.tenant_id", "signature_participants.request_id", "signature_participants.subject"],
            name="fk_signature_evidence_participant",
        ),
        UniqueConstraint("tenant_id", "provider", "provider_evidence_id", name="uq_signature_provider_evidence"),
        CheckConstraint("length(document_sha256) = 64", name="ck_signature_evidence_hash_length"),
        Index("ix_signature_evidence_request", "tenant_id", "request_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    request_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    participant_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    provider: Mapped[str] = mapped_column(String(80), nullable=False)
    provider_evidence_id: Mapped[str] = mapped_column(String(255), nullable=False)
    document_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    certificate_subject: Mapped[str | None] = mapped_column(String(500), nullable=True)
    certificate_serial: Mapped[str | None] = mapped_column(String(255), nullable=True)
    signed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class CircleUserAssignment(Base):
    """Time-bounded assignment of an authenticated account to one union circle."""

    __tablename__ = "circle_user_assignments"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["user_accounts.tenant_id", "user_accounts.id"],
            name="fk_circle_assignment_user_tenant",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "circle_id"],
            ["circles.tenant_id", "circles.id"],
            name="fk_circle_assignment_circle_tenant",
        ),
        CheckConstraint(
            "valid_until IS NULL OR valid_until > valid_from",
            name="ck_circle_assignment_validity_order",
        ),
        CheckConstraint(
            "(revoked_at IS NULL AND revoked_by_subject IS NULL AND revocation_reason IS NULL) OR "
            "(revoked_at IS NOT NULL AND revoked_by_subject IS NOT NULL AND revocation_reason IS NOT NULL)",
            name="ck_circle_assignment_revocation_complete",
        ),
        Index(
            "ix_circle_assignment_tenant_user_active",
            "tenant_id", "user_id", "revoked_at",
        ),
        Index(
            "ix_circle_assignment_tenant_circle_active",
            "tenant_id", "circle_id", "revoked_at",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    circle_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    assigned_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    authority_ref: Mapped[str] = mapped_column(String(255), nullable=False)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_by_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    revocation_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

class MembershipExitRequest(Base):
    """Auditable request only; final membership status remains mastered by OT Union Hub."""
    __tablename__ = "membership_exit_requests"
    __table_args__ = (
        ForeignKeyConstraint(["tenant_id", "member_id"], ["members.tenant_id", "members.id"], name="fk_exit_request_member_tenant"),
        CheckConstraint("status IN ('pending', 'approved_pending_hub_sync', 'rejected', 'withdrawn', 'hub_synced')", name="ck_exit_request_status"),
        Index("ix_exit_request_tenant_status", "tenant_id", "status", "created_at"),
        Index(
            "uq_exit_request_one_pending_per_member",
            "tenant_id", "member_id",
            unique=True,
            sqlite_where=__import__("sqlalchemy").text("status = 'pending'"),
            postgresql_where=__import__("sqlalchemy").text("status = 'pending'"),
        ),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    member_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    reason: Mapped[str] = mapped_column(String(1000), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    requested_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    reviewed_by_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    review_note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class EngagementEvent(Base):
    """Append-only activity evidence linked to the Hub-synced membership cache."""

    __tablename__ = "engagement_events"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "member_id"],
            ["members.tenant_id", "members.id"],
            name="fk_engagement_event_member_tenant",
        ),
        UniqueConstraint(
            "tenant_id", "source", "source_event_ref",
            name="uq_engagement_source_event",
        ),
        CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')",
            name="ck_engagement_event_status",
        ),
        CheckConstraint("points_awarded >= 0", name="ck_engagement_event_points_nonnegative"),
        CheckConstraint(
            "(status = 'pending' AND reviewed_at IS NULL AND reviewed_by_subject IS NULL) OR "
            "(status IN ('approved', 'rejected') AND reviewed_at IS NOT NULL AND reviewed_by_subject IS NOT NULL)",
            name="ck_engagement_event_review_complete",
        ),
        Index("ix_engagement_member_period", "tenant_id", "member_id", "occurred_at"),
        Index("ix_engagement_review_queue", "tenant_id", "status", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    member_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(40), nullable=False)
    source: Mapped[str] = mapped_column(String(40), nullable=False)
    source_event_ref: Mapped[str] = mapped_column(String(160), nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="pending", nullable=False)
    points_awarded: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    rule_version: Mapped[str | None] = mapped_column(String(40), nullable=True)
    evidence_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reviewed_by_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    review_note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class SafetyIncident(Base):
    """Tenant-scoped HSE record; evidence is stored separately behind secure storage ACLs."""

    __tablename__ = "safety_incidents"
    __table_args__ = (
        CheckConstraint("category IN ('slip_trip_fall', 'vehicle', 'equipment', 'ergonomics', 'chemical', 'environment', 'near_miss', 'other')", name="ck_safety_incident_category"),
        CheckConstraint("severity IN ('low', 'medium', 'high', 'critical')", name="ck_safety_incident_severity"),
        CheckConstraint("confidentiality IN ('standard', 'restricted')", name="ck_safety_incident_confidentiality"),
        CheckConstraint("status IN ('received', 'triage', 'action_pending', 'resolved', 'closed')", name="ck_safety_incident_status"),
        Index("ix_safety_incident_tenant_time", "tenant_id", "occurred_at"),
        Index("ix_safety_incident_tenant_status", "tenant_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    location: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(40), nullable=False)
    severity: Mapped[str] = mapped_column(String(16), nullable=False)
    description: Mapped[str] = mapped_column(String(2000), nullable=False)
    secure_evidence_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    confidentiality: Mapped[str] = mapped_column(String(16), default="standard", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="received", nullable=False)
    reported_by_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    reviewed_by_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

class DocumentCategory(Base):
    """Tenant-scoped document classification vocabulary; approval is explicit."""

    __tablename__ = "document_categories"
    __table_args__ = (
        CheckConstraint(
            "code IN ('GOV','COR','CBA','MTG','LEG','HSE','FIN','MEM','EVD','MED','TMP')",
            name="ck_document_category_known_code",
        ),
        ForeignKeyConstraint(
            ["tenant_id"], ["tenants.id"], name="fk_document_categories_tenant"
        ),
        UniqueConstraint("tenant_id", "code", name="uq_document_category_tenant_code"),
        UniqueConstraint("tenant_id", "id", name="uq_document_category_tenant_id"),
        Index("ix_document_category_tenant_active", "tenant_id", "is_active"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    code: Mapped[str] = mapped_column(String(8), nullable=False)
    name_mn: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    default_confidentiality: Mapped[str] = mapped_column(
        String(24), default="internal", nullable=False
    )
    vocabulary_version: Mapped[str] = mapped_column(
        String(24), default="proposal-1", nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    approved_by_subject: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class DocumentNumberSequence(Base):
    """Atomic tenant/year/direction/category counter for document numbering."""

    __tablename__ = "document_number_sequences"
    __table_args__ = (
        CheckConstraint(
            "year >= 2000 AND year <= 9999",
            name="ck_document_number_sequence_year",
        ),
        CheckConstraint(
            "direction IN ('IN','OUT','INT','EXT','SYS')",
            name="ck_document_number_sequence_direction",
        ),
        CheckConstraint(
            "next_value >= 1",
            name="ck_document_number_sequence_positive",
        ),
        ForeignKeyConstraint(
            ["tenant_id"], ["tenants.id"],
            name="fk_document_number_sequences_tenant",
        ),
        UniqueConstraint(
            "tenant_id", "year", "direction", "category_code",
            name="uq_document_number_sequence_bucket",
        ),
        Index("ix_document_number_sequence_tenant", "tenant_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    direction: Mapped[str] = mapped_column(String(8), nullable=False)
    category_code: Mapped[str] = mapped_column(String(8), nullable=False)
    next_value: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

class MailboxConnection(Base):
    """Tenant-scoped Gmail mailbox registration; OAuth secrets remain external."""

    __tablename__ = "mailbox_connections"
    __table_args__ = (
        CheckConstraint("provider = 'gmail'", name="ck_mailbox_provider"),
        CheckConstraint(
            "status IN ('pending_authorization', 'connected', 'paused', 'revoked', 'error')",
            name="ck_mailbox_status",
        ),
        ForeignKeyConstraint(
            ["tenant_id"], ["tenants.id"], name="fk_mailbox_connections_tenant"
        ),
        UniqueConstraint("tenant_id", "id", name="uq_mailbox_tenant_id"),
        UniqueConstraint(
            "tenant_id", "provider", "email_address",
            name="uq_mailbox_tenant_provider_email",
        ),
        Index("ix_mailbox_connections_tenant_id", "tenant_id"),
        Index("ix_mailbox_tenant_status", "tenant_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    provider: Mapped[str] = mapped_column(String(24), default="gmail", nullable=False)
    email_address: Mapped[str] = mapped_column(String(254), nullable=False)
    display_label: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(
        String(32), default="pending_authorization", nullable=False
    )
    token_secret_ref: Mapped[str | None] = mapped_column(String(512), nullable=True)
    authorized_by_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    connected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class MailboxSyncState(Base):
    """Mailbox synchronization cursor and status, scoped to its owning tenant."""

    __tablename__ = "mailbox_sync_states"
    __table_args__ = (
        CheckConstraint(
            "sync_mode IN ('historical_import', 'incremental')",
            name="ck_mailbox_sync_mode",
        ),
        ForeignKeyConstraint(
            ["tenant_id"], ["tenants.id"], name="fk_mailbox_sync_states_tenant"
        ),
        ForeignKeyConstraint(
            ["tenant_id", "mailbox_id"],
            ["mailbox_connections.tenant_id", "mailbox_connections.id"],
            name="fk_mailbox_sync_tenant",
        ),
        UniqueConstraint(
            "tenant_id", "mailbox_id", "sync_mode", name="uq_mailbox_sync_mode"
        ),
        Index("ix_mailbox_sync_states_tenant_id", "tenant_id"),
        Index("ix_mailbox_sync_states_mailbox_id", "mailbox_id"),
        Index("ix_mailbox_sync_tenant_mailbox", "tenant_id", "mailbox_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    mailbox_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    sync_mode: Mapped[str] = mapped_column(String(24), nullable=False)
    provider_cursor: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    is_complete: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_success_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error_code: Mapped[str | None] = mapped_column(String(80), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )


class ImportedMailMessage(Base):
    """Imported message provenance; raw message bodies are not stored in this row."""

    __tablename__ = "imported_mail_messages"
    __table_args__ = (
        CheckConstraint(
            "review_status IN ('pending_review', 'approved', 'rejected')",
            name="ck_imported_mail_review_status",
        ),
        ForeignKeyConstraint(
            ["tenant_id"], ["tenants.id"], name="fk_imported_mail_messages_tenant"
        ),
        ForeignKeyConstraint(
            ["tenant_id", "mailbox_id"],
            ["mailbox_connections.tenant_id", "mailbox_connections.id"],
            name="fk_imported_mail_mailbox_tenant",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "document_id"],
            ["documents.tenant_id", "documents.id"],
            name="fk_imported_mail_document_tenant",
        ),
        UniqueConstraint(
            "tenant_id", "mailbox_id", "provider_message_id",
            name="uq_imported_mail_provider_message",
        ),
        Index("ix_imported_mail_messages_tenant_id", "tenant_id"),
        Index("ix_imported_mail_messages_mailbox_id", "mailbox_id"),
        Index(
            "ix_imported_mail_review_queue",
            "tenant_id", "review_status", "received_at",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    mailbox_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    provider_message_id: Mapped[str] = mapped_column(String(512), nullable=False)
    provider_thread_id: Mapped[str | None] = mapped_column(String(512), nullable=True)
    received_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    content_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    review_status: Mapped[str] = mapped_column(
        String(24), default="pending_review", nullable=False
    )
    document_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    imported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class MailboxOAuthState(Base):
    """Single-use OAuth transaction metadata; only secret references are persisted."""

    __tablename__ = "mailbox_oauth_states"
    __table_args__ = (
        CheckConstraint(
            "length(state_hash) >= 64", name="ck_mailbox_oauth_state_hash"
        ),
        ForeignKeyConstraint(
            ["tenant_id"], ["tenants.id"], name="fk_mailbox_oauth_states_tenant"
        ),
        ForeignKeyConstraint(
            ["tenant_id", "mailbox_id"],
            ["mailbox_connections.tenant_id", "mailbox_connections.id"],
            name="fk_mailbox_oauth_state_mailbox_tenant",
        ),
        UniqueConstraint("state_hash", name="uq_mailbox_oauth_state_hash"),
        Index("ix_mailbox_oauth_states_tenant_id", "tenant_id"),
        Index("ix_mailbox_oauth_states_mailbox_id", "mailbox_id"),
        Index(
            "ix_mailbox_oauth_state_expiry", "expires_at", "consumed_at"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    mailbox_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    actor_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    state_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    nonce_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    pkce_verifier_secret_ref: Mapped[str] = mapped_column(String(512), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    consumed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

