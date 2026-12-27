# Хамтын гэрээний системийн ноорог импорт — 2026-12-27

## Нэг үндсэн вебийн холболт

- Үндсэн нийтийн нүүр: `web/index.html`
- Нэг удирдлагын орчин: `web/index.html#workspace/agreements`
- Нийтлэх эх үүсвэр: `web/`
- `frontend/` нь CI-аар byte-for-byte тэнцүү байхаар шалгадаг mirror.
- `collective-agreement.html` нь хуучин холбоосоос үндсэн workspace руу шилжүүлдэг redirect; тусдаа нүүр биш.

## Импортын эх өгөгдөл

- Нийтийн статик source payload: `web/data/collective-agreement-2025-2027-mn-review.json`
- Mirror: `frontend/data/collective-agreement-2025-2027-mn-review.json`
- Аудитын эх өгөгдөл: `docs/data/collective-agreement-2025-2027-mn-review.json`
- PDF SHA-256: `c922ac2da5268ae874d35fd4d14b5eac15b84b66e27e613d3aad56916bd3c5aa`
- Бүтэц: 10 бүлэг, 85 дугаарласан Монгол заалт.

Статик JSON нь зөвхөн хамтын гэрээний эхийн ноорог текст болон хуудасны дугаарыг агуулна. Нэвтрэлт, эрхийн токен, хувийн мэдээлэл, байгууллагын нууц агуулга агуулахгүй. Бичих үйлдэл нь зөвхөн API-ийн хамгаалалттай endpoint-оор хийгдэнэ.

## API

`POST /api/v1/collective-agreements/import-draft`

- Шаардлагатай scope: `agreement:write`
- Tenant: баталгаажсан Principal-ийн `tenant_id`-аас авна; хүсэлтийн body-оос tenant сонгохгүй.
- Бүтэц: гэрээний нэр, хугацаа, гарын үсгийн огноо, эх checksum, 85 clause.
- Шалгалт: яг 85 давтагдаагүй дугаар, бүлгийн тархалт 2/7/7/16/12/7/8/6/13/7, заалтын дугаар бүлэгтэйгээ таарах, PDF хуудасны хүрээ зөв байх.
- Үүсгэх өгөгдөл: 1 AgreementVersion, 10 AgreementChapter, 85 AgreementClause, 1 audit event.
- Давхар импорт: ижил tenant/title/start/checksum, бүрэн 10/85 өгөгдөл байвал одоо байгаа бүртгэлийг буцаана; өөр checksum эсвэл хагас өгөгдөлтэй бол 409 буцаана.
- Бүх clause `needs_visual_verification`; version мөн `needs_visual_verification`.
- Implementation review үүсгэхгүй, заалтыг approve хийхгүй, 84/85 зөрүүг арилгасан гэж зарлахгүй.

## Удирдлагын веб

Хамтын гэрээний одоо байгаа workspace-д:
1. API үндсэн хаяг болон эрх бүхий access token-оор холбогдоно.
2. “85 заалтын ноорог импортлох” товч эх өгөгдлийг уншиж, API endpoint руу илгээнэ.
3. Амжилтын дараа гэрээ, бүлэг, заалтын жагсаалтыг API-аас дахин уншиж харуулна.
4. Токен зөвхөн тухайн browser tab-ийн JavaScript memory-д байна; localStorage-д хадгалахгүй.
5. 401/403/503 болон API алдааг хэрэглэгчид харуулна.

## Баталгаажуулалтын хязгаар

- UI/endpoint кодыг PR салбарт нэмсэн.
- `Check web deployment mirror` workflow амжилттай.
- Backend CI эхлүүлсэн; үр дүн хүлээгдэж байгаа үед энэ баримт бичиг update хийгдсэн.
- Энэ ажлын явцад бодит Render PostgreSQL руу холбогдоогүй, production migration хийгээгүй, production өгөгдлийн сан руу импорт хийгээгүй.
- PR merge хийгдээгүй тул `www.otunion.org` дээр хараахан нийтлэгдээгүй.
