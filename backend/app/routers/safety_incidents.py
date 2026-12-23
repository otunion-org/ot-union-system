import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, SafetyIncident
from app.schemas import SafetyIncidentCreate, SafetyIncidentRead, SafetyIncidentStatusUpdate
from app.security import Principal, require_scope

router = APIRouter(prefix="/safety-incidents", tags=["health and safety"])

_TRANSITIONS = {
    "received": {"triage", "closed"},
    "triage": {"action_pending", "resolved", "closed"},
    "action_pending": {"resolved", "triage"},
    "resolved": {"closed", "action_pending"},
    "closed": set(),
}


def _incident(db: Session, incident_id: uuid.UUID, tenant_id: uuid.UUID) -> SafetyIncident:
    item = db.scalar(select(SafetyIncident).where(
        SafetyIncident.id == incident_id,
        SafetyIncident.tenant_id == tenant_id,
    ))
    if item is None:
        raise HTTPException(status_code=404, detail="Safety incident not found")
    return item


@router.get("", response_model=list[SafetyIncidentRead])
def list_safety_incidents(
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("safety:read")),
    db: Session = Depends(get_db),
) -> list[SafetyIncident]:
    tenant_id = uuid.UUID(principal.tenant_id)
    query = select(SafetyIncident).where(SafetyIncident.tenant_id == tenant_id)
    # Restricted incident narratives are visible only to explicitly authorized reviewers.
    if "safety:read_restricted" not in principal.scopes:
        query = query.where(SafetyIncident.confidentiality == "standard")
    return list(db.scalars(
        query.order_by(SafetyIncident.occurred_at.desc()).limit(limit)
    ).all())


@router.post("", response_model=SafetyIncidentRead, status_code=status.HTTP_201_CREATED)
def create_safety_incident(
    payload: SafetyIncidentCreate,
    principal: Principal = Depends(require_scope("safety:report")),
    db: Session = Depends(get_db),
) -> SafetyIncident:
    tenant_id = uuid.UUID(principal.tenant_id)
    item = SafetyIncident(
        tenant_id=tenant_id,
        occurred_at=payload.occurred_at,
        location=payload.location,
        category=payload.category,
        severity=payload.severity,
        description=payload.description,
        secure_evidence_ref=payload.secure_evidence_ref,
        confidentiality=payload.confidentiality,
        status="received",
        reported_by_subject=principal.subject,
    )
    db.add(item)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=tenant_id,
            actor_subject=principal.subject,
            action="safety.incident_reported",
            target_type="safety_incident",
            target_id=str(item.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Could not create safety incident") from exc
    db.refresh(item)
    return item


@router.patch("/{incident_id}/status", response_model=SafetyIncidentRead)
def update_safety_incident_status(
    incident_id: uuid.UUID,
    payload: SafetyIncidentStatusUpdate,
    principal: Principal = Depends(require_scope("safety:manage")),
    db: Session = Depends(get_db),
) -> SafetyIncident:
    tenant_id = uuid.UUID(principal.tenant_id)
    item = _incident(db, incident_id, tenant_id)
    if payload.status != item.status:
        if payload.status not in _TRANSITIONS.get(item.status, set()):
            raise HTTPException(status_code=409, detail="Invalid safety incident workflow transition")
        item.status = payload.status
        item.reviewed_by_subject = principal.subject
        item.reviewed_at = datetime.now(timezone.utc)
        db.add(AuditEvent(
            tenant_id=tenant_id,
            actor_subject=principal.subject,
            action="safety.incident_status_changed",
            target_type="safety_incident",
            target_id=str(item.id),
        ))
        db.commit()
        db.refresh(item)
    return item
