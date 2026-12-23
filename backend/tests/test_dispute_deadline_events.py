from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas import DisputeDeadlineEventCreate, DisputeDeadlineFilingUpdate


def test_ten_business_day_escalation_is_a_distinct_event_type():
    event = DisputeDeadlineEventCreate(
        event_type="unresolved_to_tripartite_10d",
        trigger_received_at=datetime(2027, 1, 4, 10, tzinfo=timezone.utc),
        due_at=datetime(2027, 1, 18, 23, 59, tzinfo=timezone.utc),
        due_date_verified_by="legal-reviewer-subject",
    )
    assert event.event_type == "unresolved_to_tripartite_10d"


def test_five_business_day_court_confirmation_is_a_distinct_event_type():
    event = DisputeDeadlineEventCreate(
        event_type="resolved_record_court_confirmation_5d",
        trigger_received_at=datetime(2027, 1, 4, 10, tzinfo=timezone.utc),
        due_at=datetime(2027, 1, 11, 23, 59, tzinfo=timezone.utc),
        due_date_verified_by="legal-reviewer-subject",
    )
    assert event.event_type == "resolved_record_court_confirmation_5d"


def test_deadline_due_date_must_follow_trigger_receipt():
    with pytest.raises(ValidationError):
        DisputeDeadlineEventCreate(
            event_type="unresolved_to_tripartite_10d",
            trigger_received_at=datetime(2027, 1, 4, 10, tzinfo=timezone.utc),
            due_at=datetime(2027, 1, 4, 9, tzinfo=timezone.utc),
            due_date_verified_by="legal-reviewer-subject",
        )


def test_filing_requires_secure_document_reference():
    with pytest.raises(ValidationError):
        DisputeDeadlineFilingUpdate(
            filed_at=datetime(2027, 1, 5, 10, tzinfo=timezone.utc),
            filing_document_ref="not allowed with spaces",
        )
