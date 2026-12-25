# OT UNION — Нэгдсэн системийг сэргээх, нэгтгэх ажлын бүртгэл

Огноо: 2026-12-25  
Ажлын салбар: `recovery/unified-platform-baseline-2026-12-25`  
Суурь салбар: `integration/otunion-unified-platform`  
Суурь commit: `94c7ea696e8e03e9fa9f5a2d609d15af5cc055d4`  
Үндсэн repository: `otunion-org/ot-union-system`

## 1. Зорилго

Өмнөх хөгжүүлэлтийг устгахгүй, дахин эхлүүлэхгүй. Салбар, PR, веб загвар, backend, migration, deployment тохиргоог нэг бүрчлэн тулгаж, нэг л эх кодын суурь болон нэг production архитектурт аюулгүй нэгтгэнэ.

Энэ баримт нь сэргээх ажлын эхний бүртгэл. Энд "олдсон" гэж тэмдэглэсэн нь код repository-д байгааг илэрхийлнэ; "ажиллаж байна" гэсэн production баталгаа биш.

## 2. Одоогийн эх сурвалжийн зураглал

| Эх сурвалж | Олдсон агуулга | Төлөв / анхаарах зүйл |
|---|---|---|
| `main` | FastAPI суурь, баримт бичиг/хурал/даалгаврын API, web сайт | Одоогийн production branch гэж шууд үзэж болохгүй |
| `feature/mobile-admin-web` | Render-д холбогдсон веб/backend-ийн суурь, AI/legal/innovation/member/circle API | Одоогийн Render branch; unified хувилбартай зөрүүтэй |
| `integration/combined-platform` | Гишүүн, эрх, маргаан, ХАБЭА, гарын үсэг, хурлын өргөтгөл | Давхардал ба API нийцлийг шалгана |
| `integration/otunion-unified-platform` | Нэгдсэн удирдлагын UI, нэмэлт frontend модуль, backend/архитектурын баримтууд | Одоогийн сэргээх ажлын суурь болгон сонгосон; production-ready гэж үзээгүй |

Repository-д 55-аас олон салбарын хайлтын үр дүн гарсан. Энэ тоо нь бүх салбарын файл, commit, test-ийг бүрэн аудит хийсэн гэсэн үг биш. Үлдсэн салбаруудыг нэмж харьцуулж, зөвхөн бодит нэмэлт боломж агуулсан хувилбарыг сэргээнэ.

## 3. PR болон нэгтгэлийн эрсдэл

| PR | Агуулга | Одоогийн тэмдэглэл |
|---|---|---|
| #3 | Нэгдсэн платформын үндсэн багц | Нээлттэй; нэгтгээгүй |
| #24 | Нэгдсэн веб/удирдлагын орчин | Draft; нэгтгээгүй |
| #30 | Баримт бичгийн аюулгүй API | `main`-д нэгтгэгдсэн |
| #31 | PDF боловсруулах, хувилбар, хариуцлагын өргөтгөл | Тусад нь шалгаж нэгтгэнэ |
| #51 | `main`-ийг Render-ийн салбарт нэгтгэх | Draft; их хэмжээний commit зөрүүтэй тул шууд merge хийхгүй |

PR #19 нь хуучин/давхардсан хувилбарын эрсдэлийг агуулж байгааг PR-ийн тайлбар анхааруулсан. Хуучин салбарыг зөвхөн commit-ийн тоогоор сонгохгүй; файлын diff, migration, тест, интерфэйсийн ажиллагаагаар үнэлнэ.

## 4. Модуль тус бүрийн сэргээх бүртгэл

Төлөвийн утга:
- **Код олдсон** — repository-д код/интерфэйс байна.
- **Суурь** — үндсэн бүтэц байгаа ч бизнес логик, эрх, хадгалалт эсвэл интеграц бүрэн батлагдаагүй.
- **Баталгаажаагүй** — бодит орчинд туршиж үзээгүй.
- **Дууссан** — production тест, аюулгүй байдал, хэрэглэгчийн урсгал, өгөгдлийн сангийн шалгалт амжилттай болсны дараа л хэрэглэнэ.

| Модуль | Одоогоор тогтоосон байдал | Дуусгах/батлах шалгуур |
|---|---|---|
| Нэгдсэн dashboard | UI загвар ба удирдлагын навигац олдсон | Бүх тоо API-аас ирэх; role-based menu; хоосон/алдааны төлөв; mobile layout |
| Баримт бичгийн бүртгэл | API суурь, PR #30 нэгтгэгдсэн, PR #31 өргөтгөл байна | Дугаарлалт, чиглэл, хавсралт, хувилбар, хандалтын эрх, аудит, хайлт |
| Хурал/тэмдэглэл | Backend/frontend-ийн хэд хэдэн хувилбар олдсон | Хуваарь, ирц, хэлэлцэх асуудал, шийдвэр, тэмдэглэл, гарын үсэг, даалгаврын холбоос |
| Даалгавар/ажлын тайлан | API/UI суурь олдсон | Хариуцагч, хугацаа, төлөв, нотлох баримт, тайлангийн нэгтгэл |
| Гишүүн/тойрог | Гишүүн ба circle API, томилгооны код олдсон | 15 тойргийн эрхийн матриц; зөвхөн өөрийн тойргийн өгөгдөл; гишүүний кодын баталгаажуулалт |
| Санхүү/татвар | Бүрэн санхүүгийн API нотлогдоогүй | Орлого/зарлага, төсөв, гүйлгээ, баримт, тулгалт, тайлан, аудит |
| Хамтын гэрээ | Хууль/гэрээний суурь олдсон | Заалт бүрийн эзэн, хугацаа, нотолгоо, биелэлтийн хувь, сануулга |
| Хууль/маргаан | Legal/dispute суурь олдсон | Хэрэг/маргааны бүртгэл, комисс, хугацаа, баримт, шийдвэр, нууцлал |
| ХАБЭА/осол | Safety/incidents суурь олдсон | Осол/аюулын бүртгэл, ангилал, шалгалт, арга хэмжээ, мэдэгдэл, аудит |
| Цахим гарын үсэг | Хүсэлт/оролцогч/баталгаажуулалтын суурь олдсон | Монголын хуульд нийцсэн итгэмжлэгдсэн үйлчилгээ эсвэл хүчинтэй provider; timestamp, audit, архив |
| AI HUB | AI API суурь олдсон | Provider config, нууц түлхүүр server-side, эрхийн шалгалт, эх сурвалжтай хариулт, хэрэглээний бүртгэл |
| Аналитик/оролцоо | Analytics/engagement суурь олдсон | Бодит өгөгдөл, тодорхой тооцоолол, хугацааны шүүлтүүр, экспорт |
| OT Union Hub интеграц | Холболтын суурь/нэр дурдсан код олдсон | Баталгаажсан API гэрээ, token lifecycle, retry, audit, алдааны мониторинг |
| Мэдэгдэл/имэйл | Суурь төлөвлөгөө/зарим код | SMTP/provider холболт, template, delivery status, retry, opt-out |
| Нийтийн веб/Эвлэл.мн | Тусдаа public web ба CNAME/hosting тэмдэглэл | DNS target баталгаажуулалт, HTTPS, content review, uptime |

## 5. Render болон өгөгдлийн сангийн аудит

Өмнөх шалгалтаар Render workspace-д дараах сервисүүд харагдсан:
- `ot-union-frontend` — `feature/mobile-admin-web` салбарын frontend service.
- `ot-union-system` — `feature/mobile-admin-web` салбарын backend service.
- `ot-union-system-1` — build алдаатай нэмэлт backend service.

Сервисүүдийн `Live` төлөв нь бүх хэрэглэгчийн урсгал ажиллаж байгааг нотлохгүй. Root path 404 нь заавал process down гэсэн үг биш; `/health`, `/ready`, API status-ийг тусад нь шалгана.

Render PostgreSQL instance `ot-union-db` олдсон. Өмнөх шалгалтын SQL хүснэгтийн үр дүнд application schema болон `alembic_version` хүснэгт илрээгүй. Иймд production migration хийгдсэн гэж үзэх боломжгүй. Энэ дүгнэлтийг дараагийн шалгалтаар дахин баталгаажуулна.

Мөн DB IP allow list `0.0.0.0/0` байсан тул production хамгаалалтын тохиргоо болгон үлдээж болохгүй. DB plan/expiry мэдээлэл нь 2027-01-22 дуусах төлөв харуулсан тул хугацаа, төлбөр, backup/restore-ийг баталгаажуулна.

## 6. Аюулгүй байдлын заавал биелүүлэх шалгуур

1. Нийтийн веб нэвтрэлтгүйгээр зөвхөн нийтэд зориулсан мэдээлэл харуулна.
2. Гишүүн гишүүний кодоор баталгаажсаны дараа хувийн хэсэгт орно.
3. 15 тойргийн тэргүүлэгч зөвхөн өөрийн тойргийн мэдээлэлд хандана.
4. Хорооны төв удирдлага баталгаажсан төвийн эрхтэй байна.
5. Backend бүр хүсэлт бүрд хэрэглэгчийн эрхийг шалгана; зөвхөн UI menu нуух нь хамгаалалт биш.
6. MFA/OIDC эсвэл баталгаатай identity provider, server-side session/token хамгаалалт хэрэгжүүлнэ.
7. Нууц түлхүүр, DB URL, provider secret-ийг frontend, Git, log-д оруулахгүй.
8. Баримт, санхүү, гишүүний мэдээлэлд audit trail болон role/scope check байна.
9. DB private network/allow list, backup, restore drill, encryption-at-rest/in-transit-ийг шалгана.
10. Цахим гарын үсгийг зүгээр зураг/checkbox-оор орлуулахгүй.

## 7. Нэгтгэх төлөвлөгөө

### A. Эх хувилбар ба бүрэн inventory
- Салбар бүрийн head SHA, commit date, файлын тоо, давхардсан/өвөрмөц файл, тестийн үр дүнг бүртгэх.
- PR #3, #24, #30, #31, #51 болон нээлттэй бүх PR-ийн diff-ийг шалгах.
- Нэгтгэхээс өмнө schema/migration болон API route collision-ийг илрүүлэх.

### B. Нэг backend
- FastAPI app, router prefix, dependency, auth, audit, database model-ийг нэг canonical package болгох.
- Нэг Alembic migration chain үүсгэж, хоосон PostgreSQL дээр clean migration test хийх.
- Бүх route-д permission scope, validation, pagination, error contract нэмэх.

### C. Нэг frontend
- Нэгдсэн management UI-г үндсэн shell болгох.
- Feature салбаруудын хамгийн бүрэн модуль component-уудыг авч, нэг route registry/API client-д нэгтгэх.
- LocalStorage-д хадгалсан demo/sample өгөгдлийг production өгөгдөл мэт харуулахгүй; API connection state-ийг ил тод харуулах.
- Монгол хэл, mobile-first, deep navy + gold, “Together Stronger” дизайн хадгалах.

