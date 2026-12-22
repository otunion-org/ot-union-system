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
