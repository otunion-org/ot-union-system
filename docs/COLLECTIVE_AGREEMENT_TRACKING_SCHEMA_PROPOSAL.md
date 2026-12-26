# Хамтын гэрээний хэрэгжилтийн хяналтын өгөгдлийн загварын санал

Огноо: 2026-12-27  
Төлөв: хэрэгжүүлэхээс өмнөх загварын санал; database migration биш.

## Зорилго

OT UNION-ийн нэг удирдлагын орчинд 2025–2027 оны хамтын гэрээний заалт бүрийн хэрэгжилтийг хариуцлага, хугацаа, нотлох баримт, ҮЭХ-ны үнэлгээтэй нь хянах. Гишүүнчлэлийн бүртгэлийг давхардуулахгүй; OT Union Hub-аас тусдаа гишүүний бүртгэл шинээр үүсгэхгүй.

## Санал болгож буй entity-үүд

### 1. agreement_versions
- id (UUID, primary key)
- tenant_id (UUID, required)
- title, term_start, term_end, signed_at
- source_document_id (protected document registry reference)
- source_sha256
- language_precedence (default: mn)
- source_review_status (draft, visually_reviewed, officially_confirmed)
- created_at, created_by

### 2. agreement_chapters
- id, tenant_id, agreement_version_id
- chapter_number (1–10)
- title_mn
- unique (tenant_id, agreement_version_id, chapter_number)

### 3. agreement_clauses
- id, tenant_id, agreement_version_id, chapter_id
- clause_number (e.g. 10.5)
- text_mn (source text; immutable after approval)
- source_page_start, source_page_end
- source_review_status (needs_visual_verification, visually_reviewed, approved)
- approved_at, approved_by
- unique (tenant_id, agreement_version_id, clause_number)

### 4. clause_obligations
- id, tenant_id, clause_id
- responsible_party (employer, union, joint, employee, other)
- responsible_unit (optional; avoid assigning an individual unless necessary)
- obligation_summary (clearly marked as an operational summary, not contract wording)
- deadline_type (fixed_date, recurring, event_triggered, none)
- deadline_rule / due_at
- created_at, created_by

### 5. clause_reviews
- id, tenant_id, clause_id
- implementation_status (not_assessed, in_progress, implemented, partially_implemented, not_implemented, disputed, evidence_missing)
- review_period_start, review_period_end
- union_assessment, employer_response
- reviewed_at, reviewed_by
- supersedes_review_id (for review history; do not overwrite past assessments)

### 6. clause_evidence_links
- id, tenant_id, clause_review_id
- protected_document_id (reference only; file remains in protected document storage)
- evidence_type, evidence_date, description
- added_at, added_by
- access_classification

## Заавал мөрдөх хамгаалалт

1. Бүх хүсэлт tenant_id-гаар тусгаарлагдана; tenant_id-г хэрэглэгчийн request body-оос шууд итгэж авахгүй, баталгаажсан Principal-аас тогтооно.
2. Бүх read/write endpoint тусгай scope шаардана: agreement:read, agreement:write, agreement:review, agreement:evidence:read, agreement:evidence:write.
3. ҮЭХ-ны дарга болон эрх бүхий хуульч/хяналтын ажилтан л үнэлгээ батлах эрхтэй байх; бичиг хэргийн ажилтанд нотлох баримтын эмзэг агуулгыг автоматаар нээхгүй.
4. Нотлох баримтын файл нь private storage-д хадгалагдана. Public URL, static hosting, browser localStorage-д эмзэг баримт хадгалахгүй.
5. Файлын download бүр эрх шалгаж, хугацаатай signed URL эсвэл API stream ашиглана. Upload-д malware scan шаардлагатай.
6. Өөрчлөлт бүр audit log-д actor, action, entity, timestamp, request correlation ID-тай бүртгэгдэнэ. Аудитын бичлэгийг хэрэглэгч өөрөө засах/устгах боломжгүй.
7. Шалгалтын шинэ үр дүн өмнөхийг overwrite хийхгүй; шинэ review record үүсгэнэ.
8. Хадгалалтын хугацаа, устгал, экспортын бодлогыг ҮЭХ-ны баталсан журам болон Монгол Улсын холбогдох хуульд нийцүүлэн тусад нь батална.

## Төлөвийн утга

- not_assessed — үнэлгээ хийгдээгүй
- in_progress — хэрэгжилтийн ажил үргэлжилж байгаа
- implemented — нотолгоогоор хэрэгжсэн гэж үнэлсэн
- partially_implemented — хэсэгчлэн хэрэгжсэн
- not_implemented — хэрэгжээгүй гэж үнэлсэн
- disputed — талуудын үнэлгээ зөрүүтэй
- evidence_missing — дүгнэлт хийх нотолгоо дутуу

Эдгээр нь гэрээний албан ёсны нэр томьёо биш, системийн ажлын төлөв юм.

## Одоогоор хэрэгжүүлэхгүй зүйл

- 84/85 заалтын зөрүүг баталгаажуулах хүртэл албан ёсны clause_count-ийг хатуу тогтоохгүй.
- PDF-ийн автомат гаргалгааг визуал тулгалт, эрх бүхий баталгаажуулалтгүйгээр approved болгохгүй.
- Компанийн зөрчил, ажилтны хувийн хэрэг, эрүүл мэндийн баримтыг автоматаар үүсгэхгүй.
- Database migration/API/UI-г нэвтрэлт ба нотлох баримтын хамгаалалтын архитектур батлагдахаас өмнө production-д гаргахгүй.

## Хэрэгжүүлэх дараалал

1. Эх PDF-ийн 85 бичвэрийг page reference-тай салгаж, OCR/text extraction-ийг харагдах эхтэй тулгах.
2. 84/85 тооны зөрүүг гэрээний эх хувь/талуудын албан баталгаагаар шийдэх.
3. Existing SQLAlchemy model, migration, tenant scope, audit pattern-ийг шалгах.
4. Энэ загварыг existing patterns-тэй тулгаж, migration болон endpoint contract гаргах.
5. Role/scope болон private evidence access тестүүдийг нэмэх.
6. Staging дээр эрхийн матриц, tenant isolation, upload/download, audit, retention-ийг турших.
