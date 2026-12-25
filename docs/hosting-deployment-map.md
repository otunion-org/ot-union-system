# OT UNION — байршуулалтын бодит байдал ба дараагийн алхмууд

Энэ баримт нь repository-д байгаа бодит тохиргоо болон хараахан хийгдээгүй ажлыг ялгана.

## Одоогийн repository-оос баталгаажсан зүйлс

1. `web/` хавтсыг GitHub Pages руу байршуулдаг workflow байна: `.github/workflows/deploy-website.yml`.
2. Уг workflow нь зөвхөн `main` салбарт `web/**` өөрчлөгдөхөд автоматаар ажиллахаар тохирсон. Pull request-ийн салбарын өөрчлөлт шууд production website-д орохгүй.
3. Root `Dockerfile` нь FastAPI backend-ийг Python 3.12 дээр ажиллуулах container build тодорхойлсон.
4. `backend/.env.example` нь OIDC issuer, audience, JWKS URL-ийг хоосон үлдээсэн. Тиймээс бодит Identity Provider одоогоор тохируулагдаагүй.
5. Repository-д одоогоор Docker Compose, Keycloak deployment manifest, reverse proxy config, эсвэл production DNS target тодорхойлсон файл алга.
6. Root README нь төслийг эхний source foundation, production-д бэлэн биш, одоогоор deploy хийгдээгүй гэж тэмдэглэсэн.

## Санал болгож буй production topology

```text
www.otunion.org  -> public web frontend
auth.otunion.org -> Keycloak (HTTPS reverse proxy behind)
api.otunion.org  -> FastAPI backend
                  -> private PostgreSQL
                  -> private document/object storage
```

Энэ зураглал нь зорилтот архитектур; одоогоор ажиллаж буй үйлчилгээний нотолгоо биш.

## Аюулгүй байршуулалтын дараалал

### Stage 1 — эзэмшил ба hosting
- Domain registrar/DNS provider болон DNS zone-д нэвтрэх эрхийг баталгаажуулах.
- Web, API, Identity Provider-д ашиглах hosting provider болон төсөв/байршлыг шийдэх.
- Production server-ийн public endpoint-ийг provider-оос авах. DNS A/AAAA/CNAME утгыг таамгаар зохиохгүй.
- HTTPS/TLS, backup, monitoring, firewall, update/patch хариуцагчийг тогтоох.

### Stage 2 — identity
- Keycloak-ийг тусдаа, шинэчлэлт/backup хийгдэх орчинд байрлуулах.
- `auth.otunion.org` DNS болон HTTPS баталгаажсаны дараа realm үүсгэх.
- Realm issuer, JWKS, API audience болон `tenant_id`, `scope` claim mapping-ийг backend contract-тай тааруулах.
- MFA-г администраторуудад заавал идэвхжүүлэх.
- Нууц утгуудыг зөвхөн hosting provider-ийн secret manager/environment-д хадгалах.

### Stage 3 — API ба өгөгдөл
- FastAPI container-ийг production hosting-д байрлуулах.
- PostgreSQL-ийг private network-д ажиллуулж, автомат backup/restore турших.
- API-д TLS termination, rate limiting, request logging болон monitoring хийх.
- Tenant тусгаарлалт, audit trail, эрхийн тестийг бодит test tenant-уудаар шалгах.

### Stage 4 — вебийн нэвтрэлт
- Одоогийн статик вебэд browser-facing secure login/session bridge хараахан байхгүй.
- BFF/session архитектур сонгож, server-side session cookie (Secure, HttpOnly, SameSite) болон CSRF хамгаалалт хэрэгжүүлэх; эсвэл зөвхөн шаардлага хангах SPA Authorization Code + PKCE урсгалыг хэрэгжүүлэх.
- Browser-д client secret, service token, private key хадгалахгүй.
- Нэвтрэлтээс API хүсэлт хүртэл end-to-end шалгасны дараа л production руу гаргах.

## Үйл ажиллагааны зөвшөөрөл ба хязгаарлалт

DNS provider, hosting account, төлбөрийн төлөв, серверийн endpoint болон admin credential энэ repository-д байхгүй. Эдгээрийг таамаглаж тохируулах, public repository-д нууц утга оруулах ёсгүй.

Одоогийн PR #49 нь вебийн API холболтын ажлын салбар. Identity Provider, secure browser session болон live API холболт баталгаажаагүй тул production-д бэлэн гэж үзэхгүй.