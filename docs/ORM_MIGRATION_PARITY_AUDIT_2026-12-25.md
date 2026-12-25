# OT UNION — ORM / Migration нийцлийн аудитын нэмэлт

Огноо: 2026-12-25  
Repository: otunion-org/ot-union-system  
Branch: recovery/unified-platform-baseline-2026-12-25

## 1. Хамрах хүрээ

`main` болон `recovery/unified-platform-baseline-2026-12-25` салбарын `backend/app/models.py` эх код, мөн recovery салбарын role lifecycle, governance, document, document version, document taxonomy migration-уудыг статик байдлаар шалгав.

PostgreSQL/SQLite дээр ORM metadata үүсгэж ажиллуулаагүй; Alembic upgrade, downgrade болон autogenerate parity test хийгдээгүй.

## 2. Баталгаажсан ялгаа

### 2.1 RoleAssignment — recovery загвар илүү бүрэн

Main ORM:
- `uq_user_tenant_role` unique constraint.
- Role-ийн grant/revoke түүх, хугацааны талбарууд байхгүй.

Recovery ORM:
- `granted_by_subject`, `authority_ref`, `valid_from`, `valid_until`, `revoked_at`, `revoked_by_subject`, `revocation_reason`.
- хугацааны дараалал болон цуцлалтын бүрэн байдлын CHECK.
- `revoked_at IS NULL` нөхцөлтэй `uq_active_tenant_user_role` partial unique index.

Recovery migration 0009 эдгээр талбарыг нэмж, 0010 хуучин `uq_user_tenant_role` constraint-ийг авч partial unique index үүсгэдэг. Migration ба ORM-ийн зорилго хоорондоо нийцэж байна. Runtime баталгаажуулалт хийгдээгүй.

### 2.2 Суурь гишүүн/тойрог/хэрэглэгчийн FK

Main ORM:
- Member.circle_id нь `circles.id` руу дан FK.
- UserAccount.member_id нь `members.id` руу дан FK.

Recovery ORM:
- `circles(tenant_id,id)`, `members(tenant_id,id)`, `user_accounts(tenant_id,id)` нийлмэл unique key.
- Member.tenant_id + circle_id нь нэг tenant-ийн circle руу composite FK.
- UserAccount.tenant_id + member_id нь нэг tenant-ийн member руу composite FK.

Recovery загвар нь tenant хоорондын холбоосыг DB түвшинд илүү сайн хязгаарлана. Гэхдээ main migration-ийн анхны схем болон recovery-ийн өргөтгөлүүдийг нэгтгэхдээ суурь хүснэгтүүдийн FK-г нэг стандарт болгох шаардлагатай.

### 2.3 Governance domain ба ердийн Meeting domain

Recovery GovernanceMeeting/Decision/Attendance нь эрх бүхий байгууллага, хурлын дугаар, эрх зүйн үндэслэл, шийдвэрийн хамрах хүрээ зэрэг засаглалын талбаруудтай.

Main Meeting/Decision/Attendance нь ажлын хурлын хөтөлбөр, эзэн, хугацаа, төлөв зэрэг өдөр тутмын үйл ажиллагааны талбаруудтай.

Эдгээр нь заавал нэг хүснэгт байх албагүй. Гэхдээ UI, API, тайлан, эрхийн дүрэмд аль нь албан ёсны шийдвэр гаргах хурлын бүртгэл болохыг тодорхой зааж өгөх ёстой. Одоогийн evidence-ээр нэгтгэх эсэхийг эцэслэх боломжгүй.

### 2.4 GovernanceTask ба Task

Recovery GovernanceTask:
- decision_id заавал байна.
- task_number, assigned_to_subject, progress_percent, start_at/due_at, completion_note, evidence_ref, reviewer зэрэг талбартай.

Main Task:
- decision_id nullable.
- title/description, owner_subject, responsible_unit, due_date, status.
- TaskCompletionReport тусдаа хүснэгт.

Эдгээрийн бизнес процесс давхцаж болох ч бүрэн адил биш. Санал: нэг Task aggregate ашиглах эсэхийг шийдэхдээ эх үүсвэрийн төрөл (meeting decision, governance decision, бусад), хариуцагч, нотлох баримт, хянагч, тайлангийн түүхийг тусад нь илэрхийлэх загвар боловсруулах.

## 3. Migration ↔ ORM шалгалтын тусгай findings

### Finding ORM-01 — Recovery Member / Circle / UserAccount composite FK

ORM дээр tenant composite FK загварласан. Үүнийг recovery migration 0001 суурь схем болон холбогдох нэмэлт migration-ууд дээр бодитоор ижил constraint нэр/баганаар үүсгэж байгаа эсэхийг Alembic metadata болон database Inspector-оор шалгах шаардлагатай. Эх кодын ORM дангаараа DB дээр constraint үүссэн гэдгийг батлахгүй.

