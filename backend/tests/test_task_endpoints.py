import uuid
from datetime import date, datetime, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import AuditEvent, Meeting, MeetingDecision, Task, Tenant
from app.routers.tasks import create_task, list_tasks, update_task_status
from app.schemas import TaskCreate, TaskStatusUpdate
from app.security import Principal, require_scope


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
    rows = [Tenant(name="OT Union", slug="ot-task-test"), Tenant(name="Other", slug="other-task-test")]
    db.add_all(rows)
    db.commit()
    return rows


def principal(tenant_id, scopes=None):
    return Principal("task-test-user", str(tenant_id), frozenset(scopes or {"tasks:read", "tasks:write"}))


def decision_for(db, tenant_id, state="open"):
    meeting = Meeting(
        tenant_id=tenant_id, title="Тэргүүлэгчдийн хурал", meeting_type="committee",
        starts_at=datetime(2026, 12, 25, 9, tzinfo=timezone.utc), agenda="Хэлэлцэх асуудал",
        created_by="secretary",
    )
    db.add(meeting)
    db.flush()
    decision = MeetingDecision(
        tenant_id=tenant_id, meeting_id=meeting.id, decision_text="Тайлан боловсруулах",
        owner_subject="secretary", due_date=date(2027, 1, 10), status=state, created_by="chair",
    )
    db.add(decision)
    db.commit()
    return decision


def test_task_created_from_decision_inherits_deadline_and_is_audited(db, tenants):
    tenant = tenants[0]
    decision = decision_for(db, tenant.id)
    task = create_task(
        TaskCreate(title="Тайлангийн төсөл боловсруулах", owner_subject="staff-1", decision_id=decision.id),
        principal(tenant.id), db,
    )
    assert task.decision_id == decision.id
    assert task.due_date == date(2027, 1, 10)
    assert task.status == "open"
    assert db.scalar(select(AuditEvent.action).where(AuditEvent.tenant_id == tenant.id)) == "task.created"


def test_tasks_are_tenant_scoped_and_foreign_decision_is_hidden(db, tenants):
    first, second = tenants
    decision = decision_for(db, first.id)
    with pytest.raises(HTTPException) as error:
        create_task(
            TaskCreate(title="Гаднын шийдвэр", owner_subject="user", decision_id=decision.id),
            principal(second.id), db,
        )
    assert error.value.status_code == 404
    own = create_task(TaskCreate(title="Миний ажил", owner_subject="user"), principal(first.id), db)
    create_task(TaskCreate(title="Өөр байгууллагын ажил", owner_subject="user"), principal(second.id), db)
    assert [item.id for item in list_tasks(50, 0, None, principal(first.id), db)] == [own.id]


def test_task_status_lifecycle_and_scope(db, tenants):
    tenant = tenants[0]
    task = create_task(TaskCreate(title="Хэрэгжилт шалгах", owner_subject="staff"), principal(tenant.id), db)
    updated = update_task_status(task.id, TaskStatusUpdate(status="in_progress"), principal(tenant.id), db)
    assert updated.status == "in_progress"
    completed = update_task_status(task.id, TaskStatusUpdate(status="completed"), principal(tenant.id), db)
    assert completed.status == "completed"
    with pytest.raises(HTTPException) as error:
        update_task_status(task.id, TaskStatusUpdate(status="open"), principal(tenant.id), db)
    assert error.value.status_code == 409
    with pytest.raises(HTTPException) as error:
        require_scope("tasks:write")(principal(tenant.id, {"tasks:read"}))
    assert error.value.status_code == 403
