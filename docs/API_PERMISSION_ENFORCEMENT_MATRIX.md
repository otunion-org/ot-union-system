# OT UNION API эрхийн матриц ба засварын дараалал

**Зорилтот backend:** `integration/combined-platform`  
**Аудитын commit:** `1bdfab65ee49acfbaf2cd8e45a98a16924f8f05b`  
**Баримтын төлөв:** Кодын уншилтад суурилсан ажлын матриц. Энэ нь эрх олгосон шийдвэр биш бөгөөд production тохиргоо биш.

## 1. Гол зарчим

API-ийн хамгаалалт гурван тусдаа шалгууртай байна:

1. **Identity:** OIDC token хүчинтэй, хэрэглэгч болон tenant идэвхтэй.
2. **Action permission:** тухайн үйлдлийг хийх эрхийг tenant-ийн идэвхтэй RoleAssignment + RolePermission-оор шалгах.
3. **Resource scope:** тухайн баримт, гишүүн, тойрог, осол, маргааны бичлэгт хандах эрхтэй эсэхийг тухайн объект дээр шалгах.

JWT scope нь зөвхөн нэмэлт outer boundary байна; дангаараа байгууллагын эрх олгох ёсгүй. Unknown permission бол deny-by-default.

## 2. Router-ийн шалгалтаар илэрсэн scope-ууд

| Модуль | Одоогийн JWT scope | DB permission-д шилжүүлэх санал | Нэмэлт объектын хязгаар |
|---|---|---|---|
| Баримт бичиг | `documents:read`, `documents:write`, `documents:acl_manage` | ижил кодын action permission | Баримтын ACL: read/write/approve/download; tenant |
| Хурал, шийдвэр | `governance:read`, `governance:write`, `governance:decisions:write` | ижил код | Хурал/шийдвэрийн tenant болон эрх бүхий байгууллага |
| ХАБЭА | `safety:read`, `safety:report`, `safety:manage` | ижил код | `safety:read_restricted`-ийг мөн DB permission болгох; confidential бичлэг тусгай ACL |
| Маргаан | `disputes:read`, `disputes:write`, `disputes:hearings:write`, `disputes:deadlines:write` | ижил код | Комиссын томилгоо, кейсийн тусгай ACL, tenant |
| Гишүүд | `members:read:self`, `members:read`, `members:write` | ижил код | Өөрийн бүртгэл / идэвхтэй тойргийн assignment / төвийн удирдлагын эрх |
| Тойрог | `circles:read`, `circles:write` | ижил код | Зөвхөн тухайн tenant-ийн тойрог |
| Тойргийн томилгоо | `circles:read`, `circles:write` | тусдаа `circles:assign` санал болгоно | Томилгоо хийх эрх бүхий албан тушаал, хугацаа |
| Албан тушаал/үүрэг | `roles:read`, `roles:write` | ижил код | Эрх олгогчийн authority reference; өөрийн эрхийг өөрөө нэмэхийг хориглох |
| Гарын үсэг | `documents:sign_request`, `documents:read`, `documents:sign_own`, `documents:signature_verify` | ижил код | Гарын үсэг зурагчийн identity, баримтын hash, итгэмжлэгдсэн үйлчилгээ |
| Даалгавар | `governance:read`, `governance:tasks:write`, `governance:tasks:review` | ижил код | Хариуцагч, хурал/шийдвэртэй холбогдсон хүрээ |
| Оролцоо/арга хэмжээ | `engagement:read:self`, `engagement:events:write`, `engagement:events:review`, `engagement:reports:read` | ижил код | Хувийн мэдээлэл болон тайлангийн хүрээ |
| Hub интеграц | `integrations:read` | ижил код | Service identity, зөвшөөрөгдсөн endpoint, зөвхөн шаардлагатай scope |
| Аудит | `audit:read` | ижил код | Аудитын бичлэг өөрчлөхгүй; зөвхөн эрх бүхий хяналт |
| Гишүүнчлэлээс гарах | `membership:exit:request`, `membership:exit:review` | ижил код | Хүсэлт гаргагч өөрийн хүсэлт; хянагч тусдаа эрхтэй |
| AI | `ai:use` | ижил код | AI-д дамжуулах өгөгдлийн ангилал, tenant тусгаарлалт, лог/retention |

