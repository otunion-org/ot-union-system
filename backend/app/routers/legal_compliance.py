import hashlib
import json
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.compliance_models import (
    ComplianceFinding, ComplianceRule, ComplianceScan, LegalReviewDecision,
    LegalSource, LegalSourceVersion,
)
from app.compliance_schemas import (
    ComplianceRuleCreate, ComplianceRuleRead, ComplianceScanRead, ComplianceScanRequest,
    LegalReviewCreate, LegalSourceCreate, LegalSourceRead, LegalSourceVersionCreate,
)
from app.database import get_db
from app.models import AuditEvent
from app.security import Principal, require_scope

router = APIRouter(prefix="/legal-compliance", tags=["legal-compliance"])


def _tenant(principal: Principal) -> uuid.UUID:
    return uuid.UUID(principal.tenant_id)


def _audit(db: Session, principal: Principal, action: str, target_type: str, target_id: uuid.UUID) -> None:
    db.add(AuditEvent(tenant_id=_tenant(principal), actor_subject=principal.subject,
                      action=action, target_type=target_type, target_id=str(target_id)))


@router.post("/sources", response_model=LegalSourceRead, status_code=201)
def create_source(payload: LegalSourceCreate,
                  principal: Principal = Depends(require_scope("legal:admin")),
                  db: Session = Depends(get_db)):
    values = payload.model_dump()
    if values.get("source_url") is not None:
        values["source_url"] = str(values["source_url"])
    row = LegalSource(tenant_id=_tenant(principal), **values)
    db.add(row)
    try:
        db.flush()
        db.add(LegalSourceVersion(tenant_id=_tenant(principal), source_id=row.id,
            version_number=1, citation="Анхны бүртгэл", recorded_by=principal.subject,
            effective_from=row.effective_from, effective_to=row.effective_to))
        _audit(db, principal, "legal.source_created", "legal_source", row.id)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Эх сурвалжийн код бүртгэлтэй байна") from exc
    db.refresh(row)
    return row


@router.get("/sources", response_model=list[LegalSourceRead])
def list_sources(principal: Principal = Depends(require_scope("legal:read")),
                 db: Session = Depends(get_db)):
    return list(db.scalars(select(LegalSource).where(
        LegalSource.tenant_id == _tenant(principal)).order_by(LegalSource.title)).all())


@router.post("/sources/{source_id}/versions", status_code=201)
def add_source_version(source_id: uuid.UUID, payload: LegalSourceVersionCreate,
                       principal: Principal = Depends(require_scope("legal:admin")),
                       db: Session = Depends(get_db)):
    source = db.scalar(select(LegalSource).where(
        LegalSource.id == source_id, LegalSource.tenant_id == _tenant(principal)))
    if source is None:
        raise HTTPException(status_code=404, detail="Эх сурвалж олдсонгүй")
    latest = db.scalar(select(LegalSourceVersion.version_number).where(
        LegalSourceVersion.source_id == source.id).order_by(
        LegalSourceVersion.version_number.desc()).limit(1)) or 0
    row = LegalSourceVersion(tenant_id=_tenant(principal), source_id=source.id,
        version_number=latest + 1, recorded_by=principal.subject, **payload.model_dump())
    db.add(row)
    source.effective_from = payload.effective_from
    source.effective_to = payload.effective_to
    source.is_verified = False
    source.verified_at = None
    _audit(db, principal, "legal.source_version_added", "legal_source", source.id)
    db.commit()
    return {"id": str(row.id), "version_number": row.version_number, "verification_required": True}


@router.post("/sources/{source_id}/verify")
def verify_source(source_id: uuid.UUID,
                  principal: Principal = Depends(require_scope("legal:admin")),
                  db: Session = Depends(get_db)):
    source = db.scalar(select(LegalSource).where(
        LegalSource.id == source_id, LegalSource.tenant_id == _tenant(principal)))
    if source is None:
        raise HTTPException(status_code=404, detail="Эх сурвалж олдсонгүй")
    source.is_verified = True
    source.verified_at = datetime.now(timezone.utc)
    _audit(db, principal, "legal.source_verified", "legal_source", source.id)
    db.commit()
    return {"status": "verified", "warning": "Эх сурвалжийг эрх бүхий ажилтан албан эхтэй тулгаж баталгаажуулсан байх ёстой."}


@router.post("/rules", response_model=ComplianceRuleRead, status_code=201)
def create_rule(payload: ComplianceRuleCreate,
                principal: Principal = Depends(require_scope("legal:admin")),
                db: Session = Depends(get_db)):
    if payload.source_id and db.scalar(select(LegalSource.id).where(
        LegalSource.id == payload.source_id, LegalSource.tenant_id == _tenant(principal))) is None:
        raise HTTPException(status_code=422, detail="Эх сурвалж олдсонгүй")
    values = payload.model_dump(exclude={"patterns"})
    row = ComplianceRule(tenant_id=_tenant(principal),
        patterns_json=json.dumps(payload.patterns, ensure_ascii=False), **values)
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Дүрмийн код давхардсан") from exc
    db.refresh(row)
    return row


