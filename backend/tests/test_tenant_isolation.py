import uuid

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base
from app.models import Circle, Member, RoleAssignment, Tenant, UserAccount


@pytest.fixture
def isolated_db():
    engine = create_engine("sqlite:///:memory:")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


def add_tenant(session: Session, slug: str) -> Tenant:
    tenant = Tenant(name=slug, slug=slug)
    session.add(tenant)
    session.flush()
    return tenant


def test_member_cannot_reference_circle_from_another_tenant(isolated_db):
    tenant_a = add_tenant(isolated_db, "tenant-a")
    tenant_b = add_tenant(isolated_db, "tenant-b")
    circle = Circle(tenant_id=tenant_a.id, code="C1", name="Circle A")
    isolated_db.add(circle)
    isolated_db.flush()

    isolated_db.add(
        Member(
            tenant_id=tenant_b.id,
            circle_id=circle.id,
            membership_number="M-001",
            status="active",
        )
    )
    with pytest.raises(IntegrityError):
        isolated_db.flush()


def test_user_cannot_reference_member_from_another_tenant(isolated_db):
    tenant_a = add_tenant(isolated_db, "tenant-a")
    tenant_b = add_tenant(isolated_db, "tenant-b")
    member = Member(
        tenant_id=tenant_a.id,
        membership_number="M-001",
        status="active",
    )
    isolated_db.add(member)
    isolated_db.flush()

    isolated_db.add(
        UserAccount(
            tenant_id=tenant_b.id,
            member_id=member.id,
            issuer="https://identity.example",
            subject="subject-b",
            is_active=True,
        )
    )
    with pytest.raises(IntegrityError):
        isolated_db.flush()


def test_role_cannot_reference_user_from_another_tenant(isolated_db):
    tenant_a = add_tenant(isolated_db, "tenant-a")
    tenant_b = add_tenant(isolated_db, "tenant-b")
    user = UserAccount(
        tenant_id=tenant_a.id,
        issuer="https://identity.example",
        subject=str(uuid.uuid4()),
        is_active=True,
    )
    isolated_db.add(user)
    isolated_db.flush()

    isolated_db.add(
        RoleAssignment(
            tenant_id=tenant_b.id,
            user_id=user.id,
            role="committee_admin",
        )
    )
    with pytest.raises(IntegrityError):
        isolated_db.flush()


def test_document_number_is_unique_within_tenant_but_not_across_tenants(isolated_db):
    from app.models import Document

    tenant_a = add_tenant(isolated_db, "tenant-a")
    tenant_b = add_tenant(isolated_db, "tenant-b")
    isolated_db.add_all([
        Document(
            tenant_id=tenant_a.id, document_id="IR-2026-001",
            direction="incoming", subject="A баримт", created_by="user-a",
        ),
        Document(
            tenant_id=tenant_b.id, document_id="IR-2026-001",
            direction="incoming", subject="B баримт", created_by="user-b",
        ),
    ])
    isolated_db.flush()

    isolated_db.add(
        Document(
            tenant_id=tenant_a.id, document_id="IR-2026-001",
            direction="incoming", subject="Давхардсан дугаар", created_by="user-a",
        )
    )
    with pytest.raises(IntegrityError):
        isolated_db.flush()