### Finding ORM-02 — Recovery DisputeHearing / DisputeDeadlineEvent tenant FK

ORM дээр хоёр хүснэгтийн `case_id` нь `dispute_cases.id` руу дан FK. `tenant_id`-тай composite FK алга. Хэрэв case бүр tenant-ийн хүрээнд л холбогдох ёстой бол энэ нь tenant isolation-ийн DB түвшний сул тал. Зөвлөмж: (tenant_id,id) unique key, child (tenant_id,case_id) composite FK, одоо байгаа өгөгдөлд cross-tenant холбоосын шалгалт.

### Finding ORM-03 — DocumentVersion хоёр өөр домэйн руу холбогдсон

Main DocumentVersion нь DocumentRecord-той; recovery DocumentVersion нь Document-той холбогдоно. Аль нэгийг сонгохгүйгээр хоёр ORM-ийг нэг Base metadata-д бүртгэхэд ижил `document_versions` table нэр мөргөлдөнө. Canonical Document/Version migration-гүйгээр branch merge хийхгүй.

### Finding ORM-04 — Numbering model давхцал

Main DocumentNumberSequence: document_year, series_code, last_value.  
Recovery migration: year, direction, category_code, next_value.

Recovery `models.py`-д DocumentNumberSequence model байхгүй (статик уншсан model inventory-д). Иймээс migration-ийн хүснэгтийг ORM metadata бүрэн дүрсэлж байгаа эсэх тодорхойгүй. Энэ бол шууд шалгах шаардлагатай ORM–DDL parity gap.

### Finding ORM-05 — DocumentCategory model gap

Recovery migration 0025 `document_categories` хүснэгт үүсгэж, tenant бүрт ангиллын 11 seed мөр нэмдэг. Recovery `models.py`-д DocumentCategory ORM class байхгүй (статик уншсан файлд). Хэрэв хүснэгтийг SQL migration-аас цааш ORM-оор унших/засах бол model нэмэх, эсвэл энэ хүснэгтийг зориуд migration-managed гэж баримтжуулах шаардлагатай.

### Finding ORM-06 — Meeting/Decision/Task-ийн tenant FK

Main ORM дээр Meeting/Decision/Task болон Attendance/Minutes-ийн composite FK олон газар хэрэглэсэн. Recovery Governance domain мөн composite FK хэрэглэдэг. Энэ хэв маягийг бүх child table-д жигд хэрэглэж, tenant_id нь parent-ийн tenant_id-тай заавал таарахыг DB түвшинд баталгаажуулна.

## 4. Нэгтгэх шийдвэрийн санал

1. RoleAssignment-ийн recovery lifecycle загварыг canonical болгох.
2. CircleUserAssignment-ийн хугацаат эрхийн загварыг төв/тойргийн эрхийн үндсэн бүртгэл болгон хадгалах; бодит authorization middleware ба endpoint enforcement-ийг тусад нь шалгах.
3. Member бүртгэлийн эх сурвалж OT Union Hub хэвээр байна. Main system зөвхөн зөвшөөрөгдсөн интеграцийн cache/identity reference хадгална; гишүүн шинээр бүртгэх давхар эх үүсвэр болохгүй.
4. Document, DocumentVersion, DocumentNumberSequence, DocumentCategory-д нэг canonical ORM/schema гаргах.
5. Meeting болон GovernanceMeeting-ийг тусдаа домэйн байлгах эсэхийг эрх зүйн болон ажиллагааны хэрэглээгээр шийдэх.
6. Task ба GovernanceTask-ийг нэгтгэхээс өмнө source type, approval, evidence, reporting, lifecycle-г загварчлах.
7. Dispute child FK-г tenant composite болгох.
8. Alembic autogenerate diff-ийг review хийж, migration metadata parity тест нэмэх.

## 5. Энэ удаагийн ажлын үр дүн ба дараагийн алхам

- [x] Main/recovery ORM файлыг уншиж харьцуулсан.
- [x] RoleAssignment lifecycle-ийн migration ↔ ORM загварыг статик байдлаар тулгасан.
- [x] Суурь tenant composite FK ялгааг илрүүлсэн.
- [x] Governance vs operational meeting/task домэйн ялгааг тэмдэглэсэн.
- [x] DocumentCategory болон DocumentNumberSequence ORM model gap-ийг тэмдэглэсэн.
- [ ] Бүх model-ийн автомат metadata snapshot.
- [ ] Alembic autogenerate parity.
- [ ] SQLite/PostgreSQL upgrade/downgrade runtime тест.
- [ ] Canonical schema/merge migration.

Дараагийн ажил: recovery branch-ийн `models.py`-д model class байхгүй мөртлөө migration-аар үүссэн хүснэгтүүдийн бүрэн жагсаалтыг гаргаж, migration-only table бүрийн эзэмшил, ашиглалт, ORM шаардлагыг тогтооно. Production-д өөрчлөлт хийгээгүй.
