# OT UNION — API тохиргооны нэгдсэн стандарт

Огноо: 2026-12-27
Төлөв: кодын өөрчлөлт; BFF/session үйлчилгээ хараахан байршаагүй.

## Өөрчлөлт

- `web/assets/api-config.js` нь API base path-ийг нэг цэгээс уншина.
- Баримт бичиг, хурлын, порталын API адаптерууд энэ төв тохиргоог импортолно.
- Зөвхөн same-origin relative path (`/api/v1` гэх мэт) зөвшөөрнө. Бүрэн домэйн, protocol-relative URL болон backslash бүхий утгыг хориглоно.
- Үндсэн `web/index.html`-д API тохиргоог хоосон default болгосон. Хамгаалагдсан BFF байхгүй үед API хүсэлт хийхгүй, adapter нь `not_ready` төлөв буцаана.
- Удирдлагын орчны хамтын гэрээ болон AI API кодын Render рүү шууд browser fetch хийх fallback-ийг хааж, зөвхөн same-origin path шаардана.
- `web/` болон `frontend/` mirror файлууд ижил агуулгатайгаар шинэчлэгдсэн.

## Чухал хязгаарлалт

Энэ өөрчлөлт нь BFF эсвэл нэвтрэлтийг шинээр үүсгээгүй. GitHub Pages static hosting дээр `/api/v1` endpoint ажиллана гэж үзэхгүй. Одоогийн production нэвтрэлтийг амжилттай болсон гэж зарлахгүй.

Дараагийн хэрэгжүүлэлтэд нэг origin-ийн BFF/session endpoint-ийг staging дээр байгуулж, OIDC provider сонголт батлагдсаны дараа API base path-ийг идэвхжүүлнэ. Тэр хүртэл хоосон тохиргоо нь зориудын fail-closed төлөв.

## Аюулгүй байдлын үр дүн

- Browser JavaScript-аас Render API домэйн рүү шууд fallback хийхийг зогсооно.
- Bearer token-ийг localStorage/sessionStorage-д хадгалах шинэ код нэмээгүй.
- Production DNS, Render environment, database, secrets болон deployment-д өөрчлөлт хийгээгүй.
