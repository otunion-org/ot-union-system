from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas import (
    DisputeCaseCreate,
    DisputeCaseStatusUpdate,
    DisputeHearingCreate,
    DisputeHearingUpdate,
)


def test_dispute_case_schema_accepts_minimal_metadata():
    case = DisputeCaseCreate(
        case_number="DRC-2027-0001",
        case_type="individual",
        issue_category="dismissal",
    )
    assert case.case_number == "DRC-2027-0001"
    assert case.case_type == "individual"


def test_dispute_case_rejects_unknown_case_type():
    with pytest.raises(ValidationError):
        DisputeCaseCreate(
            case_number="DRC-2027-0002",
            case_type="unrecognized",
            issue_category="wages",
        )


def test_dispute_case_status_is_limited_to_known_workflow_labels():
    with pytest.raises(ValidationError):
        DisputeCaseStatusUpdate(status="legally_resolved")


def test_hearing_schema_accepts_timezone_aware_schedule():
    hearing = DisputeHearingCreate(
        hearing_type="regular",
        scheduled_at=datetime(2027, 1, 15, 10, 0, tzinfo=timezone.utc),
    )
    assert hearing.hearing_type == "regular"


def test_hearing_update_rejects_free_text_document_content():
    with pytest.raises(ValidationError):
        DisputeHearingUpdate(minutes_document_ref="Employee personal story and evidence")
