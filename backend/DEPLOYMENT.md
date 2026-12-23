# OT UNION API — Серверт байрлуулах заавар

Энэ Docker image нь FastAPI backend-ийг hosting орчинд ажиллуулах суурь юм. GitHub Pages нь зөвхөн статик frontend байршуулдаг тул API-г тусдаа backend hosting болон PostgreSQL үйлчилгээтэй байрлуулах шаардлагатай.

## 1. Урьдчилсан нөхцөл

- HTTPS дэмждэг backend hosting.
- Managed PostgreSQL эсвэл хамгаалалттай PostgreSQL сервер.
- OIDC identity provider: issuer, audience, JWKS URL.
- MFA-г identity provider дээр идэвхжүүлсэн байх.
- Нууц тохиргоог зөвхөн hosting-ийн secret/environment тохиргоонд хадгалах.
- Database backup болон сэргээх туршилтын төлөвлөгөө.

## 2. Docker image

Build хийх context нь repository root биш, `backend/` байна:

```bash
docker build -t ot-union-api ./backend
docker run --rm -p 8000:8000 --env-file backend/.env ot-union-api
```

Hosting үйлчилгээний build context болон Dockerfile path-ийг `backend` гэж тохируулна.

## 3. Шаардлагатай environment variables

```env
APP_ENV=production
API_PREFIX=/api/v1
DATABASE_URL=postgresql+psycopg://<user>:<password>@<host>:5432/<database>
OIDC_ISSUER=https://<identity-provider>/<tenant>
OIDC_AUDIENCE=<api-audience>
OIDC_JWKS_URL=https://<identity-provider>/.well-known/jwks.json
```

Дээрх утгууд нь жишээ placeholder. Бодит утгыг сонгосон identity provider болон database hosting-оос авна. Нууц үг, токен, бодит URL-ийг Git-д commit хийхгүй.

## 4. Migration ба ажиллуулах дараалал

Шинэ хувилбар бүрт deployment release command-оор эхлээд migration ажиллуулна:

```bash
cd backend
alembic upgrade head
```

Дараа нь контейнерийг ажиллуулна. Migration амжилтгүй бол шинэ хувилбарыг production-д шилжүүлэхгүй.

## 5. Шалгах хаягууд

- `GET /health` — процесс амьд эсэх.
- `GET /api/v1/status` — API хувилбарын мэдээлэл.
- `GET /docs` — API баримтжуулалт. Production дээр нийтийн хандалтыг хязгаарлах эсвэл унтраах тохиргоог тусад нь хийх шаардлагатай.

## 6. Ашиглалтад оруулах хориглох нөхцөл

Дараах зүйлс бүрэн шийдэгдээгүй үед бодит гишүүн, ажилтан, хууль зүйн хэрэг, осол, санхүүгийн мэдээлэл оруулахгүй:

- Identity provider сонгож OIDC/JWKS тохируулж, MFA болон эрхийн хүрээний олголтыг турших.
- PostgreSQL-д холбож migration, backup/restore, tenant isolation-ийг шалгах.
- HTTPS, CORS allowlist, rate limiting, monitoring, alerting болон аудитын хамгаалалт.
- OT Union Hub-ийн албан ёсны зөвхөн-унших API гэрээ, эрх бүхий токен.
- Хандалтын эрхийн матриц, мэдээлэл хадгалах хугацаа, мэдээллийн эзний зөвшөөрөл ба хариуцлагын журам.
- Аюулгүй байдлын болон хэрэглэгчийн хүлээн авах туршилт.

Энэ файл нь hosting account үүсгэсэн, API-г интернетэд байршуулсан, эсвэл production бэлэн болсон гэсэн утга агуулахгүй.
