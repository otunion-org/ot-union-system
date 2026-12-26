#!/usr/bin/env python3
"""Extract the Mongolian numbered clauses from the OT 2025–2027 CBA PDF.

Usage:
  python scripts/extract_collective_agreement.py input.pdf output.json

Requires the pdftotext command (Poppler). The extractor deliberately stops
before the English translation and validates the known chapter distribution.
It does not replace visual/legal review of the extracted text.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

EXPECTED = {1: 2, 2: 7, 3: 7, 4: 16, 5: 12, 6: 7, 7: 8, 8: 6, 9: 13, 10: 7}
ENGLISH_MARKER = "COLLECTIVE AGREEMENT 2025-2027"
CLAUSE_START = re.compile(r"^\s*(\d{1,2}\.\d{1,2})\s+(.*)$")
PAGE_NUMBER = re.compile(r"^\d{1,2}$")


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    source = Path(sys.argv[1]).resolve()
    destination = Path(sys.argv[2]).resolve()
    if not source.is_file():
        raise SystemExit(f"PDF not found: {source}")

    raw = source.read_bytes()
    extracted = subprocess.run(
        ["pdftotext", "-layout", str(source), "-"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    ).stdout

    if ENGLISH_MARKER not in extracted:
        raise SystemExit("English translation boundary not found; refusing mixed-language extraction.")
    mongolian = extracted.split(ENGLISH_MARKER, 1)[0]

    clauses: list[dict[str, object]] = []
    current_number: str | None = None
    current_lines: list[str] = []
    current_page: int | None = None

    def flush() -> None:
        if current_number is None:
            return
        text = re.sub(r"\s+", " ", " ".join(current_lines)).strip()
        if not text:
            raise SystemExit(f"Empty clause body: {current_number}")
        chapter = int(current_number.split(".", 1)[0])
        clauses.append({
            "number": current_number,
            "chapter": chapter,
            "source_pdf_page": current_page,
            "text_mn": text,
            "status": "needs_visual_verification",
            "implementation_status": "not_assessed",
            "evidence": [],
            "notes": [],
        })

    for page_index, page_text in enumerate(mongolian.split("\f"), start=1):
        for line in page_text.splitlines():
            match = CLAUSE_START.match(line)
            if match:
                flush()
                current_number = match.group(1)
                current_lines = [match.group(2).strip()]
                current_page = page_index
            elif current_number is not None:
                value = line.strip()
                if (
                    value
                    and not PAGE_NUMBER.fullmatch(value)
                    and not re.search(r"\\bБҮЛЭГ\\b", value, re.IGNORECASE)
                ):
                    current_lines.append(value)
    flush()

    counts = Counter(int(item["chapter"]) for item in clauses)
    if len(clauses) != sum(EXPECTED.values()) or dict(counts) != EXPECTED:
        raise SystemExit(
            f"Clause count mismatch: total={len(clauses)}, chapters={dict(counts)}; "
            f"expected total={sum(EXPECTED.values())}, chapters={EXPECTED}"
        )

    numbers = [str(item["number"]) for item in clauses]
    if len(numbers) != len(set(numbers)):
        raise SystemExit("Duplicate clause numbers detected.")

    output = {
        "agreement_title": "2025–2027 оны хамтын гэрээ",
        "signed_date": "2024-11-21",
        "term": "2025–2027",
        "source_file": source.name,
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "source_language": "mn",
        "extraction_method": "pdftotext -layout; Mongolian section only",
        "translation_precedence": "10.7: Монгол эхийг баримтална",
        "count_audit": {
            "previous_project_count": 84,
            "extracted_mongolian_numbered_clauses": len(clauses),
            "chapter_counts": {str(k): counts[k] for k in sorted(counts)},
            "status": "needs_official_reconciliation",
        },
        "review_notice": (
            "Автомат текст салгалт. Заалт бүрийн text_mn-ийг эх PDF-ийн харагдах "
            "Монгол бичвэртэй нүдээр тулгаж баталгаажуулсны дараа л албан өгөгдөл болгоно."
        ),
        "clauses": clauses,
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(clauses)} clauses to {destination}")
    print("Chapter counts:", dict(sorted(counts.items())))
    print("SHA-256:", output["source_sha256"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
