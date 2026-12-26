# OT UNION — Нэг үндсэн сайтын аудит

**Огноо:** 2026-12-26  
**Үндсэн домэйн:** https://www.otunion.org/  
**Үндсэн кодын салбар:** `main`  
**Нийтлэх эх үүсвэр:** `web/`  
**Шийдвэр:** Нэг нийтийн нүүр + түүн доторх нэг удирдлагын орчин. Тусдаа хоёр дахь портал үүсгэхгүй.

## 1. Баталгаажсан үндсэн бүтэц

| Зам | Үүрэг | Төлөв |
|---|---|---|
| `web/index.html` | Нийтийн нүүр болон `#workspace` доторх удирдлагын орчин | Үндсэн |
| `web/management-app.js` | Удирдлагын навигаци, ажлын хэсгийн логик | Үндсэн |
| `web/innovation.js` | Нэмэлт 15 ажлын модуль | Үндсэн |
| `web/management.css` | Удирдлагын орчны хэв загвар | Үндсэн |
| `web/management.html` | Хуучин bookmark/link-д зориулсан `#workspace` руу шилжүүлэх redirect | Хадгална |
| `frontend/index.html` болон ижил frontend файлууд | `web/`-ийн deployment mirror | Давхар сайт биш; CI-аар ижил эсэхийг шалгана |
| `.github/workflows/deploy-website.yml` | `main`-аас `web/`-ийг GitHub Pages-д нийтлэх цорын ганц workflow | Үндсэн |

## 2. Өмнөх нүүр/портал хувилбаруудын аудит

### A. `feature/mobile-admin-web` салбар
Энд `frontend/index.html` гэсэн хуучин нийтийн нүүр, `frontend/management-preview.html` болон `frontend/preview.html` гэсэн хоёр удирдлагын preview байна. Эдгээр нь `main`-ийн production нийтлэх эх үүсвэр биш.

Шалгалтаар:
- Хуучин `app.js`-ийн үндсэн view жагсаалт нь одоогийн `web/management-app.js`-тэй ижил.
- Хуучин `innovation.js` нь 12 модультай; одоогийн үндсэн `web/innovation.js` нь үүн дээр баримт бичиг, хурал, ажлын тайлангийн 3 модулийг нэмж нийт 15 модультай.
- Иймээс эдгээр preview нүүрийг үндсэн сайт руу дахин хуулж оруулах шаардлагагүй. Эх кодын салбарыг сэргээх/харьцуулах эх сурвалж болгон хадгална.

### B. `integration/main-site-platform` болон `integration/otunion-mainline-preview`
Эдгээр салбарт `web/admin/index.html`, `web/admin/app.js`, `web/admin/innovation.js` гэсэн тусдаа админ нүүр байна.

Шалгалтаар:
- Тусдаа админ нүүр нь үндсэн системийн удирдлагын орчинтой ижил зориулалттай.
- `app.js`-ийн view-үүд үндсэн `management-app.js`-ийн view-үүдтэй ижил.
- Тус салбарын innovation модуль 12 ширхэг; үндсэн сайт 15 ширхэгтэй.
- Эдгээрийг production-д тусдаа нүүр болгон нийтлэхгүй. Давхардсан интерфэйсийг дахин нэмэхгүй.

### C. `feature/management-dashboard-foundation`
Энэ салбарт `web/dashboard.html` гэсэн тусдаа dashboard концепц байна. Энэ нь үндсэн `main` салбарын нийтлэх эх үүсвэрт байхгүй. Одоогийн нэгтгэсэн удирдлагын орчныг орлох нэмэлт шаардлага нотлогдоогүй тул тусдаа нүүр болгон оруулахгүй.

### D. `integration/combined-platform`, `integration/otunion-consolidation-2026-12-26`, `integration/otunion-unified-platform`
Эдгээр салбарууд олон зуун commit, backend router, schema, migration, test болон баримт бичиг агуулж байна. Эдгээрийг бүхлээр нь `main` руу merge хийх нь эрсдэлтэй. Backend-ийн хэрэгтэй хэсгийг router, model/schema, migration, permission, test, deployment-аар нь тус тусад нь шалгаж байж сонгон нэгтгэнэ. Энэ аудитын хүрээнд эдгээрийг production backend-д бүрэн нэгтгэсэн гэж үзэхгүй.

## 3. Нийтлэх шалгалт

2026-12-26-ны `main` commit: `44fb10ff201813473157d5607cc1c8106d5dc2af`