Дээрх нь router-ийн эх кодоос илэрсэн scope-ийн нэрсийг permission каталогийн санал болгож буй кодтой тааруулсан. Энэ нь role-уудад эдгээр эрхийг автоматаар олгох заавар биш.

## 3. Аюулгүй шилжилтийн дараалал

1. Хорооны дүрэм, сонгуульт албан тушаал, батлагдсан эрх олгох шийдвэр дээр тулгуурлан role/permission матрицыг эрх бүхий байгууллагаар батлуулах.
2. Permission каталогийг migration/seed-ээр оруулах; давтан ажиллуулахад аюулгүй, өөрчлөлтийн audit мөртэй байх.
3. RolePermission олголтыг баталгаажсан `authority_ref`-тэй холбох; эрхийг өөрөө өөртөө олгох, өөрийн эрхийг өргөтгөхийг хориглох.
4. Endpoint бүрийн scope-ийг DB permission шалгалттай давхар холбох; зөвхөн нэг модуль дээр туршилтаар эхлэх.
5. Өмнөх хэрэглэгчдийн JWT scope байгаа ч DB role grant байхгүй үед хандалт 403 болох fail-closed шилжилтийн төлөвлөгөө гаргах. Эхлээд test tenant дээр role assignment-уудыг урьдчилан үүсгэж, буцаах хувилбарыг бэлдэх.
6. Cross-tenant, cross-circle, revoked/expired role, inactive account, restricted incident, revoked document ACL, privilege escalation, өөрийн эрх өөрчлөх зэрэг сөрөг тест нэмэх.
7. Бүх router дээр ижил middleware/permission dependency-г хэрэгжүүлж, хуучин scope dependency-г зөвхөн нэмэлт давхарга болгох.
8. PostgreSQL дээр integration тест, migration, backup/restore, security review дууссаны дараа staging руу гаргах.

## 4. Одоо шууд өөрчлөхгүй байгаа зүйл

Permission-ийн нэрсийг кодод хараад хорооны дарга, нарийн бичгийн дарга, тэргүүлэгч, тойргийн ахлагч зэрэг албан тушаалд автоматаар эрх оноох нь зохисгүй. Эрх олгох матриц нь байгууллагын дүрэм, хурлын шийдвэр, томилгооны баримтаар баталгаажих ёстой. Тиймээс энэ өөрчлөлтөөр production API-ийн одоогийн нэвтрэлтийг гэнэт хаах кодын өөрчлөлт хийгээгүй.

## 5. Баталгаажуулалтын шаардлага

- Хэрэглэгч tenant-д идэвхгүй эсвэл account идэвхгүй бол бүх protected endpoint татгалзах.
- RoleAssignment хүчингүй болсон/хугацаа дууссан бол permission татгалзах.
- Tenant A хэрэглэгч Tenant B-ийн объектод хандахад 404/403.
- Тойргийн ахлагч зөвхөн идэвхтэй томилогдсон тойргийн гишүүдийг харах.
- `safety:read` дангаараа confidential ослын дэлгэрэнгүйг нээхгүй.
- Баримтын read grant цуцлагдмагц жагсаалт, дэлгэрэнгүй, хугацааны summary-оос алга болох.
- `roles:write` хэрэглэгч өөртөө эсвэл эрх олгогчоос дээгүүр эрх олгож чадахгүй.
- Бүх татгалзсан sensitive access үйлдэл аудитын мөртэй байх боловч логт нууц мэдээлэл бичихгүй.

## 6. Төлөв

- Router-уудын одоогийн scope dependency inventory: **кодын уншилтаар хийгдсэн**.
- Backend CI болон Alembic SQLite lifecycle: commit `1bdfab65ee49acfbaf2cd8e45a98a16924f8f05b` дээр амжилттай.
- Role/permission dependency бүх endpoint-д холбогдсон эсэх: **үгүй / баталгаажаагүй**.
- Албан тушаалын эрхийн матриц: **байгууллагын баталгаажуулалт шаардлагатай**.
- Production ашиглалт: **зөвшөөрөөгүй**.
