# OT UNION — Main / Recovery DDL зөрүүний аудит

Огноо: 2026-12-25  
Repository: `otunion-org/ot-union-system`  
Recovery branch: `recovery/unified-platform-baseline-2026-12-25`

## Хамрах хүрээ ба баталгааны түвшин

GitHub-аас `main` branch-ийн migration `0003_document_register`–`0011_meeting_minutes` болон recovery branch-ийн `0002_dispute_commission`–`0025_document_taxonomy_sequences` migration-уудын эх кодыг уншиж, хүснэгт, багана, FK, unique/check constraint, индекс, default болон downgrade үйлдлийг статик байдлаар тулгав.

Энэ тайлан нь эх кодын DDL inventory. PostgreSQL дээр migration ажиллуулаагүй; Alembic autogenerate, Inspector, upgrade/downgrade, өгөгдөлтэй DB migration туршилт хийгдээгүй.

## 1. Main lineage — шинээр үүсэх объект

| Migration | Үүсгэх хүснэгт | Гол өөрчлөлт |
|---|---|---|
| 0003_document_register | document_records, document_versions | Баримтын үндсэн бүртгэл ба хувилбар |
| 0004_document_assignments | document_assignments | Хариуцагч, хугацаа, төлөв |
| 0005_document_metadata | document_records | category_code, counterparty, document_date, received_at, sent_at, responsible_unit, due_date, summary; category/status index |
| 0006_document_number_sequences | document_number_sequences | tenant/year/series_code дугаарлалтын bucket |
| 0007_meetings_and_decisions | meetings, meeting_decisions | Хурал ба шийдвэр |
| 0008_tasks | tasks | meeting_decisions-той холбогдох даалгавар |
| 0009_task_completion_reports | task_completion_reports | Даалгаврын гүйцэтгэлийн тайлан |
| 0010_meeting_attendance | meeting_attendance | Хурлын ирц |
| 0011_meeting_minutes | meeting_minutes | Хурлын хувилбарт тэмдэглэл |

Main-ийн `document_records` баганууд: id, tenant_id, document_number, title, direction, document_type, classification, status, created_by, created_at, updated_at; дараагийн migration-аар ангилал, харилцагч, огноо, хариуцсан нэгж, хугацаа, summary өргөтгөнө.

Main-ийн `document_versions`: id, tenant_id, document_id, version_number, change_note, file_object_key, checksum_sha256, created_by, created_at. FK нь `document_records(tenant_id,id)` руу composite.

Main-ийн `document_number_sequences`: id, tenant_id, document_year, series_code, last_value. Unique scope: tenant_id + document_year + series_code.

## 2. Recovery lineage — шинээр үүсэх объект

| Migration | Үүсгэх хүснэгт | Гол өөрчлөлт |
|---|---|---|
| 0002_dispute_commission | dispute_cases, dispute_hearings | Маргаан, сонсгол |
| 0003_governance_meetings | governance_meetings, governance_decisions, governance_attendance | Удирдлагын хурал, шийдвэр, ирц |
| 0004_dispute_deadline_events | dispute_deadline_events | Хуулийн хугацааны event |
| 0003_documents | documents | Tenant-scoped баримтын бүртгэл |
| 0005_governance_tasks | governance_tasks | Шийдвэрээс үүсэх үүрэг |
| 0006_document_reply_link | documents өргөтгөнө | reply_to_document_id, tenant composite FK |
| 0007_document_versions | document_versions | Баримтын файлын хувилбар/хэш/хэмжээ |
| 0008_document_metadata_acl | documents өргөтгөнө; document_permissions | Ангилал, төрөл, ACL |
| 0009–0010 | role_assignments өргөтгөнө | Эрхийн хугацаа, цуцлалт, partial unique index |
| 0011–0015 | signature_requests, signature_participants, signature_evidence | Цахим гарын үсгийн хүсэлт ба нотолгоо |
| 0016_circle_user_assignments | circle_user_assignments | Хэрэглэгч–тойргийн хугацаат эрх |
| 0017_member_engagement_events | engagement_events | Гишүүний оролцооны audit ledger |
| 0018_membership_exit_requests | membership_exit_requests | Гишүүнчлэлээс гарах хүсэлт |
| 0019_safety_incidents | safety_incidents | ХАБЭА/ослын бүртгэл |
| 0020_database_role_permissions | permissions, role_permissions | Role-permission холбоос |
| 0021_permission_catalogue | permissions seed | Эрхийн нэршлийн сан |
| 0022_mailbox_registry | mailbox_connections, mailbox_sync_states, imported_mail_messages | Gmail mailbox болон импорт |
| 0023_mailbox_oauth_state | mailbox_oauth_states | Нэг удаагийн OAuth state |
| 0024_mailbox_permission_vocabulary | permissions seed | Mailbox permission нэршил |
| 0025_document_taxonomy_sequences | document_categories, document_number_sequences | Баримтын ангилал ба дугаарлалтын bucket |

Recovery-ийн `documents` хүснэгт: id, tenant_id, document_id (string), direction, subject, organization, owner_subject, due_at, status, notes, created_by, created_at, updated_at; дараа нь reply_to_document_id, document_type, classification нэмэгдэнэ.

