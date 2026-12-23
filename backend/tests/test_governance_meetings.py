from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas import (
    GovernanceAttendanceCreate,
    GovernanceDecisionCreate,
    GovernanceMeetingCreate,
)


def test_governance_meeting_supports_three_internal_meeting_types():
    for meeting_type in ("governing_body", "circle", "working_group"):
        meeting = GovernanceMeetingCreate(
            meeting_number=f"INT-{meeting_type}-001",
            meeting_type=meeting_type,
            convening_body="Authorized convening body",
            title="Internal governance meeting",
            scheduled_at=datetime(2027, 1, 10, 9, 0, tzinfo=timezone.utc),
        )
        assert meeting.meeting_type == meeting_type


def test_governance_meeting_rejects_dispute_commission_as_internal_type():
    with pytest.raises(ValidationError):
        GovernanceMeetingCreate(
            meeting_number="INT-001",
            meeting_type="dispute_commission",
            convening_body="Unknown",
            title="Not an internal meeting",
            scheduled_at=datetime(2027, 1, 10, 9, 0, tzinfo=timezone.utc),
        )


def test_governance_decision_requires_explicit_effect_scope():
    with pytest.raises(ValidationError):
        GovernanceDecisionCreate(
            decision_number="DEC-001",
            decision_type="resolution",
            title="Resolution",
            resolution_summary="Summary",
            effect_scope="all",
        )


def test_attendance_role_is_validated():
    with pytest.raises(ValidationError):
        GovernanceAttendanceCreate(
            participant_subject="member-opaque-id",
            participant_role="chairperson_with_automatic_vote",
        )