### D. Production release
- Staging DB, migration, seed-ийн зөвхөн туршилтын өгөгдөл.
- OIDC/MFA, scope authorization, audit, upload security, rate limit, backup/restore.
- CI: lint, typecheck, unit, integration, migration, API contract, frontend build, smoke tests.
- Staging smoke test амжилттай болсны дараа л production deploy.
- DNS/HTTPS target-ийг hosting provider-оос баталгаажуулж байж өөрчилнө.

## 8. Хүлээн авах шалгуур

Системийг зөвхөн дараах бүх шалгуур хангагдсаны дараа “дууссан” гэж тэмдэглэнэ:
- Нэг canonical branch, тодорхой release tag.
- CI бүрэн ногоон, тестийн тайлан хадгалагдсан.
- Шинэ PostgreSQL дээр migration амжилттай.
- Нэвтрэлт/MFA болон 15 тойргийн эрхийн тест амжилттай.
- Гол модулиуд CRUD болон бодит хэрэглэгчийн урсгалаар ажилласан.
- Frontend нь mock/localStorage биш бодит API өгөгдөлтэй.
- Backup/restore шалгалт амжилттай.
- HTTPS, custom domain, health/readiness, logs/alerts баталгаажсан.
- Нууцлал, өгөгдөл хадгалалт, аудитын хяналт хийгдсэн.

## 9. Өөрчлөлтийн хамгаалалт

Энэ сэргээх салбар нь эхлээд аудитын бүртгэл болон нэгтгэх ажлыг хөтлөх зориулалттай. `main`, одоогийн Render branch, production DB, DNS-ийг шууд өөрчлөхгүй. Нэгтгэл бүр тусдаа commit/PR, тестийн үр дүн, rollback төлөвлөгөөтэй байна.

---

**Одоогийн бодит статус: Сэргээх суурь сонгогдсон; production систем бүрэн дууссан гэж батлагдаагүй.**


## 10. CI болон deployment нотолгоо

2026-12-25-ны шалгалтын нэмэлт үр дүн:
- Суурь commit `94c7ea696e8e03e9fa9f5a2d609d15af5cc055d4` дээр GitHub-ийн Static site CI амжилттай дууссан.
- Тухайн commit-ийн GitHub status-д Vercel context `Deployment has completed` гэж буцсан.
- Гэхдээ энэ commit-д backend CI, frontend CI, database migration test амжилттай болсон гэсэн нотолгоо илрээгүй.
- Суурь салбарын README нь уг төслийг “Initial source foundation only”, “not production-ready”, “not deployed”, production authentication тохируулагдаагүй гэж тэмдэглэсэн.

Иймээс Vercel-ийн deployment status нь тухайн frontend/static deployment амжилттай дууссаны нотолгоо; харин custom domain, API, PostgreSQL, authentication, authorization, бодит модуль бүрэн ажиллаж байгаагийн нотолгоо биш. README-ийн deployment тэмдэглэгээ болон Vercel status хооронд зөрүү байгаа тул дараагийн release checklist-д бодит URL smoke test-ээр шийдвэрлэнэ.


## 11. Бүх салбарын харьцуулалтын нэмэлт дүн

2026-12-25-нд repository-ийн 56 салбарыг жагсааж, `main`-тай 54 ажлын салбарын compare шалгалт хийв (өөрийг нь болон энэ сэргээх салбарыг хассан). Git-ийн `ahead/behind` тоо нь өөр өөр merge base, салбарын түүхээс шалтгаалан том гарч болох тул түүнийг шууд “хэдэн шинэ боломж” гэж тайлбарлахгүй; бодит өөрчлөгдсөн файлуудыг тусад нь үзэх шаардлагатай.

### Салбарын бүлгүүд

| Бүлэг | Салбарууд | Олдсон нэмэлт |
|---|---|---|
| Нэгдсэн платформ | `integration/otunion-unified-platform`, `integration/combined-platform`, `integration/ot-union-platform` | Удирдлагын UI, API, эрх/тойрог, ХАБЭА, маргаан, хурлын суурь |
| Баримт бичгийн аюулгүй байдал | `feature/document-ingestion-quarantine-pipeline`, `security/clamav-configured-provider`, `security/clamav-daemon-adapter`, `security/document-malware-scan-gate`, `security/document-quarantine-lifecycle` | Хортой файл шалгалт, quarantine, private storage, preview, document endpoint тест |
| Имэйл ба ангилал | `documents/email-intake-classification-foundation`, `documents/mailbox-registry-sync-foundation` | Gmail OAuth, mailbox registry, sync cursor, импортолсон мессеж, хүний review queue, taxonomy |
| Эрхийн хамгаалалт | `security/database-rbac-foundation`, `security/permission-catalogue-governance-draft`, `feature/rbac-enforcement-test-hardening`, `test/auth-claim-validation`, `test/auth-partial-oidc-config-fail-closed`, `test/organization-circle-member-api-boundaries` | Database role-permission, permission vocabulary, tenant/role enforcement, edge-case тест |
| Удирдлагын UI нэмэлт | `feature/management-portal-foundation`, `feature/management-dashboard-foundation`, `feature/management-dashboard-api-client`, `feat/restore-management-navigation`, `feat/task-dashboard-summary`, `feat/tasks-from-meeting-decisions`, `feat/meetings-and-decisions` | Навигаци, API client, хурлаас үүсэх даалгавар, dashboard |
| Нийтийн веб | `feature/public-main-website-v2`, `feature/public-news-center`, `integration/main-site-platform`, `deploy/public-website` | Нийтийн веб, мэдээний төв, deployment workflow |
| Бусад хамгаалалт/засвар | `audit/governance-api-permission-inventory`, `compliance/iso-management-baseline`, `chore/render-production-blueprint`, `fix/backend-ci-pythonpath`, `fix/render-root-docker-deploy`, `test/*` | Governance permission inventory, ISO baseline, Render blueprint, тест/CI засвар |

### Илэрсэн migration зөрчил — нэгтгэхээс өмнө заавал шийдэх

`documents/mailbox-registry-sync-foundation` салбарт:
- `0021_mailbox_registry` → `0020_database_role_permissions`
- `0022_mailbox_oauth_state` → `0021_mailbox_registry`
- `0023_mailbox_permission_vocabulary` → `0022_mailbox_oauth_state`
- `0024_document_taxonomy_sequences` → `0023_mailbox_permission_vocabulary`

Харин `security/permission-catalogue-governance-draft` салбарт:
- `0021_permission_catalogue` → `0020_database_role_permissions`

Ингэснээр хоёр тусдаа migration ижил `revision = "0021"` дугаартай, ижил `down_revision = "0020_database_role_permissions"` дээр салаалж байна. Нэгтгэх үед Alembic-ийн migration graph салаалж, revision identifier collision үүсэх эрсдэлтэй. Энэ хоёр салбарыг шууд merge/cherry-pick хийхгүй. Нэг canonical migration chain болгон шинэ revision ID-тай дахин дугаарлаж, бүх migration-ийг хоосон PostgreSQL дээр upgrade/downgrade тестлэнэ.

### Сэргээхэд өндөр ач холбогдолтой файлууд

- `security/database-rbac-foundation`: `backend/app/authorization.py`, `authorization_models.py`, migration `0020_database_role_permissions.py`, DB authorization tests.
- `security/permission-catalogue-governance-draft`: migration `0021_permission_catalogue.py`, role/permission matrix draft.
- `documents/mailbox-registry-sync-foundation`: mailbox/Gmail OAuth модуль, migration `0021–0024`, email intake болон taxonomy.
- `feature/document-ingestion-quarantine-pipeline`: private storage, document ingestion, malware scan/quarantine, олон document endpoint/storage/OIDC тест.
- `feature/rbac-enforcement-test-hardening`: database authorization edge case болон permission dependency тестүүд.

Эдгээр нь сэргээхэд үнэ цэнтэй нэмэлтүүд боловч нэгтгэхийн өмнө импортын зам, model/schema нийцэл, Alembic migration дараалал, тестийн бодит үр дүнг батална.


## 12. Сэргээх кодын эхний бодит нэгтгэл

2026-12-25-нд recovery салбарт дараах кодын эх суурийг нэмэв:
- `backend/app/authorization.py` — идэвхтэй tenant, хэрэглэгчийн бүртгэл, role assignment, DB permission mapping-ийг хамтад нь шалгах суурь.
- `backend/app/authorization_models.py` — `permissions`, `role_permissions` өгөгдлийн сангийн model.
- `backend/tests/test_database_authorization.py` — идэвхгүй/цуцлагдсан/хугацаа дууссан эрх, зөвхөн JWT scope-оор эрх олгохгүй байх тестүүд.
- Alembic `env.py`-д permission model metadata-г бүртгэв.

### Migration дарааллын засвар

Хоёр эх салбарт ижил `0021` revision үүссэн зөрчлийг recovery салбарт дараах шугаман дарааллаар дахин дугаарлав:

| Revision | Зориулалт | Өмнөх revision |
|---|---|---|
| 0020 | Tenant role-permission хүснэгт | 0019 |
| 0021 | Permission catalogue | 0020 |
| 0022 | Mailbox registry/sync state | 0021 |
| 0023 | Gmail OAuth state | 0022 |
| 0024 | Mailbox permission vocabulary | 0023 |
| 0025 | Document taxonomy/number sequence | 0024 |

GitHub-аас зургаан migration файлыг дахин уншиж, revision болон down_revision талбаруудыг шалгахад 0020 → 0025 хүртэл шугаман холбоос зөв таарч байна. Энэ нь зөвхөн статик шалгалт; Alembic upgrade/downgrade бодит PostgreSQL дээр хараахан ажиллуулаагүй.

### Нээлттэй draft PR

- PR #53: https://github.com/otunion-org/ot-union-system/pull/53
- Суурь: `integration/otunion-unified-platform`
- Төлөв: Open, Draft; merge хийгдээгүй.
- Нийт 9 файл өөрчлөгдсөн, 707 мөр нэмэгдсэн гэж GitHub буцаасан.
- Pull-request workflow run одоогоор илрээгүй. Иймээс CI амжилттай гэж тэмдэглэхгүй.

### Хэрэгжүүлэлтийн хязгаар

- DB permission dependency-г бүх router-д залгаагүй. Үүнийг шууд залгавал role grant-гүй одоогийн бүх хэрэглэгчийг түгжих эрсдэлтэй; эхлээд эрхийн матриц, админ олголт, migration seed-ийг зөвшилцөнө.
- Mailbox/Gmail модуль болон `models.py`-ийн өргөтгөлүүдийг энэ PR-д бүрэн хуулж оруулаагүй. Model/migration/test нийцлийг тусдаа ажлаар хийнэ.
- Миграци зөвхөн revision graph түвшинд шалгагдсан; цэвэр PostgreSQL дээр бодитоор туршаагүй.
- PR draft хэвээр; production deploy хийгдээгүй.


## 13. Баримт бичгийн хамгаалалттай файл урсгал — нэмэлт аудит ба нийтийн мэдээлэл