Recovery-ийн `document_versions`: id, tenant_id, document_id, version_number, storage_key, original_filename, content_type, byte_size, sha256, uploaded_by_subject, created_at. FK нь `documents(tenant_id,id)` руу composite; version_number, byte_size, sha256 дээр CHECK; storage_key unique.

Recovery-ийн `document_number_sequences`: id, tenant_id, year, direction, category_code, next_value, updated_at. Unique scope: tenant_id + year + direction + category_code.

## 3. Нэгтгэхэд шууд хориглох DDL collision

### 3.1 `document_versions` хүснэгтийн нэр давхцаж, schema нь үл нийцнэ

Хоёр lineage хоёулаа `document_versions` үүсгэнэ. Гэвч багана, FK target, unique constraint өөр.

- Main: `document_records` руу заана; `file_object_key`, `checksum_sha256`, `change_note` ашиглана.
- Recovery: `documents` руу заана; `storage_key`, `original_filename`, `content_type`, `byte_size`, `sha256` ашиглана.
- Аль аль нь `uq_document_version_number` нэртэй unique constraint үүсгэж байна.

Иймд хоёр branch-ийн migration-ийг нэг DB дээр дарааллаар ажиллуулахад хоёр дахь `CREATE TABLE document_versions` шууд мөргөлдөнө. Нэгийг нь зүгээр rename хийхээс өмнө canonical document model, file storage lifecycle, API contracts-ийг шийдэх шаардлагатай.

### 3.2 `document_number_sequences` хүснэгтийн нэр давхцаж, зориулалт/багана өөр

- Main: document_year, series_code, last_value.
- Recovery: year, direction, category_code, next_value.

Хоёр хүснэгт ижил нэртэй тул давхар create хийх боломжгүй. Функциональ хувьд recovery хувилбар нь direction/category bucket агуулж илүү нарийвчилсан; гэхдээ main-ийн одоо ашиглаж буй API/service нь өөр баганын нэр, counter semantics хүлээж байж болно. Шууд солихгүй; service compatibility болон дугаар давхардлын дүрэм шалгана.

### 3.3 Document бүртгэлийн хоёр тусдаа үндсэн хүснэгт

- Main: `document_records` (document_number, title, direction, classification, status).
- Recovery: `documents` (document_id, subject, organization, due_at, notes).

Хүснэгтийн нэр зөрөхгүй ч ижил бизнес объектын давхар эх сурвалж болох эрсдэлтэй. Нэг баримтыг хоёр хүснэгтэд зэрэг бүртгэвэл ID, дугаар, төлөв, хариуцагч, хувилбар, зөвшөөрлийн эх сурвалж сална. Canonical Document aggregate сонгож, хуучин API-г adapter/view эсвэл data migration-аар шилжүүлэх шаардлагатай.

## 4. Бизнесийн утгын давхардал — canonicalization шаардлагатай

| Main хүснэгт | Recovery хүснэгт | Шийдвэрлэх асуудал |
|---|---|---|
| meetings | governance_meetings | Хурал нэг объект уу, эсвэл ердийн ажлын хурал ба эрх бүхий удирдлагын хурал тусдаа төрөл үү? |
| meeting_decisions | governance_decisions | Шийдвэрийн дугаар, эрх зүйн үндэслэл, хамрах хүрээ, төлөвийн загвар нэг болох эсэх |
| tasks | governance_tasks | Энгийн даалгавар ба шийдвэрийн үүрэг тусдаа уу; эсвэл нэг Task + source relation уу? |
| document_records | documents | Баримтын бүртгэлийн нэг canonical aggregate ба дугаарлалт |
| document_versions | document_versions | Нэг version entity, storage metadata, checksum, quarantine lifecycle |

Хүснэгтүүдийн нэр өөр гэдэг нь автоматаар зөрчил биш; гэхдээ хоёр модуль зэрэг хөгжвөл нэг бизнес өгөгдөл хоёр өөр загвараар хадгалагдах эрсдэлтэй.

## 5. Tenant isolation ба FK-ийн анхааруулга

Recovery-ийн олон хүснэгт tenant composite FK ашиглаж сайн хамгаалалт тавьсан. Гэхдээ dispute-ийн холбоосуудыг тусгайлан дахин шалгах шаардлагатай:

- `dispute_hearings.case_id` нь `dispute_cases.id` руу дангаар FK тавьсан; tenant_id-тай composite FK биш.
- `dispute_deadline_events.case_id` мөн `dispute_cases.id` руу дангаар FK тавьсан.

Хэрэв tenant-уудын хооронд ID таарах, эсвэл application layer буруу tenant-ийн case ID дамжуулах тохиолдолд өгөгдөл тусгаарлалтын invariant DB түвшинд бүрэн баталгаажаагүй байна. `dispute_cases` дээр (tenant_id,id) unique constraint нэмж, child FK-үүдийг (tenant_id,case_id) composite болгох хувилбарыг тестээр баталгаажуулах шаардлагатай. Энэ нь одоогийн кодыг runtime exploit гэж зарлаж буй хэрэг биш; schema-level hardening finding юм.

