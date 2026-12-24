import uuid
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import AuditEvent, DocumentAssignment, DocumentRecord, Tenant
from app.routers.documents import (
    create_document_assignment,
    document_dashboard_summary,
    document_dashboard_due_items,
    list_document_assignments,
    update_document_assignment_status,
    update_document_status,
    add_document_version,
    create_document,
    list_document_versions,
    list_documents,
)
from app.schemas import DocumentAssignmentCreate, DocumentAssignmentStatusUpdate, DocumentCreate, DocumentStatusUpdate, DocumentVersionCreate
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
    first = Tenant(name="Tenant One", slug="tenant-one")
    second = Tenant(name="Tenant Two", slug="tenant-two")
    db.add_all([first, second])
    db.commit()
    return first, second


def principal(tenant_id: uuid.UUID, scopes: set[str] | None = None) -> Principal:
    return Principal(
        subject="test-user",
        tenant_id=str(tenant_id),
        scopes=frozenset(scopes or {"documents:read", "documents:write"}),
    )


def payload(number: str = "ҮЭХ/2026/001") -> DocumentCreate:
    return DocumentCreate(
        document_number=number,
        title="Хурлын тэмдэглэл",
        direction="internal",
        document_type="minutes",
    )


def test_document_list_is_limited_to_current_tenant(db, tenants):
    first, second = tenants
    create_document(payload("ҮЭХ/2026/001"), principal(first.id), db)
    create_document(payload("ҮЭХ/2026/002"), principal(second.id), db)

    rows = list_documents(limit=50, offset=0, q=None, direction=None, category_code=None, document_status=None, principal=principal(first.id), db=db)

    assert [row.document_number for row in rows] == ["ҮЭХ/2026/001"]


def test_document_number_is_unique_per_tenant(db, tenants):
    first, second = tenants
    create_document(payload(), principal(first.id), db)
    create_document(payload(), principal(second.id), db)

    with pytest.raises(HTTPException) as error:
        create_document(payload(), principal(first.id), db)

    assert error.value.status_code == 409
    assert db.scalar(select(DocumentRecord).where(
        DocumentRecord.tenant_id == first.id
    )) is not None


def test_versions_and_audit_events_are_tenant_scoped(db, tenants):
    first, second = tenants
    created = create_document(payload(), principal(first.id), db)

    added = add_document_version(
        created.id,
        DocumentVersionCreate(change_note="Хянаж засварлав"),
        principal(first.id),
        db,
    )
    versions = list_document_versions(created.id, principal(first.id), db)

    assert added.version_number == 2
    assert [version.version_number for version in versions] == [2, 1]

    with pytest.raises(HTTPException) as error:
        list_document_versions(created.id, principal(second.id), db)
    assert error.value.status_code == 404

    events = list(db.scalars(select(AuditEvent).where(
        AuditEvent.tenant_id == first.id
    )).all())
    assert {event.action for event in events} == {
        "document.created",
        "document.version_added",
    }


def test_document_search_ignores_whitespace_only_query(db, tenants):
    first, _ = tenants
    create_document(payload(), principal(first.id), db)

    rows = list_documents(limit=50, offset=0, principal=principal(first.id), db=db, q="   ", direction=None, category_code=None, document_status=None)

    assert len(rows) == 1


def test_concurrent_version_conflict_rolls_back_audit_event(db, tenants, monkeypatch):
    from app.models import DocumentVersion

    first, _ = tenants
    created = create_document(payload(), principal(first.id), db)
    db.add(DocumentVersion(
        tenant_id=first.id,
        document_id=created.id,
        version_number=2,
        change_note="Өөр хүсэлтээр нэмэгдсэн",
        created_by="other-user",
    ))
    db.commit()

    original_scalar = db.scalar
    calls = {"count": 0}

    def stale_version_read(statement, *args, **kwargs):
        calls["count"] += 1
        if calls["count"] == 2:
            return 1
        return original_scalar(statement, *args, **kwargs)

    monkeypatch.setattr(db, "scalar", stale_version_read)
    with pytest.raises(HTTPException) as error:
        add_document_version(
            created.id,
            DocumentVersionCreate(change_note="Зэрэгцээ өөрчлөлт"),
            principal(first.id),
            db,
        )

    assert error.value.status_code == 409
    assert db.scalar(select(DocumentVersion).where(
        DocumentVersion.document_id == created.id,
        DocumentVersion.version_number == 2,
    )) is not None
    actions = list(db.scalars(select(AuditEvent.action).where(
        AuditEvent.tenant_id == first.id
    )).all())
    assert actions.count("document.version_added") == 0



