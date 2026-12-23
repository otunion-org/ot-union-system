from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas import GovernanceTaskCreate, GovernanceTaskProgressUpdate


def test_task_create_accepts_decision_action_fields():
    task = GovernanceTaskCreate(
        task_number="TASK-2027-001",
        title="Prepare committee report",
        assigned_to_subject="opaque-user-1",
        start_at=datetime(2027, 1, 2, tzinfo=timezone.utc),
        due_at=datetime(2027, 1, 10, tzinfo=timezone.utc),
    )
    assert task.task_number == "TASK-2027-001"
    assert task.assigned_to_subject == "opaque-user-1"


def test_task_due_date_cannot_precede_start_date():
    with pytest.raises(ValidationError):
        GovernanceTaskCreate(
            task_number="TASK-2027-002",
            title="Invalid dates",
            assigned_to_subject="opaque-user-1",
            start_at=datetime(2027, 1, 10, tzinfo=timezone.utc),
            due_at=datetime(2027, 1, 9, tzinfo=timezone.utc),
        )


@pytest.mark.parametrize("progress", [-1, 101])
def test_task_progress_must_be_between_zero_and_one_hundred(progress):
    with pytest.raises(ValidationError):
        GovernanceTaskProgressUpdate(progress_percent=progress, status="in_progress")


def test_task_completion_status_is_supported():
    update = GovernanceTaskProgressUpdate(
        progress_percent=100,
        status="completed",
        completion_note="Report submitted",
    )
    assert update.status == "completed"
    assert update.progress_percent == 100


def test_task_evidence_reference_rejects_unsafe_characters():
    with pytest.raises(ValidationError):
        GovernanceTaskProgressUpdate(
            progress_percent=50,
            status="in_progress",
            evidence_ref="../private/file",
        )


def test_governance_relationships_enforce_same_tenant_in_database_metadata():
    from app.models import GovernanceAttendance, GovernanceDecision, GovernanceMeeting, GovernanceTask

    meeting = next(
        constraint
        for constraint in GovernanceDecision.__table__.foreign_key_constraints
        if constraint.name == "fk_governance_decision_meeting_tenant"
    )
    attendance = next(
        constraint
        for constraint in GovernanceAttendance.__table__.foreign_key_constraints
        if constraint.name == "fk_governance_attendance_meeting_tenant"
    )
    task = next(
        constraint
        for constraint in GovernanceTask.__table__.foreign_key_constraints
        if constraint.name == "fk_governance_task_decision_tenant"
    )

    assert [column.name for column in meeting.columns] == ["tenant_id", "meeting_id"]
    assert [element.column.name for element in meeting.elements] == ["tenant_id", "id"]
    assert [column.name for column in attendance.columns] == ["tenant_id", "meeting_id"]
    assert [element.column.name for element in attendance.elements] == ["tenant_id", "id"]
    assert [column.name for column in task.columns] == ["tenant_id", "decision_id"]
    assert [element.column.name for element in task.elements] == ["tenant_id", "id"]
    assert GovernanceMeeting.__table__.c.tenant_id is not None


def test_membership_and_role_relationships_are_tenant_scoped_in_metadata():
    from app.models import Circle, Member, RoleAssignment, UserAccount

    member_circle = next(
        constraint for constraint in Member.__table__.foreign_key_constraints
        if constraint.name == "fk_member_circle_tenant"
    )
    user_member = next(
        constraint for constraint in UserAccount.__table__.foreign_key_constraints
        if constraint.name == "fk_user_account_member_tenant"
    )
    role_user = next(
        constraint for constraint in RoleAssignment.__table__.foreign_key_constraints
        if constraint.name == "fk_role_assignment_user_tenant"
    )

    assert [column.name for column in member_circle.columns] == ["tenant_id", "circle_id"]
    assert [element.column.name for element in member_circle.elements] == ["tenant_id", "id"]
    assert [column.name for column in user_member.columns] == ["tenant_id", "member_id"]
    assert [element.column.name for element in user_member.elements] == ["tenant_id", "id"]
    assert [column.name for column in role_user.columns] == ["tenant_id", "user_id"]
    assert [element.column.name for element in role_user.elements] == ["tenant_id", "id"]
    assert any(
        constraint.name == "uq_circle_tenant_id"
        for constraint in Circle.__table__.constraints
    )
