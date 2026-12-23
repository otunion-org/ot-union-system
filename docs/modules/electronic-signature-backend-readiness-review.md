# OT UNION цахим гарын үсэг — backend readiness review

**Төлөв:** Кодын одоогийн байдлыг шалгасан техникийн gap review. Энэ баримт нь кодын өөрчлөлт биш.
**Шалгасан branch:** `integration/combined-platform`
**Шалгасан файлууд:** `backend/app/models.py`, `backend/app/routers/documents.py`, `backend/app/main.py`, `backend/app/security.py`, `backend/app/database.py`, `backend/app/schemas.py`, `backend/README.md`.

## 1. Одоогийн баталгаажсан байдал

1. `Document` model нь tenant, баримтын дугаар, чиглэл, гарчиг, байгууллага, хариуцагч, хугацаа, төлөв, тайлбар болон үүсгэсэн этгээдийн subject-ийг хадгалж байна.
2. Documents router нь бүртгэл, жагсаалт, төлөв/эзэмшигчийн өөрчлөлт, түүхийн endpoint-уудтай.
3. Одоогийн Document model-д PDF/object storage key, файл MIME type, byte size, content hash, version number, immutable file reference талбар харагдахгүй.
4. Backend-д OIDC JWT шалгалт болон token scope dependency бий. Гэхдээ scope нь токеноос уншигдаж байгаа; RoleAssignment-тай холбогдсон DB-backed permission enforcement одоогоор байхгүй.
5. Main API router-д signature router холбогдоогүй.
6. README нь identity provider, MFA, secure document storage, encryption/key management, append-only audit, backup/restore зэрэг production хязгаарлалтуудыг тодорхой дурдсан.

## 2. Шийдвэрлэх ёстой blocker

### BLOCKER-01 — Баримтын бодит файл ба immutable version
Гарын үсэг нь зөвхөн Document бүртгэлийн мөрөнд бус, яг ямар файлын яг аль хувилбарт хийгдсэнийг нотлох ёстой. Иймээс дараах бүрдэл хэрэгтэй:
- DocumentFile / DocumentVersion тусдаа entity;
- storage provider-оос үл хамаарах opaque object key;
- MIME type, byte size, SHA-256;
- version number болон created_by/created_at;
- signature request үүссэний дараа version-ийг өөрчлөхгүй байх дүрэм;
- файл татах/үзэх эрхийн шалгалт, malware scan, encryption, retention, backup.

Файлын binary-г PostgreSQL/SQLite хүснэгтэд шууд хийх эсэхийг одоогоор шийдээгүй. Object storage adapter загвар илүү зохистой байж болох ч сонгосон үйлчилгээ, үнэ, мэдээллийн байршил, нууцлалын шаардлагаар шийднэ. Үнэтэй provider сонголт хийхгүй.

### BLOCKER-02 — Эрхийн баталгаажуулалт
- `documents:sign_request`, `documents:sign_own`, `documents:signature_verify` permission-уудыг DB-backed role/permission системд холбох.
- Зурагчийн subject нь хүсэлтэд заасан зурагчтай таарч байгааг батлах.
- Tenant, document version, signer, provider callback бүгд нэг tenant-д хамаарахыг шалгах.
- Бусдын өмнөөс гарын үсэг зурах эрхийг тусгай хууль/дүрмийн шийдвэр, хүчинтэй хугацаатайгаар шалгах.
- Одоогийн token scope дангаар production authorization-д хангалтгүй.

### BLOCKER-03 — Тоон гарын үсгийн provider
- Эрх бүхий үйлчилгээ үзүүлэгч болон сертификатын төрлийг албан ёсны эх сурвалжаар шалгах.
- API/SDK, sandbox, timestamp, certificate chain, revocation шалгалт, callback баталгаажуулалт, SLA болон үнийг баримтаар баталгаажуулах.
- Сонгогдоогүй provider-ийн нэр, endpoint, payload-ийг таамгаар кодлохгүй.
- Private key, PIN, OTP-г OT UNION-д авч хадгалахгүй.

### BLOCKER-04 — Аудитын нотолгооны бүрэн бүтэн байдал
- Signature evidence-ийг энгийн өөрчлөгдөх audit event-тэй андуурахгүй.
- Append-only эсвэл tamper-evident хадгалалт, backup/restore verification, retention/legal hold шаардлагыг тодорхойлох.
- Provider-ийн баталгаажуулсан хариугүйгээр `signed` төлөв тавихгүй.

## 3. Зөв дараалал

1. File storage болон DocumentVersion-ийн архитектур, threat model, мэдээлэл хадгалах бодлогыг батлах.
2. DocumentVersion schema, migration, repository/service layer, тест.
3. Upload/download authorization, MIME/size validation, malware scanning hook, encryption/storage adapter.
4. Hash verification, immutable version rules, version audit tests.
5. DB-backed authorization ба signer identity matching.
6. Үүний дараа SignatureRequest/Participant/Evidence API болон provider adapter.

## 4. Эхний кодын ажлын acceptance criteria

- Нэг Document олон хувилбартай байж болно; хувилбарын дугаар tenant/document хүрээнд давхардахгүй.
- Файл upload хийхэд server талд SHA-256 тооцож хадгална.
- Download хийхдээ tenant ба permission шалгана.
- SignatureRequest үүссэн version-ийг өөрчлөх/устгах боломжгүй.
- Шинэ хувилбар үүсэхэд хуучин version болон hash өөрчлөгдөхгүй.
- Upload тасалдах, hash mismatch, зөвшөөрөлгүй таталт, cross-tenant access тестүүд байна.
- Storage/provider secret код, Git history, frontend bundle-д байхгүй.
- Бүх migration upgrade/downgrade болон CI тестийг шалгаж байж дараагийн шат руу орно.

## 5. Одоогийн дүгнэлт

Цахим гарын үсгийн шаардлагын зураг төсөл болон ажлын backlog байгаа. Харин signature backend, файл хадгалалт, криптограф provider integration хэрэгжээгүй. Одоогийн API-г бодит гарын үсэг цуглуулахад ашиглаж болохгүй. Энэ gap review-ээр дараагийн кодын ажлын эхний суурь нь DocumentVersion + secure file storage гэдгийг тогтоов.