def test_document_status_and_assignment_workflow_is_audited_and_tenant_scoped(db, tenants):
    first, second = tenants
    created = create_document(payload(), principal(first.id), db)

    registered = update_document_status(
        created.id,
        DocumentStatusUpdate(status="registered"),
        principal(first.id),
        db,
    )
    assert registered.status == "registered"

    assignment = create_document_assignment(
        created.id,
        DocumentAssignmentCreate(
            assignee_subject="unit-reviewer-01",
            responsible_unit="Хууль, эрх зүйн нэгж",
            note="Хариу боловсруулах",
        ),
        principal(first.id, {"documents:assign"}),
        db,
    )
    assert assignment.status == "open"
    assert db.get(DocumentRecord, created.id).status == "assigned"
    assert len(list_document_assignments(created.id, principal(first.id), db)) == 1

    in_progress = update_document_assignment_status(
        assignment.id,
        DocumentAssignmentStatusUpdate(status="in_progress"),
        principal(first.id, {"documents:assign"}),
        db,
    )
    assert in_progress.status == "in_progress"

    completed = update_document_assignment_status(
        assignment.id,
        DocumentAssignmentStatusUpdate(status="completed"),
        principal(first.id, {"documents:assign"}),
        db,
    )
    assert completed.status == "completed"

    with pytest.raises(HTTPException) as error:
        update_document_assignment_status(
            assignment.id,
            DocumentAssignmentStatusUpdate(status="open"),
            principal(first.id, {"documents:assign"}),
            db,
        )
    assert error.value.status_code == 409

    with pytest.raises(HTTPException) as error:
        list_document_assignments(created.id, principal(second.id), db)
    assert error.value.status_code == 404

    actions = list(db.scalars(select(AuditEvent.action).where(
        AuditEvent.tenant_id == first.id
    )).all())
    assert "document.status_changed" in actions
    assert "document.assigned" in actions
    assert "document.assignment_status_changed" in actions


def test_document_status_transition_rejects_skipping_registration(db, tenants):
    first, _ = tenants
    created = create_document(payload(), principal(first.id), db)

    with pytest.raises(HTTPException) as error:
        update_document_status(
            created.id,
            DocumentStatusUpdate(status="closed"),
            principal(first.id),
            db,
        )
    assert error.value.status_code == 409



def test_document_register_persists_structured_correspondence_metadata(db, tenants):
    first, _ = tenants
    payload_with_metadata = DocumentCreate(
        document_number="ҮЭХ/2026/МЕТА-001",
        title="Хамтын гэрээний хэрэгжилтийн албан бичиг",
        direction="incoming",
        document_type="letter",
        category_code="CBA",
        counterparty="Оюу Толгой ХХК",
        document_date=date(2026, 12, 24),
        responsible_unit="Хөдөлмөрийн харилцааны нэгж",
        due_date=date(2027, 1, 10),
        summary="Хамтын гэрээний хэрэгжилтийн талаарх албан харилцаа.",
    )
    record = create_document(payload_with_metadata, principal(first.id), db)

    assert record.category_code == "CBA"
    assert record.counterparty == "Оюу Толгой ХХК"
    assert record.document_date == date(2026, 12, 24)
    assert record.responsible_unit == "Хөдөлмөрийн харилцааны нэгж"
    assert record.due_date == date(2027, 1, 10)
    assert record.summary.startswith("Хамтын гэрээний хэрэгжилт")



