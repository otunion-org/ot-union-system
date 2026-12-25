from datetime import date, timedelta
import uuid

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import Task, Tenant
from app.routers.tasks import task_dashboard
from app.security import Principal


def test_task_dashboard_counts_overdue_due_soon_and_units_per_tenant():
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    try:
        with Session(engine, expire_on_commit=False) as db:
            tenant = Tenant(name="OT Union", slug="dashboard-test")
            other = Tenant(name="Other", slug="dashboard-other-test")
            db.add_all([tenant, other])
            db.flush()
            db.add_all([
                Task(tenant_id=tenant.id, title="Хугацаа хэтэрсэн", owner_subject="a",
                     responsible_unit="1-р тойрог", due_date=date.today() - timedelta(days=1),
                     status="open", created_by="tester"),
                Task(tenant_id=tenant.id, title="Удахгүй дуусах", owner_subject="b",
                     responsible_unit="1-р тойрог", due_date=date.today() + timedelta(days=3),
                     status="in_progress", created_by="tester"),
                Task(tenant_id=tenant.id, title="Дууссан", owner_subject="c",
                     responsible_unit="2-р тойрог", due_date=date.today() - timedelta(days=5),
                     status="completed", created_by="tester"),
                Task(tenant_id=other.id, title="Бусад байгууллага", owner_subject="x",
                     responsible_unit="Гаднын", due_date=date.today() - timedelta(days=1),
                     status="open", created_by="tester"),
            ])
            db.commit()

            summary = task_dashboard(
                Principal("tester", str(tenant.id), frozenset({"tasks:read"})), db
            )

            assert summary.total_tasks == 3
            assert summary.active_tasks == 2
            assert summary.overdue_tasks == 1
            assert summary.due_soon_tasks == 1
            assert summary.completed_tasks == 1
            assert summary.tasks_by_status == {"completed": 1, "in_progress": 1, "open": 1}
            assert summary.tasks_by_unit == {"1-р тойрог": 2, "2-р тойрог": 1}
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()
