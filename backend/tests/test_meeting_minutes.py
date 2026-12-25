import uuid

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import AuditEvent, MeetingMinutes, Tenant
from app.routers.meetings import create_meeting
from app.routers.meeting_minutes import create_minutes, list_minutes
from app.schemas import MeetingCreate, MeetingMinutesCreate
from app.security import Principal


@pytest.fixture()
def db():
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def tenants(db):
    first = Tenant(name="OT Union", slug="ot-union-minutes")
    second = Tenant(name="Other Union", slug="other-union-minutes")
    db.add_all([first, second])
    db.commit()
    return first, second


def principal(tenant_id):
    return Principal(subject="minutes-recorder", tenant_id=str(tenant_id), scopes=frozenset({"meetings:read", "meetings:write"}))


def create_test_meeting(tenant_id, db):
    return create_meeting(MeetingCreate(title="Тэргүүлэгчдийн хурал", meeting_type="committee", starts_at="2026-12-25T09:00:00Z", agenda="Хурлын тэмдэглэл"), principal(tenant_id), db)


def payload(change_note, status="draft"):
    return MeetingMinutesCreate(chairperson="Даргалагч", secretary="Нарийн бичгийн дарга", summary="Хурлын агуулга", discussion="Хэлэлцүүлэг", voting_record="Зөвшөөрсөн 5", resolutions="Шийдвэр 1", attachments_note=None, status=status, change_note=change_note)


def test_minutes_versions_are_immutable_and_audited(db, tenants):
    tenant, _ = tenants
    meeting = create_test_meeting(tenant.id, db)
    first = create_minutes(meeting.id, payload("Анхны ноорог"), principal(tenant.id), db)
    second = create_minutes(meeting.id, payload("Найруулга зассан", "final"), principal(tenant.id), db)
    assert first.version_number == 1
    assert second.version_number == 2
    assert [x.version_number for x in list_minutes(meeting.id, principal(tenant.id), db)] == [2, 1]
    assert db.scalar(select(AuditEvent.action).where(AuditEvent.target_type == "meeting_minutes")) == "meeting.minutes_revision_created"
    assert db.scalar(select(func.count()).select_from(MeetingMinutes)) == 2


def test_minutes_are_tenant_scoped(db, tenants):
    tenant, other = tenants
    meeting = create_test_meeting(tenant.id, db)
    create_minutes(meeting.id, payload("Ноорог"), principal(tenant.id), db)
    with pytest.raises(HTTPException) as error:
        list_minutes(meeting.id, principal(other.id), db)
    assert error.value.status_code == 404
    with pytest.raises(HTTPException) as error:
        create_minutes(meeting.id, payload("Зөвшөөрөлгүй"), principal(other.id), db)
    assert error.value.status_code == 404
