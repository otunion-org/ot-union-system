# OT UNION — Keycloak OIDC тохиргооны техникийн хувилбар (батлагдаагүй)

Энэ баримт нь зөвхөн Keycloak-ийг сонгосон тохиолдолд ашиглах техникийн хувилбар юм. **Keycloak одоогоор эзэмшигчээр батлагдаагүй, байршуулалт эхлээгүй.** Эзэмшигчид үйлчилгээний зориулалт, зардал, удирдлага, аюулгүй байдлыг тайлбарлаж зөвшөөрөл авсны дараа л хэрэгжүүлнэ. Баримт бичиг нэмэгдсэнээр Keycloak сервер автоматаар үүсэхгүй; DNS, hosting, TLS болон администраторын эрх шаардлагатай.

## 1. Байршуулалтын хаяг

- Нийтийн веб: `https://www.otunion.org`
- Identity Provider: `https://auth.otunion.org`
- API: `https://api.otunion.org`
- Realm: `ot-union`
- API audience/client: `ot-union-api`

Эдгээр URL-ийг ашиглахаас өмнө DNS болон HTTPS сертификат ажиллаж байгааг шалгана. Keycloak-ийг public internet-д гаргахдаа зөвхөн HTTPS reverse proxy ард байршуулж, hostname/proxy тохиргоог Keycloak-ийн тухайн хувилбарын албан ёсны заавраар тохируулна.

## 2. Realm ба client-үүд

Keycloak-д `ot-union` realm үүсгэнэ.

### API resource client
- Client ID: `ot-union-api`
- Client authentication: enabled (confidential resource client).
- Standard flow: disabled.
- Direct access grants: disabled.
- Энэ client-ийн secret-ийг frontend-д хэзээ ч тавихгүй.

API нь audience-г `ot-union-api` гэж шалгадаг. Access token-д API audience орсон байх ёстой. Keycloak-ийн Audience protocol mapper эсвэл dedicated client scope ашиглан `aud` claim-д `ot-union-api` оруулна.

### Browser login client
Browser-д зориулсан client-ийг BFF/session архитектур тодорхой болсны дараа үүсгэнэ. Browser SPA бол Authorization Code + PKCE (S256), exact redirect URI, exact web origin ашиглана. Client secret-ийг public SPA-д байрлуулахгүй. Одоогийн вебд BFF/session bridge байхгүй тул энэ client-ийг одоогоор production-д идэвхжүүлэхгүй.

## 3. Token claim contract

Backend `backend/app/security.py` дараах claim-үүдийг шалгадаг:

| Claim | Шаардлага | Keycloak тохиргоо |
|---|---|---|
| `iss` | Яг тохируулсан issuer URL | Realm issuer |
| `aud` | `ot-union-api` агуулсан байх | Audience mapper |
| `sub` | Хоосон биш хэрэглэгчийн ID | Keycloak subject |
| `exp`, `iat` | Заавал байх | Keycloak стандарт |
| `tenant_id` | UUID хэлбэртэй string | User attribute protocol mapper |
| `scope` | Space-аар тусгаарласан эрхийн нэрс | User attribute protocol mapper |

### Tenant ID
Хэрэглэгч бүрийн Keycloak user profile-д `tenant_id` нэртэй UUID attribute онооно. Энэ утгыг зөвхөн эрх бүхий администратор удирдана. Нэг байгууллагын бүх хэрэглэгчид тухайн байгууллагын ижил tenant UUID авна. Tenant-ийг хэрэглэгч өөрөө өөрчилдөг UI/API гаргаж болохгүй.

Protocol mapper:
- Mapper type: User Attribute
- User Attribute: `tenant_id`
- Token Claim Name: `tenant_id`
- Claim JSON Type: String
- Add to access token: ON
- Add to ID token: шаардлагагүй
- Multivalued: OFF

### Scope
Одоогийн API нь access token-ийн `scope` claim-ийг space-аар тусгаарласан string хэлбэрээр уншина. Хэрэглэгчийн профайлд `ot_union_scopes` гэсэн администраторын хяналттай attribute үүсгээд, User Attribute mapper-оор:
- User Attribute: `ot_union_scopes`
- Token Claim Name: `scope`
- Claim JSON Type: String
- Add to access token: ON
- Multivalued: OFF

Жишээ утга (зөвхөн тест хэрэглэгчид, эрхийг баталсны дараа онооно):
`tasks:read meetings:read documents:read`

Энэ утгыг шууд хуулж бүх хэрэглэгчид өгөхгүй. Хамгийн бага эрхийн зарчмаар албан үүрэгт нь тааруулж олгоно. `tasks:write`, `documents:write`, `audit:read` зэрэг эрхийг тусгайлан зөвшөөрсөн тохиолдолд л олгоно.


## 3.1. 15 тойргийн удирдлагын claim

Backend-ийн `Principal` нь `roles` болон `circle_id` claim-ийг access token-оос уншина. Тойргийн тэргүүлэгчид дараах бүтэцтэй token авсан байх ёстой:

```json
{
  "roles": ["circle_leader"],
  "circle_id": "<тухайн тойргийн бодит UUID>",
  "tenant_id": "<OT UNION tenant-ийн бодит UUID>",
  "scope": "members:read circles:read meetings:read tasks:read tasks:write"
}
```

Энэ нь зөвхөн claim-ийн бүтэц харуулсан жишээ; өнцөгт хаалттай утгуудыг бодит UUID-аар солихгүйгээр ашиглаж болохгүй.

