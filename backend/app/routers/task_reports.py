import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Task, TaskCompletionReport, utc_now
from app.schemas import (
    TaskCompletionReportCreate,
    TaskCompletionReportRead,
    TaskCompletionReportReview,
)
from app.security import Principal, require_scope

router = APIRouter(prefix="/tasks", tags=["task-completion-reports"])


def _task(db: Session, task_id: uuid.UUID, tenant_id: uuid.UUID) -> Task:
    task = db.scalar(select(Task).where(Task.id == task_id, Task.tenant_id == tenant_id))
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.get("/{task_id}/completion-reports", response_model=list[TaskCompletionReportRead])
def list_completion_reports(
    task_id: uuid.UUID,
    principal: Principal = Depends(require_scope("tasks:read")),
    db: Session = Depends(get_db),
) -> list[TaskCompletionReport]:
    tenant_id = uuid.UUID(principal.tenant_id)
    _task(db, task_id, tenant_id)
    return list(db.scalars(
        select(TaskCompletionReport).where(
            TaskCompletionReport.task_id == task_id,
            TaskCompletionReport.tenant_id == tenant_id,
        ).order_by(TaskCompletionReport.submitted_at.desc())
    ).all())


@router.post(
    "/{task_id}/completion-reports",
    response_model=TaskCompletionReportRead,
    status_code=status.HTTP_201_CREATED,
)
def submit_completion_report(
    task_id: uuid.UUID,
    payload: TaskCompletionReportCreate,
    principal: Principal = Depends(require_scope("tasks:write")),
    db: Session = Depends(get_db),
) -> TaskCompletionReport:
    tenant_id = uuid.UUID(principal.tenant_id)
    task = _task(db, task_id, tenant_id)
    if task.status in {"completed", "cancelled"}:
        raise HTTPException(status_code=409, detail="Closed tasks cannot receive new reports")
    report = TaskCompletionReport(
        tenant_id=tenant_id, task_id=task.id, report_text=payload.report_text.strip(),
        outcome="submitted", submitted_by=principal.subject,
    )
    db.add(report)
    db.flush()
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="task.completion_report_submitted", target_type="task_completion_report",
        target_id=str(report.id),
    ))
    db.commit()
    db.refresh(report)
    return report


@router.patch(
    "/completion-reports/{report_id}/review",
    response_model=TaskCompletionReportRead,
)
def review_completion_report(
    report_id: uuid.UUID,
    payload: TaskCompletionReportReview,
    principal: Principal = Depends(require_scope("tasks:write")),
    db: Session = Depends(get_db),
) -> TaskCompletionReport:
    tenant_id = uuid.UUID(principal.tenant_id)
    report = db.scalar(select(TaskCompletionReport).where(
        TaskCompletionReport.id == report_id,
        TaskCompletionReport.tenant_id == tenant_id,
    ))
    if report is None:
        raise HTTPException(status_code=404, detail="Completion report not found")
    if report.outcome != "submitted":
        raise HTTPException(status_code=409, detail="Only submitted reports can be reviewed")
    report.outcome = payload.outcome
    report.reviewer_subject = principal.subject
    report.review_note = payload.review_note
    report.reviewed_at = utc_now()
    if payload.outcome == "accepted":
        task = _task(db, report.task_id, tenant_id)
        if task.status not in {"completed", "cancelled"}:
            task.status = "completed"
            task.updated_at = utc_now()
            db.add(AuditEvent(
                tenant_id=tenant_id, actor_subject=principal.subject,
                action="task.completed_after_report_acceptance",
                target_type="task", target_id=str(task.id),
            ))
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action=f"task.completion_report_{payload.outcome}",
        target_type="task_completion_report", target_id=str(report.id),
    ))
    db.commit()
    db.refresh(report)
    return report