2026-12-25-нд `feature/document-ingestion-quarantine-pipeline` салбарын өөрчлөлтийг recovery салбартай харьцуулж шалгав.
- Хоёр салбарын түүх ихээхэн зөрүүтэй: compare үр дүнд `diverged`, recovery тал 332 commit-оор түрүүлсэн, нөгөө тал 111 commit-оор түрүүлсэн гэж гарсан. Иймд уг салбарыг бүхэлд нь merge хийхгүй.
- Нөгөө салбарт `DocumentIngestionService`, ClamAV INSTREAM scanner, private filesystem/S3 storage adapter, document upload route болон тусгай тестүүд байгааг статик байдлаар уншиж баталгаажуулав.
- Урсгалын санаа: PDF magic bytes шалгах → quarantine хадгалалт → malware scan → цэвэр файлыг clean төлөвт шилжүүлэх → metadata/version/audit бүртгэх.
- Scanner тохируулаагүй эсвэл ажиллахгүй үед upload-ийг хаах fail-closed зарчим туссан.
- S3 adapter нь public ACL тохируулахгүй, server-side encryption хүсдэг. Гэхдээ provider bucket policy, public access block, KMS, versioning, lifecycle болон бодит IAM эрхийг код дангаараа батлахгүй.
- Одоогийн recovery салбарт эдгээр модулийг хуулж оруулаагүй. Model, router, dependency, migration, OIDC болон тестийн нийцлийг тусдаа шалгаж байж дараагийн PR үүсгэнэ.
- Энэ удаагийн шалгалт нь GitHub эх кодын статик уншилт; pytest, ClamAV daemon, S3 provider, PostgreSQL дээр ажиллуулсан тест биш.

### Нийтийн сайтад нэмсэн мэдээлэл

- `web/development.html` — OT UNION системийн хөгжүүлэлтийн чиглэл, үе шат, дараагийн ажлын дарааллыг олон нийтэд зориулан тайлбарласан хуудас.
- `web/index.html` — нүүр хуудасны үндсэн цэсэнд “Хөгжүүлэлтийн явц” холбоос нэмэв.
- Нийтийн хуудсанд серверийн нэр, дотоод branch/PR, нэвтрэх эрхийн бүтэц, сул тал, нууц тохиргоо, хувийн баримтын мэдээлэл оруулаагүй.
- Нийтийн хуудсанд байгаа төлөвүүд нь хөгжүүлэлтийн тойм; production-д нэвтэрсэн гэсэн мэдэгдэл биш.

### Энэ удаагийн хадгалалтын баталгаа

- Нийтийн хуудасны commit: `200dd74eb471f7c0066a5467c2e1591bb83cc834`
- Нүүр хуудасны холбоосын commit: `306d3d2a34bddafaf97257ae1d77a5a6d95d0ec7`
- Хоёр өөрчлөлт хоёулаа `recovery/unified-platform-baseline-2026-12-25` салбарт хадгалагдсан.
- Энэ нь GitHub repository-д хадгалсан өөрчлөлт; Render/Vercel production deployment хийсэн гэсэн үг биш.

### Дараагийн үргэлжлэх цэг

1. Recovery branch дахь migration/model-ийн бодит нийцлийг дахин шалгах.
2. Quarantine/storage модулиас тусгаарлаж авах боломжтой файлуудыг сонгож, одоогийн model ба settings-тэй нийцүүлэх.
3. Upload/download эрхийн шалгалт, malware failure, DB/object-storage тасалдлын нөхөн сэргээх тест нэмэх.
4. Цэвэр PostgreSQL болон тусгаарласан staging орчинд тестлэсний дараа л PR-д оруулах.
5. PR #53 draft хэвээр үлдэнэ; merge, production deploy, DNS болон өгөгдлийн сангийн өөрчлөлт хийхгүй.


## 14. Орхигдолгүй хөгжүүлэлтийн хяналтын журам (Master Control)

Энэ хэсэг нь цаашдын бүх хөгжүүлэлтийн заавал мөрдөх бүртгэлийн стандарт. Хуучин ажлыг арилгахгүй, дууссан гэж таамаглахгүй, нотолгоогүй ажлыг баталгаажсан гэж тэмдэглэхгүй.

### 14.1 Ажлын нэгж ба төлөвийн дүрэм

Ажил бүр давтагдашгүй ID-тай байна: `OTU-0001`, `OTU-0002` гэх мэт. ID-г дахин ашиглахгүй. Ажил жижиг дэд алхамтай бол `OTU-0001.1` гэх мэтээр холбоно.

Зөвшөөрөгдсөн төлөв:
- `BACKLOG` — шаардлага бүртгэгдсэн, эхлээгүй.
- `IN_PROGRESS` — ажиллаж байгаа.
- `CODE_ADDED` — код/баримт нэмсэн, тестийн нотолгоо хараахан бүрдээгүй.
- `STATIC_CHECKED` — эх код, тохиргоог уншиж статик шалгалт хийсэн.
- `TESTED` — нэрлэсэн автомат/гар тестийг бодитоор ажиллуулж амжилттай болгосон.
- `STAGING_VERIFIED` — тусгаарласан staging орчинд бодит урсгал шалгасан.
- `PRODUCTION_VERIFIED` — production-д зөвшөөрөгдсөн шалгалтаар баталсан.
- `BLOCKED` — гаднын эрх, үйлчилгээ, шийдвэр эсвэл өгөгдөл хүлээж байгаа.
- `DEFERRED` — шалтгаантайгаар хойшлуулсан.
- `REJECTED` — үндэслэлтэйгээр хэрэгжүүлэхгүй гэж шийдсэн.

“Хийсэн”, “бэлэн”, “ажиллаж байна” гэдэг ерөнхий үг төлөв биш. Код байгаа нь TESTED биш; GitHub-д хадгалсан нь deployment биш.

### 14.2 Ажил бүрийн заавал бөглөх нотолгоо

| Талбар | Заавал бүртгэх зүйл |
|---|---|
| ID | OTU-#### |
| Шаардлага | Яг ямар хэрэглэгчийн/бизнесийн хэрэгцээ |
| Хамрах хүрээ | Backend, frontend, DB, security, docs, deployment аль нь |
| Төлөв | 14.1-ийн нэг төлөв |
| Эх сурвалж | Issue, PR, branch, хэрэглэгчийн шийдвэр, өмнөх бүртгэл |
| Кодын байршил | Файлын зам(ууд) |
| Хадгалалт | Branch + commit SHA |
| Шалгалт | Команд/тестийн нэр, үр дүн, огноо |
| Үлдэгдэл | Юу баталгаажаагүй, ямар эрсдэлтэй |
| Дараагийн алхам | Хэмжигдэхүйц дараагийн үйлдэл |
| Хамаарал | Өмнө/дараа хийх ажлын ID |
| Өөрчлөлтийн зөвшөөрөл | Production/DB/DNS/merge шаардсан бол зөвшөөрлийн тэмдэглэл |

### 14.3 Ажил дуусгах үеийн хаалтын шалгах хуудас

- [ ] Шаардлагыг ажлын ID-тай бүртгэсэн.
- [ ] Өмнөх ижил/холбоотой ажлуудтай тулгасан.
- [ ] Кодын өөрчлөлт зөв branch-д хадгалагдсан.
- [ ] Commit SHA болон файлын замыг тэмдэглэсэн.
- [ ] Холбогдох тестийг ажиллуулсан эсвэл яагаад боломжгүйг тэмдэглэсэн.
- [ ] Security, permission, migration, backward compatibility-г шалгасан.
- [ ] UI болон API хоорондын бодит холболтыг ялгаж тэмдэглэсэн.
- [ ] Staging/production шалгалтыг хийсэн эсэхийг тусад нь тэмдэглэсэн.
- [ ] Үлдсэн ажил болон дараагийн эхлэх цэгийг бичсэн.
- [ ] Master register шинэчлэгдсэн.

### 14.4 Нөхөн тулгах 55 ажлын бүртгэл

Өмнөх ярианд дурдсан “55 ажил”-ын эх жагсаалт энэ удаагийн сэргээсэн контекстэд бүхэлдээ олдоогүй. Иймээс доорх 55 мөр нь өмнөх шаардлага, repository audit, архитектурын шийдвэрээс сэргээн байгуулсан **нөхөн тулгалтын ажлын жагсаалт** бөгөөд өмнөх 55-ын яг хуулбар гэж батлахгүй. Мөр бүрийг нотолгоотой тулгаж төлөвийг шинэчилнэ. Эхний төлөвийг шаардлагын бүртгэл гэж үзнэ; энэ нь гүйцэтгэлийн баталгаа биш.

