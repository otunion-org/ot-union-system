# Хамтын гэрээний модулийн backend хэрэгжүүлэлтийн өмнөх архитектурын шалгалт

Огноо: 2026-12-27  
Төлөв: эх кодын шалгалт; production орчинд туршсан гэсэн үг биш.

## Шалгасан эх код

- `backend/app/models.py`: SQLAlchemy 2.0 declarative model-ууд, tenant_id, UUID, composite tenant foreign key, unique constraint болон index ашигладаг.
- `backend/app/schemas.py`: Pydantic v2 schema-ууд; input/output schema-г салгаж, `extra="forbid"` ашигладаг жишээ бий.
- `backend/app/security.py`: OIDC Bearer token-оос tenant_id, roles, scopes авдаг; role-to-scope нь сервер талд тодорхойлогддог.
- `backend/app/routers/documents.py`: tenant-scoped query, scope dependency, audit event, private file storage, malware scan жишээ.
- `backend/app/main.py`: router-уудыг API prefix дор бүртгэдэг.
- `backend/migrations/versions/`: Alembic migration chain байна. Хамгийн сүүлийн шалгасан revision `0011_meeting_minutes`, parent нь `0010_meeting_attendance`.
- `backend/requirements.txt`: Alembic, SQLAlchemy, FastAPI, pytest болон шаардлагатай хамаарлууд бүртгэлтэй.

## Дүгнэлт

Өмнөх төлөвлөгөөнд migration framework-ийг дахин эхнээс нь байгуулах мэт ойлгогдохоор байсан. Энэ шаардлагагүй: одоо байгаа Alembic chain-д дараагийн migration-ийг `0012_collective_agreement` нэрээр нэмэх нь зөв чиглэл.

## Хэрэгжүүлэх дараалал

1. Migration `0012_collective_agreement`:
   - agreement_versions
   - agreement_chapters
   - agreement_clauses
   - clause_obligations
   - clause_reviews
   - clause_evidence_links
2. Model-уудыг одоогийн SQLAlchemy pattern-тай ижил UUID, tenant_id, created_at, composite tenant foreign key, unique constraints/index-тэй нэмэх.
3. Эхний migration-д 85 заалтын эх бичвэрийг шууд production seed болгохгүй. PDF-ийн бүх заалт харагдах эхтэй тулгагдаж, эрх бүхий этгээд баталгаажсаны дараа тусдаа import/seed хийх.
4. `agreement:read`, `agreement:write`, `agreement:review`, `agreement:evidence:read`, `agreement:evidence:write` scope-уудыг сервер талын role mapping-д нэмэх. Эдгээрийг хэн авахыг ҮЭХ-ны эрхийн матрицаар баталгаажуулна; secretary-д review эрх автоматаар олгохгүй.
5. Router-уудыг `require_scope` ашиглан хамгаалж, tenant_id-г зөвхөн Principal-аас авна.
6. Үнэлгээний түүхийг append-only байдлаар хадгалж, өөрчлөлт бүрт AuditEvent нэмнэ.
7. Нотлох баримтын файл нь одоо байгаа DocumentRecord/DocumentVersion болон private storage pipeline-тай холбогдоно; public URL эсвэл localStorage-д хадгалахгүй.
8. Tenant isolation, эрхийн шалгалт, status transition, audit, revision history, migration upgrade/downgrade тест нэмнэ.

## Хэрэгжүүлэлтийн хориглох нөхцөл

- Хамтын гэрээний эх текстийг бүрэн тулгаж баталгаажуулахаас өмнө `approved` төлөвт оруулахгүй.
- 84/85 зөрүүг албан эх сурвалжаар шийдээгүй байхад clause count-ийг албан ёсны гэж нийтлэхгүй.
- OIDC/BFF холболтын зөрүү шийдэгдээгүй байхад UI-г ажиллаж буй production API-тай холбогдсон гэж зарлахгүй.
- Энэ өөрчлөлт нь нэг үндсэн OT UNION вебийн доторх модуль байна; шинэ сайт, нүүр хуудас үүсгэхгүй.

## Production статус

Энэ баримт нь repository code review дээр үндэслэсэн. Live database, OIDC provider, object storage, malware scanner, Render deployment болон production endpoint-ийг шалгаагүй.
