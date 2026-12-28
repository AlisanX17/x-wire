<p align="center"><img src="docs/banner.svg" alt="X-Wire"></p>

<div dir="rtl">

پنل ساده و مینیمال وایرگارد با تانل BackPack. نسخه‌ی **0.0.1 beta**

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

## امکانات

- پیشخوان با آمار و نمودار ۳۰ روزه
- کاربران با حجم، مدت، QR و فایل کانفیگ
- فروشندگان با سهمیه‌ی حجم
- حالت روز و شب

## ساختار

</div>

```
app/       server.py, web/
scripts/   install.sh, update.sh, common.sh
docs/      banner.svg
licenses/  OFL.txt
```

<div dir="rtl">

تانل: [BackPack](https://github.com/AminMGMT/BackPack) از AminMGMT · فونت: [Vazirmatn](https://github.com/rastikerdar/vazirmatn) (OFL) · [حمایت مالی](https://reymit.ir/alisanshirzad)

</div>