Keycloak user profile болон mapper-ийн шаардлага:
- `roles`: access token-д root түвшний JSON array хэлбэрээр гарна. Утга нь зөвхөн администраторын оноосон `union_chair`, `secretary`, `circle_leader`, `finance_officer`, `legal_officer`, `member` зэрэг системийн зөвшөөрсөн role байна. Backend-ийн код `roles`-ийг string array гэж шалгадаг; `realm_access.roles` доторх nested claim дангаараа хангалтгүй.
- `circle_id`: тойргийн тэргүүлэгч хэрэглэгчид нэг л тойргийн бодит UUID онооно. Claim JSON type нь String байна.
- Тойргийн тэргүүлэгчид өөр тойргийн UUID-г өөрчлөх эрхгүй. Тойрог солих эрх зөвхөн эрх бүхий системийн администраторт байна.
- Тойргийн UUID-г таамгаар үүсгэхгүй. Өгөгдлийн сан дахь 15 идэвхтэй тойргийн бүртгэлтэй тулгаж байж Keycloak user attribute-д онооно.
- Удирдлагын болон гишүүний role-ийг давхардуулж оноохдоо тухайн албан тушаалын баталгаажсан эрхийн матрицыг баримтална. `union_chair`-ийн бүх эрхийг бусад role-д хуулж болохгүй.

## 3.2. 15 тойргийн эрхийн туршилт

Production хэрэглэгчээр бус, тусгай тест хэрэглэгчид болон тест өгөгдөл дээр дараах шалгалтыг хийнэ:
1. Тойрог A-ийн тэргүүлэгч A-ийн гишүүд, хурлын тэмдэглэл, даалгаврыг уншиж/өөрийн эрхийн хүрээнд шинэчилж чадна.
2. Тойрог A-ийн тэргүүлэгч B–O тойргийн гишүүн болон тойргийн мэдээлэлд ID-г шууд тааруулж хүсэлт явуулсан ч мэдээлэл авахгүй.
3. `circle_id` байхгүй эсвэл UUID буруу бол тойргийн тэргүүлэгчийн хүсэлт зөвшөөрөгдөхгүй.
4. Энгийн гишүүнд `circle_leader` role болон тойргийн удирдлагын эрх очоогүй байна.
5. Tenant өөр хэрэглэгчийн ID эсвэл хүсэлтийн параметрээр солигдохгүй.
6. Зөвшөөрөгдөөгүй хүсэлтүүдийн audit мөрийг шалгана.

Өмнөх өгөгдөлд `circle_id` байхгүй бол тойргийн тэргүүлэгчид харагдахгүй байж болох тул production-д нэвтрүүлэхээс өмнө зөвшөөрөгдсөн эх сурвалжаар өгөгдлийг нөхөж, мөр бүрийг тулган баталгаажуулна. Хамаарал тодорхойгүй бүртгэлийг автоматаар аль нэг тойрогт оноохгүй.

## 4. Backend environment

Production backend-ийн secret/environment тохиргоонд дараах утгыг provider-ийн console-оор оруулна:

```env
OIDC_ISSUER=https://auth.otunion.org/realms/ot-union
OIDC_AUDIENCE=ot-union-api
OIDC_JWKS_URL=https://auth.otunion.org/realms/ot-union/protocol/openid-connect/certs
```

Issuer URL нь тухайн realm-ийн discovery document дахь `issuer` утгатай тэмдэгт бүрээрээ таарах ёстой. Discovery endpoint:
`https://auth.otunion.org/realms/ot-union/.well-known/openid-configuration`

Дээрх URL-үүд нь Keycloak-ийн ердийн realm endpoint-ийн жишээ. DNS/realm бодитоор ажиллаж эхэлсний дараа discovery document-оос шалгаж баталгаажуулна. Нууц утга, admin password, client secret-ийг GitHub-д commit хийхгүй, чатанд илгээхгүй.

## 5. Production-д нээхээс өмнөх шалгалт

- [ ] DNS: `auth.otunion.org` зөв hosting target руу заасан.
- [ ] HTTPS: хүчинтэй TLS сертификаттай.
- [ ] Discovery document нээгдэж, issuer зөв.
- [ ] JWKS endpoint нээгдэж, signing key буцаж байна.
- [ ] Тест access token-ийн `iss`, `aud`, `sub`, `tenant_id`, `scope`, `exp`, `iat` шалгагдсан.
- [ ] Буруу issuer/audience/tenant болон эрхгүй token-ийг API татгалздаг.
- [ ] Нэг tenant-ийн хэрэглэгч нөгөө tenant-ийн өгөгдөлд хүрч чадахгүй.
- [ ] Browser login + secure BFF/session flow end-to-end ажилласан.
- [ ] Audit log, нууцын удирдлага, backup/restore, administrator MFA шалгагдсан.

## 6. Одоогийн хязгаарлалт ба дараагийн ажил

- Keycloak сервер, DNS, TLS, realm эсвэл client-ийг энэ repository commit дангаараа үүсгэхгүй.
- Backend token validation бэлэн боловч browser login/session bridge хараахан хэрэгжээгүй.
- Нэвтрэлтийн шийдлийг бүрэн баталгаажуулж, authenticated end-to-end тест амжилттай болтол PR #49-ийг production-ready гэж үзэхгүй.
- Эхлээд hosting provider болон DNS удирдлагын эрхийг баталгаажуулж, Keycloak байрлуулах орчныг сонгоно.