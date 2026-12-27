# Хамтын гэрээний ноорог өгөгдлийг системд оруулах заавар

## Зорилго

2025–2027 оны хамтын гэрээний Монгол эхийн 85 заалтын одоогийн ноорог өгөгдлийг OT UNION API-ийн tenant-scoped agreement tables-д давхардуулахгүйгээр оруулах.

## Оруулах өгөгдөл

- 1 agreement version
- 10 chapter
- 85 clause
- Эх PDF-ийн SHA-256 checksum
- Заалт бүрийн PDF хуудасны эх сурвалжийн дугаар
- Audit event

## Хамгаалалтын төлөв

Энэ бол **review draft import**. Импортын дараа:
- Agreement version: `needs_visual_verification`
- Бүх clause: `needs_visual_verification`
- Implementation status: үнэлэхгүй / review record үүсгэхгүй
- Source approval: хийхгүй
- Эх бичвэрийг засварлахгүй

84/85 тооны зөрүүг албан эхээр шийдвэрлэх хүртэл reconciliation шаардлагатай хэвээр үлдэнэ.

## Ажиллуулахын өмнөх шаардлага

1. Backend dependency-үүд суусан байх.
2. Database migration `0012_collective_agreement` тухайн database-д амжилттай хийгдсэн байх.
3. `DATABASE_URL` нь зориуд сонгосон **development/staging** database руу зааж байх.
4. `--tenant-slug` нь тухайн database-д байгаа идэвхтэй tenant-ийн бодит slug байх.
5. JSON review file болон эх PDF checksum-ийг урьдчилан шалгасан байх.

## Dry-run

Repository root-оос:

```bash
PYTHONPATH=backend python backend/scripts/import_collective_agreement_draft.py \
  --tenant-slug "<verified-tenant-slug>" \
  --created-by "<authorized-operator>"
```

Dry-run нь өгөгдлийн санг өөрчлөхгүй. 1 version, 10 chapter, 85 clause үүсэх боломжтойг л шалгана.

## Staging import

Dry-run-ийн гаралт зөв, database target баталгаатай үед:

```bash
PYTHONPATH=backend python backend/scripts/import_collective_agreement_draft.py \
  --tenant-slug "<verified-tenant-slug>" \
  --created-by "<authorized-operator>" \
  --apply
```

Скрипт нь ижил tenant, гэрээний нэр, эх checksum-тай гэрээ өмнө нь байвал дахин үүсгэхгүй. Ижил гэрээний нэртэй боловч өөр checksum байвал зогсож, overwrite хийхгүй.

## Дараах шалгалт

- Agreement version 1
- Chapter 10
- Clause 85
- Clause number unique 85
- Clause source review status бүгд `needs_visual_verification`
- Нэг `agreement.draft_imported` audit event
- Эх checksum таарч байгаа эсэх

## Production хориг

Энэ PR merge болоогүй үед production API/DB руу импорт хийхгүй. Production импорт нь тусдаа баталгаажсан release, migration, backup, зөв tenant, эрх бүхий операторын зөвшөөрөл шаардана. Энэ скрипт өөрөө production deploy хийхгүй.
