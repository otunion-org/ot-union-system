# OT UNION — хувийн баримт бичгийн хадгалалтын загвар

Төлөв: хэрэгжүүлэлтийн өмнөх техникийн шаардлага. Энэ баримт нь файл upload/download функцийг идэвхжүүлэхгүй.

## 1. Аюулгүй байдлын зарчим

- Баримтын бинар файл нь public GitHub repository, GitHub Pages, вебийн `web/` хавтас, frontend bundle, эсвэл нийтэд нээлттэй URL-д хэзээ ч хадгалагдахгүй.
- Зөвхөн private object storage bucket/container ашиглана. Public access, anonymous listing болон public ACL-ийг provider түвшинд хаана.
- API нь хэрэглэгчийн өгсөн object key, bucket, URL, checksum-д итгэхгүй. Object key-г сервер криптографийн санамсаргүй утгаар үүсгэнэ.
- Бүх хүсэлт OIDC access token, tenant, scope болон баримтын ангиллын эрхийг сервер талд дахин шалгана.
- Хадгалалтын credential-ийг зөвхөн secret manager/environment-д байрлуулна. Репозиторт түлхүүр, token, нууц үг оруулахгүй.

## 2. Upload урсгал

1. Хэрэглэгч `documents:write` эрхтэй эсэх болон тухайн tenant-ийн баримтад хандах эрхийг шалгана.
2. API upload session үүсгэж, баримт/хувилбарын төлөвийг `pending_upload` болгоно.
3. Файлын хэмжээ, өргөтгөл, MIME төрлийг allowlist-аар шалгана. Өргөтгөл ба MIME-г дангаар нь итгэмжлэхгүй; magic bytes болон бодит форматыг шалгана.
4. Файлыг quarantine төлөвтэй private bucket-д байршуулна. Object key нь tenant ID-г ил гаргахгүй, серверийн үүсгэсэн opaque ID байна.
5. SHA-256 checksum сервер талд тооцно. Malware scan болон archive/decompression хамгаалалтыг ажиллуулна.
6. Scan амжилттай, checksum баталгаажсан үед л `available` болгоно. Алдаа/сэжигтэй файл `rejected` эсвэл `quarantined` хэвээр байна.
7. Метадата, хувилбар, checksum, scan төлөв болон audit event-ийг транзакцтай уялдуулна. Object storage ба SQL хоёрын хоорондын тасалдлыг нөхөх retry/cleanup job шаардлагатай.

## 3. Download урсгал

1. API хэрэглэгчийн token, `documents:read` scope, tenant, баримтын ангилал, төлөв, тухайн объектын хамаарлыг шалгана.
2. Зөвшөөрөгдсөн үед л сервер богино хугацааны signed URL (зорилтот хугацаа 60 секундээс ихгүй) эсвэл API streaming endpoint олгоно.
3. Signed URL нь зөвхөн тухайн object, зөвхөн унших эрхтэй, богино хугацаатай байна. URL-г audit log, analytics, browser history-д шаардлагагүйгээр хадгалахгүй.
4. Download амжилттай эхэлсэн үйлдэлд баримтын ID, хувилбар, actor, tenant, цаг, үр дүнг audit хийнэ. Нууц файл, URL, token-ийг audit payload-д бичихгүй.
5. Нууцлалын ангиллаас шалтгаалан `Content-Disposition: attachment`, `X-Content-Type-Options: nosniff`, зөв MIME болон cache-control тохируулна.

## 4. Өгөгдлийн загварт шаардагдах нэмэлт төлөв

Файлтай хувилбарт дараах сервер удирддаг талбарууд шаардлагатай:
- `storage_provider`, `storage_object_key` — public URL биш.
- `upload_status` — `pending_upload | quarantined | scanning | available | rejected | deleted`.
- `detected_mime_type`, `size_bytes`, `checksum_sha256`.
- `scan_engine`, `scan_result`, `scanned_at`.
- `uploaded_by`, `uploaded_at`, `deleted_at` болон устгалын үндэслэл.

Хэрэглэгч эдгээр талбарыг request body-оор шууд тохируулах боломжгүй. Файл бүр tenant болон document/version-той composite холбоосоор холбогдоно.

## 5. Эрхийн загвар

Эхний хувилбарын scope:
- `documents:read` — тухайн tenant-ийн ангиллын бодлогын хүрээнд метадата, хувилбар харах.
- `documents:write` — шинэ баримт, хувилбар, upload session үүсгэх.
- `documents:download` — файлыг татах тусгай эрх.
- `documents:manage` — ангилал, хадгалалтын хугацаа, legal hold зэрэг хязгаарлагдмал удирдлага.

