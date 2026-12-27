import uuid
from datetime import date, datetime, timezone

from sqlalchemy import Boolean, Date, DateTime, JSON, ForeignKey, ForeignKeyConstraint, Index, String, Text, UniqueConstraint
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
    __table_args__ = (UniqueConstraint("tenant_id", "code", name="uq_circle_tenant_code"),)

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
        Index("ix_member_tenant_status", "tenant_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    circle_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("circles.id"), nullable=True, index=True)
    membership_number: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="pending", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class MemberStatusHistory(Base):
    """Append-only record of membership status transitions."""

    __tablename__ = "member_status_history"
    __table_args__ = (
        Index("ix_member_status_history_tenant_member_time", "tenant_id", "member_id", "changed_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    member_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("members.id"), nullable=False, index=True)
    previous_status: Mapped[str | None] = mapped_column(String(24), nullable=True)
    new_status: Mapped[str] = mapped_column(String(24), nullable=False)
    changed_by: Mapped[str] = mapped_column(String(255), nullable=False)
    note: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class UserAccount(Base):
    """Authentication identity reference; passwords and tokens are never stored here."""

    __tablename__ = "user_accounts"
    __table_args__ = (UniqueConstraint("tenant_id", "issuer", "subject", name="uq_user_external_identity"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    member_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("members.id"), nullable=True, index=True)
    issuer: Mapped[str] = mapped_column(String(255), nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class RoleAssignment(Base):
    """Role grant placeholder; authorization enforcement must precede protected APIs."""

    __tablename__ = "role_assignments"
    __table_args__ = (UniqueConstraint("tenant_id", "user_id", "role", name="uq_user_tenant_role"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_accounts.id"), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(60), nullable=False)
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


class DocumentRecord(Base):
    """Tenant-scoped document metadata; binary files stay in private object storage."""

    __tablename__ = "document_records"
    __table_args__ = (
        UniqueConstraint("tenant_id", "document_number", name="uq_document_tenant_number"),
        UniqueConstraint("tenant_id", "id", name="uq_document_tenant_id_id"),
        Index("ix_document_tenant_updated", "tenant_id", "updated_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    document_number: Mapped[str] = mapped_column(String(60), nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    direction: Mapped[str] = mapped_column(String(20), nullable=False)
    document_type: Mapped[str] = mapped_column(String(40), nullable=False)
    category_code: Mapped[str] = mapped_column(String(8), default="COR", server_default="COR", nullable=False)
    counterparty: Mapped[str | None] = mapped_column(String(180), nullable=True)
    document_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    received_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    responsible_unit: Mapped[str | None] = mapped_column(String(160), nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    summary: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    classification: Mapped[str] = mapped_column(String(24), default="internal", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="draft", nullable=False)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)


class DocumentVersion(Base):
    """Version metadata only; no public file URL or binary payload is stored."""

    __tablename__ = "document_versions"
    __table_args__ = (
        UniqueConstraint("document_id", "version_number", name="uq_document_version_number"),
        ForeignKeyConstraint(
            ["tenant_id", "document_id"],
            ["document_records.tenant_id", "document_records.id"],
            name="fk_document_version_tenant_document",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    document_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    version_number: Mapped[int] = mapped_column(nullable=False)
    change_note: Mapped[str] = mapped_column(String(500), nullable=False)
    file_object_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    checksum_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)



class DocumentAssignment(Base):
    """Tenant-scoped responsibility handoff for a registered document."""

    __tablename__ = "document_assignments"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "document_id"],
            ["document_records.tenant_id", "document_records.id"],
            name="fk_document_assignment_tenant_document",
        ),
        Index("ix_document_assignment_tenant_status", "tenant_id", "status"),
        Index("ix_document_assignment_document_created", "document_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    document_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    assignee_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    assigned_by: Mapped[str] = mapped_column(String(255), nullable=False)
    responsible_unit: Mapped[str | None] = mapped_column(String(160), nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    note: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="open", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)


class DocumentNumberSequence(Base):
    """Atomic tenant/year/series counter for server-generated document numbers."""

    __tablename__ = "document_number_sequences"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "document_year", "series_code",
            name="uq_document_sequence_scope",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False)
    document_year: Mapped[int] = mapped_column(nullable=False)
    series_code: Mapped[str] = mapped_column(String(8), nullable=False)
    last_value: Mapped[int] = mapped_column(default=0, nullable=False)


class Meeting(Base):
    """Tenant-scoped union meeting record and agenda."""
    __tablename__ = "meetings"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="uq_meeting_tenant_id_id"),
        Index("ix_meeting_tenant_date", "tenant_id", "starts_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    meeting_type: Mapped[str] = mapped_column(String(32), nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    location: Mapped[str | None] = mapped_column(String(180), nullable=True)
    agenda: Mapped[str] = mapped_column(String(5000), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="planned", nullable=False)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class MeetingDecision(Base):
    """A decision and its accountable owner/deadline from a meeting."""
    __tablename__ = "meeting_decisions"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="uq_meeting_decision_tenant_id_id"),
        ForeignKeyConstraint(
            ["tenant_id", "meeting_id"],
            ["meetings.tenant_id", "meetings.id"],
            name="fk_meeting_decision_tenant_meeting",
        ),
        Index("ix_meeting_decision_tenant_status_due", "tenant_id", "status", "due_date"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    meeting_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    decision_text: Mapped[str] = mapped_column(String(3000), nullable=False)
    owner_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    responsible_unit: Mapped[str | None] = mapped_column(String(160), nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="open", nullable=False)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)


class Task(Base):
    """Tenant-scoped work item optionally originating from a meeting decision."""
    __tablename__ = "tasks"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="uq_task_tenant_id_id"),
        ForeignKeyConstraint(
            ["tenant_id", "decision_id"],
            ["meeting_decisions.tenant_id", "meeting_decisions.id"],
            name="fk_task_tenant_decision",
        ),
        Index("ix_task_tenant_status_due", "tenant_id", "status", "due_date"),
        Index("ix_task_tenant_owner", "tenant_id", "owner_subject"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    decision_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    description: Mapped[str | None] = mapped_column(String(3000), nullable=True)
    owner_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    responsible_unit: Mapped[str | None] = mapped_column(String(160), nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="open", nullable=False)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)


class TaskCompletionReport(Base):
    """Append-only submission of evidence and outcome for a task."""
    __tablename__ = "task_completion_reports"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "task_id"],
            ["tasks.tenant_id", "tasks.id"],
            name="fk_task_report_tenant_task",
        ),
        Index("ix_task_report_tenant_task_submitted", "tenant_id", "task_id", "submitted_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    task_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    report_text: Mapped[str] = mapped_column(String(5000), nullable=False)
    outcome: Mapped[str] = mapped_column(String(24), default="submitted", nullable=False)
    submitted_by: Mapped[str] = mapped_column(String(255), nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    reviewer_subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    review_note: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class MeetingAttendance(Base):
    """Tenant-scoped attendance record for one participant at a meeting."""
    __tablename__ = "meeting_attendance"
    __table_args__ = (
        UniqueConstraint("tenant_id", "meeting_id", "attendee_subject", name="uq_meeting_attendance_person"),
        ForeignKeyConstraint(
            ["tenant_id", "meeting_id"],
            ["meetings.tenant_id", "meetings.id"],
            name="fk_meeting_attendance_tenant_meeting",
        ),
        Index("ix_meeting_attendance_tenant_meeting_status", "tenant_id", "meeting_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    meeting_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    attendee_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(180), nullable=False)
    responsible_unit: Mapped[str | None] = mapped_column(String(160), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="present", nullable=False)
    note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    recorded_by: Mapped[str] = mapped_column(String(255), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

class MeetingMinutes(Base):
    """Immutable version of formal meeting minutes."""
    __tablename__ = "meeting_minutes"
    __table_args__ = (
        UniqueConstraint("tenant_id", "meeting_id", "version_number", name="uq_meeting_minutes_version"),
        ForeignKeyConstraint(["tenant_id", "meeting_id"], ["meetings.tenant_id", "meetings.id"], name="fk_meeting_minutes_tenant_meeting"),
        Index("ix_meeting_minutes_tenant_meeting", "tenant_id", "meeting_id", "version_number"),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    meeting_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    version_number: Mapped[int] = mapped_column(nullable=False)
    chairperson: Mapped[str] = mapped_column(String(180), nullable=False)
    secretary: Mapped[str] = mapped_column(String(180), nullable=False)
    summary: Mapped[str] = mapped_column(String(5000), nullable=False)
    discussion: Mapped[str] = mapped_column(String(10000), nullable=False)
    voting_record: Mapped[str | None] = mapped_column(String(5000), nullable=True)
    resolutions: Mapped[str] = mapped_column(String(10000), nullable=False)
    attachments_note: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    change_note: Mapped[str] = mapped_column(String(500), nullable=False)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class AgreementVersion(Base):
    """Tenant-scoped source agreement metadata; source text is not assumed approved."""
    __tablename__ = "agreement_versions"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="uq_agreement_version_tenant_id"),
        UniqueConstraint("tenant_id", "title", "term_start", name="uq_agreement_version_tenant_title_start"),
        ForeignKeyConstraint(["tenant_id", "source_document_id"], ["document_records.tenant_id", "document_records.id"], name="fk_agreement_source_document"),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    term_start: Mapped[date] = mapped_column(Date, nullable=False)
    term_end: Mapped[date] = mapped_column(Date, nullable=False)
    signed_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_document_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    source_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source_review_status: Mapped[str] = mapped_column(String(32), default="needs_visual_verification", nullable=False)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class AgreementChapter(Base):
    __tablename__ = "agreement_chapters"
    __table_args__ = (
        UniqueConstraint("tenant_id", "agreement_version_id", "chapter_number", name="uq_agreement_chapter_number"),
        ForeignKeyConstraint(["tenant_id", "agreement_version_id"], ["agreement_versions.tenant_id", "agreement_versions.id"], name="fk_agreement_chapter_version"),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    agreement_version_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    chapter_number: Mapped[int] = mapped_column(nullable=False)
    title_mn: Mapped[str] = mapped_column(String(300), nullable=False)


class AgreementClause(Base):
    __tablename__ = "agreement_clauses"
    __table_args__ = (
        UniqueConstraint("tenant_id", "agreement_version_id", "clause_number", name="uq_agreement_clause_number"),
        ForeignKeyConstraint(["tenant_id", "agreement_version_id"], ["agreement_versions.tenant_id", "agreement_versions.id"], name="fk_agreement_clause_version"),
        ForeignKeyConstraint(["tenant_id", "chapter_id"], ["agreement_chapters.tenant_id", "agreement_chapters.id"], name="fk_agreement_clause_chapter"),
        Index("ix_agreement_clauses_tenant_chapter", "tenant_id", "chapter_id"),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    agreement_version_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    chapter_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    clause_number: Mapped[str] = mapped_column(String(20), nullable=False)
    text_mn: Mapped[str] = mapped_column(Text, nullable=False)
    source_page_start: Mapped[int | None] = mapped_column(nullable=True)
    source_page_end: Mapped[int | None] = mapped_column(nullable=True)
    source_review_status: Mapped[str] = mapped_column(String(32), default="needs_visual_verification", nullable=False)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(255), nullable=True)


class ClauseObligation(Base):
    __tablename__ = "clause_obligations"
    __table_args__ = (ForeignKeyConstraint(["tenant_id", "clause_id"], ["agreement_clauses.tenant_id", "agreement_clauses.id"], name="fk_clause_obligation_clause"),)
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    clause_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    responsible_party: Mapped[str] = mapped_column(String(24), nullable=False)
    responsible_unit: Mapped[str | None] = mapped_column(String(160), nullable=True)
    obligation_summary: Mapped[str] = mapped_column(String(2000), nullable=False)
    deadline_type: Mapped[str] = mapped_column(String(24), default="none", nullable=False)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class ClauseReview(Base):
    """Append-only implementation review; create a new row for each assessment."""
    __tablename__ = "clause_reviews"
    __table_args__ = (
        ForeignKeyConstraint(["tenant_id", "clause_id"], ["agreement_clauses.tenant_id", "agreement_clauses.id"], name="fk_clause_review_clause"),
        Index("ix_clause_reviews_tenant_clause_date", "tenant_id", "clause_id", "reviewed_at"),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    clause_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    implementation_status: Mapped[str] = mapped_column(String(32), nullable=False)
    review_period_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    review_period_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    union_assessment: Mapped[str] = mapped_column(String(5000), nullable=False)
    employer_response: Mapped[str | None] = mapped_column(String(5000), nullable=True)
    reviewed_by: Mapped[str] = mapped_column(String(255), nullable=False)
    reviewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class ClauseEvidenceLink(Base):
    __tablename__ = "clause_evidence_links"
    __table_args__ = (
        ForeignKeyConstraint(["tenant_id", "clause_review_id"], ["clause_reviews.tenant_id", "clause_reviews.id"], name="fk_clause_evidence_review"),
        ForeignKeyConstraint(["tenant_id", "document_id"], ["document_records.tenant_id", "document_records.id"], name="fk_clause_evidence_document"),
        Index("ix_clause_evidence_tenant_review", "tenant_id", "clause_review_id"),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    clause_review_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    document_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    evidence_type: Mapped[str] = mapped_column(String(32), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    added_by: Mapped[str] = mapped_column(String(255), nullable=False)
    added_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class LegalRecord(Base):
    """Tenant-scoped legal assistance and case form record; payload is access-controlled."""
    __tablename__ = "legal_records"
    __table_args__ = (Index("ix_legal_tenant_code_created", "tenant_id", "form_code", "created_at"), Index("ix_legal_tenant_case", "tenant_id", "case_number"))
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    form_code: Mapped[str] = mapped_column(String(24), nullable=False)
    form_name: Mapped[str] = mapped_column(String(200), nullable=False)
    case_number: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    status: Mapped[str] = mapped_column(String(40), default="new", nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    deadline_approval: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    approved_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)


class InnovationRecord(Base):
    """Tenant- and circle-scoped records for OT UNION workspaces."""
    __tablename__ = "innovation_records"
    __table_args__ = (Index("ix_innovation_tenant_module_created", "tenant_id", "module_key", "created_at"), Index("ix_innovation_tenant_status", "tenant_id", "status"))
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tenants.id"), nullable=False, index=True)
    module_key: Mapped[str] = mapped_column(String(40), nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="new", nullable=False)
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    updated_by: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)
