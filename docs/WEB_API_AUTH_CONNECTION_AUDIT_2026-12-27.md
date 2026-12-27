# OT UNION — веб/API нэвтрэлтийн холболтын нэмэлт аудит

Огноо: 2026-12-27
Хамрах хүрээ: `main` салбарын эх кодын уншилт; production runtime тест биш.

## Баталгаажсан кодын баримт

1. `web/index.html` дотор `window.OT_UNION_CONFIG.apiBase` нь Render API URL руу заасан.
2. `web/assets/document-register-api.js`, `web/assets/meetings-api.js`, `web/assets/portal-connection.js` нь `meta[name="ot-union-api-base"]`-ээс API_BASE уншдаг. Үндсэн `web/index.html`-д энэ meta тохиргоо илрээгүй.
3. Тусдаа `web/document-register.html`, `web/meetings.html` хуудсууд дээр `meta[name="ot-union-api-base"] content="/api/v1"` байна. Эдгээр нь үндсэн `index.html` доторх удирдлагын workspace-ийн нэг хэсэг биш тусдаа HTML entry point юм.
4. `web/vercel.json` нь `/api/v1/*`-ийг Render API руу rewrite хийхээр бичигдсэн. Харин `.github/workflows/deploy-website.yml` нь `web/` хавтсыг GitHub Pages руу байршуулдаг; энэ workflow Vercel rewrite-ийг ажиллуулахгүй.
5. `web/assets/document-register-api.js` болон `meetings-api.js` нь `credentials: "same-origin"` ашиглаж, browser-оос Bearer token дамжуулахгүй. Энэ нь BFF/session endpoint байгаа тохиолдолд л зохих загвартай нийцнэ.
6. `backend/app/routers/auth.py` нь зөвхөн `GET /api/v1/auth/me` баталгаажсан principal-ийн мэдээлэл буцаадаг. Browser login, authorization callback, session үүсгэх, logout endpoint байхгүй.
7. `backend/app/main.py` CORS middleware-тэй. Default allowlist-д үндсэн домэйнүүд болон development origin-ууд бий; `allow_credentials=False`, Authorization header зөвшөөрөгдсөн. Энэ нь CORS бүрэн байхгүй гэсэн өмнөх тэмдэглэлийг залруулна. Гэхдээ CORS тохиргоо өөрөө нэвтрэлт/session bridge үүсгэхгүй.
8. `web/index.html`-ийн удирдлагын workspace нээх код нь `#workspace` hash-аар интерфэйсийг харуулдаг. Тэр үйлдэл өөрөө хэрэглэгчийн identity-г баталгаажуулахгүй. Дэлгэц дээр хөгжүүлэлтийн загвар гэж анхааруулсан байна.

## Дүгнэлт

- Нэг үндсэн нүүр `web/index.html` болон доторх workspace загвар байгаа.
- Одоогийн Pages deployment нь статик веб; ижил origin BFF/session үйлчилгээ энэ repository-ийн шалгасан файлуудаас харагдсангүй.
- `vercel.json` rewrite нь одоогийн GitHub Pages workflow-д үйлчлэхгүй.
- Main workspace-ийн API тохиргоо ба API adapter-ийн уншиж буй meta тохиргоо зөрүүтэй байж болзошгүй; production-д засвар хийхээс өмнө бүх хэрэглэгчийн урсгал болон нэгтгэсэн source-ийг шалгах шаардлагатай.
- Одоогийн баримт бичиг/API adapter-ийн зарим нь secure BFF session хүлээж байгаа боловч тэр BFF хараахан хэрэгжээгүй.
- Тиймээс UI харагдаж байгаа нь нэвтрэлттэй API ажиллагаа бэлэн гэсэн үг биш.

## Аюулгүй дараагийн алхам

1. Нэг үндсэн вебийг хэвээр хадгалж, одоогийн GitHub Pages deployment-ийг шууд өөрчлөхгүй.
2. Static Pages дээр шууд Render API-г browser-оос дуудах түр шийдэл хийхгүй; Bearer token-ийг browser storage-д хадгалахгүй.
3. Нэг ижил origin-ийн BFF/session hosting-ийг үндсэн вебийн hosting загвартай хамт сонгоно.
4. BFF нь IdP login callback, server-side token custody, Secure/HttpOnly/SameSite session cookie, CSRF хамгаалалт, logout, audit болон API proxy-г хариуцна.
5. API adapter-ууд нэг төв API client/config руу шилжих төлөвлөгөө гаргаж, `web/` ба `frontend/` mirror parity-г хадгална.
6. Эхлээд staging integration test; дараа нь л production rollout.

## Энэ аудитын хязгаар

Энэ нь GitHub дахь эх кодын аудит. Live website, browser network, DNS, TLS, Render environment, API endpoint болон нэвтрэлтийн бодит хэрэглэгчийн урсгалыг end-to-end туршаагүй. Production тохиргоо, database, domain, secret-д өөрчлөлт оруулаагүй.
