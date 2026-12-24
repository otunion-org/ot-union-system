import uuid
from datetime import date, datetime, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import AuditEvent, MeetingDecision, Tenant
from app.routers.meetings import (
    create_meeting, create_meeting_decision, list_meeting_decisions,
    list_meetings, update_meeting_decision_status,
)
from app.schemas import MeetingCreate, MeetingDecisionCreate, MeetingDecisionStatusUpdate
from app.security import Principal, require_scope


@pytest.fixture()
def db():
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def tenants(db):
    first = Tenant(name="OT Union", slug="ot-union-meetings")
    second = Tenant(name="Other Union", slug="other-union-meetings")
    db.add_all([first, second])
    db.commit()
    return first, second


def principal(tenant_id, scopes=None):
    return Principal(
        subject="meeting-test-user",
        tenant_id=str(tenant_id),
        scopes=frozenset(scopes or {"meetings:read", "meetings:write"}),
    )


def meeting_payload(title="Тэргүүлэгчдийн хурал"):
    return MeetingCreate(
        title=title,
        meeting_type="committee",
        starts_at=datetime(2026, 12, 25, 9, 0, tzinfo=timezone.utc),
        location="Улаанбаатар",
        agenda="1. Хамтын гэрээний хэрэгжилт",
    )


def test_meetings_are_tenant_scoped_and_audited(db, tenants):
    first, second = tenants
    own = create_meeting(meeting_payload(), principal(first.id), db)
    create_meeting(meeting_payload("Өөр байгууллагын хурал"), principal(second.id), db)

    rows = list_meetings(50, 0, principal(first.id), db)
    assert [row.id for row in rows] == [own.id]
    events = list(db.scalars(select(AuditEvent).where(AuditEvent.tenant_id == first.id)).all())
    assert [event.action for event in events] == ["meeting.created"]


def test_meeting_decisions_track_owner_deadline_and_status(db, tenants):
    first, _ = tenants
    meeting = create_meeting(meeting_payload(), principal(first.id), db)
    decision = create_meeting_decision(
        meeting.id,
        MeetingDecisionCreate(
            decision_text="Хамтын гэрээний хэрэгжилтийн тайлан боловсруулах",
            owner_subject="unit-secretary",
            responsible_unit="Хууль, эрх зүйн нэгж",
            due_date=date(2027, 1, 10),
        ),
        principal(first.id),
        db,
    )

    assert decision.status == "open"
    assert decision.owner_subject == "unit-secretary"
    assert decision.due_date == date(2027, 1, 10)
    assert [item.id for item in list_meeting_decisions(meeting.id, principal(first.id), db)] == [decision.id]

    updated = update_meeting_decision_status(
        decision.id, MeetingDecisionStatusUpdate(status="in_progress"), principal(first.id), db
    )
    assert updated.status == "in_progress"
    completed = update_meeting_decision_status(
        decision.id, MeetingDecisionStatusUpdate(status="completed"), principal(first.id), db
    )
    assert completed.status == "completed"
    with pytest.raises(HTTPException) as error:
        update_meeting_decision_status(
            decision.id, MeetingDecisionStatusUpdate(status="open"), principal(first.id), db
        )
    assert error.value.status_code == 409

    actions = list(db.scalars(select(AuditEvent.action).where(AuditEvent.tenant_id == first.id)).all())
    assert actions == [
        "meeting.created", "meeting.decision_created",
        "meeting.decision_status_changed", "meeting.decision_status_changed",
    ]


def test_foreign_tenant_cannot_read_meeting_or_create_decision(db, tenants):
    first, second = tenants
    meeting = create_meeting(meeting_payload(), principal(first.id), db)

    with pytest.raises(HTTPException) as error:
        list_meeting_decisions(meeting.id, principal(second.id), db)
    assert error.value.status_code == 404

    with pytest.raises(HTTPException) as error:
        create_meeting_decision(
            meeting.id,
            MeetingDecisionCreate(decision_text="Гадаад хурал", owner_subject="someone"),
            principal(second.id),
            db,
        )
    assert error.value.status_code == 404
    assert db.scalar(select(MeetingDecision)) is None


def test_meeting_api_requires_correct_scopes(db, tenants):
    first, _ = tenants
    with pytest.raises(HTTPException) as error:
        require_scope("meetings:write")(principal(first.id, {"meetings:read"}))
    assert error.value.status_code == 403

    allowed = require_scope("meetings:read")(principal(first.id, {"meetings:read"}))
    assert allowed.tenant_id == str(first.id)
