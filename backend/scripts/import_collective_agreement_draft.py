#!/usr/bin/env python3
"""Idempotently stage the unapproved 2025–2027 Mongolian CBA draft.

Dry-run by default. Use --apply only against the intended non-production database.
The script never marks source text approved and never assesses implementation.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from sqlalchemy import select

from app.database import SessionLocal
from app.models import (
    AgreementVersion,
    AgreementChapter,
    AgreementClause,
    AuditEvent,
    Tenant,
)

EXPECTED_CHAPTER_COUNTS = {
    1: 2, 2: 7, 3: 7, 4: 16, 5: 12,
    6: 7, 7: 8, 8: 6, 9: 13, 10: 7,
}
CHAPTER_TITLES = {
    1: "I БҮЛЭГ – ГЭРЭЭНИЙ ЗОРИЛГО",
    2: "II БҮЛЭГ – НИЙТЛЭГ ҮНДЭСЛЭЛ",
    3: "III БҮЛЭГ – ХӨДӨЛМӨР ЭРХЛЭЛТ, АЖЛЫН БАЙРНЫ",
    4: "IV БҮЛЭГ – ЦАЛИН ХӨЛС",
    5: "V БҮЛЭГ – АЖИЛТНЫ НИЙГМИЙН ХАМГААЛАЛ",
    6: "VI БҮЛЭГ – АЖИЛ, АМРАЛТЫН ХУВААРИЙН ТАЛААР",
    7: "VII БҮЛЭГ",
    8: "VIII БҮЛЭГ – ХӨДӨЛМӨРИЙН АЮУЛГҮЙ БАЙДАЛ, ЭРҮҮЛ АХУЙН",
    9: "IX БҮЛЭГ – ҮЙЛДВЭРЧНИЙ ЭВЛЭЛИЙН ҮЙЛ АЖИЛЛАГАА",
    10: "X БҮЛЭГ – ХАМТЫН ГЭРЭЭНИЙ ХЭРЭГЖИЛТ",
}


def load_and_validate(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    clauses = data.get("clauses", [])
    numbers = [row.get("number") for row in clauses]
    counts = Counter(int(number.split(".", 1)[0]) for number in numbers)
    if len(clauses) != 85 or len(set(numbers)) != 85:
        raise ValueError("Expected exactly 85 unique numbered clauses.")
    if dict(counts) != EXPECTED_CHAPTER_COUNTS:
        raise ValueError(f"Chapter distribution mismatch: {dict(counts)}")
    if not re.fullmatch(r"[a-fA-F0-9]{64}", data.get("source_sha256", "")):
        raise ValueError("A valid source PDF SHA-256 is required.")
    if any(row.get("status") != "needs_visual_verification" for row in clauses):
        raise ValueError("Draft import must retain needs_visual_verification status.")
    if any(row.get("implementation_status") != "not_assessed" for row in clauses):
        raise ValueError("Draft import must retain not_assessed implementation status.")
    return data


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", default="docs/data/collective-agreement-2025-2027-mn-review.json")
    parser.add_argument("--tenant-slug", required=True)
    parser.add_argument("--created-by", required=True)
    parser.add_argument("--apply", action="store_true", help="Commit the draft to the configured database.")
    args = parser.parse_args()

    data = load_and_validate(Path(args.json))
    print(f"Validated: {len(data['clauses'])} clauses; chapter counts={data['count_audit']['chapter_counts']}")
    print(f"Source SHA-256: {data['source_sha256']}")
    print(f"Mode: {'APPLY' if args.apply else 'DRY RUN'}")

    with SessionLocal() as db:
        tenant = db.scalar(select(Tenant).where(Tenant.slug == args.tenant_slug, Tenant.is_active.is_(True)))
        if tenant is None:
            raise SystemExit(f"Active tenant not found: {args.tenant_slug}")

        existing = db.scalar(select(AgreementVersion).where(
            AgreementVersion.tenant_id == tenant.id,
            AgreementVersion.title == data["agreement_title"],
            AgreementVersion.term_start == date(2025, 1, 1),
        ))
        if existing is not None:
            existing_clauses = list(db.scalars(select(AgreementClause).where(
                AgreementClause.tenant_id == tenant.id,
                AgreementClause.agreement_version_id == existing.id,
            )).all())
            if existing.source_sha256 != data["source_sha256"]:
                raise SystemExit("Existing agreement has a different source checksum; refusing overwrite.")
            print(f"Already staged: version={existing.id}, clauses={len(existing_clauses)}; no changes made.")
            return 0

        print(f"Tenant: {tenant.slug} ({tenant.id})")
        print("Would create 1 draft agreement version, 10 chapters, and 85 unapproved clauses.")
        if not args.apply:
            print("Dry run only. Re-run with --apply to commit to this configured database.")
            return 0

        version = AgreementVersion(
            tenant_id=tenant.id,
            title=data["agreement_title"],
            term_start=date(2025, 1, 1),
            term_end=date(2027, 12, 31),
            signed_at=date(2024, 11, 21),
            source_sha256=data["source_sha256"],
            source_review_status="needs_visual_verification",
            created_by=args.created_by,
        )
        db.add(version)
        db.flush()

        chapter_rows = {}
        for number, title in CHAPTER_TITLES.items():
            chapter = AgreementChapter(
                tenant_id=tenant.id,
                agreement_version_id=version.id,
                chapter_number=number,
                title_mn=title,
            )
            db.add(chapter)
            chapter_rows[number] = chapter
        db.flush()

        for clause_data in data["clauses"]:
            chapter_number = int(clause_data["chapter"])
            page = int(clause_data["source_pdf_page"])
            db.add(AgreementClause(
                tenant_id=tenant.id,
                agreement_version_id=version.id,
                chapter_id=chapter_rows[chapter_number].id,
                clause_number=clause_data["number"],
                text_mn=clause_data["text_mn"],
                source_page_start=page,
                source_page_end=page,
                source_review_status="needs_visual_verification",
            ))

        db.add(AuditEvent(
            tenant_id=tenant.id,
            actor_subject=args.created_by,
            action="agreement.draft_imported",
            target_type="agreement_version",
            target_id=str(version.id),
        ))
        db.commit()
        print(f"Committed draft version={version.id}; 10 chapters; 85 clauses.")
        print("All clauses remain needs_visual_verification; no implementation status was assessed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
