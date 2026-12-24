# OT UNION Backend-ийн кодын аудит ба нэгдсэн салбарт оруулах төлөвлөгөө

**Шалгасан repository:** `otunion-org/ot-union-system`  
**Шалгасан backend эх:** `integration/combined-platform`  
**Зорилтот UI салбар:** `integration/otunion-mainline-preview`  
**Төлөв:** Кодын уншилтад суурилсан аудит; runtime тест, migration execution, production шалгалт хийгдээгүй.

## 1. Гол дүгнэлт

Backend-ийн бодит суурь код `integration/combined-platform` салбарт байна. Энэ нь зөвхөн UI биш: FastAPI, SQLAlchemy, Alembic, OIDC JWT шалгалт, tenant/account загвар, баримт бичиг, хурал/шийдвэр, даалгавар, маргаан, гишүүдийн оролцоо, OT Union Hub интеграц, цахим гарын үсэг, ХАБЭА мэдээллийн API болон тестүүд агуулж байна.

Гэхдээ энэ backend нь одоогийн `main` салбартай нэгтгэгдээгүй. Мөн backend-ийн бүх модуль production-ready гэж үзэх боломжгүй.

## 2. Кодын түвшинд харагдсан боломжууд

| Бүрэлдэхүүн | Кодын нотолгоо | Төлөвийн тайлбар |
|---|---|---|
| API framework | `backend/app/main.py` FastAPI router-уудыг бүртгэдэг | Суурь код байна |
| Identity | `security.py`, `routers/auth.py` OIDC JWKS / JWT шалгалт, идэвхтэй account шалгалттай | Provider тохиргоо хийгдээгүй бол protected API 503 fail-closed |
| Tenant isolation | Tenant ID-г API query-д ашигласан, нийлмэл FK болон isolation тестүүд бий | DB RLS болон бүрэн security review дутуу |
| Баримт бичиг | `routers/documents.py`, document version / ACL migration-ууд | Код байгаа; UI болон API интеграц баталгаажаагүй |
| Хурал, шийдвэр | `routers/governance_meetings.py` | Код байгаа |
| Даалгавар | `routers/governance_tasks.py` | Код байгаа |
| Цахим гарын үсэг | `routers/signatures.py`, signature migration-ууд | Workflow/evidence код байгаа; Монголын хуульд нийцсэн эрх бүхий үйлчилгээтэй холболт баталгаажаагүй |
| ХАБЭА | `routers/safety_incidents.py` | Хязгаарлагдмал мэдээллийн scope шаарддаг код байна |
| Маргаан | `routers/disputes.py` | Код байгаа |
| AI | `routers/ai.py`, `ai_agents.py` | API суурь байна; өгөгдөл хамгаалалт, эх сурвалжийн баталгаажуулалт, production тохиргоо тусад нь шалгана |
| OT Union Hub | `routers/hub_integration.py` | Холболтын код байна; бодит endpoint/token болон синхрончлол баталгаажаагүй |

## 3. Илэрсэн чухал эрхийн зөрүү

`backend/app/authorization.py` файлд DB-ийн `RoleAssignment` + `RolePermission` + `Permission` ашиглан эрх тооцох `require_permission()` dependency байна.

Гэвч шалгасан үндсэн router-уудын endpoint-үүд `require_permission()` биш, ихэвчлэн `require_scope()` ашиглаж байна. Жишээ нь:
- `routers/documents.py`
- `routers/governance_meetings.py`
- `routers/safety_incidents.py`

Иймд DB role-to-permission загвар байгаа ч бүх API endpoint-д бодитоор enforcement хийгдсэн гэж хэлж болохгүй. JWT scope нь endpoint-ийн гаднах хязгаар хэвээр байгаа бөгөөд role assignment, circle assignment, record classification-тай уялдсан бүрэн шийдэл шаардлагатай.

`members.py` дотор тойргийн assignment болон зарим role-based тусгай шалгалтууд тусдаа байна. Энэ нь бусад router-уудад ижил түвшний хамгаалалт байгаа гэсэн баталгаа биш.

**Release blocker:** эрхийн каталог, role mapping-ийг эрх бүхий байгууллага баталж, endpoint бүрт server-side permission + resource scope шалгалтыг холбож, tenant/circle cross-access тестүүдийг ажиллуулах хүртэл бодит гишүүний болон эмзэг мэдээлэл оруулахгүй.

## 4. Migration ба интеграцийн эрсдэл

`integration/combined-platform` салбарын migration сан нь олон домэйны migration агуулна. Жагсаалтад ижил дарааллын дугаартай өөр нэртэй migration-ууд (жишээ нь `0002_*`, `0003_*`) байна. Энэ нь өөрөө алдаа гэдгийг нотлохгүй боловч Alembic-ийн `revision/down_revision` граф, олон head байгаа эсэх, upgrade/downgrade ажиллах эсэхийг бодит орчинд шалгах шаардлагатай.