def test_document_list_filters_by_category_and_status(db, tenants):
    first, _ = tenants
    matching = DocumentCreate(
        document_number="ҮЭХ/2026/FILTER-01",
        title="Хамтын гэрээний хэрэгжилт",
        direction="incoming",
        document_type="letter",
        category_code="CBA",
    )
    other = DocumentCreate(
        document_number="ҮЭХ/2026/FILTER-02",
        title="Ерөнхий мэдэгдэл",
        direction="incoming",
        document_type="letter",
        category_code="COR",
    )
    target = create_document(matching, principal(first.id), db)
    create_document(other, principal(first.id), db)
    update_document_status(
        target.id,
        DocumentStatusUpdate(status="registered"),
        principal(first.id),
        db,
    )

    rows = list_documents(
        limit=50,
        offset=0,
        q=None,
        direction=None,
        category_code="CBA",
        document_status="registered",
        principal=principal(first.id),
        db=db,
    )
    assert [row.document_number for row in rows] == ["ҮЭХ/2026/FILTER-01"]

def test_document_dashboard_summary_is_tenant_scoped_and_tracks_due_dates(db, tenants, monkeypatch):
    from app.schemas import DocumentAssignmentCreate, DocumentAssignmentStatusUpdate
    from app.routers.documents import update_document_assignment_status

    today = date(2026, 12, 25)
    monkeypatch.setattr(
        "app.routers.documents.utc_now",
        lambda: datetime(2026, 12, 25, 4, 0, tzinfo=timezone.utc),
    )
    first, second = tenants

    overdue = create_document(
        DocumentCreate(
            document_number="ҮЭХ/2026/DASH-01",
            title="Хугацаа хэтэрсэн бичиг",
            direction="incoming",
            document_type="letter",
            category_code="CBA",
            due_date=today - timedelta(days=1),
        ),
        principal(first.id),
        db,
    )
    due_soon = create_document(
        DocumentCreate(
            document_number="ҮЭХ/2026/DASH-02",
            title="Удахгүй хугацаа болох бичиг",
            direction="incoming",
            document_type="letter",
            category_code="COR",
            due_date=today + timedelta(days=3),
        ),
        principal(first.id),
        db,
    )
    create_document(
        DocumentCreate(
            document_number="ҮЭХ/2026/DASH-03",
            title="Хугацаагүй бичиг",
            direction="internal",
            document_type="minutes",
        ),
        principal(first.id),
        db,
    )
    closed = create_document(
        DocumentCreate(
            document_number="ҮЭХ/2026/DASH-04",
            title="Хаагдсан бичиг",
            direction="internal",
            document_type="letter",
            due_date=today - timedelta(days=5),
        ),
        principal(first.id),
        db,
    )
    update_document_status(closed.id, DocumentStatusUpdate(status="registered"), principal(first.id), db)
    update_document_status(closed.id, DocumentStatusUpdate(status="closed"), principal(first.id), db)

    other_tenant_document = create_document(
        DocumentCreate(
            document_number="ҮЭХ/2026/OTHER-01",
            title="Өөр tenant-ийн бичиг",
            direction="incoming",
            document_type="letter",
            due_date=today - timedelta(days=10),
        ),
        principal(second.id),
        db,
    )

    overdue_assignment = create_document_assignment(
        overdue.id,
        DocumentAssignmentCreate(
            assignee_subject="reviewer-overdue",
            due_date=today - timedelta(days=1),
        ),
        principal(first.id, {"documents:assign"}),
        db,
    )
    create_document_assignment(
        due_soon.id,
        DocumentAssignmentCreate(
            assignee_subject="reviewer-soon",
            due_date=today + timedelta(days=2),
        ),
        principal(first.id, {"documents:assign"}),
        db,
    )
    completed_assignment = create_document_assignment(
        due_soon.id,
        DocumentAssignmentCreate(assignee_subject="reviewer-done"),
        principal(first.id, {"documents:assign"}),
        db,
    )
    update_document_assignment_status(
        completed_assignment.id,
        DocumentAssignmentStatusUpdate(status="completed"),
        principal(first.id, {"documents:assign"}),
        db,
    )
    create_document_assignment(
        other_tenant_document.id,
        DocumentAssignmentCreate(
            assignee_subject="other-tenant-reviewer",
            due_date=today - timedelta(days=3),
        ),
        principal(second.id, {"documents:assign"}),
        db,
    )

    summary = document_dashboard_summary(principal(first.id), db)

    assert summary.as_of == today
    assert summary.total_documents == 4
    assert summary.overdue_documents == 1
    assert summary.due_soon_documents == 1
    assert summary.open_assignments == 2
    assert summary.overdue_assignments == 1
    assert summary.documents_by_status == {
        "draft": 3,
        "closed": 1,
    }
    assert summary.documents_by_category == {
        "COR": 3,
        "CBA": 1,
    }

