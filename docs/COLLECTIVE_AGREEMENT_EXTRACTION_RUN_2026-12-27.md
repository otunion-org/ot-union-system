# Collective agreement extraction run — 2026-12-27

## Result

The committed extractor `scripts/extract_collective_agreement.py` was executed against the supplied source PDF:

- Source: `Hamtiin gereenii tovhimol 2025-2027 (1).pdf`
- PDF pages: 42
- SHA-256: `c922ac2da5268ae874d35fd4d14b5eac15b84b66e27e613d3aad56916bd3c5aa`
- Extracted Mongolian numbered clauses: **85**
- Chapter distribution: I=2, II=7, III=7, IV=16, V=12, VI=7, VII=8, VIII=6, IX=13, X=7
- English translation boundary was found; the extractor stopped before the English section.
- Duplicate clause-number check passed.
- Empty clause-body check passed.

## Review status

A clause-by-clause source review index is now committed at `docs/data/collective-agreement-source-review-index.json`. It contains all 85 extracted clause numbers, the first PDF page, chapter distribution, source SHA-256, and a `needs_visual_verification` status for every entry. It is an index only, not the full clause text, and is **not approved for import**. Every clause remains marked `needs_visual_verification`. The earlier project record of 84 clauses conflicts with this extraction and remains `needs_official_reconciliation`.

The extractor records the first PDF page for each clause. A human reviewer must compare each extracted body with the visible Mongolian PDF text, including headings, subparagraphs, punctuation, and page continuations. In particular, extracted text must not be treated as legally authoritative until that review is complete.

## Next controlled step

1. Visually verify the 85 clause texts against the PDF.
2. Reconcile the 84/85 count with the official signed original and parties' registered copy.
3. Approve the source text and only then import it into the tenant-scoped agreement tables.
4. Record approval actor, timestamp, source checksum, and any corrected transcription.

No production database was changed, no migration was run against production, and no website was deployed by this extraction. The index addition is documentation-only and does not alter the live agreement module.