Мөн `document_records`, `documents`, meeting/task загваруудын tenant-scoped relationship болон unique constraints-ийг canonical загварт нэг стандарт болгоно.

## 6. CHECK, partial index, default, seed-ийн онцлог

- Recovery signature хүсэлт/оролцогч/нотолгоо дээр status, hash length, workflow mode, positive sequence CHECK constraint ашигладаг.
- Recovery document ACL нь classification, document_type, permission vocabulary-г CHECK-ээр хязгаарладаг.
- Recovery role assignment нь `revoked_at IS NULL` нөхцөлтэй partial unique index ашиглан нэг идэвхтэй role grant-ийг хязгаарладаг.
- Recovery membership exit хүсэлт нь pending төлөвт нэг хүсэлт байх partial unique index-тэй.
- Recovery mailbox registry/OAuth нь provider/status/sync mode/state hash constraint болон unique index-тэй.
- Recovery permission catalogue нь permission seed өгөгдөл оруулдаг. Mailbox permission seed мөн `permissions` хүснэгтэд нэмнэ.
- Recovery document taxonomy нь tenant бүрт 11 category seed хийдэг; default confidentiality, vocabulary version, approval талбаруудтай.
- Main нь document category default `COR`, meeting/task status default болон sequence last_value default ашигладаг.

Эдгээр seed migration-уудын downgrade нь code утгаар DELETE хийдэг тул production-д seed-ийг хэрэглэгч өөрчилсөн бол downgrade хийхэд өөрчлөгдсөн мөрүүд устах эрсдэлтэй. Downgrade test-ээс гадна seed ownership/immutable policy шаардлагатай.

## 7. ORM-той тулгах шаардлага

Одоогийн model inventory (өмнөх static inspection):
- Main models.py: 16 class; document_records/meeting/task загварууд орсон.
- Recovery models.py: 23 class; dispute/governance/documents/signature/permissions/mailbox/safety загварууд орсон.

Энэ тоолол нь ORM column/constraint parity-г батлахгүй. Дараагийн ажилд model бүрийн `__tablename__`, column type/nullability/default, ForeignKey/relationship, UniqueConstraint/Index, CheckConstraint-ийг migration inventory-тэй тулгана. Нэн тэргүүнд Document/DocumentVersion/Sequence, Meeting/Decision/Task болон permission tables.

## 8. Canonical reconciliation санал

1. Хоёр migration lineage-г одоогоор салангид хэвээр хадгал; merge revision бүү үүсгэ.
2. Нэг canonical Document aggregate сонго. Зөвлөмжит candidate нь recovery-ийн document lifecycle (classification, ACL, reply link, file version metadata) болон main-ийн official correspondence fields (document_number, direction, counterparty, dates, responsible_unit, summary)-ийг нэг загварт нэгтгэх. Энэ нь design санал болохоос хэрэгжүүлсэн өөрчлөлт биш.
3. Нэг canonical version table сонгож, recovery storage/quarantine metadata болон main change note/checksum semantics-ийг нэгтгэнэ. API compatibility migration болон existing data mapping-ийг урьдчилан бич.
4. Нэг canonical numbering service сонгож, tenant/year/direction/category/series bucket-ийг тодорхойл; хуучин дугааруудыг өөрчлөхгүй, uniqueness collision test хий.
5. Meeting/Decision/Task-ийг нэг aggregate загварт нэгтгэх эсэхийг шийд; эсвэл хоёр өөр domain гэдгийг тодорхойлж нэршил, API, UI-г ялга.
6. Dispute FK-үүдэд tenant composite constraint нэмэх migration бэлтгэ.
7. ORM metadata болон DDL parity-г автомат шалгах тест нэм.
8. Тусгаарласан хоосон PostgreSQL дээр main lineage болон recovery lineage тус тус upgrade/downgrade; дараа нь canonical merge хувилбарын upgrade/downgrade турш.
9. Өгөгдөлтэй staging snapshot дээр data migration, rollback rehearsal хийсний дараа л release шийдвэр гарга.
10. Production DB, Render, DNS-д энэ аудитын хүрээнд ямар ч өөрчлөлт хийхгүй.

## 9. Статус ба дараагийн алхам

- [x] Main migration 0003–0011 эх кодыг fetch хийж уншсан.
- [x] Recovery migration 0002, 0003, 0004, 0005–0025 эх кодыг fetch хийж уншсан.
- [x] Давхардсан table name болон schema incompatibility-г илрүүлсэн.
- [x] Canonical reconciliation-ийн эхний санал боловсруулсан.
- [ ] Бүх ORM model-ийн column/constraint parity.
- [ ] PostgreSQL дээр Alembic graph/upgrade/downgrade runtime тест.
- [ ] Canonical merge migration боловсруулах.
- [ ] Staging data migration/rollback test.

Дараагийн шууд ажил: хоёр branch-ийн `models.py` болон холбогдох ORM model-уудыг багана, төрөл, FK, unique/index/check constraint түвшинд тулгаж, дээрх DDL findings-ийг батлах/засах.