| ID | Ажлын багц / шалгах зүйл | Эхний төлөв | Батлах нотолгоо / дуусгах шалгуур |
|---|---|---|---|
| OTU-0001 | Canonical repository/branch сонгох | STATIC_CHECKED | Нэг эх branch, owner, release strategy |
| OTU-0002 | Бүх branch inventory, давхардал | IN_PROGRESS | Branch SHA, unique diff, merge-base тайлан |
| OTU-0003 | Бүх PR inventory ба төлөв | IN_PROGRESS | PR бүрийн diff, CI, merge status |
| OTU-0004 | Commit болон файл өөрчлөлтийн ledger | IN_PROGRESS | Commit→ажлын ID mapping |
| OTU-0005 | Master requirements traceability | IN_PROGRESS | Шаардлага→код→тест→release холбоос |
| OTU-0006 | Нэгдсэн dashboard | BACKLOG | Бодит API өгөгдөл, role-aware view |
| OTU-0007 | Монгол хэлний UI/i18n | BACKLOG | Хэрэглэгчийн урсгалын бүх дэлгэц Монгол |
| OTU-0008 | Mobile-first/responsive дизайн | BACKLOG | Гар утасны viewport тест |
| OTU-0009 | Deep navy + gold, Together Stronger дизайн систем | BACKLOG | Нэгдсэн design tokens/component |
| OTU-0010 | Public website, нийтэд нээлттэй мэдээлэл | CODE_ADDED | Нийтийн route, content review, smoke test |
| OTU-0011 | Хөгжүүлэлтийн явцын public page | CODE_ADDED | web/development.html болон live URL шалгалт |
| OTU-0012 | Homepage navigation холбоос | CODE_ADDED | web/index.html link ба browser smoke test |
| OTU-0013 | Гишүүний кодоор нэвтрэх | BACKLOG | Баталгаажсан identity flow, abuse/rate-limit test |
| OTU-0014 | Төв удирдлагын эрх | BACKLOG | Server-side role assignment, audit |
| OTU-0015 | 15 тойргийн тусгаарласан хандалт | BACKLOG | 15 тойргийн positive/negative API tests |
| OTU-0016 | Олон нийт ба гишүүний хэсгийн тусгаарлалт | BACKLOG | Anonymous/member access matrix |
| OTU-0017 | RBAC permission catalogue | CODE_ADDED | Migration + seed + DB integration test |
| OTU-0018 | Permission dependency бүх API route-д холбох | BACKLOG | Route inventory ба deny-by-default tests |
| OTU-0019 | OIDC/MFA, identity claim validation | BACKLOG | Provider config, token validation tests |
| OTU-0020 | Session/token lifecycle, logout/revoke | BACKLOG | Expiry/revoke/refresh tests |
| OTU-0021 | Audit trail, өөрчлөлтийн мөр | BACKLOG | Actor/action/object/time immutable audit test |
| OTU-0022 | Document register API | CODE_ADDED | PR #30/main code integration review |
| OTU-0023 | Баримтын дугаарлалт, ангилал, дараалал | CODE_ADDED | Unique numbering, concurrency test |
| OTU-0024 | Баримт upload validation | BACKLOG | MIME + magic bytes + size tests |
| OTU-0025 | Quarantine + malware scan (ClamAV) | STATIC_CHECKED | Scanner integration, fail-closed integration tests |
| OTU-0026 | Private file storage (filesystem/S3) | STATIC_CHECKED | Private ACL, encryption, IAM/provider tests |
| OTU-0027 | Баримтын version history | BACKLOG | Version lineage, restore, immutable audit |
| OTU-0028 | Баримт татах/үзэх эрхийн шалгалт | BACKLOG | IDOR, cross-circle, expired-link tests |
| OTU-0029 | Document preview/PDF pipeline | BACKLOG | Isolated rendering, content safety tests |
| OTU-0030 | Хурал товлох, оролцогч/ирц | BACKLOG | CRUD + permission + notification tests |
| OTU-0031 | Хурлын тэмдэглэл, шийдвэр | BACKLOG | Versioned minutes, approval workflow |
| OTU-0032 | Шийдвэрээс даалгавар үүсгэх | BACKLOG | Meeting→task linkage integration test |
| OTU-0033 | Даалгавар, хугацаа, хариуцагч | BACKLOG | Status transitions, overdue rules |
| OTU-0034 | Ажлын тайлан, нотлох баримт | BACKLOG | Report approval/export, audit |
| OTU-0035 | Хуульд нийцэх цахим гарын үсэг | BACKLOG | Qualified provider/legal review, timestamp validation |
| OTU-0036 | Хамтын гэрээний заалтын бүртгэл | BACKLOG | 2025–2027 agreement clause catalogue |
| OTU-0037 | Гэрээний хэрэгжилтийн мониторинг | BACKLOG | Owner, deadline, evidence, reminder test |
| OTU-0038 | Хууль, маргаан, шүүхийн хэрэг | BACKLOG | Confidential case workflow and access test |
| OTU-0039 | ХАБЭА осол/аюулын бүртгэл | BACKLOG | Incident intake, investigation, action log |
| OTU-0040 | Санхүүгийн орлого/зарлага/төсөв | BACKLOG | Double-entry or approved ledger rules, reconciliation |
| OTU-0041 | Гишүүний татвар/шимтгэлийн бүртгэл | BACKLOG | Reconciliation, receipt, privacy controls |
| OTU-0042 | Санхүүгийн тайлан, аудит | BACKLOG | Period close, export, immutable audit |
| OTU-0043 | Гишүүн/тойргийн үндсэн лавлах | BACKLOG | Core employee-only source, 15-circle mapping |
| OTU-0044 | OT Union Hub тусдаа аппын интеграц | BLOCKED | Approved API contract, credentials, consent |
| OTU-0045 | Gmail/mailbox OAuth intake | STATIC_CHECKED | OAuth callback, token encryption, sync tests |
| OTU-0046 | Имэйл ангилал, хүний review queue | BACKLOG | Classification accuracy and approval workflow |
| OTU-0047 | Мэдэгдэл/push/email delivery | BACKLOG | Provider delivery, retries, opt-out |
| OTU-0048 | AI HUB provider integration | BACKLOG | Server-side secrets, quotas, provider failover |
| OTU-0049 | AI хууль/тайлангийн туслах | BACKLOG | Grounded sources, citations, human review |
| OTU-0050 | Analytics/гишүүнчлэлийн оролцоо | BACKLOG | Source-backed metrics, date filters, export |
| OTU-0051 | evlel.mn редакц/контентын workflow | BACKLOG | Editorial roles, approval, legal boundaries |
| OTU-0052 | Voice greeting/music toggle preferences | BACKLOG | User-controlled settings, no autoplay by default |
| OTU-0053 | Alembic migration chain/clean DB test | STATIC_CHECKED | Revision graph + PostgreSQL upgrade/downgrade |
| OTU-0054 | CI, test coverage, build/release gates | BACKLOG | Lint, unit, integration, migration, frontend build |
| OTU-0055 | Render/DNS/HTTPS/backup/monitoring release | BLOCKED | Approved staging/prod smoke test, restore drill |

### 14.5 Энэ 55 мөрийн тайлбар ба засварын журам

1. Дээрх хүснэгтэд CODE_ADDED болон STATIC_CHECKED гэж тэмдэглэсэн нь зөвхөн өмнөх бүртгэлд байгаа нотолгооны түвшинг илэрхийлнэ; тест эсвэл production баталгаа биш.
2. OTU-0001–0005 нь ажлын хяналтын суурь бөгөөд бүх модульд үйлчилнэ.
3. Шинэ шаардлага гарвал 0056-аас цааш дугаарлана. Өмнөх ID-г дахин дугаарлахгүй.
4. Нэг ажлыг хэд хэдэн commit-д хийж болно; бүх commit-ийг нэг ID-д холбоно. Нэг commit хэд хэдэн ID-г хамарвал тус бүрийг заана.
5. Нэг ажлын төлөв өөрчлөгдөх бүрд огноо, нотолгоо, commit, тестийн үр дүнг энэ бүртгэлд шинэчилнэ.
6. Хэрэглэгчийн шаардлага өөрчлөгдвөл хуучин шийдвэрийг устгахгүй; superseded гэж тэмдэглээд шинэ ID/шийдвэртэй холбоно.
7. Энэ register нь одоогийн сэргээх салбарт хөтлөгдөнө. PR #53 draft, production branch, Render, DNS, production DB-д зөвшөөрөлгүй өөрчлөлт хийхгүй.

### 14.6 Дараагийн ажил — заавал мөрдөх дараалал

1. GitHub-ийн бүх нээлттэй PR, branch, commit, issue-г дахин татаж OTU ID-тай тулгах.
2. Энэ нөхөн сэргээсэн 55 мөрийг өмнөх хэрэглэгчийн эх жагсаалт/архивтай тулгаж зөрүүг тэмдэглэх; эх жагсаалт олдвол яг тэр дарааллыг хадгалах.
3. Branch бүрийн unique файлыг ажлын ID-д холбох; аль хэдийн хийсэн ажлыг дахин эхлүүлэхгүй.
4. OTU-0001–0005 хяналтын ажлуудын нотолгоог бүрдүүлж, master index үүсгэх.
5. Дараа нь баримт бичгийн хамгаалалттай upload pipeline-г сонгомлоор нэгтгэх ажлыг OTU-0024–0029-аар үргэлжлүүлэх.


## 15. GitHub PR/branch нөхөн тулгалт — 2026-12-25

