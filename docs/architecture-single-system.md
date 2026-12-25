# OT UNION — Нэгдсэн системийн архитектурын шийдвэр

Огноо: 2026-12-25

## Үндсэн шийдвэр
OT UNION нь нэг бүтээгдэхүүн, нэг үндсэн кодын сан, нэг өгөгдлийн сан, нэг удирдлагын портал байна. Давхар frontend болон давхар backend үүсгэхгүй.

## Каноник эх сурвалж
- GitHub: `otunion-org/ot-union-system`
- Үндсэн салбар: `main`
- Нийтийн веб ба удирдлагын портал: `frontend/`
- Backend API: `backend/`
- Нэг төвлөрсөн PostgreSQL өгөгдлийн сан.

## Байршуулалт
- Vercel `ot-union-web`: үндсэн frontend.
- Render `ot-union-system`: backend API.
- `otunion.org`, `www.otunion.org`: Vercel-ийн үндсэн веб рүү чиглэнэ.
- Backend тусдаа серверт ажиллах боловч хэрэглэгчид нэг платформ мэт харагдана.

## Модуль эзэмшил
- Баримт бичиг: `backend/app/routers/documents.py`, `frontend/document-register.html`, `frontend/documents.html`
- Хурал, ирц, тэмдэглэл: `backend/app/routers/meetings.py`, `meeting_attendance.py`, `meeting_minutes.py`
- Даалгавар, тайлан: `backend/app/routers/tasks.py`, `task_reports.py`
- Нэвтрэлт ба хамгаалалт: `backend/app/routers/auth.py`, `backend/app/security.py`
- Удирдлагын портал: `frontend/management.html`

## Салбарын сахилга
- `main` нь үйлдвэрлэлийн үндсэн салбар.
- `feature/mobile-admin-web` нь түр хадгалсан хөгжүүлэлтийн салбар; шууд production-д холбохгүй.
- Шаардлагатай кодыг файл тус бүрээр шалгаж, тесттэйгээр `main` руу сонгон нэгтгэнэ.
- Туршилтын үйлчилгээ production өгөгдөл, үндсэн домэйныг эзэмшихгүй.

## Аюулгүй ажиллагаа
- Ажиллаж буй веб, API-г хэрэглэгчийн зөвшөөрөлгүйгээр устгах, suspend хийхгүй.
- Өгөгдлийн сан, secrets, DNS-ийг таамгаар өөрчлөхгүй.
- Migration, API contract, тест, backup-ийг шалгасны дараа production deploy хийнэ.
- Deploy бүрийн дараа health check болон гол хэрэглэгчийн урсгалыг баталгаажуулна.

## Үлдэгдэл ажил
1. `main` backend-д production Docker build тохиргоо бэлтгэх.
2. Render backend-ийг `main` кодоор ажиллуулахын өмнө тохиргоо, migration, environment-ийг шалгах.
3. Vercel вебээс удирдлагын портал болон API хүртэлх урсгалыг баталгаажуулах.
4. Давхар Render frontend болон буруу rootDir-тэй `ot-union-system-1`-ийг ашиглалтгүйг баталгаажуулсны дараа л цэгцлэх.