- `Deploy OT UNION website`: build амжилттай, deploy амжилттай.
- `Check web deployment mirror`: амжилттай.
- Нийтлэх workflow нь зөвхөн `web/` директорыг GitHub Pages-д байршуулна.
- Энэ нь GitHub Actions deployment амжилттайг батална; харин бүх браузер/гар утас дээр live UI болон API өгөгдөл бүрэн ажиллаж байгааг дангаараа батлахгүй.

## 4. Устгах/хадгалах шийдвэр

- Үндсэн `main`-аас нэмэлт админ нүүр, dashboard нүүр нийтлэгдэхгүй.
- `web/management.html` redirect-ийг устгахгүй: хуучин bookmark болон холбоос эвдрэхээс хамгаална.
- `frontend/` mirror-ийг устгахгүй: deployment mirror-ийн нийцлийн CI шалгалт ашигладаг.
- Хуучин preview HTML болон integration салбаруудыг эх кодын түүх, сэргээх боломж болгон хадгална. Эдгээр нь production сайт биш. Эдгээрийг үндсэн нүүр рүү буцаан оруулах эрсдэлийг хаахын тулд давхардсан UI бүхий PR #16, #24, #25, #29-ийг merge хийхгүйгээр хаасан; эх салбаруудыг устгаагүй.
- Давхардсан UI агуулсан хуучин Pull Request-уудыг merge хийхгүй, superseded гэж хааж болно; салбаруудыг устгахгүй.


## 6. Backend integration branch-ийн эхний аудит

`integration/combined-platform` салбар нь зөвхөн нүүрний хувилбар биш. `main`-д хараахан байхгүй дараах backend боломжуудын код агуулж байна: маргаан/комисс, ХАБЭА ослын бүртгэл, цахим гарын үсэг, тойргийн томилгоо, гишүүнчлэлээс гарах хүсэлт, гишүүдийн оролцоо, OT UNION Hub интеграц, AI, өргөтгөсөн эрхийн удирдлага.

Гэхдээ шууд бүхлээр нь нэгтгэх боломжгүй шалтгаан:
- `main`-ийн model-ууд `DocumentRecord`, `Meeting`, `Task` зэрэг нэршилтэй; интеграцийн салбар `Document`, `GovernanceMeeting`, `GovernanceTask` зэрэг өөр загвар ашиглаж байна. Ижил домэйнд давхар хүснэгт/модель үүсгэх эрсдэлтэй.
- Хоёр салбарын migration chain болон schema нь өөр. Интеграцийн салбарт 20 migration байгаа ч production PostgreSQL дээр үндсэн салбарын одоогийн schema-тай нийцэж, upgrade/downgrade баталгаажсан гэж үзэх боломжгүй.
- Интеграцийн салбарын хамгийн сүүлийн шалгалтад Frontend CI амжилттай, demo deployment бүтэлгүй байсан; backend production баталгаажуулалт гэж үзэхгүй.
- Тус салбарын README өөрөө OIDC provider/MFA тохируулаагүй, role assignment scope issuance-тэй холбогдоогүй, database RLS, secure document storage, append-only audit, rate limiting, monitoring, backup/restore болон security review дутуу гэж анхааруулсан.

**Сонгон нэгтгэх дараалал:** маргаан/комисс, ХАБЭА, гарын үсэг, тойргийн томилгоо, membership lifecycle, engagement, AI, Hub integration-ийг тус бүрээр нь main-ийн model/schema/migration/API permission-тэй тулгаж, давхардалгүйгээр шилжүүлэх. Эхлээд тест, PostgreSQL migration lifecycle, tenant/circle authorization баталгаажна. Одоогийн аудитын хүрээнд эдгээрийг production backend-д нэгтгэсэн гэж зарлахгүй.

## 7. Дараагийн техникийн ажил

1. Backend integration салбаруудын давхардалгүй router/model/schema/migration-ийг тус бүрээр аудитлах.
2. OIDC/MFA, role/scope, тойргийн өгөгдлийн тусгаарлалт, audit trail-ийг бодит сервер дээр шалгах.
3. PostgreSQL migration болон production backup/restore-ийг баталгаажуулах.
4. Баримт, хурал, шийдвэр, санхүү, хууль, ХАБЭА, AI модулийн UI/API/өгөгдөл/эрхийн шалгалтыг тус тусад нь хийх.
5. Chrome/Safari дээр `www.otunion.org`-ийн live smoke test хийх.

**Эцсийн зарчим:** Нэг домэйн, нэг нийтийн нүүр, нэг нэвтрэх урсгал, нэг удирдлагын орчин, нэг backend/өгөгдлийн бодлого. Preview болон recovery салбаруудыг production сайттай андуурахгүй.
