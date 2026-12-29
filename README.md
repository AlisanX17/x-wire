<div dir="rtl">

![X-Wire](docs/banner.svg)

ایکس‌وایر پنل مدیریت وایرگارد است. اتصال کاربر وارد سرور ایران می‌شود و از تانل به سرور اصلی یا نود می‌رسد.

![مسیر](docs/flow.svg)

![امکانات](docs/features.svg)

## نصب
۱. رکورد A دامنه را روی IP سرور ایران بگذارید.
۲. دستور زیر را اول روی سرور ایران (گزینه‌ی ۱) و بعد روی سرور اصلی (گزینه‌ی ۲) اجرا کنید.

</div>

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/AlisanX17/X-WireGuard/main/install.sh)
```

<div dir="rtl">

**نود:** در پنل نود بسازید، دستور بالا را روی سرور نود اجرا کنید، گزینه‌ی ۳ و کلید.
در فایروال دیتاسنتر ایران، برای نود شماره‌ی N پورت `3100+N` و پورت UDP `51900+N` باز باشد.

## آپدیت
روی هر سرور همین یک دستور را اجرا کنید. ترتیب: سرور اصلی، ایران، نودها.

</div>

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/AlisanX17/X-WireGuard/main/install.sh) update
```

<div dir="rtl">

## حذف
سرویس‌های ایکس‌وایر را پاک می‌کند و از داده‌ها در `/root` یک نسخه نگه می‌دارد.

</div>

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/AlisanX17/X-WireGuard/main/install.sh) uninstall
```

<div dir="rtl">

## حذف کامل
ایکس‌وایر، داده‌ها و همه‌ی بکاپ‌های روی سرور را پاک می‌کند. برگشت ندارد.

</div>

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/AlisanX17/X-WireGuard/main/install.sh) purge
```

<div dir="rtl">

## مستندات
[API — فارسی و English](docs/API.md)

</div>

Font license: [OFL](licenses/OFL.txt)
