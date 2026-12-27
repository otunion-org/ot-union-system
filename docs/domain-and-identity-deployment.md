# OT UNION домэйн ба нэвтрэлтийн байршуулалтын төлөвлөгөө

## 1. Үндсэн домэйн

Байгууллагын үндсэн домэйн: `otunion.org`

Санал болгож буй дэд домэйнүүд:

| Хаяг | Зориулалт | Төлөв |
|---|---|---|
| `www.otunion.org` | Нийтийн веб сайт | Одоогийн веб байршуулалтын тохиргоотой тулган баталгаажуулна |
| `auth.otunion.org` | Identity Provider / нэвтрэлт | Санал болгож буй; DNS болон үйлчилгээ хараахан баталгаажаагүй |
| `api.otunion.org` | Backend API | Санал болгож буй; DNS болон backend байршуулалт хараахан баталгаажаагүй |

Эдгээр хаяг нь архитектурын санал юм. DNS бичлэг, TLS сертификат, серверийн IP/hostname болон үйлчилгээний бодит төлөвийг шалгаж байж идэвхжүүлнэ. DNS target, IP хаяг эсвэл нууц утгыг таамгаар тохируулахгүй.

## 2. Нэвтрэлтийн шийдэл

Backend нь OIDC access token-ийг дараах тохиргоогоор шалгана:

- `OIDC_ISSUER`
- `OIDC_AUDIENCE`
- `OIDC_JWKS_URL`

Одоогийн код JWT гарын үсгийг JWKS-ээр шалгаж, issuer, audience болон шаардлагатай claim-үүдийг баталгаажуулдаг. Мөн `tenant_id` болон `scope` claim шаардана.

**Identity Provider-ийн төлөв: эцэслэн сонгоогүй.** Keycloak нь одоогоор судалж буй саналын хувилбар болохоос систем эзэмшигчийн баталсан үйлчилгээ биш. Системийн эзэмшигч Keycloak-ийн талаар өмнө нь мэдээлэл аваагүй тул энэ баримтаар зөвшөөрөл өгсөн гэж үзэхгүй. Keycloak, Auth0 эсвэл өөр үйлчилгээний сонголтыг өртөг, hosting, нууцлал, backup, MFA, админ удирдлага, browser login-ийн архитектуртай нь танилцуулсны дараа батална. `auth.otunion.org` дээр сервер байршуулсан, DNS/TLS тохируулсан, realm үүсгэсэн гэсэн баталгаа одоогоор байхгүй. Иймээс бодит сонголт, байршуулалт, тохиргоог эзэмшигчийн тодорхой зөвшөөрөлгүй эхлүүлэхгүй.

## 3. Вебээс API руу аюулгүй холбох зарчим

- Browser дотор client secret эсвэл service credential байрлуулахгүй.
- Access token-ийг localStorage/sessionStorage-д хадгалахгүй.
- Нэвтрэлтийн browser flow шаардлагатай бол Authorization Code + PKCE ашиглана.
- Server-side BFF/session ашиглах бол session cookie-г Secure, HttpOnly, SameSite тохиргоотой байлгана; CSRF хамгаалалт хэрэгжүүлнэ.
- Backend API нь зөвхөн баталгаажсан token болон шаардлагатай scope-той хүсэлтийг зөвшөөрнө.
- Tenant тусгаарлалт болон audit trail-ийг хэвээр хадгална.

## 4. Идэвхжүүлэхийн өмнөх шалгах жагсаалт

1. Домэйны бүртгэл эзэмшил болон DNS удирдлагын эрхийг баталгаажуулах.
2. `www`, `auth`, `api` дэд домэйнүүдийн DNS target-ийг бодит hosting/provider-оос авах.
3. TLS сертификат болон HTTPS redirect тохируулах.
4. Identity Provider сонголтыг эзэмшигчээр батлуулах.
5. OIDC issuer, audience, JWKS URL болон `tenant_id`, `scope` claim mapping-ийг шалгах.
6. Нууц утгуудыг зөвхөн сервер/hosting provider-ийн environment secrets хэсэгт оруулах; GitHub repository-д commit хийхгүй.
7. BFF эсвэл баталгаажсан OIDC browser flow-ийг нэвтрүүлэх.
8. Нэвтрэлт, эрхийн шалгалт, tenant тусгаарлалт болон API end-to-end тестийг амжилттай дуусгах.
9. Дараа нь л production deployment болон PR merge-ийг зөвшөөрөх.

## 5. Одоогийн хязгаарлалт

Энэхүү баримт бичиг нь төлөвлөлтийн баримт бичиг бөгөөд DNS, hosting, Keycloak instance эсвэл production deployment үүсгэсэн гэсэн үг биш. Нэвтрэлтийн үйлчилгээний бодит URL, DNS target болон credential одоогоор баталгаажаагүй. PR #49-ийг authenticated end-to-end шалгалт амжилттай болтол production-ready гэж үзэхгүй.