UI PR #25-ын салбарт backend-ийг шууд бүхлээр нь хуулж тавих, эсвэл migration-уудыг шалгалтгүй нэгтгэхгүй. Эхлээд нэг canonical backend branch сонгож, migration graph болон бүх тестийг ажиллуулна.

## 5. Нэгдсэн платформд оруулах аюулгүй дараалал

1. `main` дахь одоогийн backend болон `integration/combined-platform` backend-ийн commit/file diff-ийг бүрэн харьцуулах.
2. Backend-ийн нэг canonical эх салбарыг сонгож, бусад feature branch-уудын хэрэгтэй өөрчлөлтийг зөвхөн diff-ээр нэмж авах.
3. Alembic-ийн revision graph-ийг шалгах: ганц head эсэх, бүх down_revision шийдэгдсэн эсэх, upgrade/downgrade тест.
4. Python test suite болон security tests-ийг CI дээр ажиллуулах; зөвхөн static JS CI-г backend CI гэж тооцохгүй.
5. Endpoint бүрийн permission inventory гаргаж, `require_permission` ба circle/resource ACL-ийг бүрэн холбох.
6. OIDC provider-ийг сонгож test tenant, fake member data ашиглан нэвтрэлт, эрх, MFA, session/token lifecycle шалгах.
7. Admin UI-г зөвхөн баталгаажсан API contract-аар холбох; frontend-д нууц түлхүүр хадгалахгүй.
8. Нөөцлөлт/сэргээх, monitoring, rate limiting, file malware scanning/quarantine, encryption/key management болон incident response-ийг баталгаажуулах.
9. Security review ба эрх бүхий release approval-ын дараа л staging, дараа нь production.

## 6. Шууд хийхгүй зүйлс

- Backend branch-ийг `main` руу шууд merge хийхгүй.
- Migration-ийг production database дээр туршилтгүй ажиллуулахгүй.
- OIDC issuer/audience/JWKS тохиргоог зохиомлоор бөглөхгүй.
- Бодит гишүүний мэдээлэл, осол/эрүүл мэндийн баримт, маргааны нотлох баримтыг туршилтад ашиглахгүй.
- Цахим гарын үсгийн API кодыг хуульд нийцсэн гарын үсгийн үйлчилгээ гэж зарлахгүй.
- UI-д байгаа модуль бүрийг backend бүрэн дууссан гэж тэмдэглэхгүй.

## 7. Дараагийн кодын ажил

Эхний хэрэгжүүлэх ажил нь **API permission enforcement ба admin UI-ийн API contract** байна. Үүний өмнө backend branch-ийн migration graph болон одоогийн CI-г бодитоор ажиллуулж баталгаажуулах шаардлагатай. Кодын уншилтын аудит дангаараа энэ шалгуурыг хангахгүй.


## 8. CI баталгаажуулалтын шинэчлэл — 2026-12-25

Дээрх аудитын эхний хувилбарт runtime тест болон migration execution баталгаажаагүй гэж тэмдэглэсэн байсан. Үүнийг дараах GitHub Actions үр дүнгээр шинэчилж байна.

- Backend CI run: [51411883862](https://github.com/otunion-org/ot-union-system/actions/runs/51411883862)
- Шалгасан commit: `1bdfab65ee49acfbaf2cd8e45a98a16924f8f05b` (`integration/combined-platform`)
- Үр дүн: `success`
- Амжилттай алхмууд: dependency install, Python compile, `pytest -q`, Alembic `heads`, SQLite дээр `upgrade head`, `current`, `downgrade base`, дахин `upgrade head`, `current`.

Энэ нь тухайн commit-ийн CI орчинд backend тестүүд болон SQLite migration lifecycle амжилттай байсныг нотолно. Production PostgreSQL дээрх migration, бодит OIDC provider, гадаад интеграц, гүйцэтгэл болон security penetration test-ийг орлохгүй.

Мөн `integration/combined-platform` салбарын 16 router файлыг endpoint dependency-ийн түвшинд уншиж шалгахад шалгасан router-ууд `require_scope()` ашиглаж байгаа бөгөөд `require_permission()` хэрэглэсэн дуудлага олдоогүй. Энэ нь role/permission DB загварын dependency одоогоор эдгээр router endpoint-д холбогдоогүй байгааг илтгэнэ. Дараагийн release blocker хэвээр.

**Статусын өөрчлөлт:** migration graph/lifecycle болон тухайн commit-ийн CI тестийн шалгуур — CI дээр баталгаажсан. DB role permission enforcement, resource/circle ACL бүрэн эсэх — баталгаажаагүй, засвар шаардлагатай.
