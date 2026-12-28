# X-Wire API

## فارسی
کلید را از بخش «API» پنل بسازید (فقط یک بار نمایش داده می‌شود).
آدرس پایه و هدر: `https://DOMAIN/v1` · `Authorization: Bearer <key>`

```
GET /info · GET /users · GET /users/{id}
POST /users   {"name":"ali","gb":30,"days":30,"devices":2,"node":""}
PATCH /users/{id}   {"gb":50,"days":30,"devices":1,"node":"","reset":true}
DELETE /users/{id}
```

`name` فقط حروف انگلیسی، عدد، `_` و `-` تا ۱۵ نویسه است. `gb` و `days` و `devices` با مقدار ۰ نامحدود هستند. `node` شناسه‌ی نود از `/info` است و خالی یعنی سرور اصلی.
پاسخ کاربر شامل `sub_url` و `config` است. خطاها: 401 کلید نادرست، 400 ورودی نامعتبر، 404 پیدا نشد.

## English
Create a key on the panel's API page (shown once).
Base URL and header: `https://DOMAIN/v1` · `Authorization: Bearer <key>`

```
GET /info · GET /users · GET /users/{id}
POST /users   {"name":"ali","gb":30,"days":30,"devices":2,"node":""}
PATCH /users/{id}   {"gb":50,"days":30,"devices":1,"node":"","reset":true}
DELETE /users/{id}
```

`name` is up to 15 Latin letters, digits, `_` or `-`. `0` means unlimited for `gb`, `days` and `devices`. `node` is a node id from `/info`; empty means the main server.
User responses include `sub_url` and `config`. Errors: 401 bad key, 400 bad input, 404 not found.
