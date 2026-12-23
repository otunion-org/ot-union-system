# Баримт бичгийг систем дотроос шууд үзэх — хэрэгжүүлэлтийн суурь

**Төлөв:** хэрэгжүүлэлтийн шаардлага ба аюулгүй байдлын суурь; production preview хараахан идэвхжээгүй.  
**Салбар:** `documents/inline-preview-foundation`  
**Зорилго:** эрхтэй хэрэглэгч баримт бичгийг татаж авахгүйгээр OT UNION дотор нээж унших; шаардлагатай үед тусдаа эрхээр татах.

## 1. Хэрэглэгчийн туршлага

- Баримтын жагсаалт бүрт **“Шууд үзэх”** үйлдэл байна.
- PDF баримт системийн дотор хуудас, томруулах, хайх, хэвлэх боломжтой viewer-д нээгдэнэ.
- Зураг (PNG/JPEG) аюулгүй preview хэлбэрээр нээгдэнэ.
- DOC/DOCX/XLS/XLSX/PPT/PPTX зэрэг Office файлыг эх хувиар нь browser-д шууд render хийхгүй. Зөвшөөрөгдсөн тусгаарласан хөрвүүлэгчээр PDF preview үүсгэж, эх файл ба preview-ийн hash/version холбоосыг хадгалсны дараа үзүүлнэ.
- Preview болон татах эрхийг тусад нь шалгана. “Шууд үзэх” эрх нь “Татах” эрхийг автоматаар олгохгүй.
- Гар утасны дэлгэцэд тохирсон, Монгол хэлтэй viewer; хуудасны тоо, хувилбар, бүртгэлийн дугаар, нууцлалын ангилал харагдана.

## 2. Одоогийн баталгаажсан суурь

- Document router нь бүртгэл, эрхийн ACL, хувилбарын metadata endpoint-уудтай.
- DocumentVersion нь одоогоор хувилбарын metadata-г өгдөг; файлын байтыг HTTP-ээр өгөх content endpoint байхгүй.
- LocalPrivateStorage adapter байгаа боловч HTTP route-д холбогдоогүй.
- Хадгалалтын үйлчилгээ, malware scanning, production object storage, бүрэн database-backed authorization одоогоор production-д бэлэн гэж үзэх боломжгүй.

Иймээс энэ PR нь аюулгүй preview-ийн шаардлага, API гэрээ, release gate-ийг тогтооно. Бодит баримтын content endpoint-ийг одоо нээлттэй болгохгүй.

## 3. Зорилтот API гэрээ

- `GET /documents/{document_id}/versions/{version_id}/preview` — preview metadata болон богино настай, тухайн хэрэглэгч/tenant/version-д хязгаарласан stream ticket эсвэл authenticated stream.
- `GET /documents/{document_id}/versions/{version_id}/content` — зөвхөн `download` эрхтэй үед эх файлыг татах.
- `GET /documents/{document_id}/versions/{version_id}/preview/content` — зөвхөн `preview` эрхтэй үед урьдчилан шалгасан PDF/зураг stream хийх.
- Эдгээр бүх endpoint нь tenant ownership, баримтын ACL, хугацаа дууссан/цуцалсан эрх, идэвхтэй version, malware scan төлөв, SHA-256 integrity-г шалгана.
- ID таахад эрх олдохгүй; version ID нь нэвтрэх эрх биш.

## 4. HTTP болон browser хамгаалалт

Preview stream:
- PDF/PNG/JPEG зэрэг allowlist MIME төрөл; MIME-г өргөтгөлөөс таамаглахгүй, bytes/signature болон scan үр дүнгээр баталгаажуулна.
- `Content-Disposition: inline` зөвхөн preview хувилбарт; эх файлд `attachment`.
- `X-Content-Type-Options: nosniff`, restrictive CSP, `Cache-Control: private, no-store`, `Referrer-Policy: no-referrer`.
- HTML, SVG, XML, executable, macro-enabled, archive файлыг шууд inline render хийхгүй.
- Range request зөвхөн зөвшөөрөгдсөн stream handler-аар; tenant болон ACL шалгалтыг хүсэлт бүрт хийнэ.
- Public bucket, permanent public URL, shared unauthenticated link ашиглахгүй.
- Preview-ийн event-д actor, tenant, document/version, timestamp, outcome бүртгэнэ; баримтын агуулгыг audit log-д хуулбарлахгүй.

## 5. Preview ба татах эрхийн ялгаа

| Үйлдэл | Шаардлагатай эрх |
|---|---|
| Жагсаалт харах | documents:read + document read ACL |
| Шууд preview | documents:read + тусгай preview ACL |
| Эх файл татах | documents:read + download ACL |
| Хувилбар нэмэх | documents:write + write ACL |
| Эрх олгох/цуцлах | тусгай ACL удирдах эрх |

Эцсийн permission code болон role mapping нь хорооны баталсан эрхийн матрицаар шийдэгдэнэ. Энэ баримт өөрөө хэнд ч эрх олгохгүй.

## 6. Хэрэгжүүлэх дараалал

1. Хорооны нууцлалын ангилал, preview/download эрхийн бодлогыг батлах.
2. Database-backed authorization enforcement болон audit event-ийн хамгаалалтыг дуусгах.
3. Private object storage, encryption, backup/restore, retention, malware scan provider-ийг сонгон турших.
4. DocumentVersion content metadata, storage adapter, upload quarantine/promote lifecycle-г migration ба тесттэй хэрэгжүүлэх.
5. PDF/image preview stream endpoint, content hash verify, tenant/ACL tests хийх.
6. Office-to-PDF хөрвүүлэлтийг тусгаарласан worker/container-д хэрэгжүүлэх; хөрвүүлэгчид production файл өгөхөөс өмнө security review хийх.
7. Mobile-first viewer UI, preview loading/error states, version indicator, access denied UX нэмэх.
8. Security review, penetration tests, backup/restore test, legal/privacy review-ийн дараа л production rollout хийх.

## 7. Заавал шалгах тестүүд

- Зөвшөөрөлтэй хэрэглэгч зөвхөн өөрийн tenant болон баримтыг preview хийнэ.
- Өөр tenant-ийн document/version ID ашиглахад 404/403 буцаана.
- Read/preview эрх цуцлагдсан эсвэл хугацаа дууссан бол preview хаагдана.
- Preview эрхтэй боловч download эрхгүй хэрэглэгч эх файлыг татаж чадахгүй.
- Scan pending/failed/quarantined файлыг preview хийхгүй.
- MIME spoofing, polyglot, oversized, malformed PDF, path traversal, range abuse туршилт.
- SHA-256 mismatch бол content өгөхгүй, security event үүсгэнэ.
- Cache болон browser history-д нууц баримтын байт үлдээхгүй.

## 8. Release gate

Энэ суурь баримт нь production feature асаах зөвшөөрөл биш. Бодит content route, upload route, public link эсвэл sample real-member documents-ийг security gates дуусахаас өмнө нээхгүй. CI pass, code review, authorization review, storage/scan configuration, operational backup, эрхийн матрицын баталгаа бүгд шаардлагатай.
