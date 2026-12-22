import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, Circle, CircleUserAssignment, EngagementEvent, Member, RoleAssignment, UserAccount
from app.schemas import EngagementEventCreate, EngagementEventRead, EngagementCircleBreakdown, EngagementEventReview, EngagementManagementReport, EngagementPeriodReport, EngagementSummary
from app.security import Principal, require_scope
from app.settings import settings

router = APIRouter(prefix="/engagement", tags=["member engagement"])

_COMMITTEE_REPORT_ROLES = {
    "committee_chair", "committee_secretary", "presidium_member",
    "committee_board_member", "executive_member",
}


def _allowed_report_circles(db: Session, principal: Principal) -> set[uuid.UUID] | None:
    """None grants committee-wide reporting; otherwise return assigned circle IDs."""
    tenant_id = uuid.UUID(principal.tenant_id)
    account = db.scalar(select(UserAccount).where(
        UserAccount.tenant_id == tenant_id,
        UserAccount.issuer == settings.oidc_issuer,
        UserAccount.subject == principal.subject,
        UserAccount.is_active.is_(True),
    ))
    if account is None:
        raise HTTPException(status_code=403, detail="Active provisioned account required")
    now = datetime.now(timezone.utc)
    role_id = db.scalar(select(RoleAssignment.id).where(
        RoleAssignment.tenant_id == tenant_id,
        RoleAssignment.user_id == account.id,
        RoleAssignment.role.in_(_COMMITTEE_REPORT_ROLES),
        RoleAssignment.revoked_at.is_(None),
        RoleAssignment.valid_from <= now,
        (RoleAssignment.valid_until.is_(None) | (RoleAssignment.valid_until > now)),
    ).limit(1))
    if role_id is not None:
        return None
    return set(db.scalars(select(CircleUserAssignment.circle_id).where(
        CircleUserAssignment.tenant_id == tenant_id,
        CircleUserAssignment.user_id == account.id,
        CircleUserAssignment.revoked_at.is_(None),
        CircleUserAssignment.valid_from <= now,
        (CircleUserAssignment.valid_until.is_(None) | (CircleUserAssignment.valid_until > now)),
    )).all())



def _current_member(db: Session, principal: Principal) -> uuid.UUID:
    account = db.scalar(select(UserAccount).where(
        UserAccount.tenant_id == uuid.UUID(principal.tenant_id),
        UserAccount.issuer == settings.oidc_issuer,
        UserAccount.subject == principal.subject,
        UserAccount.is_active.is_(True),
    ))
    if account is None or account.member_id is None:
        raise HTTPException(status_code=404, detail="Hub-linked membership is not available")
    return account.member_id


@router.get("/me", response_model=EngagementSummary)
def my_engagement(
    principal: Principal = Depends(require_scope("engagement:read:self")),
    db: Session = Depends(get_db),
) -> EngagementSummary:
    tenant_id = uuid.UUID(principal.tenant_id)
    member_id = _current_member(db, principal)
    approved = db.scalar(select(func.count()).select_from(EngagementEvent).where(
        EngagementEvent.tenant_id == tenant_id,
        EngagementEvent.member_id == member_id,
        EngagementEvent.status == "approved",
    )) or 0
    pending = db.scalar(select(func.count()).select_from(EngagementEvent).where(
        EngagementEvent.tenant_id == tenant_id,
        EngagementEvent.member_id == member_id,
        EngagementEvent.status == "pending",
    )) or 0
    points = db.scalar(select(func.coalesce(func.sum(EngagementEvent.points_awarded), 0)).where(
        EngagementEvent.tenant_id == tenant_id,
        EngagementEvent.member_id == member_id,
        EngagementEvent.status == "approved",
    )) or 0
    return EngagementSummary(
        approved_events=approved,
        pending_events=pending,
        total_points=points,
        scoring_active=False,
        message="Онооны журам албан ёсоор батлагдаагүй тул одоогоор оноо тооцохгүй. Баталгаажсан үйл ажиллагааны бүртгэл л харагдана.",
    )


