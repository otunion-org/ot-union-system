# Collective agreement extraction run — 2026-12-27

## Source

- Source: `Hamtiin gereenii tovhimol 2025-2027 (1).pdf`
- PDF pages: 42
- SHA-256: `c922ac2da5268ae874d35fd4d14b5eac15b84b66e27e613d3aad56916bd3c5aa`
- Mongolian signed agreement text: printed page 3 through printed page 17.
- Signed-party pages: printed pages 18–19.
- English-language material follows the Mongolian signed text and is not used as the source of the Mongolian clause bodies.
- Clause text was extracted from the PDF page text while retaining the actual PDF page marker for each clause.

## Current extraction result

Review file: `docs/data/collective-agreement-2025-2027-mn-review.json`

- Mongolian numbered clauses: **85**
- Chapter distribution: I=2, II=7, III=7, IV=16, V=12, VI=7, VII=8, VIII=6, IX=13, X=7.
- First clause: 1.1, PDF page 3.
- Last clause: 10.7, PDF page 17.
- Duplicate clause-number check: passed.
- Empty clause-body check: passed.
- Source page references: corrected to use the PDF's explicit page markers (the earlier draft's page numbers were offset/misaligned and must not be relied on).

## Visual review performed

The rendered source pages 3–17 were inspected as page images for:
- the Mongolian text section boundary;
- chapter headings and clause-number sequence;
- page continuations and the final clause 10.7;
- signed-party pages immediately following the Mongolian text.

This was a structural/page-sequence visual pass only. It is **not** a line-by-line legal transcription approval. Every clause remains `needs_visual_verification`; wording, punctuation, subparagraphs, and cross-page continuations still require clause-by-clause comparison and authorized review.

## Count discrepancy

The earlier project record says 84 clauses. The source extraction yields 85 numbered Mongolian clauses with the distribution above. The discrepancy remains `needs_official_reconciliation`; this run does not declare 85 to be the legally approved count.

## Controlled next steps

1. Compare each of the 85 extracted clause bodies against the visible Mongolian source, including all subparagraphs and continuation lines.
2. Reconcile 84 versus 85 against the signed original and the parties' registered copy.
3. Record review status and any transcription correction without silently changing the source text.
4. Only after authorized approval, import the source text into tenant-scoped agreement tables.
5. Record approver, timestamp, source checksum, and audit event.

No production database was changed, no production migration was run, and no production website/API deployment was performed by this review.
