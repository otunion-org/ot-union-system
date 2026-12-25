# OT UNION — Migration-only хүснэгтийн эзэмшил ба ORM inventory

Огноо: 2026-12-25  
Repository: `otunion-org/ot-union-system`  
Branch audited: `recovery/unified-platform-baseline-2026-12-25`

## 1. Зорилго ба хязгаар

Recovery branch-ийн 26 Alembic migration болон ORM файлуудыг статик байдлаар тулгав. `backend/app/models.py` ба `backend/app/authorization_models.py` хоёрыг тус тус шалгасан. GitHub code search нь default branch индексэлдэг тул branch-specific хайлтын үр дүнг зөвхөн нэмэлт нотолгоо гэж үзэв. PostgreSQL runtime schema inspection хийгдээгүй.

## 2. ORM хүснэгтийн бүрэн бүртгэл

Recovery `backend/app/models.py` — 23 хүснэгт:
`tenants`, `circles`, `members`, `user_accounts`, `role_assignments`, `audit_events`, `dispute_cases`, `dispute_hearings`, `governance_meetings`, `governance_decisions`, `governance_attendance`, `dispute_deadline_events`, `documents`, `document_versions`, `document_permissions`, `governance_tasks`, `signature_requests`, `signature_participants`, `signature_evidence`, `circle_user_assignments`, `membership_exit_requests`, `engagement_events`, `safety_incidents`.

Recovery `backend/app/authorization_models.py` — 2 хүснэгт:
- `permissions` → `Permission`
- `role_permissions` → `RolePermission`

Иймээс authorization хүснэгтүүдийг өмнөх model.py-only inventory-д байхгүй гэж үзэж болохгүй. Тэд тусдаа ORM module-д тодорхойлогдсон байна.

## 3. Migration-only гэж харагдсан хүснэгтүүд

Дараах 6 хүснэгт recovery migration-д үүссэн боловч шалгасан ORM module-уудын аль алинд нь `__tablename__`-тай model class илрээгүй:

| Хүснэгт | Үүсгэсэн migration | Зориулалт | Санал болгож буй эзэмшил |
|---|---|---|---|
| mailbox_connections | 0022_mailbox_registry | Холбогдсон байгууллагын mailbox, provider, authorization, secret reference | Mailbox ORM module |
| mailbox_sync_states | 0022_mailbox_registry | Sync cursor/state | Mailbox ORM module |
| imported_mail_messages | 0022_mailbox_registry | Импортолсон имэйлийн provenance/metadata | Mailbox ORM module |
| mailbox_oauth_states | 0023_mailbox_oauth_state | Нэг удаагийн OAuth state, nonce/PKCE secret reference | Mailbox ORM module |
| document_categories | 0025_document_taxonomy_sequences | Tenant бүрийн баримтын ангиллын сан | Document domain ORM |
| document_number_sequences | 0025_document_taxonomy_sequences | Tenant/year/direction/category дугаарын bucket | Document domain ORM |

### Чухал залруулга: DocumentNumberSequence

Main branch-ийн `backend/app/models.py`-д `DocumentNumberSequence` class БАЙНА. Тэр нь main-ийн schema-тай таарч, дараах баганатай:
- tenant_id
- document_year
- series_code
- last_value

Харин recovery branch-ийн `backend/app/models.py`-д ийм class алга; recovery migration 0025 нь өөр бүтэцтэй `document_number_sequences` хүснэгт үүсгэнэ:
- tenant_id
- year
- direction
- category_code
- next_value

Тиймээс энэ нь “репод хаана ч ORM байхгүй” гэдэг асуудал биш. Энэ нь recovery ORM–recovery migration parity gap бөгөөд main/recovery schema collision юм.

### Permission хүснэгтийн залруулга

`permissions`, `role_permissions` нь `backend/app/authorization_models.py`-д тусдаа ORM class-тай. Migration env-д энэ module импортлогддог байх шаардлагатай; өмнөх migration env duplicate import fix нь нэг импорт үлдээсэн.

## 4. Table lifecycle ба эзэмшлийн шийдвэр

### 4.1 Mailbox хүснэгтүүд — ORM хэрэгтэй

