<p align="center"><img src="docs/banner.svg" alt="ایکس‌وایر"></p>

<p align="center"><img src="docs/features.svg" alt="محدودیت دستگاه، تنظیم بازی، پیشخوان تازه"></p>

<div dir="rtl">

پنل ساده و مینیمال وایرگارد با تانل BackPack. نسخه‌ی **0.0.2 beta**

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

<p align="center"><img src="docs/flow.svg" alt="دستگاه، سرور ایران، تانل، سرور خارج، اینترنت"></p>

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
