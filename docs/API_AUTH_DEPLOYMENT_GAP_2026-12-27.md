# OT UNION API холболт ба нэвтрэлтийн бодит бэлэн байдлын шалгалт

Огноо: 2026-12-27
Хамрах хүрээ: PR #65-ийн feature branch болон одоогийн үндсэн deploy workflow-ийн эх код.

## Баталгаажсан зүйлс

1. Нийтийн вебийн одоогийн workflow `.github/workflows/deploy-website.yml` нь `web/` хавтсыг GitHub Pages руу байршуулдаг.
2. `web/CNAME` нь `www.otunion.org` гэж заасан.
3. `web/vercel.json` дотор `/api/v1/*` хүсэлтийг Render API руу rewrite хийх тохиргоо бий. Гэхдээ GitHub Pages deploy workflow Vercel-ийг ашигладаггүй тул энэ rewrite GitHub Pages дээр үйлчлэхгүй.
4. Backend-ийн `backend/app/security.py` нь `HTTPBearer`-аар Bearer access token шаарддаг. OIDC issuer, audience, JWKS тохируулаагүй үед API 503 буцаана.
5. `web/assets/document-register-api.js` болон `web/assets/meetings-api.js` нь `credentials: "same-origin"` ашиглаж байгаа боловч `Authorization: Bearer ...` header дамжуулахгүй.
6. Backend-ийн `backend/app/main.py` дотор одоогоор CORS middleware харагдахгүй байна.

## Үр дагавар

Одоогийн эх кодын байдлаар GitHub Pages дээрх вебээс Render backend рүү жинхэнэ нэвтрэлттэй API ажиллагаа бүрэн холбогдсон гэж үзэх боломжгүй. UI-ийн API адаптер байгаа нь бодит серверийн холболт, OIDC нэвтрэлт, эрхийн шалгалт амжилттай гэсэн баталгаа биш. Нэмж шалгахад үндсэн `web/index.html`-ийн `window.OT_UNION_CONFIG.apiBase` тохиргоо нь `document-register-api.js`, `meetings-api.js`, `portal-connection.js`-ийн `meta[name="ot-union-api-base"]` тохиргоотой ижил эх үүсвэрээс уншигдахгүй байна. Эдгээр адаптерийг ашигладаг хуудсанд meta тохиргоо байхгүй бол API_BASE хоосон үлдэнэ. `web/vercel.json` rewrite нь Vercel дээр л үйлчлэх бөгөөд GitHub Pages deploy workflow түүнийг ажиллуулахгүй.

## Дараагийн зайлшгүй ажил

1. Нэг л нийтэд ашиглах вебийн hosting шийдвэрийг хэвээр хадгалж, API хүсэлтийг backend рүү дамжуулах бодит reverse proxy эсвэл BFF байршуулалтыг сонгох.
2. OIDC Authorization Code + PKCE урсгал болон сервер талын session/BFF шийдлийг тодорхойлох. Access token-ийг localStorage-д хадгалахгүй.
3. Proxy/BFF дээр CSRF, cookie Secure/HttpOnly/SameSite, origin allowlist, rate limiting, аудитын хамгаалалт хийх.
4. Backend-ийн OIDC тохиргоо, role/scope mapping, tenant isolation-ийг staging дээр баталгаажуулах.
5. Хурал, баримт бичиг, PDF upload/download-ийг бодит эрхтэй тест хэрэглэгчээр шалгах.
6. Зөвхөн staging шалгалт амжилттай болсны дараа production deploy хийх.

## Хийж болохгүй зүйлс

- GitHub Pages дээр Vercel rewrite ажиллаж байна гэж таамаглахгүй.
- Bearer token шаарддаг API-г cookie session-ээр автоматаар ажиллана гэж үзэхгүй.
- Нэвтрэлт, эрхийн шалгалтгүйгээр хувийн болон хууль зүйн бодит мэдээлэл оруулах UI-г production-д нээхгүй.
- Хэрэглэгчийн зөвшөөрөлгүйгээр үндсэн домэйн/hosting архитектурыг солихгүй.

## Төлөв

Энэ баримт нь эх кодын шалгалтын дүгнэлт; live DNS, Render environment variables, production reverse proxy болон identity provider-ийн бодит тохиргоог шалгасан гэсэн үг биш.