Эдгээр хүснэгтүүдийг API/service-ээр унших, OAuth холбох, sync cursor шинэчлэх, импортолсон мессежийг ангилахад ашиглах бизнес өгөгдөл. Тэдгээрийг зөвхөн migration-managed гэж үлдээх нь зөвхөн raw SQL-ээр зориуд удирддаг архитектур батлагдсан тохиолдолд тохирно.

Санал:
- `backend/app/mailbox_models.py` гэсэн тусдаа module үүсгэх.
- Дөрвөн class-ийг migration DDL-тай яг тааруулах.
- ORM import registration-ийг `app/__init__` эсвэл Alembic env-ийн одоогийн pattern-тай нийцүүлэх.
- OAuth token, PKCE verifier зэрэг нууц утгыг хүснэгтэд plaintext хадгалахгүй; зөвхөн secret manager reference хадгалах.
- OAuth state single-use, expiry, tenant, actor binding-ийг service layer болон DB constraint-ээр давхар хамгаалах.
- Imported mail body/attachment-ийг шууд public document storage-д гаргахгүй; quarantine, malware scan, classification workflow ашиглах.

### 4.2 DocumentCategory — ORM хэрэгтэй

Ангиллын санг админ UI болон document service ашиглах тул ORM model хэрэгтэй. `approved_at`, `approved_by_subject`, `is_active`, `default_confidentiality`, `vocabulary_version` нь засаглалын хяналттай өөрчлөгдөх ёстой. Migration seed нь 11 ангиллыг санал болгож байгаа тул энэ vocabulary-г эрх бүхий байгууллагын баталсан өөрчлөлтийн процессоор удирдах ёстой; автоматаар батлагдсан хууль/дүрэм гэж үзэхгүй.

### 4.3 DocumentNumberSequence — нэг canonical model зайлшгүй

Main ба recovery schema хоёр өөр. Хоёр загварыг нэг DB-д ижил хүснэгтийн нэрээр байлгаж болохгүй.

Зөвлөмжит canonical key:
`tenant_id + year + direction + category_code`

Үндсэн counter:
`next_value` эсвэл `last_value`-ийн аль нэгийг сонгоно. Нэг семантик хэрэглэнэ; counter update нь атомик transaction/UPDATE RETURNING эсвэл DB locking-оор хамгаалагдана. Өмнө олгосон албан бичгийн дугаарыг өөрчлөхгүй. Main-ийн одоо ашиглаж буй `document_year/series_code/last_value` API-г adapter-аар шинэ загварт шилжүүлж, дугаар давхардлын data test хийнэ.

## 5. Бүртгэлд засварлах ёстой дүгнэлтүүд

1. `authorization_models.py`-г ORM inventory-д тусдаа эх сурвалж гэж тооцох.
2. `permissions`, `role_permissions`-г migration-only гэж тэмдэглэхгүй.
3. `document_number_sequences`-г recovery branch дээр ORM gap гэж тэмдэглэх; main branch дээр ORM class байгаа гэдгийг тусад нь тэмдэглэх.
4. `document_categories` ба mailbox дөрвөн хүснэгтийг recovery branch-ийн migration-only хүснэгт гэж бүртгэх.
5. ORM metadata бүртгэлд бүх model module импортлогдсон эсэхийг Alembic env import test-ээр шалгах.

## 6. Дараагийн ажил

- [x] Recovery models.py table inventory
- [x] authorization_models.py inventory
- [x] Migration-created tables-ийг ORM module-тай тулгах
- [x] DocumentNumberSequence-ийн main/recovery зөрүүг ялгах
- [x] Mailbox болон category migration-only хүснэгтүүдийг тодорхойлох
- [ ] Mailbox ORM class-уудыг DDL-тай багана/constraint түвшинд загварчлах
- [ ] DocumentCategory ORM class боловсруулах
- [ ] DocumentNumberSequence canonical schema болон compatibility plan боловсруулах
- [ ] Alembic target_metadata import coverage тест
- [ ] PostgreSQL upgrade/downgrade runtime test

Энэ тайлангийн хүрээнд application code, migration chain, production DB, Render, DNS-д өөрчлөлт хийгээгүй.
