import uuid

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import AuditEvent, MeetingAttendance, Tenant
from app.routers.meetings import create_meeting
from app.routers.meeting_attendance import create_attendance, list_attendance, update_attendance
from app.schemas import MeetingAttendanceCreate, MeetingAttendanceStatusUpdate, MeetingCreate
from app.security import Principal


@pytest.fixture()
def db():
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False},
                           poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def tenants(db):
    first = Tenant(name="OT Union", slug="ot-union-attendance")
    second = Tenant(name="Other Union", slug="other-union-attendance")
    db.add_all([first, second])
    db.commit()
    return first, second


def principal(tenant_id):
    return Principal(subject="attendance-recorder", tenant_id=str(tenant_id),
                     scopes=frozenset({"meetings:read", "meetings:write"}))


def create_test_meeting(tenant_id, db):
    return create_meeting(
        MeetingCreate(title="Тэргүүлэгчдийн хурал", meeting_type="committee",
                      starts_at="2026-12-25T09:00:00Z", agenda="Ирцийн бүртгэл"),
        principal(tenant_id), db,
    )


def test_attendance_create_list_update_and_audit(db, tenants):
    tenant, _ = tenants
    meeting = create_test_meeting(tenant.id, db)
    row = create_attendance(
        meeting.id,
        MeetingAttendanceCreate(attendee_subject="member-001", display_name="Гишүүн 1",
                                responsible_unit="1-р тойрог", status="present"),
        principal(tenant.id), db,
    )
    assert row.status == "present"
    assert row.recorded_by == "attendance-recorder"
    assert [x.id for x in list_attendance(meeting.id, principal(tenant.id), db)] == [row.id]

    updated = update_attendance(
        row.id, MeetingAttendanceStatusUpdate(status="excused", note="Урьдчилан мэдэгдсэн"),
        principal(tenant.id), db,
    )
    assert updated.status == "excused"
    assert updated.note == "Урьдчилан мэдэгдсэн"
    actions = list(db.scalars(select(AuditEvent.action).where(
        AuditEvent.tenant_id == tenant.id, AuditEvent.target_type == "meeting_attendance"
    )).all())
    assert actions == ["meeting.attendance_recorded", "meeting.attendance_updated"]


def test_attendance_is_tenant_scoped_and_unique_per_meeting(db, tenants):
    tenant, other = tenants
    meeting = create_test_meeting(tenant.id, db)
    payload = MeetingAttendanceCreate(attendee_subject="member-001", display_name="Гишүүн 1")
    create_attendance(meeting.id, payload, principal(tenant.id), db)

    with pytest.raises(HTTPException) as error:
        list_attendance(meeting.id, principal(other.id), db)
    assert error.value.status_code == 404

    with pytest.raises(HTTPException) as error:
        create_attendance(meeting.id, payload, principal(tenant.id), db)
    assert error.value.status_code == 409
    assert len(list(db.scalars(select(MeetingAttendance)).all())) == 1


def test_foreign_tenant_cannot_update_attendance(db, tenants):
    tenant, other = tenants
    meeting = create_test_meeting(tenant.id, db)
    row = create_attendance(
        meeting.id, MeetingAttendanceCreate(attendee_subject="member-001", display_name="Гишүүн 1"),
        principal(tenant.id), db,
    )
    with pytest.raises(HTTPException) as error:
        update_attendance(row.id, MeetingAttendanceStatusUpdate(status="absent"),
                          principal(other.id), db)
    assert error.value.status_code == 404