@router.get("/rules", response_model=list[ComplianceRuleRead])
def list_rules(principal: Principal = Depends(require_scope("legal:read")),
               db: Session = Depends(get_db)):
    return list(db.scalars(select(ComplianceRule).where(
        ComplianceRule.tenant_id == _tenant(principal),
        ComplianceRule.is_active.is_(True)).order_by(ComplianceRule.code)).all())


@router.post("/scan", response_model=ComplianceScanRead, status_code=201)
def scan_text(payload: ComplianceScanRequest,
              principal: Principal = Depends(require_scope("legal:scan")),
              db: Session = Depends(get_db)):
    # This first release uses deterministic local rules only. Text is never sent to an external AI service.
    if payload.document_id:
        from app.document_models import Document, DocumentVersion
        doc = db.scalar(select(Document).where(
            Document.id == payload.document_id, Document.tenant_id == _tenant(principal)))
        if doc is None:
            raise HTTPException(status_code=404, detail="Баримт олдсонгүй")
        from app.routers.documents import _can_read
        if not _can_read(db, doc, principal):
            raise HTTPException(status_code=404, detail="Баримт олдсонгүй")
        if payload.document_version_id and db.scalar(select(DocumentVersion.id).where(
            DocumentVersion.id == payload.document_version_id,
            DocumentVersion.document_id == doc.id,
            DocumentVersion.tenant_id == _tenant(principal))) is None:
            raise HTTPException(status_code=404, detail="Баримтын хувилбар олдсонгүй")

    rules = list(db.scalars(select(ComplianceRule).where(
        ComplianceRule.tenant_id == _tenant(principal),
        ComplianceRule.is_active.is_(True))).all())
    body = payload.text
    findings_data = []
    normalized = body.casefold()
    for rule in rules:
        patterns = json.loads(rule.patterns_json)
        matches = [p for p in patterns if p.casefold() in normalized]
        failed = (rule.check_type == "required_phrase" and not matches) or (
            rule.check_type == "forbidden_phrase" and bool(matches))
        if failed:
            excerpt = None
            if matches:
                pos = normalized.find(matches[0].casefold())
                excerpt = body[max(0, pos - 120):pos + len(matches[0]) + 120][:1000]
            findings_data.append((rule, excerpt))

    status_value = "red" if any(r.severity == "red" for r, _ in findings_data) else (
        "yellow" if findings_data else "green")
    scan = ComplianceScan(tenant_id=_tenant(principal), document_id=payload.document_id,
        document_version_id=payload.document_version_id,
        input_sha256=hashlib.sha256(body.encode("utf-8")).hexdigest(),
        status=status_value, rules_checked=len(rules), scanned_by=principal.subject)
    db.add(scan)
    db.flush()
    findings = []
    for rule, excerpt in findings_data:
        finding = ComplianceFinding(tenant_id=_tenant(principal), scan_id=scan.id,
            rule_id=rule.id, severity=rule.severity, finding_code=rule.code,
            message=rule.description, evidence_excerpt=excerpt, remediation=rule.remediation)
        db.add(finding)
        findings.append(finding)
    _audit(db, principal, "legal.compliance_scanned", "compliance_scan", scan.id)
    db.commit()
    for finding in findings:
        db.refresh(finding)
    return ComplianceScanRead(id=scan.id, status=scan.status, rules_checked=scan.rules_checked,
                              findings=findings)


@router.get("/scans/{scan_id}", response_model=ComplianceScanRead)
def get_scan(scan_id: uuid.UUID,
             principal: Principal = Depends(require_scope("legal:read")),
             db: Session = Depends(get_db)):
    scan = db.scalar(select(ComplianceScan).where(
        ComplianceScan.id == scan_id, ComplianceScan.tenant_id == _tenant(principal)))
    if scan is None:
        raise HTTPException(status_code=404, detail="Шалгалтын тайлан олдсонгүй")
    findings = list(db.scalars(select(ComplianceFinding).where(
        ComplianceFinding.scan_id == scan.id,
        ComplianceFinding.tenant_id == _tenant(principal))).all())
    return ComplianceScanRead(id=scan.id, status=scan.status,
        rules_checked=scan.rules_checked, findings=findings)


@router.post("/scans/{scan_id}/review")
def review_scan(scan_id: uuid.UUID, payload: LegalReviewCreate,
                principal: Principal = Depends(require_scope("legal:review")),
                db: Session = Depends(get_db)):
    scan = db.scalar(select(ComplianceScan).where(
        ComplianceScan.id == scan_id, ComplianceScan.tenant_id == _tenant(principal)))
    if scan is None:
        raise HTTPException(status_code=404, detail="Шалгалтын тайлан олдсонгүй")
    row = LegalReviewDecision(tenant_id=_tenant(principal), scan_id=scan.id,
        reviewer_subject=principal.subject, **payload.model_dump())
    db.add(row)
    _audit(db, principal, "legal.compliance_reviewed", "compliance_scan", scan.id)
    db.commit()
    return {"status": "recorded", "decision": row.decision}