def test_document_dashboard_due_items_combines_deadlines_and_is_tenant_scoped(db, tenants, monkeypatch):
    today = date(2026, 12, 25)
    monkeypatch.setattr(
        "app.routers.documents.utc_now",
        lambda: datetime(2026, 12, 25, 4, 0, tzinfo=timezone.utc),
    )
    first, second = tenants
    overdue = create_document(
        DocumentCreate(
            document_number="ҮЭХ/2026/QUEUE-01",
            title="Хугацаа хэтэрсэн баримт",
            direction="incoming",
            document_type="letter",
            due_date=today - timedelta(days=2),
        ),
        principal(first.id),
        db,
    )
    upcoming = create_document(
        DocumentCreate(
            document_number="ҮЭХ/2026/QUEUE-02",
            title="Удахгүй дуусах баримт",
            direction="outgoing",
            document_type="letter",
            due_date=today + timedelta(days=4),
        ),
        principal(first.id),
        db,
    )
    other_tenant = create_document(
        DocumentCreate(
            document_number="ҮЭХ/2026/QUEUE-03",
            title="Өөр байгууллагын баримт",
            direction="incoming",
            document_type="letter",
            due_date=today - timedelta(days=1),
        ),
        principal(second.id),
        db,
    )
    create_document_assignment(
        overdue.id,
        DocumentAssignmentCreate(
            assignee_subject="reviewer-queue",
            responsible_unit="Хууль, эрх зүй",
            due_date=today - timedelta(days=1),
        ),
        principal(first.id, {"documents:assign"}),
        db,
    )
    create_document_assignment(
        other_tenant.id,
        DocumentAssignmentCreate(
            assignee_subject="other-tenant-reviewer",
            due_date=today - timedelta(days=1),
        ),
        principal(second.id, {"documents:assign"}),
        db,
    )

    items = document_dashboard_due_items(
        days=7,
        limit=100,
        include_overdue=True,
        principal=principal(first.id),
        db=db,
    )
    assert len(items) == 3
    assert {item.document_number for item in items} == {
        "ҮЭХ/2026/QUEUE-01",
        "ҮЭХ/2026/QUEUE-02",
    }
    assert sum(item.item_type == "assignment" for item in items) == 1
    assert next(item for item in items if item.item_type == "assignment").assignee_subject == "reviewer-queue"
    assert min(item.days_until_due for item in items) == -2

    upcoming_only = document_dashboard_due_items(
        days=7,
        limit=100,
        include_overdue=False,
        principal=principal(first.id),
        db=db,
    )
    assert len(upcoming_only) == 1
    assert upcoming_only[0].document_id == upcoming.id



