import uuid

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import AuditEvent, Circle, Member, MemberStatusHistory, Tenant
from app.routers.circles import create_circle, list_circles, update_circle
from app.routers.members import create_member, get_member, list_member_status_history, update_member_circle, update_member_status
from app.schemas import CircleCreate, CircleUpdate, MemberCircleUpdate, MemberCreate, MemberStatusUpdate
from app.security import Principal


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
    first = Tenant(name="OT Union", slug="ot-union")
    second = Tenant(name="Other Union", slug="other-union")
    db.add_all([first, second])
    db.commit()
    return first, second


def principal(tenant_id, scopes=None):
    return Principal(
        subject="organization-test-user",
        tenant_id=str(tenant_id),
        scopes=frozenset(scopes or {"circles:read", "circles:write", "members:read", "members:write"}),
    )


def test_circle_listing_and_member_lookup_are_tenant_scoped(db, tenants):
    first, second = tenants
    circle_a = create_circle(CircleCreate(code="T-01", name="Тойрог 1"), principal(first.id), db)
    create_circle(CircleCreate(code="T-01", name="Өөр байгууллагын тойрог"), principal(second.id), db)
    member = create_member(MemberCreate(membership_number="OT-0001", circle_id=circle_a.id), principal(first.id), db)

    assert [circle.id for circle in list_circles(principal(first.id), db)] == [circle_a.id]
    assert get_member(member.id, principal(first.id), db).membership_number == "OT-0001"

    with pytest.raises(HTTPException) as error:
        get_member(member.id, principal(second.id), db)
    assert error.value.status_code == 404


def test_member_cannot_be_assigned_to_another_tenants_or_inactive_circle(db, tenants):
    first, second = tenants
    member = create_member(MemberCreate(membership_number="OT-0002"), principal(first.id), db)
    foreign_circle = create_circle(CircleCreate(code="X-01", name="Гадаад тойрог"), principal(second.id), db)

    with pytest.raises(HTTPException) as error:
        update_member_circle(member.id, MemberCircleUpdate(circle_id=foreign_circle.id), principal(first.id), db)
    assert error.value.status_code == 404

    own_circle = create_circle(CircleCreate(code="T-02", name="Тойрог 2"), principal(first.id), db)
    update_circle(own_circle.id, CircleUpdate(is_active=False), principal(first.id), db)
    with pytest.raises(HTTPException) as error:
        update_member_circle(member.id, MemberCircleUpdate(circle_id=own_circle.id), principal(first.id), db)
    assert error.value.status_code == 404

    assert db.get(Member, member.id).circle_id is None


def test_circle_and_member_changes_create_tenant_audit_events(db, tenants):
    first, _ = tenants
    circle = create_circle(CircleCreate(code="T-03", name="Тойрог 3"), principal(first.id), db)
    member = create_member(MemberCreate(membership_number="OT-0003"), principal(first.id), db)
    update_circle(circle.id, CircleUpdate(name="Шинэ нэр"), principal(first.id), db)
    update_member_circle(member.id, MemberCircleUpdate(circle_id=circle.id), principal(first.id), db)
    update_member_status(member.id, MemberStatusUpdate(status="active"), principal(first.id), db)

    history = list_member_status_history(member.id, principal(first.id), db)
    assert [(item.previous_status, item.new_status) for item in history] == [
        (None, "pending"), ("pending", "active")
    ]
    assert all(item.changed_by == "organization-test-user" for item in history)

    events = list(db.scalars(select(AuditEvent).where(AuditEvent.tenant_id == first.id)).all())
    assert {event.action for event in events} == {
        "circle.created",
        "member.created",
        "circle.updated",
        "member.circle_changed",
        "member.status_changed",
    }
    assert all(event.actor_subject == "organization-test-user" for event in events)


def test_duplicate_circle_code_and_member_number_return_conflict(db, tenants):
    first, _ = tenants
    create_circle(CircleCreate(code="DUP-01", name="Эхний тойрог"), principal(first.id), db)
    with pytest.raises(HTTPException) as error:
        create_circle(CircleCreate(code="DUP-01", name="Давхардсан тойрог"), principal(first.id), db)
    assert error.value.status_code == 409

    create_member(MemberCreate(membership_number="OT-DUP-01"), principal(first.id), db)
    with pytest.raises(HTTPException) as error:
        create_member(MemberCreate(membership_number="OT-DUP-01"), principal(first.id), db)
    assert error.value.status_code == 409
