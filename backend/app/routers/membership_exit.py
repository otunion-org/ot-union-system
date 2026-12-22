import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditEvent, MembershipExitRequest, Member, UserAccount
from app.schemas import MembershipExitRequestCreate, MembershipExitRequestRead, MembershipExitRequestReview
from app.security import Principal, require_scope
from app.settings import settings

router = APIRouter(prefix="/membership-exit-requests", tags=["membership lifecycle"])


def _my_member(db: Session, principal: Principal) -> Member:
    account = db.scalar(select(UserAccount).where(
        UserAccount.tenant_id == uuid.UUID(principal.tenant_id),
        UserAccount.issuer == settings.oidc_issuer,
        UserAccount.subject == principal.subject,
        UserAccount.is_active.is_(True),
    ))
    if account is None or account.member_id is None:
        raise HTTPException(status_code=404, detail="Hub-linked member account not found")
    member = db.scalar(select(Member).where(
        Member.id == account.member_id,
        Member.tenant_id == account.tenant_id,
    ))
    if member is None:
        raise HTTPException(status_code=404, detail="Hub membership record not found")
    return member


@router.post("", response_model=MembershipExitRequestRead, status_code=status.HTTP_201_CREATED)
def create_exit_request(
    payload: MembershipExitRequestCreate,
    principal: Principal = Depends(require_scope("membership:exit:request")),
    db: Session = Depends(get_db),
):
    member = _my_member(db, principal)
    existing = db.scalar(select(MembershipExitRequest.id).where(
        MembershipExitRequest.tenant_id == member.tenant_id,
        MembershipExitRequest.member_id == member.id,
        MembershipExitRequest.status == "pending",
    ))
    if existing:
        raise HTTPException(status_code=409, detail="A pending exit request already exists")
    request = MembershipExitRequest(
        tenant_id=member.tenant_id, member_id=member.id, reason=payload.reason.strip(),
        requested_by_subject=principal.subject, status="pending",
    )
    db.add(request)
    try:
        db.flush()
        db.add(AuditEvent(
            tenant_id=member.tenant_id, actor_subject=principal.subject,
            action="membership.exit_requested", target_type="membership_exit_request",
            target_id=str(request.id),
        ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="A pending exit request already exists") from exc
    db.refresh(request)
    return request


@router.post("/{request_id}/withdraw", response_model=MembershipExitRequestRead)
def withdraw_exit_request(
    request_id: uuid.UUID,
    principal: Principal = Depends(require_scope("membership:exit:request")),
    db: Session = Depends(get_db),
):
    member = _my_member(db, principal)
    request = db.scalar(select(MembershipExitRequest).where(
        MembershipExitRequest.id == request_id,
        MembershipExitRequest.tenant_id == member.tenant_id,
        MembershipExitRequest.member_id == member.id,
    ))
    if request is None:
        raise HTTPException(status_code=404, detail="Exit request not found")
    if request.status != "pending":
        raise HTTPException(status_code=409, detail="Only a pending request can be withdrawn")
    request.status = "withdrawn"
    db.add(AuditEvent(
        tenant_id=member.tenant_id, actor_subject=principal.subject,
        action="membership.exit_withdrawn", target_type="membership_exit_request",
        target_id=str(request.id),
    ))
    db.commit()
    db.refresh(request)
    return request


@router.get("/me", response_model=list[MembershipExitRequestRead])
def my_exit_requests(
    principal: Principal = Depends(require_scope("membership:exit:request")),
    db: Session = Depends(get_db),
):
    member = _my_member(db, principal)
    return list(db.scalars(select(MembershipExitRequest).where(
        MembershipExitRequest.tenant_id == member.tenant_id,
        MembershipExitRequest.member_id == member.id,
    ).order_by(MembershipExitRequest.created_at.desc()).limit(50)).all())


@router.get("/pending", response_model=list[MembershipExitRequestRead])
def pending_exit_requests(
    limit: int = Query(default=100, ge=1, le=200),
    principal: Principal = Depends(require_scope("membership:exit:review")),
    db: Session = Depends(get_db),
):
    return list(db.scalars(select(MembershipExitRequest).where(
        MembershipExitRequest.tenant_id == uuid.UUID(principal.tenant_id),
        MembershipExitRequest.status == "pending",
    ).order_by(MembershipExitRequest.created_at.asc()).limit(limit)).all())


@router.post("/{request_id}/review", response_model=MembershipExitRequestRead)
def review_exit_request(
    request_id: uuid.UUID,
    payload: MembershipExitRequestReview,
    principal: Principal = Depends(require_scope("membership:exit:review")),
    db: Session = Depends(get_db),
):
    request = db.scalar(select(MembershipExitRequest).where(
        MembershipExitRequest.id == request_id,
        MembershipExitRequest.tenant_id == uuid.UUID(principal.tenant_id),
    ))
    if request is None:
        raise HTTPException(status_code=404, detail="Exit request not found")
    if request.status != "pending":
        raise HTTPException(status_code=409, detail="Exit request has already been reviewed")
    if request.requested_by_subject == principal.subject:
        raise HTTPException(status_code=403, detail="The requester cannot review their own request")
    request.status = "approved_pending_hub_sync" if payload.decision == "approve" else "rejected"
    request.reviewed_by_subject = principal.subject
    request.reviewed_at = datetime.now(timezone.utc)
    request.review_note = payload.note.strip()
    db.add(AuditEvent(
        tenant_id=request.tenant_id, actor_subject=principal.subject,
        action="membership.exit_" + payload.decision,
        target_type="membership_exit_request", target_id=str(request.id),
    ))
    db.commit()
    db.refresh(request)
    return request