@router.get("/me/events", response_model=list[EngagementEventRead])
def my_engagement_events(
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("engagement:read:self")),
    db: Session = Depends(get_db),
) -> list[EngagementEvent]:
    return list(db.scalars(
        select(EngagementEvent).where(
            EngagementEvent.tenant_id == uuid.UUID(principal.tenant_id),
            EngagementEvent.member_id == _current_member(db, principal),
        ).order_by(EngagementEvent.occurred_at.desc()).limit(limit)
    ).all())


@router.post("/events", response_model=EngagementEventRead, status_code=status.HTTP_201_CREATED)
def record_engagement_event(
    payload: EngagementEventCreate,
    principal: Principal = Depends(require_scope("engagement:events:write")),
    db: Session = Depends(get_db),
) -> EngagementEvent:
    tenant_id = uuid.UUID(principal.tenant_id)
    member = db.scalar(select(Member).where(
        Member.id == payload.member_id,
        Member.tenant_id == tenant_id,
        Member.status == "active",
    ))
    if member is None:
        raise HTTPException(status_code=404, detail="Active Hub-synced member not found")
    event = EngagementEvent(
        tenant_id=tenant_id, member_id=member.id,
        event_type=payload.event_type, source=payload.source,
        source_event_ref=payload.source_event_ref,
        occurred_at=payload.occurred_at, evidence_ref=payload.evidence_ref,
        created_by_subject=principal.subject, status="pending", points_awarded=0,
    )
    db.add(event)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id, actor_subject=principal.subject,
            action="engagement.event_recorded", target_type="engagement_event",
            target_id=str(event.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="This source event has already been recorded") from exc
    db.refresh(event)
    return event


@router.get("/events/pending", response_model=list[EngagementEventRead])
def pending_engagement_events(
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("engagement:events:review")),
    db: Session = Depends(get_db),
) -> list[EngagementEvent]:
    tenant_id = uuid.UUID(principal.tenant_id)
    allowed = _allowed_report_circles(db, principal)
    query = select(EngagementEvent).join(
        Member, (Member.id == EngagementEvent.member_id) & (Member.tenant_id == EngagementEvent.tenant_id)
    ).where(EngagementEvent.tenant_id == tenant_id, EngagementEvent.status == "pending")
    if allowed is not None:
        if not allowed:
            return []
        query = query.where(Member.circle_id.in_(allowed))
    return list(db.scalars(query.order_by(EngagementEvent.created_at.asc()).limit(limit)).all())


@router.post("/events/{event_id}/review", response_model=EngagementEventRead)
def review_engagement_event(
    event_id: uuid.UUID,
    payload: EngagementEventReview,
    principal: Principal = Depends(require_scope("engagement:events:review")),
    db: Session = Depends(get_db),
) -> EngagementEvent:
    event = db.scalar(select(EngagementEvent).where(
        EngagementEvent.id == event_id,
        EngagementEvent.tenant_id == uuid.UUID(principal.tenant_id),
    ))
    if event is None:
        raise HTTPException(status_code=404, detail="Engagement event not found")
    if event.status != "pending":
        raise HTTPException(status_code=409, detail="Engagement event has already been reviewed")
    allowed = _allowed_report_circles(db, principal)
    if allowed is not None:
        member_circle = db.scalar(select(Member.circle_id).where(
            Member.id == event.member_id, Member.tenant_id == event.tenant_id
        ))
        if member_circle not in allowed:
            raise HTTPException(status_code=404, detail="Engagement event not found")
    if event.created_by_subject == principal.subject:
        raise HTTPException(status_code=403, detail="The submitter cannot review their own event")
    event.status = payload.decision
    event.points_awarded = 0
    event.reviewed_by_subject = principal.subject
    event.reviewed_at = datetime.now(timezone.utc)
    event.review_note = payload.note.strip()
    db.add(AuditEvent(
        tenant_id=event.tenant_id, actor_subject=principal.subject,
        action=f"engagement.event_{payload.decision}",
        target_type="engagement_event", target_id=str(event.id),
    ))
    db.commit()
    db.refresh(event)
    return event


