import uuid
from datetime import date, datetime, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import AuditEvent, Meeting, Task, TaskCompletionReport, Tenant
from app.routers.task_reports import (
    list_completion_reports,
    review_completion_report,
    submit_completion_report,
)
from app.schemas import TaskCompletionReportCreate, TaskCompletionReportReview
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
    rows = [Tenant(name="OT Union", slug="ot-report-test"), Tenant(name="Other", slug="other-report-test")]
    db.add_all(rows)
    db.commit()
    return rows


def principal(tenant_id):
    return Principal("reviewer-1", str(tenant_id), frozenset({"tasks:read", "tasks:write"}))


def task_for(db, tenant_id):
    from app.models import Task
    task = Task(
        tenant_id=tenant_id, title="Хурлын шийдвэр хэрэгжүүлэх",
        owner_subject="circle-lead", created_by="secretary",
        status="in_progress",
    )
    db.add(task)
    db.commit()
    return task


def test_report_submission_review_and_task_completion_are_audited(db, tenants):
    tenant = tenants[0]
    task = task_for(db, tenant.id)
    report = submit_completion_report(
        task.id, TaskCompletionReportCreate(report_text="Ажлыг бүрэн гүйцэтгэж, үр дүнг нэгтгэв."),
        principal(tenant.id), db,
    )
    assert report.outcome == "submitted"
    accepted = review_completion_report(
        report.id, TaskCompletionReportReview(outcome="accepted", review_note="Хүлээн авлаа."),
        principal(tenant.id), db,
    )
    db.refresh(task)
    assert accepted.outcome == "accepted"
    assert accepted.reviewer_subject == "reviewer-1"
    assert task.status == "completed"
    actions = set(db.scalars(select(AuditEvent.action)).all())
    assert "task.completion_report_submitted" in actions
    assert "task.completion_report_accepted" in actions
    assert "task.completed_after_report_acceptance" in actions


def test_reports_are_tenant_scoped_and_revision_can_be_requested(db, tenants):
    first, second = tenants
    task = task_for(db, first.id)
    report = submit_completion_report(
        task.id, TaskCompletionReportCreate(report_text="Тайлангийн эхний хувилбар."),
        principal(first.id), db,
    )
    with pytest.raises(HTTPException) as error:
        list_completion_reports(task.id, principal(second.id), db)
    assert error.value.status_code == 404
    revised = review_completion_report(
        report.id, TaskCompletionReportReview(outcome="revision_requested", review_note="Нотлох баримт нэмнэ үү."),
        principal(first.id), db,
    )
    assert revised.outcome == "revision_requested"
    with pytest.raises(HTTPException) as error:
        review_completion_report(
            report.id, TaskCompletionReportReview(outcome="accepted"),
            principal(first.id), db,
        )
    assert error.value.status_code == 409
