<p align="center"><img src="docs/banner.svg" alt="ایکس‌وایر"></p>

<div dir="rtl">

ایکس‌وایر پنل مدیریت وایرگارد است. اتصال کاربر از سرور ایران و تانل BackPack به سرور خارج می‌رسد و می‌تواند از یک نود دیگر خارج شود. نسخه‌ی **0.0.4 beta**

</div>

<p align="center"><img src="docs/features.svg" alt="کاربران، صفحه اشتراک، نودها، API، دو زبان، روز و شب"></p>

<div dir="rtl">

## نصب

اول سرور ایران، بعد سرور خارج. دستور هر دو یکی است (با کاربر root):

</div>

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/AlisanX17/X-WireGuard/main/install.sh)
```

<div dir="rtl">

۱. روی سرور ایران گزینه‌ی ۱ را بزنید و کد اتصال `XW1:...` را کپی کنید.
۲. رکورد A دامنه را روی IP سرور ایران بگذارید.
۳. روی سرور خارج گزینه‌ی ۲ را بزنید، کد، IP ایران و دامنه را وارد کنید.

## آپدیت

روی هر دو سرور. نصب قدیمی خودکار به X-Wire منتقل می‌شود و کاربران حفظ می‌شوند.

</div>

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/AlisanX17/X-WireGuard/main/install.sh) update
```

<div dir="rtl">

## مسیر اتصال

</div>

<p align="center"><img src="docs/flow.svg" alt="کاربر، سرور ایران، سرور اصلی، نودها"></p>

<div dir="rtl">

## افزودن نود

۱. در پنل، بخش «نودها»، نام و IP سرور تازه را وارد کنید و کلید نصب را کپی کنید.
۲. روی همان سرور دستور نصب را اجرا کنید، گزینه‌ی ۳ را بزنید و کلید را بچسبانید.
۳. پورت `51821/udp` باز باشد. وضعیت «وصل» در پنل دیده می‌شود.
۴. هنگام ساخت یا ویرایش کاربر، لوکیشن را انتخاب کنید.

کاربر هیچ‌وقت مستقیم به نود وصل نمی‌شود. اگر نود قطع شود، اینترنت کاربرانش هم قطع می‌شود و از سرور اصلی نشت نمی‌کند. مسیر یک پرش اضافه دارد، پس نود نزدیک به سرور اصلی پینگ بهتری می‌دهد.

## API

کلید را از بخش API بسازید. آدرس پایه `https://دامنه-پنل/v1` است.

</div>

```bash
curl -H "Authorization: Bearer $KEY" https://panel.example.com/v1/info
curl -H "Authorization: Bearer $KEY" -d '{"name":"ali","gb":30,"days":30,"devices":2}' https://panel.example.com/v1/users
curl -H "Authorization: Bearer $KEY" -X PATCH -d '{"days":60}' https://panel.example.com/v1/users/ID
curl -H "Authorization: Bearer $KEY" -X DELETE https://panel.example.com/v1/users/ID
```

<div dir="rtl">

## محدودیت دستگاه (HWID)

خود وایرگارد شناسه‌ی دستگاه ندارد، برای همین محدودیت روی **لینک اشتراک** اعمال می‌شود. برنامه‌هایی مثل Happ و v2RayTun این شناسه را می‌فرستند.

- عدد ۰ یعنی نامحدود.
- برای کاربر محدود فقط لینک اشتراک بدهید. فایل `.conf` و QR این محدودیت را دور می‌زنند.
- «آزاد کردن دستگاه‌ها» کلید را هم عوض می‌کند تا دستگاه قبلی قطع شود.
- شناسه را برنامه می‌فرستد و کاربر حرفه‌ای می‌تواند جعلش کند.

## برای بازی

سرور ایرانِ نزدیک انتخاب کنید و اگر شبکه اجازه می‌دهد تانل `kcp` یا `quic` بگذارید. پینگ نهایی به مسیر شبکه بستگی دارد.

## ساختار

</div>

```
app/       server.py, web/
scripts/   install.sh, update.sh, common.sh
docs/      banner.svg, features.svg, flow.svg
licenses/  OFL.txt
```

<div dir="rtl">

تانل: [BackPack](https://github.com/AminMGMT/BackPack) از AminMGMT · فونت: [Estedad](https://github.com/aminabedi68/Estedad) (OFL) · [حمایت مالی](https://reymit.ir/alisanshirzad)

</div>

## 0.0.4 — Nodes
User → Iran → node. Traffic no longer passes through the main server. Add the node in the panel, run option 4 on Iran and option 3 on the node with the same key. Old nodes must be reinstalled.
