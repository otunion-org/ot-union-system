import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import case, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, GovernanceDecision, GovernanceTask
from app.schemas import GovernanceTaskCreate, GovernanceTaskProgressUpdate, GovernanceTaskRead
from app.security import Principal, require_scope

router = APIRouter(prefix="/governance/tasks", tags=["governance tasks"])

_TASK_TRANSITIONS = {
    "open": {"in_progress", "blocked", "cancelled"},
    "in_progress": {"blocked", "completed", "cancelled"},
    "blocked": {"in_progress", "cancelled"},
    "completed": set(),
    "cancelled": set(),
}


def _task(db: Session, task_id: uuid.UUID, tenant_id: uuid.UUID) -> GovernanceTask:
    item = db.scalar(select(GovernanceTask).where(
        GovernanceTask.id == task_id,
        GovernanceTask.tenant_id == tenant_id,
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Governance task not found")
    return item


@router.get("", response_model=list[GovernanceTaskRead])
def list_tasks(
    task_status: str | None = Query(
        default=None, alias="status",
        pattern=r"^(open|in_progress|blocked|completed|cancelled)$",
    ),
    decision_id: uuid.UUID | None = None,
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("governance:read")),
    db: Session = Depends(get_db),
) -> list[GovernanceTask]:
    statement = select(GovernanceTask).where(
        GovernanceTask.tenant_id == uuid.UUID(principal.tenant_id)
    )
    if task_status:
        statement = statement.where(GovernanceTask.status == task_status)
    if decision_id:
        statement = statement.where(GovernanceTask.decision_id == decision_id)
    return list(db.scalars(
        statement.order_by(GovernanceTask.due_at.asc()).limit(limit)
    ).all())


@router.post(
    "/decisions/{decision_id}",
    response_model=GovernanceTaskRead,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    decision_id: uuid.UUID,
    payload: GovernanceTaskCreate,
    principal: Principal = Depends(require_scope("governance:tasks:write")),
    db: Session = Depends(get_db),
) -> GovernanceTask:
    tenant_id = uuid.UUID(principal.tenant_id)
    decision = db.scalar(select(GovernanceDecision).where(
        GovernanceDecision.id == decision_id,
        GovernanceDecision.tenant_id == tenant_id,
    ))
    if decision is None:
        raise HTTPException(status_code=404, detail="Governance decision not found")
    if decision.status == "cancelled":
        raise HTTPException(status_code=409, detail="Cannot create a task from a cancelled decision")

    item = GovernanceTask(
        tenant_id=tenant_id,
        decision_id=decision.id,
        task_number=payload.task_number,
        title=payload.title.strip(),
        description=payload.description,
        assigned_to_subject=payload.assigned_to_subject,
        start_at=payload.start_at,
        due_at=payload.due_at,
        progress_percent=0,
        status="open",
        evidence_ref=payload.evidence_ref,
        created_by_subject=principal.subject,
    )
    db.add(item)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="governance.task_created", target_type="governance_task",
            target_id=str(item.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Task number already exists") from exc
    db.refresh(item)
    return item


@router.patch("/{task_id}/progress", response_model=GovernanceTaskRead)
def update_task_progress(
    task_id: uuid.UUID,
    payload: GovernanceTaskProgressUpdate,
    principal: Principal = Depends(require_scope("governance:tasks:write")),
    db: Session = Depends(get_db),
) -> GovernanceTask:
    tenant_id = uuid.UUID(principal.tenant_id)
    item = _task(db, task_id, tenant_id)
    if payload.status != item.status and payload.status not in _TASK_TRANSITIONS[item.status]:
        raise HTTPException(status_code=409, detail="Invalid task status transition")
    if payload.status == "completed" and payload.progress_percent != 100:
        raise HTTPException(status_code=422, detail="Completed tasks must have 100 percent progress")
    if payload.status != "completed" and payload.progress_percent == 100:
        raise HTTPException(status_code=422, detail="100 percent progress requires completed status")
    item.progress_percent = payload.progress_percent
    item.status = payload.status
    item.completion_note = payload.completion_note
    item.evidence_ref = payload.evidence_ref or item.evidence_ref
    if payload.status == "completed":
        item.completed_at = datetime.now(timezone.utc)
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="governance.task_progress_changed", target_type="governance_task",
        target_id=str(item.id),
    ))
    db.commit()
    db.refresh(item)
    return item


@router.get("/summary", response_model=dict[str, int | float])
def task_summary(
    principal: Principal = Depends(require_scope("governance:read")),
    db: Session = Depends(get_db),
) -> dict[str, int | float]:
    """Tenant-scoped operational summary; overdue is a workflow flag, not a legal finding."""
    tenant_id = uuid.UUID(principal.tenant_id)
    now = datetime.now(timezone.utc)
    row = db.execute(
        select(
            func.count(GovernanceTask.id),
            func.coalesce(func.sum(case((GovernanceTask.status == "open", 1), else_=0)), 0),
            func.coalesce(func.sum(case((GovernanceTask.status == "in_progress", 1), else_=0)), 0),
            func.coalesce(func.sum(case((GovernanceTask.status == "blocked", 1), else_=0)), 0),
            func.coalesce(func.sum(case((GovernanceTask.status == "completed", 1), else_=0)), 0),
            func.coalesce(func.sum(case((GovernanceTask.status == "cancelled", 1), else_=0)), 0),
            func.coalesce(func.sum(case((
                (GovernanceTask.due_at < now)
                & GovernanceTask.status.notin_([ "completed", "cancelled" ]), 1
            ), else_=0)), 0),
            func.coalesce(func.avg(GovernanceTask.progress_percent), 0.0),
        ).where(GovernanceTask.tenant_id == tenant_id)
    ).one()
    return {
        "total": int(row[0]),
        "open": int(row[1]),
        "in_progress": int(row[2]),
        "blocked": int(row[3]),
        "completed": int(row[4]),
        "cancelled": int(row[5]),
        "overdue": int(row[6]),
        "average_progress_percent": round(float(row[7]), 1),
    }
