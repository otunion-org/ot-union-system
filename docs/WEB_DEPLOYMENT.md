# OT UNION веб байршуулалт ба домэйн холболт

## Одоогийн байдал

- Туршилтын веб: https://otunion-org.github.io/ot-union-system/
- Эх кодын салбар: `integration/combined-platform`
- Production API, OIDC/MFA болон бодит өгөгдлийн санг бүрэн тохируулж баталгаажуулаагүй.
- `otunion.org` домэйн энэ баримтаар автоматаар өөрчлөгдөхгүй.

## Custom domain-д бэлтгэх

GitHub repository-ийн **Settings → Secrets and variables → Actions → Variables** хэсэгт дараах repository variables-ийг тохируулна:

| Variable | Утга |
|---|---|
| `OT_UNION_CUSTOM_DOMAIN` | `otunion.org` (DNS GitHub Pages руу чиглүүлэхэд бэлэн болсны дараа) |
| `VITE_API_BASE_URL` | HTTPS API үндсэн хаяг; frontend-ийн API замын тохиргоотой тааруулна |

Custom domain variable хоосон үед одоогийн GitHub Pages repository subpath хэвээр байна. Variable тохируулсан үед build root path ашиглаж, `dist/CNAME` үүсгэнэ.

## DNS ба GitHub Pages

1. Домэйн бүртгэгчийн DNS удирдлагаас өмнөх зөрчилтэй A, AAAA, CNAME бичлэгүүдийг шалгана.
2. GitHub Pages-ийн одоогийн албан ёсны DNS зааврын дагуу apex domain-д A/AAAA эсвэл www дэд домэйнд CNAME бичлэг тохируулна. IP хаягийг энд хатуу кодлохгүй; GitHub-ийн зааврыг дагана.
3. Repository → Settings → Pages → Custom domain хэсэгт `otunion.org` оруулж DNS шалгалтыг хийнэ.
4. DNS баталгаажсаны дараа Enforce HTTPS-г идэвхжүүлнэ.
5. Actions deployment амжилттай болсны дараа root URL, HTTPS, navigation, refresh болон API холболтыг шалгана.

## Аюулгүй байдлын босго

- API зөвхөн HTTPS ашиглана.
- OIDC issuer/audience/JWKS болон MFA-г сервер талд тохируулна.
- Нууц түлхүүр, access token-ийг GitHub Variables эсвэл frontend build-д хэзээ ч байрлуулахгүй. Frontend variables нь хэрэглэгчдэд харагддаг.
- CORS allowlist-д зөвхөн баталгаажсан веб домэйныг оруулна.
- Нэвтрэлт, tenant isolation, RBAC, аудит, backup, monitoring шалгалт дуусахаас өмнө бодит гишүүний болон санхүүгийн мэдээлэл оруулахгүй.
- Энэ deployment нь туршилтын веб; production readiness гэсэн баталгаа биш.

## Rollback

Custom domain DNS эсвэл Pages тохиргоо асуудалтай бол `OT_UNION_CUSTOM_DOMAIN` variable-ийг хоосолж, workflow-г дахин ажиллуулснаар repository subpath build руу буцна. DNS-ийн өөрчлөлтийг домэйн бүртгэгч дээр тусад нь буцаана.