Scope нь дангаараа хангалтгүй: tenant, объектын эзэмшил, ангилал, хэрэглэгчийн role/assignment болон тухайн баримтын workflow-г хамтад нь шалгана. Бүх lookup tenant-аар хязгаарлагдсан байна.

## 6. Хадгалалт, устгал, аудит

- Encryption in transit (TLS) болон at-rest encryption; боломжтой бол байгууллагын удирддаг KMS key.
- Versioning болон object lock/WORM-г хууль, гэрээ, хадгалалтын бодлогоор баталгаажуулсны дараа сонгоно.
- Backup ба restore туршилт, lifecycle policy, legal hold, retention schedule-ийг баталж байж бодит баримт оруулна.
- Устгал нь зөвшөөрөл, хадгалалтын хугацаа, legal hold шалгалттай; устгалын audit event үлдэнэ.
- Audit event нь хэн, юу, аль баримтын аль хувилбарт, хэзээ, ямар үр дүнтэй үйлдэл хийснийг хадгална. Файлын агуулгыг хадгалахгүй.

## 7. Нэвтрүүлэхээс өмнөх заавал шалгах зүйл

- Бодит OIDC provider, MFA болон role/scope issuance интеграцийн тест.
- Cross-tenant upload/download хориглох тест.
- Public ACL болон public URL байхгүйг provider integration test-ээр нотлох.
- MIME spoofing, том файл, zip bomb, malware, checksum mismatch, expired/replayed URL тест.
- Concurrent upload, DB/object-storage partial failure, retry/idempotency тест.
- Security review, penetration test, backup/restore test, incident response болон retention/legal hold журам.
- Нууцлалын ангилал, хууль ёсны хадгалалтын хугацааг ҮЭХ баталсны дараа production тохиргоог сонгох.

## Одоогийн хэрэгжилтийн зааг

Одоогийн API зөвхөн баримтын метадата болон хувилбарын бүртгэл үүсгэнэ. Бинар файл upload/download, object storage adapter, malware scan, signed URL, MFA, бодит OIDC provider болон production эрхийн бодлого хараахан хэрэгжээгүй. Иймээс бодит болон нууц баримт байршуулахгүй.


## 8. Одоогийн кодын storage adapter

- `PrivateFilesystemStorage`: зөвхөн development/test орчинд.
- `S3PrivateDocumentStorage`: S3-compatible private bucket руу серверээс upload/delete хийх эхний adapter.
- Тохиргоо: `DOCUMENT_STORAGE_BACKEND=s3`, `DOCUMENT_STORAGE_BUCKET`, optional `DOCUMENT_STORAGE_REGION`, `DOCUMENT_STORAGE_ENDPOINT_URL`. Credential-ийг boto3-ийн стандарт credential chain/secret manager-аас авна; repository-д хадгалахгүй.
- Upload бүр серверийн UUID object key, SHA-256 metadata болон server-side AES256 encryption хүснэ. Public ACL огт тохируулахгүй.

Энэ adapter нь зөвхөн storage primitive. Upload/download HTTP route, signed URL, malware scan/quarantine, bucket public-access block болон bucket policy-г код дангаараа баталгаажуулахгүй. Иймээс бодит баримт ашиглахын өмнө provider дээр public access block, TLS-only policy, encryption/KMS, versioning/retention, least-privilege IAM, malware scanning, audit болон restore туршилтыг тусад нь тохируулж шалгана. S3 adapter production-д холбогдсон эсвэл бодит bucket дээр туршигдсан гэж үзэхгүй.


## 9. Quarantine ба malware scan-ийн кодын суурь

- Шинэ S3 объектууд `quarantine/{uuid}` түлхүүрээр хадгалагдана; энгийн document key болгон шууд ашиглахгүй.
- `backend/app/malware.py` нь ClamAV daemon-ийн INSTREAM протоколд файл дамжуулах adapter.
- Scanner тохируулаагүй, холболт тасарсан, эсвэл танигдаагүй хариу ирсэн тохиолдолд шалгалт амжилттай гэж үзэхгүй (fail closed).
- Илэрсэн аюултай файл `MalwareDetected` алдаа үүсгэнэ.

Одоогоор scanner болон storage adapter нь дан service primitives; HTTP upload session, DB quarantine төлөв, scanner worker, clean төлөвт шилжүүлэх, татах endpoint хараахан холбогдоогүй. Иймээс энэ шатанд бодит upload нээхгүй.
