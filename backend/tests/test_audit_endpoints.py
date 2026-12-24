import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import AuditEvent, Tenant
from app.routers.audit import list_audit_events
from app.security import Principal


def test_audit_event_listing_is_tenant_scoped_newest_first_and_limited():
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    try:
        with Session(engine, expire_on_commit=False) as db:
            own = Tenant(name="OT Union", slug="ot-union-audit")
            other = Tenant(name="Other Union", slug="other-union-audit")
            db.add_all([own, other])
            db.flush()

            now = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)
            own_events = [
                AuditEvent(
                    tenant_id=own.id,
                    actor_subject="auditor",
                    action=f"event.{index}",
                    target_type="document",
                    target_id=str(uuid.uuid4()),
                    occurred_at=now - timedelta(minutes=index),
                )
                for index in range(3)
            ]
            foreign_event = AuditEvent(
                tenant_id=other.id,
                actor_subject="other-user",
                action="foreign.event",
                target_type="member",
                target_id=str(uuid.uuid4()),
                occurred_at=now + timedelta(minutes=1),
            )
            db.add_all([*own_events, foreign_event])
            db.commit()

            principal = Principal(
                subject="auditor",
                tenant_id=str(own.id),
                scopes=frozenset({"audit:read"}),
            )
            result = list_audit_events(limit=2, principal=principal, db=db)

            assert len(result) == 2
            assert all(event.tenant_id == own.id for event in result)
            assert result[0].occurred_at > result[1].occurred_at
            assert [event.action for event in result] == ["event.0", "event.1"]
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()
