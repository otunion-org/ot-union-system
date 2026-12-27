# OT UNION — Нэг домэйнтэй BFF байршуулалтын шийдэл

Огноо: 2026-12-27
Төлөв: техникийн санал; production тохиргоо өөрчлөөгүй.

## Одоогийн баталгаажсан нөхцөл

- Үндсэн вебийн publish workflow нь `web/` хавтсыг GitHub Pages руу байршуулдаг.
- GitHub Pages нь `vercel.json` rewrite дүрмийг хэрэгжүүлэхгүй.
- FastAPI backend нь Render дээр тусдаа service хэлбэрээр ажилладаг.
- FastAPI-д OIDC bearer token шалгалт байна; browser login/callback болон server-side session хараахан байхгүй.
- CORS `allow_credentials=False`; одоогийн CORS тохиргоо cookie session-ийн шийдэл биш.
- Frontend browser кодыг Render API домэйн рүү шууд хандуулахыг зогсоох same-origin хамгаалалт PR #74-д боловсруулагдсан.

## Зорилтот нэг системийн бүтэц

Нэг үндсэн домэйн → нэг вебийн origin → BFF/session → одоогийн FastAPI API → нэг PostgreSQL.

- Browser зөвхөн `https://www.otunion.org` origin руу хандана.
- BFF нь login callback, session cookie, CSRF хамгаалалт, logout/revoke, server-side token хадгалалтыг хариуцна.
- BFF нь backend API руу server-to-server хүсэлт дамжуулна.
- Browser-д OIDC access/refresh token ил гаргахгүй.
- Одоогийн модуль API router-уудыг дахин бичихгүй; BFF-ээр дамжуулан ашиглана.

## Байршуулалтын хувилбарууд

### A. Нэг Render web service дээр веб + FastAPI + BFF

Frontend static файлууд болон FastAPI нэг service дээр байрлаж, нэг origin-оос `/`, `/api/*`, `/auth/*` үйлчилнэ. Одоогийн backend кодтой хамгийн шууд нийцэх боломжтой хувилбар. Гэхдээ production domain routing/DNS болон Pages workflow-ийг өөрчлөхөөс өмнө staging дээр турших ёстой.

### B. Нэг домэйн урд reverse proxy, ард GitHub Pages + Render

Proxy нь `/`-ийг static hosting руу, `/api/*` ба `/auth/*`-ийг BFF/API руу дамжуулна. Тусдаа хоёр hosting service үлдэх боловч browser-д нэг origin харагдана. Proxy-ийн TLS, cookie, cache, timeout, health check тохиргоог нэмэлтээр хариуцна.

### C. GitHub Pages хэвээр, Render API-г browser-оос шууд дуудах

Нэвтрэлтийн хувьд тохиромжгүй. Нэг origin BFF байхгүй, token browser талд ил гарах эрсдэлтэй. Энэ хувилбарыг сонгохгүй.

## Санал

Эхний ээлжид A хувилбарыг staging орчинд турших техникийн spike хийх. Энэ нь үндсэн вебийг нэг байршуулалтын нэгж болгох хамгийн энгийн зам. Гэхдээ www.otunion.org домэйны DNS, GitHub Pages production deployment, Render service-ийн custom domain-ийг эзэмшигчийн зөвшөөрөлгүй өөрчлөхгүй.

## Нэвтрэлтийн үйлчилгээний зайлшгүй шаардлага

- OpenID Connect Authorization Code Flow + PKCE.
- State, nonce, redirect URI-г хатуу шалгах.
- Secure, HttpOnly, SameSite cookie; session identifier rotation.
- CSRF token болон Origin/Referer шалгалт.
- Server-side encrypted token storage; refresh rotation; logout/revoke.
- Tenant болон role/scope mapping нь зөвхөн баталгаажсан identity claim-ээс.
- Rate limiting, login audit trail, session expiry, key rotation.
- Нууц түлхүүрийг зөвхөн server secret store-д хадгалах.

## Одоогоор хийхгүй зүйл

- Keycloak/Auth0 эсвэл өөр provider-ийг хэрэглэгчийн зөвшөөрөлгүй сонгох/суулгахгүй.
- Production DNS, Render service, environment secrets, database болон migration-д хүрэхгүй.
- PR #74-ийг автоматаар merge хийхгүй.
- Browser-д bearer token-ийг localStorage/sessionStorage-д хадгалахгүй.

## Дараагийн туршилтын ажлын багц

1. FastAPI дээр static web mount болон `/api/v1` routing-ийн staging-only prototype.
2. Render-ийн тусдаа staging service ашиглан health/readiness болон нэг origin route-ийг шалгах.
3. Cookie/session/CSRF-ийн unit test ба integration test.
4. OIDC provider-ийн сонголт, үнэ, Монгол хэрэглэгчдэд тохирох ажиллагааг харьцуулах.
5. Эзэмшигчийн зөвшөөрөл авсны дараа л production шилжилтийн төлөвлөгөө гаргах.
## Render service-ийн бодит зураглал (2026-12-27)

Read-only шалгалтаар гурван service илэрсэн:

- `ot-union-frontend`: static site, root directory `frontend`, branch `feature/mobile-admin-web`.
- `ot-union-system`: web service, root directory `backend/`, Dockerfile runtime, branch `feature/mobile-admin-web`.
- `ot-union-system-1`: web service, repository root Dockerfile, branch `feature/mobile-admin-web`.

Одоогоор эдгээрийн аль нь ч `main` branch дээр биш. `ot-union-system-1` нь backend service-тэй төстэй Docker service тул зориулалт/ашиглалтыг эзэмшигч баталгаажуулах шаардлагатай; одоогоор устгах, өөрчлөхгүй. Илэрсэн service-үүдээс staging гэж баталгаажсан тусдаа service алга. Иймээс staging spike эхлэхээс өмнө service ownership болон зорилгыг тогтоох ёстой.
