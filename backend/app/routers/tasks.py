import uuid
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, MeetingDecision, Task, utc_now
from app.schemas import TaskCreate, TaskDashboardSummary, TaskRead, TaskStatusUpdate
from app.security import Principal, require_scope

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskRead])
def list_tasks(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    task_status: str | None = Query(default=None, alias="status", pattern=r"^(open|in_progress|completed|cancelled)$"),
    principal: Principal = Depends(require_scope("tasks:read")),
    db: Session = Depends(get_db),
) -> list[Task]:
    statement = select(Task).where(Task.tenant_id == uuid.UUID(principal.tenant_id))
    if task_status:
        statement = statement.where(Task.status == task_status)
    return list(db.scalars(statement.order_by(Task.due_date.asc().nullslast(), Task.created_at.desc()).offset(offset).limit(limit)).all())


@router.get("/dashboard", response_model=TaskDashboardSummary)
def task_dashboard(
    principal: Principal = Depends(require_scope("tasks:read")),
    db: Session = Depends(get_db),
) -> TaskDashboardSummary:
    """Return tenant-scoped task counts and workload breakdowns."""
    tenant_id = uuid.UUID(principal.tenant_id)
    today = date.today()
    active_statuses = ("open", "in_progress")
    total = db.scalar(select(func.count(Task.id)).where(Task.tenant_id == tenant_id)) or 0
    active = db.scalar(select(func.count(Task.id)).where(
        Task.tenant_id == tenant_id, Task.status.in_(active_statuses)
    )) or 0
    overdue = db.scalar(select(func.count(Task.id)).where(
        Task.tenant_id == tenant_id, Task.status.in_(active_statuses),
        Task.due_date.is_not(None), Task.due_date < today,
    )) or 0
    due_soon = db.scalar(select(func.count(Task.id)).where(
        Task.tenant_id == tenant_id, Task.status.in_(active_statuses),
        Task.due_date >= today, Task.due_date <= today + timedelta(days=7),
    )) or 0
    status_rows = db.execute(
        select(Task.status, func.count(Task.id))
        .where(Task.tenant_id == tenant_id).group_by(Task.status)
    ).all()
    unit_rows = db.execute(
        select(Task.responsible_unit, func.count(Task.id))
        .where(Task.tenant_id == tenant_id).group_by(Task.responsible_unit)
    ).all()
    return TaskDashboardSummary(
        as_of=today,
        total_tasks=total,
        active_tasks=active,
        overdue_tasks=overdue,
        due_soon_tasks=due_soon,
        completed_tasks=dict(status_rows).get("completed", 0),
        tasks_by_status={str(key): value for key, value in status_rows},
        tasks_by_unit={(key or "Тодорхойгүй"): value for key, value in unit_rows},
    )


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    principal: Principal = Depends(require_scope("tasks:write")),
    db: Session = Depends(get_db),
) -> Task:
    tenant_id = uuid.UUID(principal.tenant_id)
    decision = None
    if payload.decision_id:
        decision = db.scalar(select(MeetingDecision).where(
            MeetingDecision.id == payload.decision_id,
            MeetingDecision.tenant_id == tenant_id,
        ))
        if decision is None:
            raise HTTPException(status_code=404, detail="Meeting decision not found")
        if decision.status in {"completed", "cancelled"}:
            raise HTTPException(status_code=409, detail="Cannot create a task from a closed decision")
    task = Task(
        tenant_id=tenant_id,
        decision_id=decision.id if decision else None,
        title=payload.title.strip(),
        description=payload.description,
        owner_subject=payload.owner_subject.strip(),
        responsible_unit=payload.responsible_unit,
        due_date=payload.due_date or (decision.due_date if decision else None),
        status="open",
        created_by=principal.subject,
    )
    db.add(task)
    db.flush()
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="task.created", target_type="task", target_id=str(task.id),
    ))
    db.commit()
    db.refresh(task)
    return task


@router.patch("/{task_id}/status", response_model=TaskRead)
def update_task_status(
    task_id: uuid.UUID,
    payload: TaskStatusUpdate,
    principal: Principal = Depends(require_scope("tasks:write")),
    db: Session = Depends(get_db),
) -> Task:
    tenant_id = uuid.UUID(principal.tenant_id)
    task = db.scalar(select(Task).where(Task.id == task_id, Task.tenant_id == tenant_id))
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    allowed = {
        "open": {"in_progress", "completed", "cancelled"},
        "in_progress": {"open", "completed", "cancelled"},
        "completed": set(),
        "cancelled": set(),
    }
    if payload.status == task.status:
        return task
    if payload.status not in allowed[task.status]:
        raise HTTPException(status_code=409, detail="Invalid task status transition")
    task.status = payload.status
    task.updated_at = utc_now()
    db.add(AuditEvent(
        tenant_id=tenant_id, actor_subject=principal.subject,
        action="task.status_changed", target_type="task", target_id=str(task.id),
    ))
    db.commit()
    db.refresh(task)
    return task
