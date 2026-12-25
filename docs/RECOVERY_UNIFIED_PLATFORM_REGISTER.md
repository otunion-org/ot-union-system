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
