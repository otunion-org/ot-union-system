# OT UNION — нэгдсэн нэвтрэлтийн шийдлийн техникийн төлөвлөгөө

Огноо: 2026-12-27
Төлөв: судалгаа/төлөвлөлт; production өөрчлөлт хийгдээгүй.

## 1. Одоогийн бодит код

- Backend нь FastAPI бөгөөд `backend/app/security.py` дотор OIDC JWKS ашиглан RS256 access token шалгах суурь код байна.
- Шалгах claim: `iss`, `aud`, `exp`, `iat`, `sub`, `tenant_id`, `scope`; мөн `roles`, `circle_id`-г уншдаг.
- `OIDC_ISSUER`, `OIDC_AUDIENCE`, `OIDC_JWKS_URL` тохируулаагүй үед хамгаалалттай endpoint 503 буцааж fail-closed ажиллана.
- `backend/app/routers/auth.py` зөвхөн `GET /api/v1/auth/me` endpoint-оор баталгаажсан principal-ийн мэдээллийг буцаана.
- Одоогийн код browser-д нэвтрэх урсгал, callback, session cookie, logout, CSRF хамгаалалт, BFF хэрэгжүүлээгүй.
- Иймээс backend OIDC token баталгаажуулах чадвартай ч веб хэрэглэгчийн бүрэн нэвтрэлт одоогоор хийгдээгүй.

## 2. Шийдвэрийн төлөв

Identity Provider (IdP)-ийг эзэмшигч одоогоор сонгоогүй. Keycloak нь зөвхөн судлах боломжит хувилбар. Keycloak-ийг баталсан, сервер байршуулсан, `auth.otunion.org` ажиллаж байгаа гэж үзэхгүй.

## 3. Санал болгож буй зорилтот урсгал

Нэг үндсэн веб, нэг backend API, нэг PostgreSQL, нэг Identity Provider байна. Нэвтрэлт нь browser болон API хооронд токен дамжуулахдаа нууц утгыг browser-д ил гаргахгүй байх шаардлагатай.

Санал болгох browser урсгал:
1. Хэрэглэгч үндсэн `www.otunion.org` вебийн Нэвтрэх товч дарна.
2. Browser нь IdP-ийн Authorization Code урсгал руу шилжинэ.
3. Callback-ийг сервер талын BFF хүлээн авч code-г token болгон солино.
4. BFF нь сервер талд access/refresh token-ийг хамгаалж, browser-д зөвхөн Secure, HttpOnly, SameSite cookie бүхий session өгнө.
5. Browser API хүсэлтийг нэг origin-ийн BFF рүү илгээнэ; BFF нь backend рүү зөв эрхтэй access token дамжуулна.
6. Logout үед IdP session болон BFF session-ийг цэвэрлэж, refresh token-ийг revoke хийх бодлоготой байна.

Access token, client secret, refresh token-ийг localStorage/sessionStorage, HTML, JavaScript bundle эсвэл GitHub repository-д хадгалахгүй. Cookie session ашиглахад CSRF хамгаалалт, origin allowlist, rate limit, audit шаардлагатай.

## 4. IdP сонгох шалгуур

- Байгууллага өөрөө эзэмшиж, админ эрхийг хянах боломж.
- MFA, админ хамгаалалт, хэрэглэгчийн lifecycle, нууц үг сэргээх бодлого.
- OIDC discovery, JWKS, RS256, audience mapper, custom claims (`tenant_id`, `scope`, `roles`, `circle_id`).
- Backup/restore, шинэчлэлт, мониторинг, өндөр хүртээмж.
- Hosting-ийн бодит өртөг, өгөгдлийн байрлал, ажиллагааны хариуцагч.
- BFF/session архитектуртай нийцэх байдал.
- Нэг IdP-ээс нөгөөд шилжих боломж ба lock-in эрсдэл.

Keycloak нь өөрөө байршуулж удирдах боломжтой тул сонголт байж болно. Гэхдээ серверийн шинэчлэлт, хамгаалалт, backup, TLS, мониторингийн ажлыг OT UNION хариуцах шаардлагатай. Удирдах нөөцгүй бол hosted IdP хувилбартай зардал/эрсдэлийг харьцуулна.

## 5. Хэрэгжүүлэх дараалал

1. IdP хувилбаруудын өртөг, давуу/сул тал, ажиллагааны ачааллыг эзэмшигчид танилцуулах.
2. Эзэмшигчийн сонголт, зөвшөөрлийг баримтжуулах.
3. Нэг IdP болон нэг BFF/session загварыг архитектурын шийдвэр болгон батлах.
4. Test/staging орчинд IdP-г байршуулж discovery/JWKS/TLS-г шалгах.
5. Claim mapping болон role/scope матрицыг test tenant дээр баталгаажуулах.
6. Backend OIDC token validation болон BFF интеграцийн тест хийх.
7. CSRF, cookie, logout, expiry, refresh, tenant isolation, privilege escalation тест хийх.
8. Backup/restore, админ MFA, incident recovery-г турших.
9. Зөвхөн дараа нь production deploy болон үндсэн вебийн API холбоосыг идэвхжүүлэх.

## 6. Production-д хүрэх хүртэл хориглох зүйл

- IdP сонголтыг зөвшөөрөлгүй эцэслэхгүй.
- DNS, домэйн, үндсэн вебийн hosting-ийг өөрчлөхгүй.
- Production Render service, environment secret, PostgreSQL schema-д өөрчлөлт хийхгүй.
- Бодит гишүүний мэдээлэл, хамтын гэрээний өгөгдөл оруулахгүй.
- OIDC тохиргоо хоосон байхад хамгаалалттай endpoint-ийг нээлттэй болгохгүй.
- Нэг үндсэн вебээс тусдаа шинэ веб эсвэл давхар хэрэглэгчийн сан үүсгэхгүй.
