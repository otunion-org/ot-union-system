from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas import SafetyIncidentCreate, SafetyIncidentStatusUpdate


def test_safety_incident_requires_timezone_aware_occurrence_time():
    with pytest.raises(ValidationError):
        SafetyIncidentCreate(
            occurred_at=datetime(2026, 12, 22, 9, 0),
            location="Ил уурхай",
            category="slip_trip_fall",
            severity="high",
            description="Явган зам мөстсөн.",
        )


def test_safety_incident_accepts_minimal_report():
    incident = SafetyIncidentCreate(
        occurred_at=datetime(2026, 12, 22, 9, 0, tzinfo=timezone.utc),
        location="Ил уурхай · авто зогсоол",
        category="slip_trip_fall",
        severity="high",
        description="Явган хүний зам мөстсөн.",
        confidentiality="restricted",
    )
    assert incident.category == "slip_trip_fall"
    assert incident.confidentiality == "restricted"


def test_safety_incident_rejects_unknown_category_and_severity():
    with pytest.raises(ValidationError):
        SafetyIncidentCreate(
            occurred_at=datetime(2026, 12, 22, 9, 0, tzinfo=timezone.utc),
            location="Ил уурхай",
            category="unknown",
            severity="high",
            description="Аюултай нөхцөл илэрсэн.",
        )
    with pytest.raises(ValidationError):
        SafetyIncidentCreate(
            occurred_at=datetime(2026, 12, 22, 9, 0, tzinfo=timezone.utc),
            location="Ил уурхай",
            category="other",
            severity="extreme",
            description="Аюултай нөхцөл илэрсэн.",
        )


def test_safety_status_update_only_accepts_workflow_states():
    assert SafetyIncidentStatusUpdate(status="triage").status == "triage"
    with pytest.raises(ValidationError):
        SafetyIncidentStatusUpdate(status="signed_off")