@router.get("/reports/period", response_model=EngagementPeriodReport)
def engagement_period_report(
    period_start: datetime,
    period_end: datetime,
    principal: Principal = Depends(require_scope("engagement:reports:read")),
    db: Session = Depends(get_db),
) -> EngagementPeriodReport:
    if period_start.tzinfo is None or period_end.tzinfo is None or period_end <= period_start:
        raise HTTPException(status_code=422, detail="A valid timezone-aware period is required")
    tenant_id = uuid.UUID(principal.tenant_id)
    query = select(EngagementEvent).join(
        Member, (Member.id == EngagementEvent.member_id) & (Member.tenant_id == EngagementEvent.tenant_id)
    ).where(
        EngagementEvent.tenant_id == tenant_id,
        EngagementEvent.occurred_at >= period_start,
        EngagementEvent.occurred_at < period_end,
    )
    allowed = _allowed_report_circles(db, principal)
    if allowed is None:
        rows = list(db.scalars(query).all())
    elif allowed:
        rows = list(db.scalars(query.where(Member.circle_id.in_(allowed))).all())
    else:
        rows = []
    counts: dict[str, int] = {}
    for row in rows:
        if row.status == "approved":
            counts[row.event_type] = counts.get(row.event_type, 0) + 1
    return EngagementPeriodReport(
        period_start=period_start,
        period_end=period_end,
        approved_events=sum(1 for row in rows if row.status == "approved"),
        pending_events=sum(1 for row in rows if row.status == "pending"),
        rejected_events=sum(1 for row in rows if row.status == "rejected"),
        total_points=sum(row.points_awarded for row in rows if row.status == "approved"),
        scoring_active=False,
        event_counts=counts,
        message="Тайлан нь баталгаажсан үйл ажиллагааг нэгтгэнэ. Онооны журам батлагдаагүй тул оноо олголт идэвхгүй.",
    )


@router.get("/reports/management", response_model=EngagementManagementReport)
def engagement_management_report(
    period_start: datetime,
    period_end: datetime,
    principal: Principal = Depends(require_scope("engagement:reports:read")),
    db: Session = Depends(get_db),
) -> EngagementManagementReport:
    if period_start.tzinfo is None or period_end.tzinfo is None or period_end <= period_start:
        raise HTTPException(status_code=422, detail="A valid timezone-aware period is required")
    tenant_id = uuid.UUID(principal.tenant_id)
    query = (
        select(EngagementEvent, Member.circle_id, Circle.name)
        .join(Member, (Member.id == EngagementEvent.member_id) & (Member.tenant_id == EngagementEvent.tenant_id))
        .outerjoin(Circle, (Circle.id == Member.circle_id) & (Circle.tenant_id == Member.tenant_id))
        .where(
            EngagementEvent.tenant_id == tenant_id,
            EngagementEvent.occurred_at >= period_start,
            EngagementEvent.occurred_at < period_end,
        )
    )
    allowed = _allowed_report_circles(db, principal)
    if allowed is None:
        rows = list(db.execute(query).all())
    elif allowed:
        rows = list(db.execute(query.where(Member.circle_id.in_(allowed))).all())
    else:
        rows = []
    totals = {"approved": 0, "pending": 0, "rejected": 0}
    event_counts: dict[str, int] = {}
    grouped: dict[tuple[uuid.UUID | None, str], dict[str, int]] = {}
    points = 0
    for event, circle_id, circle_name in rows:
        totals[event.status] += 1
        key = (circle_id, circle_name or "Тойрогт хуваарилагдаагүй")
        grouped.setdefault(key, {"approved": 0, "pending": 0, "rejected": 0})
        grouped[key][event.status] += 1
        if event.status == "approved":
            event_counts[event.event_type] = event_counts.get(event.event_type, 0) + 1
            points += event.points_awarded
    breakdown = [
        EngagementCircleBreakdown(circle_id=cid, circle_name=name,
            approved_events=values["approved"], pending_events=values["pending"],
            rejected_events=values["rejected"])
        for (cid, name), values in sorted(grouped.items(), key=lambda item: item[0][1])
    ]
    return EngagementManagementReport(
        period_start=period_start, period_end=period_end,
        approved_events=totals["approved"], pending_events=totals["pending"],
        rejected_events=totals["rejected"], total_points=points,
        scoring_active=False, event_counts=event_counts, circle_breakdown=breakdown,
        message="Удирдлагын тайлан. Тойргийн ангилал нь гишүүний Hub-с синк хийгдсэн тойргийн мэдээлэлд тулгуурлана. Оноо олгох журам идэвхгүй.",
    )