def test_automatic_document_numbers_are_scoped_by_series_year_and_tenant(db, tenants):
    first, second = tenants

    def create_auto(tenant, direction, document_type="letter", document_date=None):
        return create_document(
            DocumentCreate(
                title="Автомат дугаарлалт",
                direction=direction,
                document_type=document_type,
                document_date=document_date,
            ),
            principal(tenant.id),
            db,
        )

    incoming_1 = create_auto(first, "incoming", document_date=date(2027, 2, 1))
    incoming_2 = create_auto(first, "incoming", document_date=date(2027, 2, 2))
    outgoing_1 = create_auto(first, "outgoing", document_date=date(2027, 2, 2))
    minutes_1 = create_auto(first, "internal", "minutes", date(2027, 2, 2))
    other_tenant_1 = create_auto(second, "incoming", document_date=date(2027, 2, 2))
    next_year_1 = create_auto(first, "incoming", document_date=date(2028, 1, 1))

    assert incoming_1.document_number == "ҮЭХ/ИР-2027/0001"
    assert incoming_2.document_number == "ҮЭХ/ИР-2027/0002"
    assert outgoing_1.document_number == "ҮЭХ/ЯВ-2027/0001"
    assert minutes_1.document_number == "ҮЭХ/ХТ-2027/0001"
    assert other_tenant_1.document_number == "ҮЭХ/ИР-2027/0001"
    assert next_year_1.document_number == "ҮЭХ/ИР-2028/0001"


def test_manual_document_number_is_preserved(db, tenants):
    first, _ = tenants
    record = create_document(payload("ҮЭХ/ГАР-2027/0099"), principal(first.id), db)
    assert record.document_number == "ҮЭХ/ГАР-2027/0099"



def test_deadline_queue_excludes_closed_archived_documents_and_completed_assignments(db, tenants, monkeypatch):
    today = date(2026, 12, 25)
    monkeypatch.setattr(
        "app.routers.documents.utc_now",
        lambda: datetime(2026, 12, 25, 4, 0, tzinfo=timezone.utc),
    )
    first, _ = tenants

    closed = create_document(
        DocumentCreate(
            document_number="ҮЭХ/2026/TERMINAL-01",
            title="Хаагдсан хугацаатай баримт",
            direction="incoming",
            document_type="letter",
            due_date=today - timedelta(days=3),
        ),
        principal(first.id),
        db,
    )
    update_document_status(closed.id, DocumentStatusUpdate(status="registered"), principal(first.id), db)
    update_document_status(closed.id, DocumentStatusUpdate(status="closed"), principal(first.id), db)

    archived = create_document(
        DocumentCreate(
            document_number="ҮЭХ/2026/TERMINAL-02",
            title="Архивласан хугацаатай баримт",
            direction="incoming",
            document_type="letter",
            due_date=today - timedelta(days=2),
        ),
        principal(first.id),
        db,
    )
    update_document_status(archived.id, DocumentStatusUpdate(status="registered"), principal(first.id), db)
    update_document_status(archived.id, DocumentStatusUpdate(status="closed"), principal(first.id), db)
    update_document_status(archived.id, DocumentStatusUpdate(status="archived"), principal(first.id), db)

    active = create_document(
        DocumentCreate(
            document_number="ҮЭХ/2026/TERMINAL-03",
            title="Дууссан даалгавартай баримт",
            direction="incoming",
            document_type="letter",
            due_date=today - timedelta(days=1),
        ),
        principal(first.id),
        db,
    )
    assignment = create_document_assignment(
        active.id,
        DocumentAssignmentCreate(
            assignee_subject="reviewer-completed",
            due_date=today - timedelta(days=1),
        ),
        principal(first.id, {"documents:assign"}),
        db,
    )
    update_document_assignment_status(
        assignment.id,
        DocumentAssignmentStatusUpdate(status="completed"),
        principal(first.id, {"documents:assign"}),
        db,
    )

    items = document_dashboard_due_items(
        days=7,
        limit=100,
        include_overdue=True,
        principal=principal(first.id),
        db=db,
    )

    # The active draft document itself remains due; its completed assignment is excluded.
    assert len(items) == 1
    assert items[0].item_type == "document"
    assert items[0].document_id == active.id
    assert items[0].assignment_id is None