Live шалгалтаар 56 branch, 53 PR (#1–#53; #7 байхгүй) олдов. PR-ийн төлөв нь энэ шалгалтын агшин зуурын зураг бөгөөд цааш өөрчлөгдөж болно. Нээлттэй эсвэл Draft PR нь үндсэн салбарт нэгтгэгдсэн гэсэн үг биш.

### 15.1 Нэгтгэгдсэн PR-үүдийн нотолгоо

| PR | Агуулга | Холбох OTU ID | Төлөвийн тайлбар |
|---|---|---|---|
| #49 | Management portal + document/meeting/task/report API | OTU-0006, OTU-0022, OTU-0030–0034 | Merged; PR тайлбарт backend CI ба web mirror workflow pass. Authenticated browser E2E болон production deploy баталгаагүй |
| #48 | Task dashboard summary API | OTU-0006, OTU-0033 | Merged; API ба regression test багтсан |
| #47 | Meeting decision-оос task үүсгэх | OTU-0032, OTU-0033 | Merged; tenant scope, lifecycle, audit, migration/test багтсан |
| #46 | Meeting болон decision tracking | OTU-0030, OTU-0031 | Merged; tenant scope, audit, migration/test багтсан |
| #45 | Audit event tenant scope/order tests | OTU-0021 | Merged; тестийн нэмэлт, audit feature бүхэлдээ дууссан биш |
| #44 | Circle/member API boundary tests | OTU-0015, OTU-0043 | Merged; тестийн нэмэлт, 15 тойргийн production эрхийн баталгаа биш |
| #43 | Document deadline queue terminal-state tests | OTU-0022 | Merged; зөвхөн regression test |
| #42 | Partial OIDC fail-closed tests | OTU-0019 | Merged; live identity provider тохируулсан биш |
| #41 | Management navigation restore | OTU-0006 | Merged; UI навигац, бүх модуль API-тай гэсэн үг биш |
| #40 | API authentication readiness UI | OTU-0013, OTU-0016, OTU-0019 | Merged; login/session bridge баталгаажаагүй |
| #38 | Identity claim validation tests | OTU-0019 | Merged; тест, live IdP биш |
| #34 | Validated identity endpoint | OTU-0013, OTU-0019 | Merged; бодит хэрэглэгчийн login урсгал тусдаа |
| #33 | Mobile-first management portal preview | OTU-0006, OTU-0008, OTU-0009 | Merged; preview UI, production portal биш |
| #32 | Document register + secure ingestion integration | OTU-0022, OTU-0024–0029 | Merged; scanner/provider runtime баталгаа тусдаа |
| #30 | Secure document register API foundation | OTU-0022, OTU-0023 | Merged; API foundation, бүрэн upload/versioning биш |
| #28 | Public news center | OTU-0010, OTU-0051 | Merged; редакцийн workflow тусдаа |
| #23 | Meeting/decision register demo | OTU-0030, OTU-0031 | Merged; demo, дараа нь #46-ийн API workflow-оор өргөжсөн |
| #22 | Render Docker build fix | OTU-0055 | Merged; build засвар, production readiness биш |
| #21 | Backend CI import fix | OTU-0054 | Merged; CI засвар, одоогийн бүх тест ногоон гэсэн үг биш |
| #18 | Document register prototype | OTU-0022 | Merged; prototype, API хувилбаруудаар үргэлжилсэн |
| #17 | Public main website v2 | OTU-0010 | Merged; custom domain/live deploy тусдаа |
| #9 | Public document preview page | OTU-0029 | Merged; private document authorization тусдаа |
| #6 | Database-backed role permission foundation | OTU-0017 | Merged into integration/combined-platform; recovery migration-тай дахин тулгах шаардлагатай |
| #5 | Public website GitHub Pages workflow | OTU-0010, OTU-0055 | Merged; custom domain/HTTPS баталгаа биш |

### 15.2 Нээлттэй PR-үүдийн хяналт

| PR | Агуулга | Холбох OTU ID | Төлөв / эрсдэл |
|---|---|---|---|
| #53 | RBAC permission foundation + ordered migrations | OTU-0017, OTU-0023, OTU-0053 | Open, Draft; merge болоогүй |
| #52 | DB readiness health endpoint | OTU-0055 | Open, Draft; CI/merge/deploy баталгаажаагүй |
| #51 | Main платформыг Render салбарт нэгтгэх | OTU-0001, OTU-0002, OTU-0055 | Open, Draft; 150 commit-ийн divergence, шууд merge хийхгүй |
| #50 | Render API deployment blueprint | OTU-0055 | Open, Draft; staging/prod-д хэрэгжүүлээгүй |
| #39 | API status integration | OTU-0013, OTU-0019 | Open; #40-той давхардлыг шалгана |
| #37 | BFF session security contract | OTU-0019, OTU-0020 | Open; merge болоогүй |
| #36 | Safe management dashboard API client | OTU-0006, OTU-0013 | Open; browser session bridge/IdP шаардлагатай |
| #35 | Live dashboard API contract | OTU-0006 | Open |
| #31 | Quarantine-first scanned PDF ingestion | OTU-0024–0029 | Open; merge болон scanner/storage тест хүлээнэ |
| #29 | Management dashboard concept | OTU-0006 | Open, Draft; #33/#49-тай давхардлыг шалгана |
| #27 | Governance API permission inventory | OTU-0017, OTU-0018 | Open, Draft; enforcement бүрэн биш |
| #26 | RBAC edge-case tests | OTU-0017, OTU-0018 | Open, Draft |
| #25 | Management portal preview | OTU-0006, OTU-0008 | Open, Draft; #33-тай харьцуулна |
| #24 | Public site + admin workspace consolidation | OTU-0001, OTU-0006, OTU-0010 | Open, Draft |
| #20 | Document API deployment foundation | OTU-0022, OTU-0055 | Open, Draft |
| #19 | Document register backend API | OTU-0022 | Open, Draft; #30/#32-тай давхардлыг шалгана |
| #16 | Main website + portal integration | OTU-0010, OTU-0006 | Open, Draft |
| #15 | Mailbox registry and sync | OTU-0045, OTU-0046 | Open, Draft; migration chain-ийг тулгана |
| #14 | Email-linked document classification | OTU-0045, OTU-0046 | Open, Draft |
| #13 | Fail-closed ClamAV provider config | OTU-0025 | Open, Draft |
| #12 | ClamAV daemon scanner adapter | OTU-0025 | Open, Draft |
| #11 | Quarantine-first ingestion lifecycle | OTU-0024–0026 | Open, Draft |
| #10 | Malware scan gate | OTU-0024, OTU-0025 | Open, Draft |
| #8 | Secure inline preview foundation | OTU-0029 | Open, Draft |
| #4 | Responsive management web interface | OTU-0006, OTU-0008 | Open; 146 commit, #49/unified branch-тай ялгааг тулгана |
| #3 | Platform modules integration | OTU-0001–0055 | Open; 300 commit, модуль тус бүрээр diff тулгана |
| #2 | AI HUB foundation | OTU-0048, OTU-0049 | Open, Draft |
| #1 | Dispute/commission/statutory deadlines | OTU-0038, OTU-0039 | Open, Draft |

### 15.3 Нөхөн тулгалтын дүгнэлт

1. Хурал, шийдвэр, даалгаврын API болон management portal-ийн тодорхой хэсэг PR #46–#49-өөр main-д merge болсон. Гэхдээ production login/session, hosting баталгаажаагүй.
2. Document API-ийн суурь PR #30, #32-оор merge болсон. Quarantine-first malware scanning-ийн PR #31 болон #8, #10–#13 нээлттэй; хамгаалалттай upload бүрэн дууссан гэж зарлахгүй.
3. RBAC суурь PR #6 merged боловч enforcement болон migration нэгтгэл бүрэн баталгаажаагүй. PR #53 draft хэвээр.
4. Health readiness #52 болон Render blueprint #50 draft хэвээр. Production readiness бүрэн хангагдсан гэж үзэхгүй.
5. Том интеграцийн PR #3, #4, #24, #51-ийг бүхэлд нь merge хийхгүй; файлын diff, migration, тестээр нь салгаж сэргээнэ.
6. PR бүрийг нэг OTU ажил гэж үзэхгүй. Нэг ажил олон PR-д хуваагдаж болно; нэг PR олон ажлыг хамарч болно. OTU ID нь үндсэн хяналтын нэгж хэвээр.

### 15.4 Дараагийн хэрэгжүүлэлтийн дараалал

- PR #49-өөр main-д орсон meetings/tasks/document UI-ийн recovery branch-д дутуу файлыг compare хийж тогтоох.
- PR #31 болон security PR #8, #10–#13-ын ingestion файлуудыг recovery суурьтай харьцуулах; model/migration dependency-г тусгаарлах.
- PR #6 болон #53-ийн RBAC model/migration-ийг нэг canonical chain болгон тулгах.
- Нэгтгэхээс өмнө CI run, test log, clean PostgreSQL migration test-ийг шалгах.


## 16. File-level compare: portal, document security, RBAC — 2026-12-25

### 16.1 Compare үр дүн

Recovery branch-ийг дараах эхүүдтэй GitHub compare хийв:

| Харьцуулалт | GitHub compare | Үр дүн |
|---|---|---|
| Recovery ↔ feat/connect-task-dashboard-web (PR #49 head) | diverged; head 123 commit ahead, recovery 337 commit ahead | Portal, meetings/tasks, document UI/API болон test файлууд head талд байна. Бүх салбарыг merge хийх боломжгүй; migration болон model давхардалтай |
| Recovery ↔ feature/document-ingestion-quarantine-pipeline (PR #31 head) | diverged; head 111 commit ahead, recovery 337 commit ahead | Ingestion/malware/storage болон document router/model/test файлууд head талд байна. Бүх салбарыг merge хийхгүй |
| Recovery ↔ security/database-rbac-foundation (PR #6 head) | diverged; head 7 commit ahead, recovery 39 commit ahead | authorization.py, authorization_models.py, migration 0020, tests болон enforcement plan-ын өөрчлөлт байна |
| Recovery ↔ main | diverged; head 151 commit ahead, recovery 337 commit ahead | Main-д meetings/tasks, document ingestion, web mirror, identity/deployment docs зэрэг recovery-д байхгүй файлууд байна; blind merge хориглоно |

Commit ahead/behind тоо нь merge-base болон түүхийн ялгааг илэрхийлдэг. Үүнийг шууд шинэ feature-ийн тоо гэж тооцохгүй.

### 16.2 Main салбар дээрх баримт бичгийн хамгаалалтын кодын статик шалгалт

Дараах файлуудыг main branch-аас GitHub fetch хийж эх кодын агуулгыг уншив:
- backend/app/document_ingestion.py — PDF magic header шалгаж quarantine руу хадгалан scanner ажиллуулж, цэвэр болсон тохиолдолд promote хийх service.
- backend/app/malware.py — ClamAV INSTREAM scanner; host тохируулаагүй үед fail-closed алдаа үүсгэх загвар.
- backend/app/storage.py — private storage adapter, StoredObject checksum/size, quarantine/clean object lifecycle.
- backend/app/routers/documents.py — document endpoint-ууд ingestion/scanner/storage adapter ашиглаж буйг батлав.
- backend/app/settings.py — storage backend, private root, max bytes, bucket/region/endpoint, ClamAV host/port/timeout тохиргоо.
- backend/requirements.txt — boto3 болон python-multipart dependency байна.
- backend/tests/test_document_ingestion.py — clean promotion, invalid file, malware/scanner failure зэрэг ingestion tests-ийн эх код байна.
- backend/tests/test_malware.py — ClamAV протоколын fake socket tests-ийн эх код байна.

### 16.3 Шийдвэр

Эдгээр файлыг recovery branch руу одоогоор хуулж оруулахгүй. Учир нь main branch дахь document router, models, schemas, migrations нь recovery дээрх RBAC/mailbox migration 0020–0025 болон одоогийн model-уудтай давхцах/зөрөх магадлалтай. Нэг дор хуулбал migration graph, ORM model, route dependency-г эвдэх эрсдэлтэй.

Сонгосон дараагийн алхам:
1. main болон recovery-ийн models.py, schemas.py, main.py, security.py, migrations 0003–0025-ийг line-by-line тулгах.
2. Нэг canonical migration history үүсгэх, revision ID давхардлыг арилгах.
3. Document ingestion/storage/security service-ийг router-оос тусад нь нэгтгэх.
4. Clean PostgreSQL дээр migration upgrade/downgrade, upload clean/infected/scanner offline, unauthorized download tests ажиллуулах.
5. Тестийн нотолгоо бүрдээгүй байхад TESTED/STAGING_VERIFIED гэж тэмдэглэхгүй.

Энэ удаагийн баталгааны хүрээ: GitHub compare metadata болон эх кодын статик уншилт. Pytest, ClamAV daemon, S3, PostgreSQL, staging, production-д runtime тест хийгдээгүй.

### 16.4 Одоогийн үргэлжлэх цэг

Дараагийн session эхлэхэд эхлээд main/recovery-ийн ORM model + Alembic migration graph-ийн зөрүүг гаргана. Энэ шалгалтын дараа л quarantine pipeline-ийг аюулгүйгээр recovery branch-д сонгомлоор сэргээнэ.


## 17. ORM ба migration graph-ийн зөрүүний аудит — 2026-12-25

### 17.1 Баталгаатай олдсон зөрүү

GitHub-аас main болон recovery branch-ийн файлуудыг шууд уншиж харьцуулахад:

- Main `backend/app/models.py`: 16 ORM class.
- Recovery `backend/app/models.py`: 23 ORM class.
- Main-д байгаа боловч recovery-д байхгүй class: `DocumentRecord`, `DocumentAssignment`, `DocumentNumberSequence`, `Meeting`, `MeetingDecision`, `Task`, `TaskCompletionReport`, `MeetingAttendance`, `MeetingMinutes`.
- Recovery-д байгаа боловч main-д байхгүй class: `DisputeCase`, `DisputeHearing`, `GovernanceMeeting`, `GovernanceDecision`, `GovernanceAttendance`, `DisputeDeadlineEvent`, `Document`, `DocumentPermission`, `GovernanceTask`, signature, circle assignment, membership exit, engagement, safety incident-ийн model-ууд.
- Main schemas.py-д 35, recovery schemas.py-д 61 class байна. Тоо нь зөвхөн class тоолол бөгөөд schema нийцлийн тест биш.
- Main migration folder-д 0001–0011 дугаарласан 11 файл байна.
- Recovery migration folder-д 26 файл байна. Файлын нэршилд `0002` болон `0003` гэсэн давхардсан prefix байна: `0002_audit_events.py` ба `0002_dispute_commission.py`; `0003_documents.py` ба `0003_governance_meetings.py`. Prefix давхардал дангаараа Alembic revision collision гэдгийг батлахгүй; revision/down_revision утгуудыг бүрэн уншиж батлах шаардлагатай.
- Recovery `backend/migrations/env.py` файлд `authorization_models` ижил import хоёр удаа байсныг илрүүлж, нэгийг нь арилгав.

### 17.2 Оруулсан бодит засвар

Файл: `backend/migrations/env.py`
Branch: `recovery/unified-platform-baseline-2026-12-25`
Commit: `9f49925783964662365d532b64df92af14d874af`
Өөрчлөлт: давхар import-ыг нэг мөр болгосон.
Шалгалт: GitHub update API commit амжилттай буцаасан. Энэ нь runtime migration тест амжилттай гэсэн баталгаа биш.

### 17.3 Хориглох шийдвэр

Одоогоор main-ийн model/schema/migration-ийг recovery руу, эсвэл recovery-ийн model/schema/migration-ийг main руу шууд хуулж болохгүй. Model нэр, хүснэгтийн нэр, холбоос, migration history өөр тул өгөгдөл алдах, migration branch үүсэх, API contract эвдрэх эрсдэлтэй.

### 17.4 Дараагийн нарийвчилсан ажил

1. Recovery-ийн 26 migration бүрийн `revision` ба `down_revision` утгыг уншиж DAG байдлаар шалгах.
2. Main-ийн 11 migration-ийн revision graph-ийг гаргах.
3. Хоёр branch-ийн migration-ийн бодит DDL, table/column/index/constraint өөрчлөлтийг харьцуулах.
4. Canonical model set гаргаж, main-д байгаа meeting/task/document API-ууд болон recovery-д байгаа dispute/signature/safety/permission/mailbox модулиудыг нэгтгэх төлөвлөгөө гаргах.
5. Шинэ merge migration эсвэл stamp/branch merge шийдвэрийг clean PostgreSQL дээр туршсаны дараа л гаргах.
6. Өмнөх production DB дээр migration ажиллуулахгүй; эхлээд тусгаарласан test database ашиглах.

Одоогийн баталгааны хүрээ: GitHub source file static inspection, class inventory, migration filename inventory болон нэг давхар import засвар. Alembic revision DAG, DDL parity, PostgreSQL upgrade/downgrade, API integration runtime тест хараахан хийгдээгүй.


## 18. Alembic revision graph — бодит холбоосоор баталгаажуулсан нь

### 18.1 Main branch

Main migration түүх нэг дараалсан шугам байна:

`0001_initial_schema`
→ `0002_audit_events`
→ `0003_document_register`
→ `0004_document_assignments`
→ `0005_document_metadata`
→ `0006_document_number_sequences`
→ `0007_meetings_and_decisions`
→ `0008_tasks`
→ `0009_task_completion_reports`
→ `0010_meeting_attendance`
→ `0011_meeting_minutes`

### 18.2 Recovery branch

Recovery-ийн revision ID-гаар уншсан түүх мөн нэг дараалсан шугам байна:

`0001_initial_schema`
→ `0002_audit_events`
→ `0002_dispute_commission`
→ `0003_governance_meetings`
→ `0004_dispute_deadline_events`
→ `0003_documents`
→ `0005_governance_tasks`
→ `0006_document_reply_link`
→ `0007_document_versions`
→ `0008_document_metadata_acl`
→ `0009_role_assignment_lifecycle`
→ `0010_active_role_grant_unique`
→ `0011_electronic_signatures`
→ `0012_signature_workflow_mode`
→ `0013_signature_integrity_checks`
→ `0014_signature_evidence_participant_fk`
→ `0015_signature_request_expiry`
→ `0016_circle_user_assignments`
→ `0017_member_engagement_events`
→ `0018_membership_exit_requests`
→ `0019_safety_incidents`
→ `0020_database_role_permissions`
→ `0021_permission_catalogue`
→ `0022_mailbox_registry`
→ `0023_mailbox_oauth_state`
→ `0024_mailbox_permission_vocabulary`
→ `0025_document_taxonomy_sequences`

### 18.3 Дүгнэлт

- Recovery-д файлын нэрний дугаар давхардсан боловч шалгасан revision ID-ууд өөр байна. Тиймээс зөвхөн filename prefix давхардсан нь revision collision биш.
- Recovery-ийн `0003_documents` migration нь `0004_dispute_deadline_events`-ээс хамаарч байна. Файлын дугаарын дараалал revision-ийн дараалалтай адил биш.
- Main ба recovery хоёр өөр migration lineage-тэй: main нь `0002_audit_events`-ийн дараа үндсэн document/meeting/task модулиудаар явдаг; recovery нь dispute/governance/documents/signature/permission/mailbox чиглэлээр үргэлжилдэг.
- Иймд хоёр branch-ийн migration-уудыг тус тусад нь хэвээр хадгалаад, нэгтгэхдээ migration graph-ийн хоёр салааг нийтлэг ancestor дээр тулгуурлан нэг merge revision-д нэгтгэх эсэхийг DDL болон ORM dependency audit-ийн дараа шийдэх шаардлагатай.
- Одоогийн шалгалт нь GitHub дахь revision/down_revision утгуудын static inspection. Alembic өөрөө ажиллуулсан graph check биш; бодит PostgreSQL дээр upgrade/downgrade баталгаажаагүй.

### 18.4 Дараагийн ажил

1. Main болон recovery-ийн 0001 initial schema migration-ийн DDL-ийг мөр мөрөөр харьцуулах.
2. Хоёр lineage-д үүсэх table, index, FK, unique constraint давхцал/зөрүүг гаргах.
3. ORM metadata-тай migration state-ийг тулгах.
4. Тусгаарласан PostgreSQL test DB дээр хоёр lineage-ийн цэвэр upgrade болон downgrade-ийг турших.
5. Үүний дараа л canonical merge revision-ийн загварыг батлах.

Статус: revision/down_revision бүх recovery migration (26 файл) болон main migration-ийн 0003–0011 файлуудыг шалгасан; graph нь нэг дараалсан шугам болохыг статик байдлаар тогтоосон. Runtime Alembic verification хийгдээгүй.


## 19. Нийтлэг суурь migration-ийн DDL харьцуулалт

Main болон recovery branch-ийн дараах файлуудыг GitHub-аас шууд татаж харьцуулав:

- `0001_initial_schema.py`
- `0002_audit_events.py`

Үр дүн:
- Хоёр branch-ийн `0001_initial_schema` ижил 5 хүснэгт үүсгэж байна: `tenants`, `circles`, `members`, `user_accounts`, `role_assignments`.
- Шалгасан индексийн нэрс болон FK constraint-ийн тоо ижил байна.
- Хоёр branch-ийн `0002_audit_events` ижил `audit_events` хүснэгт, tenant/time индексүүд, tenant FK үүсгэж байна.
- Энэ нь нийтлэг суурийн DDL ижил байгааг static source comparison-аар батална. Файлын SHA-256 эсвэл Alembic runtime comparison биш.

Нэгтгэхэд хэрэгтэй гол баримт: хоёр lineage нийтлэг ancestor болох `0002_audit_events` дээр ижил суурь schema-тай. Тиймээс боломжит merge төлөвлөгөө нь main-ийн `0003_document_register`–`0011_meeting_minutes` шугам болон recovery-ийн `0002_dispute_commission`–`0025_document_taxonomy_sequences` шугамыг нийтлэг ancestor-аас салаалсан хоёр migration branch байдлаар хадгалах, дараа нь хоёуланг нь хэрэглэсэн merge revision нэмэх хувилбар юм.

Анхаарах зүйл: хоёр салбарын migration-уудын DDL давхцал, хүснэгтийн нэр/constraint collision бүрэн шалгагдаагүй тул merge revision одоогоор үүсгээгүй. Main-ийн 0003–0011 ба recovery-ийн нэмэлт migration-уудыг schema объектын түвшинд тулгах нь дараагийн алхам.

## 20. Recovery ORM — document taxonomy болон sequence загвар нэмэв

2026-12-25-нд `backend/app/models.py` файлд recovery migration 0025-ийн DDL-тай нийцүүлэх зорилгоор хоёр ORM class нэмэв:

- `DocumentCategory` → `document_categories`
- `DocumentNumberSequence` → `document_number_sequences`

Хамрах талбар/constraint:
- DocumentCategory: tenant FK, category code CHECK, tenant/code unique, tenant/id unique, active index, confidentiality, vocabulary version, approval metadata, created_at.
- DocumentNumberSequence: tenant FK, year/direction/next_value CHECK, tenant/year/direction/category_code unique, tenant index, updated_at.

Өөрчлөлт:
- File: `backend/app/models.py`
- Commit: `70956db157315e308e058be844fc9c51fe0b374e`
- Өмнөх blob SHA: `b2dca2eb01b836963b65d7773f99b11eecfb48bb`
- Шинэ blob SHA: `948867f202629369f813ec5ddc2fa1e40dca448a`

Статик шалгалт:
- Alembic env нь `app.models`-ийг импортолдог тул шинэ class-ууд Base.metadata-д бүртгэгдэх бүтэцтэй.
- Migration 0025-ийн хүснэгтийн нэр, талбар, check/unique/index нэрийг эх кодтой тулган загварчилсан.
- Өмнөх main branch-ийн өөр sequence загварыг recovery branch руу шууд хуулж оруулаагүй; recovery migration-ийн canonical bucket key-г хадгалсан.

Хийгдээгүй:
- Python compile/import test.
- SQLAlchemy metadata vs live migration DDL diff.
- PostgreSQL clean upgrade/downgrade.
- Document creation API-г sequence counter-той холбох атомик дугаар олголтын service.
- Өмнө олгосон main sequence дугааруудын өгөгдөл шилжүүлэх migration.

Дараагийн алхам:
1. Model metadata import/compile test.
2. `DocumentCategory` болон `DocumentNumberSequence` schema parity test.
3. Дараа нь mailbox ORM-ийн дөрвөн class-ийг migration 0022/0023-тай тулган нэмэх.
4. Дугаар олголтын canonical service/API-г хуучин main API-гаас тусад нь compatibility plan-тай хэрэгжүүлэх.

Энэ өөрчлөлт нь GitHub source branch дээрх кодын өөрчлөлт. Runtime, staging, production баталгаажуулалт биш. Production DB, Render, DNS-д өөрчлөлт хийгээгүй.

## 21. Mailbox ORM загваруудыг recovery migration-тэй нийцүүлэв

2026-12-25-нд `backend/app/models.py` файлд migration 0022/0023-ын хүснэгтүүдэд зориулсан дөрвөн ORM class нэмэв:

- `MailboxConnection` → `mailbox_connections`
- `MailboxSyncState` → `mailbox_sync_states`
- `ImportedMailMessage` → `imported_mail_messages`
- `MailboxOAuthState` → `mailbox_oauth_states`

### Загварын хамгаалалт
- Mailbox бүр tenant-д харьяалагдана; provider нь одоогоор Gmail гэж хязгаарлагдсан.
- Sync cursor нь mailbox + tenant composite FK-ээр холбогдоно.
- Импортолсон имэйл нь эх mailbox болон тухайн tenant-ийн document-той холбогдоно.
- OAuth state нь зөвхөн state/nonce hash болон PKCE secret reference хадгална. OAuth token, PKCE verifier-ийн бодит нууц утгыг ORM талбарт хадгалахгүй.
- Давхардсан provider message ID, OAuth state hash, sync mode-ийг unique constraint хязгаарлана.

### Өөрчлөлт
- File: `backend/app/models.py`
- Commit: `803e7d1664c17a2830242ed7c893a19fbe8025b8`
- Өмнөх blob SHA: `948867f202629369f813ec5ddc2fa1e40dca448a`
- Шинэ blob SHA: `351091f9873e50a894224cf5b7c2f62173d41818`

### Статик шалгалтын хүрээ
Migration 0022/0023 дахь багана, constraint, index-ийн нэр болон төрлийг эх кодтой тулган ORM загвар гаргасан. Alembic env нь `app.models`-ийг импортолдог тул эдгээр class-ууд metadata-д бүртгэгдэхээр нэг файлд байрласан.

### Хийгдээгүй / анхаарах зүйл
- Python compile болон SQLAlchemy mapper import test хараахан ажиллуулаагүй.
- PostgreSQL дээр migration/metadata parity test хийгдээгүй.
- OAuth callback, Gmail API sync, secret manager холболт, permission enforcement хийгдээгүй.
- Migration 0024-ийн permission vocabulary нь permission grant биш; ямар ч role-д mailbox эрх автоматаар олгоогүй.
- Mailbox-оос орж ирсэн имэйл шууд албан бичиг болохгүй; хүний review/approve процесс шаардлагатай.

Дараагийн алхам: model import/compile test, дараа нь migration parity test. Дараа нь Gmail OAuth болон sync service-ийг permission enforcement-тэй, нууц утгыг secret manager-т хадгалдаг байдлаар тусад нь хөгжүүлнэ.

Энэ commit нь GitHub source кодын өөрчлөлт. Runtime, staging, production баталгаажуулалт биш. Production DB, Render, DNS-д өөрчлөлт хийгээгүй.

## 22. Recovery ORM metadata contract tests нэмэв

2026-12-25-нд `backend/tests/test_recovery_model_metadata.py` тестийн файл нэмэв.

Тестийн хамрах хүрээ:
- Баримт бичгийн ангилал, дугаарлалтын sequence, дөрвөн mailbox ORM хүснэгт metadata-д бүртгэгдсэн эсэх.
- DocumentCategory болон DocumentNumberSequence-ийн баганын бүрдэл, үндсэн CHECK/UNIQUE constraint нэрс.
- Mailbox хүснэгтүүдийн tenant composite FK, provider message ID болон OAuth state unique constraint.
- Бүх бүртгэгдсэн ORM хүснэгтийг тусгаарлагдсан in-memory SQLite schema дээр үүсгэж болох эсэх.

Өөрчлөлт:
- File: `backend/tests/test_recovery_model_metadata.py`
- Commit: `77aaed0f05b994392f5e584332b1f16ff98f5d27`

Хязгаарлалт:
- Энэ commit нь тестийн эх код нэмсэн; тест ажилласан эсвэл pass болсон гэсэн үг биш.
- SQLite metadata create_all нь PostgreSQL migration parity-г орлохгүй.
- Дараагийн шатанд Python test suite ажиллуулж, дараа нь Alembic revision graph болон PostgreSQL clean upgrade/downgrade шалгана.
- Production DB, Render, DNS-д өөрчлөлт хийгээгүй.

## 23. ORM metadata test болон backend CI-ийн бодит үр дүн

2026-12-26-ны байдлаар `77aaed0f05b994392f5e584332b1f16ff98f5d27` commit дээр GitHub Actions-ийн Backend CI ажиллаж дууссан.

CI run:
- Run ID: `51803271340`
- Workflow: `Backend CI`
- Төлөв: `completed`
- Дүгнэлт: `success`
- Job: `test` — бүх алхам амжилттай.

Бодитоор баталгаажсан:
1. Python compile: амжилттай.
2. Pytest: **125 passed in 1.35s**.
3. Alembic revision graph: `alembic heads` амжилттай, ганц head `0025_document_taxonomy_sequences`.
4. Цэвэр SQLite CI database дээр `alembic upgrade head` амжилттай.
5. `alembic downgrade base` амжилттай.
6. Дахин `alembic upgrade head` амжилттай; `alembic current` нь `0025_document_taxonomy_sequences (head)` гэж баталсан.

Энэ нь GitHub Actions-ийн тусгаарлагдсан SQLite орчны баталгаа. PostgreSQL сервер дээрх бодит upgrade, production DB, ORM-vs-PostgreSQL DDL autogenerate diff болон бодит имэйл/OAuth урсгал баталгаажаагүй хэвээр.

Нөлөөлөл:
- Зөвхөн GitHub CI орчин ашигласан.
- Production DB, Render, DNS-д өөрчлөлт хийгээгүй.



## 24. PostgreSQL 16 migration lifecycle CI job нэмэв

2026-12-26-нд .github/workflows/backend-ci.yml workflow-д тусгаарлагдсан PostgreSQL 16 service ашиглах postgres-migrations job нэмэв.

Шалгах дараалал:
1. PostgreSQL 16 контейнерийн health check (pg_isready).
2. Backend requirements суулгах.
3. alembic heads.
4. PostgreSQL дээр alembic upgrade head.
5. alembic current.
6. alembic downgrade base.
7. Дахин alembic upgrade head болон alembic current.

Өөрчлөлт:
- File: .github/workflows/backend-ci.yml
- Commit: 0f7683de36c61602ed04214cf134f4bcbadcbbfa
- GitHub Actions run: 51811853939 (run #1149)
- Бүртгэл шинэчлэх үеийн төлөв: queued — PostgreSQL job-ийн үр дүн хараахан баталгаажаагүй.

Хязгаарлалт:
- Зөвхөн GitHub Actions-ийн түр PostgreSQL CI database-д ажиллана.
- Production PostgreSQL, Render, DNS болон бодит хэрэглэгчийн өгөгдөлд холбогдохгүй.
- PostgreSQL migration lifecycle амжилттай болох нь ORM metadata ба бүх migration DDL бүрэн ижил гэдгийг дангаараа батлахгүй. Дараагийн ажилд metadata diff/autogenerate-ийн гарцыг тусад нь шалгаж, migration-уудаар зориуд үүсгэсэн зөрүүг тайлбарлана.

## 25. OTU-0056 — PostgreSQL document-version tenant key

- Илэрсэн асуудал: PostgreSQL 16 migration run `51811853939` нь `signature_requests` хүснэгтийн `(tenant_id, document_version_id)` гадаад түлхүүрийг үүсгэх үед `document_versions(tenant_id, id)` баганад тохирох UNIQUE constraint байхгүй тул унасан.
- Засвар: `0026_document_version_tenant_key` migration нэмсэн; `DocumentVersion` ORM metadata-д `uq_document_version_tenant_id` constraint-ийг тусгасан.
- Commit: migration `1583342eeb13c9fea80e953721989a750960ddd5`; ORM `d1a88770f53dd89314ec87659f72788bca4abd91`.
- Баталгаажуулалт: засварын дараах Backend CI run `51813259324` queued төлөвтэй; PostgreSQL 16 дээр амжилттай дуусахаас өмнө энэ ажлыг баталгаажсан гэж үзэхгүй.
- Production: Render болон `www.otunion.org` руу deploy хийгээгүй.

## 26. 354 commit-ийн нэмэлт аудит

- `feature/mobile-admin-web` болон `recovery/unified-platform-baseline-2026-12-25` салбарууд diverged төлөвтэй: recovery талд 354 commit ahead, харин feature талд 147 commit ahead.
- Энэ нь 354 тусдаа ажил/модуль гэсэн үг биш. Commit бүрийг файл, модуль, тест, migration болон давхардлаар ангилж байж OTU-0057-аас цааш шинэ ажлууд болгон бүртгэнэ.
- PR #51 нь 121 файл, 8,120 нэмэлт мөртэй draft бөгөөд mergeable=false; шууд нэгтгэхгүй.
- PR #24 нь 13 файл, 1,284 нэмэлт мөртэй draft бөгөөд mergeable=true гэж харагдсан ч кодын аудит, тест, production тохиргооны шалгалтгүйгээр merge хийхгүй.
- Одоогийн ажиллаж буй Render branch-д нөлөөлөх production cutover хийгдээгүй.

## 27. OTU-0056 — Migration compatibility correction

- CI run `51813259324` failed in both SQLite and PostgreSQL for related but distinct reasons: SQLite does not support direct `ALTER TABLE ADD CONSTRAINT`; PostgreSQL rejected the composite FK because the referenced `(tenant_id, id)` key did not exist at the point `0011_electronic_signatures` ran.
- Corrective change: `0007_document_versions.py` now creates `uq_document_version_tenant_id` together with the table, before signature migrations; `0026_document_version_tenant_key.py` now inspects existing unique keys and conditionally adds the constraint using Alembic batch mode for SQLite and PostgreSQL compatibility.
- Commits: `aabc929eb68094121c5f530d9f2768dcf381935a` (0026 compatibility), `78f6467161242252492eea68c7eb7ce20ab5eae5` (0007 initial constraint).
- New Backend CI run: `51814010201`, in progress at the time of this register update. Do not mark complete until both `test` and `postgres-migrations` jobs succeed.
- Production remains unchanged; no Render deploy, domain/DNS change, or production database migration was run.

## 28. OTU-0056 — Signature migration ordering correction

- CI run `51814010201`: backend test/SQLite lifecycle passed; PostgreSQL 16 failed because the `(tenant_id, id)` unique key added in revision 0007 was not guaranteed to exist on the migration ancestry that reaches revision 0011.
- Root cause corrected at the point of use: `0011_electronic_signatures.py` now checks the referenced key and creates it with Alembic batch mode before creating `signature_requests` and its composite foreign key.
- Commit: `edfb1aee732d10ee17533a64ccf06af6646b3c0d`.
- New CI run: `51814170182` (run #1160), queued at register update time.
- Render inspection reconfirmed three active services all deploy from `feature/mobile-admin-web` with auto-deploy enabled. No `www.otunion.org` custom domain was exposed in service configuration; domain mapping still requires separate verification. No production deployment or domain change performed.

## 29. OTU-0057 — Alembic revision identifier length

- CI run `51814440395`: backend test job passed; PostgreSQL 16 migration advanced through signature request/participant creation but failed updating `alembic_version` because revision id `0014_signature_evidence_participant_fk` exceeded the default `VARCHAR(32)` limit.
- Corrected migration revision id to `0014_sig_evidence_participant` (within 32 characters); migration filename remains unchanged and its `down_revision` remains `0013_signature_integrity_checks`.
- Commit: `2c706d4342d6bb4dbb8672aca001e1c627daa3f1`.
- CI result for this commit was not yet returned by the workflow lookup at register update time; PostgreSQL migration is not yet certified.

## 30. OTU-0058 — PostgreSQL migration lifecycle баталгаажуулалт ба revision compatibility

2026-12-26-ны CI run #1173 (51815715222) нь дараах хоёр job-оор бүрэн амжилттай дууссан:
- test: Python compile, pytest, Alembic graph болон clean SQLite lifecycle — success.
- postgres-migrations: PostgreSQL 16 clean upgrade, downgrade base, дахин upgrade — success.

Засварын дараалал:
- 0014 revision ID-г 32 тэмдэгтийн хязгаарт багтаасан.
- 0015_signature_request_expiry.py-ийн down_revision-ийг шинэ 0014_sig_evidence_participant ID-тай нийцүүлсэн.
- 0024_mailbox_permission_vocabulary revision ID-г 0024_mailbox_permissions болгон богиносгож, 0025 migration-ийн parent reference-ийг шинэчилсэн.
- 0026_document_version_tenant_key.py downgrade үед signature_requests хүснэгтийн хамааралтай composite FK-г эхэлж устгадаг болгосон.

Гол баталгаажуулсан засварын commit: 6008b2eb8d8b350ef9e628c908ea81018608a8ab.

CI run ID: 51815715222; run number: 1173; бүх job success.

Хязгаарлалт ба дараагийн алхам:
- Энэ нь GitHub Actions-ийн цэвэр SQLite/PostgreSQL 16 CI орчны баталгаа; production database migration хийгдээгүй.
- Recovery ба Render-д холбогдсон feature/mobile-admin-web салбарууд diverged хэвээр: recovery 369 commit ahead, feature 147 commit ahead.
- Нэгтгэл хийхээс өмнө файлын түвшний collision, API/model нийцэл, frontend build, deploy workflow болон PR-ийн diff-ийг аудитлана.
- Production Render branch, environment, database, DNS болон одоо ажиллаж буй www.otunion.org вебд өөрчлөлт хийгээгүй.
## 31. OTU-0059 — PR overlap audit (51 / 24 / 16)

2026-12-26 audit of open pull requests:
- PR #51: 150 commits, 121 files, +8,120/-17; mergeable=false.
- PR #24: 15 commits, 13 files, +1,284/-0; mergeable=true (open, not merged).
- PR #16: 13 commits, 12 files, +1,127/-3; mergeable=false.
- Shared changed paths: #51/#24 overlap in web/app.js, web/assets/favicon.svg, web/documents.html, web/documents.js, web/index.html, web/styles.css.
- #51/#16 overlap in backend-ci workflow, backend deployment docs, backend Dockerfile, web/index.html.
- #24/#16 overlap in web/admin/app.js, web/admin/index.html, web/admin/innovation.js, web/admin/styles.css, web/index.html.

Decision: do not merge these PRs wholesale. Resolve overlapping web entrypoints, admin assets, Docker/deployment configuration and CI workflows first. PR #24 is mergeable at GitHub metadata level but remains open and overlaps both other PRs; mergeability alone is not an approval.

Production status: no PR merged and no Render production deployment triggered by this audit.
## 32. OTU-0060 — PR #24-ийн функциональ ба аюулгүй байдлын кодын аудит

PR #24-ийн `integration/otunion-unified-platform` салбарын эх кодыг шалгав:
- `web/admin/app.js` дотор хууль зүйн маягт, мэдээлэл хүсэлт, салбарын стратегийн мэдээллийг `localStorage`-д хадгалдаг demo функцүүд байна. Код өөрөө эдгээрийг туршилтын горим, зөвхөн тухайн төхөөрөмжид хадгалагдана гэж анхааруулдаг. Үүнийг production өгөгдөл хадгалалт гэж үзэхгүй.
- AI chat хүсэлт `https://api.otunion.org/api/v1/ai/chat` руу явдаг боловч browser хүсэлтэд Authorization bearer token дамжуулахгүй байна. Backend endpoint-ийн бодит auth хамгаалалтыг тусад нь шалгах шаардлагатай; одоогоор frontend-ээс auth хийгддэг гэж батлах боломжгүй.
- Гишүүдийн лавлахын API хэсэг хэрэглэгчээс API base URL болон access token гараар оруулахыг шаарддаг; энэ нь эцсийн identity/OIDC/MFA шийдэл биш.
- Баримт бичиг үзэх хуудас PDF/PNG/JPG файлыг browser-ийн local object URL-аар үзүүлдэг; серверийн эрхтэй архив, төвлөрсөн хадгалалт биш.
- Мастер бүртгэлийн өөрийнх нь тайлбарт PR-д CI/build болон production deploy баталгаажаагүй, UI харагдах нь backend/auth/data persistence баталгаа биш гэж тэмдэглэсэн.

Үнэлгээ: PR #24 нь UI болон туршилтын ажлын орчны хувьд хэрэгтэй суурь. Гэхдээ localStorage demo, API authentication, member-data authorization, tenant/circle scope, audit trail, server-side document storage, browser security, CI/build баталгааг шийдээгүй тул production-д шууд гаргах боломжгүй.

Шийдвэр: PR #24-ийг бүхлээр нь merge хийхгүй. Давхардсан файлуудыг #51/#16-тай тулгаж, хэрэгтэй UI-г backend auth ба эрхийн загвартай холбож, staging тест хийсний дараа тус тусад нь нэгтгэнэ. Production branch, Render, DNS-д өөрчлөлт хийгээгүй.

## 33. OTU-0061 — PR #51 backend, authorization, storage ба deployment аудит

2026-12-26-ны аудит:
- PR #51: `Integrate main platform modules into Render deployment branch`; base `main`, head `main`, head SHA `7c85174298ee9f2ea9e9903deb1ed530376dfd7c`; open, `mergeable=false`. 121 өөрчлөгдсөн файлтай.
- PR #16 мөн open, `mergeable=false`; backend Dockerfile, backend deployment docs, backend CI workflow зэрэг файлууд PR #51-тэй давхцаж байна. #51/#16-ийг бүхлээр нь нэгтгэхгүй.

Эерэг суурь:
- OIDC JWT баталгаажуулалт нь issuer, audience, JWKS, RS256 болон exp/iat/iss/aud/sub шаарддаг.
- Tenant ID болон role/scope claim-ийг token-оос уншдаг; members endpoint-үүд tenant-аар тусгаарлагдсан.
- Гишүүний жагсаалтад circle_leader-ийн circle_id шүүлтүүр байна; ганцаарчилсан гишүүний уншилтад мөн тойргийн хяналт байна.
- Баримтын storage adapter нь filesystem-ийг зөвхөн development/test-д зөвшөөрч, S3-compatible private bucket, quarantine/clean төлөв, SHA-256 checksum, хэмжээний хязгаарлалт болон malware scan урсгалын суурьтай.
- Document download нь tenant/document/version ownership шалгаж, clean object key шаардаж, download audit event үүсгэдэг.
- Docker image non-root хэрэглэгч ашигладаг; CI workflow compile, pytest, Alembic upgrade болон Docker build алхмуудтай.

Production-д нэвтрүүлэхээс өмнө засах шаардлагатай:
1. **Тойргийн эрхийн зөрүү:** `circle_leader` role-д `tasks:read` болон `tasks:write` өгсөн боловч `tasks.py` жагсаалт, dashboard, task үүсгэх/төлөв өөрчлөх endpoint-үүд зөвхөн tenant-аар шүүж байна; `circle_id`-аар хязгаарлахгүй. Иймээс тойргийн тэргүүлэгчид tenant доторх бусад тойргийн даалгавар, тайланг харах/өөрчлөх эрсдэлтэй.
2. **Баримтын тойргийн хязгаарлалт:** document endpoint-үүд tenant-аар шүүж байгаа ч circle leader-ийн тойргийн түвшний хязгаарлалт харагдсангүй. Мөн `documents:read/write/assign` нь role map-д circle_leader-д өгөөгүй ч IdP scope claim-ээр нэмэлт эрх орж ирэх боломжтой тул backend дээрх объектын түвшний тойргийн шалгалтыг заавал хийх хэрэгтэй.
3. **Хурлын мэдээлэл:** meetings/attendance/minutes endpoint-үүд tenant-аар тусгаарлагдсан; meeting/record түвшний circle scope харагдсангүй. IdP-ээс meetings scope олгогдсон хэрэглэгч тойрог хоорондын өгөгдөлд хүрэх эсэхийг тусгайлан тестлэх шаардлагатай.
4. **Эрхийн загварын бүрэн байдал:** token дахь `roles` ба `scope` claim-ийг IdP дээр зөвхөн эрх бүхий админ олгодог тохиргоо, provisioning, эрх цуцлалт, MFA болон 15 тойргийн бодит хэрэглэгчийн mapping-ийг энэ кодын шалгалтаар баталгаажуулах боломжгүй.
5. **Storage/production тохиргоо:** S3 adapter байгаа нь production bucket private policy, IAM least privilege, backup/restore, retention, malware scanner availability, key rotation болон Render persistent storage тохиргоог батлахгүй. Эдгээр нь environment/staging дээр тусдаа шалгагдана.
6. **CI coverage:** PR #51-ийн backend-ci workflow нь compile, pytest, Alembic upgrade, Docker build хийдэг боловч энэ workflow өөрөө PostgreSQL service/container lifecycle test ажиллуулахгүй. Өмнөх recovery CI-ийн PostgreSQL 16 амжилтыг энэ PR-ийн head commit-д автоматаар хамааруулж болохгүй.

Шийдвэр:
- PR #51-ийн backend нь OIDC, tenant-aware API, document storage, meetings/tasks болон audit-ийн хэрэгтэй суурь агуулж байна.
- Гэхдээ circle-level authorization-ийн зөрүү нь OT UNION-ийн 15 тойргийн нэвтрэх эрхийн баталсан шаардлагад нийцэхгүй тул засвар, negative authorization tests, PostgreSQL CI болон staging verification-гүйгээр production-д гаргахгүй.
- Дараагийн ажил: tasks/documents/meetings/attendance/minutes-д circle ownership болон role scope enforcement нэмэх; tenant/circle cross-access 403/404 тест бичих; PR #16-тай Docker/CI файлын зөрчлийг шийдэх.

Хязгаарлалт: Энэ бол PR diff болон эх кодын статик аудит. GitHub Actions-ийг PR #51 head дээр шинээр ажиллуулаагүй; production Render, database, DNS болон www.otunion.org-д ямар ч өөрчлөлт хийгээгүй.


## 34. OTU-0062 — Circle leader task access fail-closed хамгаалалт

2026-12-26:
- PR #51 backend audit-аар `Task` model нь одоогоор зөвхөн `tenant_id`-тай, `circle_id`-гүй болохыг баталгаажуулав. Ийм бүтэцтэй үед тойргийн тэргүүлэгчид task read/write эрх өгөх нь нэг байгууллагын бусад тойргийн ажлын мэдээллийг ил гаргах эрсдэлтэй.
- Аюулгүй байдлын түр засвар: `require_scope` dependency-д `circle_leader` role-той хэрэглэгчийн `tasks:read` болон `tasks:write` хүсэлтийг 403-оор хаах fail-closed guard нэмэв. Бусад role-ийн task эрх өөрчлөгдөөгүй.
- Тусгаарласан branch: `fix/circle-task-access-guard-2026-12-26`.
- Commit: `b0b9477a3f808961090d6b4281d481fd27f874db`.
- Энэ нь production hotfix биш; branch-ийг Render service-д холбогоогүй, merge хийгээгүй. Commit-д push event-ийн workflow run хараахан илрээгүй.
- Дараагийн бүрэн шийдэл: meetings болон tasks-д authoritative `circle_id` нэмэх migration, шийдвэр/даалгаврын circle ownership inheritance, task completion report-ийн объектын түвшний шалгалт, бусад тойргийн өгөгдөлд хандах negative tests, PostgreSQL CI. Үүний дараа тойргийн тэргүүлэгчийн өөрийн тойргийн task эрхийг хязгаарлагдмал байдлаар сэргээнэ.

Хязгаарлалт: зөвхөн тусгаарласан засварын branch-д нэг файл өөрчилсөн; recovery branch, PR #51, PR #16, production Render, production database, DNS болон www.otunion.org-д өөрчлөлт хийгээгүй.
