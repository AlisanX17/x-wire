# X-Wire API

[فارسی](#فارسی) · [English](#english)

## فارسی
کلید را از صفحه‌ی API پنل بسازید. آدرس پایه `https://DOMAIN/v1` و هدر `Authorization: Bearer KEY` است.

| مسیر | |
|---|---|
| `GET /info` | نسخه، آمار، نودها |
| `GET /server` | منابع سرورها |
| `GET /nodes` | فهرست نودها |
| `GET /users` | همه‌ی کاربران |
| `POST /users` | ساخت کاربر |
| `GET /users/{id}` | یک کاربر با کانفیگ |
| `PATCH /users/{id}` | ویرایش و تمدید |
| `DELETE /users/{id}` | حذف |
| `POST /users/{id}/toggle` | روشن و خاموش |
| `POST /users/{id}/reset` | صفر کردن مصرف |
| `POST /users/{id}/renew` | +30 روز |
| `POST /users/{id}/revoke` | کلید جدید و آزاد کردن دستگاه‌ها |

```bash
curl -X POST https://DOMAIN/v1/users -H "Authorization: Bearer KEY" \
  -d '{"name":"ali","gb":30,"days":30,"devices":2,"node":""}'
```

`name`: حروف انگلیسی، عدد، `_` و `-` تا ۱۵ نویسه. `gb`، `days`، `devices`: صفر یعنی نامحدود. `node`: شناسه از `/nodes`، خالی یعنی سرور اصلی.
خطاها: 400 ورودی نامعتبر، 401 کلید نادرست، 404 پیدا نشد.

## English
Create a key on the panel's API page. Base URL `https://DOMAIN/v1`, header `Authorization: Bearer KEY`.

| Endpoint | |
|---|---|
| `GET /info` | Version, totals, nodes |
| `GET /server` | Server usage |
| `GET /nodes` | Node list |
| `GET /users` | All users |
| `POST /users` | Create user |
| `GET /users/{id}` | One user with config |
| `PATCH /users/{id}` | Edit and renew |
| `DELETE /users/{id}` | Delete |
| `POST /users/{id}/toggle` | Enable or disable |
| `POST /users/{id}/reset` | Reset usage |
| `POST /users/{id}/revoke` | New keys, clear devices |

```bash
curl -X POST https://DOMAIN/v1/users -H "Authorization: Bearer KEY" \
  -d '{"name":"ali","gb":30,"days":30,"devices":2,"node":""}'
```

`name`: up to 15 Latin letters, digits, `_` or `-`. `gb`, `days`, `devices`: 0 means unlimited. `node`: id from `/nodes`, empty means the main server.
Errors: 400 bad input, 401 bad key, 404 not found.
