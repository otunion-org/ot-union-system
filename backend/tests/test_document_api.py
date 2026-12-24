import datetime
import uuid

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import AuditEvent, DocumentAssignment, DocumentRecord, Tenant
from app.routers.documents import (
    create_document, create_document_assignment, list_document_assignments,
    list_document_versions, list_documents, update_document_assignment_status, update_document_status,
)
from app.schemas import (
    DocumentAssignmentCreate, DocumentAssignmentStatusUpdate,
    DocumentCreate, DocumentStatusUpdate,
)
from app.security import Principal


def make_session() -> Session:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return Session(engine, expire_on_commit=False)


def test_document_crud_is_tenant_scoped_and_audited():
    with make_session() as db:
        tenant_a = Tenant(name="OT UNION test A", slug=f"test-a-{uuid.uuid4().hex}")
        tenant_b = Tenant(name="OT UNION test B", slug=f"test-b-{uuid.uuid4().hex}")
        db.add_all([tenant_a, tenant_b])
        db.commit()

        principal_a = Principal("test-user-a", str(tenant_a.id), frozenset({"documents:read", "documents:write", "documents:assign"}))
        principal_b = Principal("test-user-b", str(tenant_b.id), frozenset({"documents:read", "documents:write"}))

        payload = DocumentCreate(
            document_type="incoming",
            title="  Хамтын гэрээний албан бичиг ",
            document_date=datetime.date(2026, 12, 24),
        )
        created = create_document(payload, principal_a, db)
        assert created.title == "Хамтын гэрээний албан бичиг"
        assert created.document_number.startswith("OT-")

        visible_to_a = list_documents(None, None, 50, principal_a, db)
        visible_to_b = list_documents(None, None, 50, principal_b, db)
        assert [item.id for item in visible_to_a] == [created.id]
        assert visible_to_b == []

        changed = update_document_status(
            created.id,
            DocumentStatusUpdate(status="resolved"),
            principal_a,
            db,
        )
        assert changed.status == "resolved"
        versions = list_document_versions(created.id, principal_a, db)
        assert [version.version_number for version in versions] == [2, 1]
        assert versions[0].status == "resolved"
        assert versions[1].change_note == "Анхны бүртгэл"

        assignment = create_document_assignment(
            created.id,
            DocumentAssignmentCreate(
                assignee_subject="oidc-subject-operator-1",
                responsible_unit="Ээлжийн зохицуулалт",
                due_date=datetime.date(2026, 12, 30),
                note="Хариу боловсруулж танилцуулах",
            ),
            principal_a,
            db,
        )
        assert assignment.status == "open"
        assert len(list_document_assignments(created.id, principal_a, db)) == 1
        import pytest
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as assignment_error:
            list_document_assignments(created.id, principal_b, db)
        assert assignment_error.value.status_code == 404
        updated_assignment = update_document_assignment_status(
            assignment.id,
            DocumentAssignmentStatusUpdate(status="completed"),
            principal_a,
            db,
        )
        assert updated_assignment.status == "completed"

        events = list(db.scalars(select(AuditEvent).where(AuditEvent.tenant_id == tenant_a.id)).all())
        assert {event.action for event in events} == {"document.created", "document.status_changed", "document.assigned", "document.assignment_status_changed"}


        with pytest.raises(HTTPException) as version_error:
            list_document_versions(created.id, principal_b, db)
        assert version_error.value.status_code == 404

        # A different tenant cannot fetch this document by its UUID.
        import pytest
        from fastapi import HTTPException
        from app.routers.documents import get_document
        with pytest.raises(HTTPException) as error:
            get_document(created.id, principal_b, db)
        assert error.value.status_code == 404

        db.close()
