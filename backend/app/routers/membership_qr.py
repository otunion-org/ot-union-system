"""Signed, privacy-preserving membership QR verification."""
import base64
import hashlib
import hmac
import json
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Member
from app.security import Principal, require_scope
from app.settings import settings

router = APIRouter(prefix="/membership-qr", tags=["membership-qr"])


def _secret() -> bytes:
    value = settings.membership_qr_secret
    if not value or len(value.encode("utf-8")) < 32:
        raise HTTPException(status_code=503, detail="Membership QR verification is not configured")
    return value.encode("utf-8")


def _encode(tenant_id: uuid.UUID, member_id: uuid.UUID) -> str:
    payload = json.dumps(
        {"v": 1, "t": str(tenant_id), "m": str(member_id)},
        separators=(",", ":"), sort_keys=True,
    ).encode("utf-8")
    body = base64.urlsafe_b64encode(payload).rstrip(b"=")
    signature = hmac.new(_secret(), body, hashlib.sha256).digest()
    return body.decode("ascii") + "." + base64.urlsafe_b64encode(signature).rstrip(b"=").decode("ascii")


def _decode(token: str) -> tuple[uuid.UUID, uuid.UUID]:
    try:
        body_text, signature_text = token.split(".", 1)
        body = body_text.encode("ascii")
        signature = base64.urlsafe_b64decode(signature_text + "=" * (-len(signature_text) % 4))
        expected = hmac.new(_secret(), body, hashlib.sha256).digest()
        if not hmac.compare_digest(signature, expected):
            raise ValueError("signature")
        payload = json.loads(base64.urlsafe_b64decode(body_text + "=" * (-len(body_text) % 4)))
        if payload.get("v") != 1:
            raise ValueError("version")
        return uuid.UUID(payload["t"]), uuid.UUID(payload["m"])
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid membership QR code") from exc


@router.get("/me")
def my_membership_qr(
    principal: Principal = Depends(require_scope("members:read:self")),
    db: Session = Depends(get_db),
) -> dict:
    tenant_id = uuid.UUID(principal.tenant_id)
    from app.models import UserAccount
    account = db.scalar(select(UserAccount).where(
        UserAccount.tenant_id == tenant_id,
        UserAccount.issuer == settings.oidc_issuer,
        UserAccount.subject == principal.subject,
        UserAccount.is_active.is_(True),
    ))
    if account is None or account.member_id is None:
        raise HTTPException(status_code=404, detail="Member account not found")
    member = db.scalar(select(Member).where(Member.tenant_id == tenant_id, Member.id == account.member_id))
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return {"membership_number": member.membership_number, "qr_token": _encode(tenant_id, member.id)}


@router.get("/verify/{token}")
def verify_membership_qr(token: str, db: Session = Depends(get_db)) -> dict:
    tenant_id, member_id = _decode(token)
    member = db.scalar(select(Member).where(Member.tenant_id == tenant_id, Member.id == member_id))
    if member is None:
        return {"valid": False, "status": "not_found"}
    return {
        "valid": member.status == "active",
        "status": member.status,
        "membership_number": member.membership_number,
    }
