# Toobit Trend Hunter — MVP

## هشدار امنیتی
هر توکن تلگرامی که در چت یا جای عمومی ارسال شده را در BotFather با `/revoke` باطل کنید. توکن تازه را فقط در GitHub Secrets بگذارید. برای این نسخه هیچ Toobit API key لازم نیست.

## نصب
1. یک GitHub repository بسازید و این فایل‌ها را در آن آپلود کنید.
2. در Settings → Secrets and variables → Actions دو secret بسازید:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`
3. در Actions، workflow به نام `Toobit Trend Hunter scan` را انتخاب و Run workflow کنید.
4. در صورت موفقیت، `data/signals.json` و `data/sent.json` به مخزن commit می‌شوند.
5. برای داشبورد محلی: `pip install -r requirements.txt` سپس `streamlit run dashboard.py`.

## دریافت chat_id
بعد از Start در ربات خودتان، از مرورگر یا curl آدرس زیر را با توکن جدید و خصوصی اجرا کنید:
`https://api.telegram.org/bot<TOKEN>/getUpdates`
مقدار `message.chat.id` در پاسخ همان chat_id است. توکن را در URL ارسالی به دیگران یا اسکرین‌شات آشکار نکنید.
اگر update قدیمی/خالی بود، یک پیام تازه مثل `/start` به ربات بفرستید و دوباره getUpdates را اجرا کنید.
اگر webhook فعال است، ابتدا با Bot API متد `deleteWebhook` آن را پاک کنید.

## محدودیت‌های مهم این MVP
- اسکنر ابتدا 35 قرارداد USDT-M با بیشترین حجم quote را بررسی می‌کند؛ نه همه قراردادها.
- تشخیص 15M در این نسخه یک proxy مکانیکی از sweep/reclaim و شکست کندل قبلی است؛ تشخیص کامل ICT/OB/FVG نیست.
- ADX/EMA و تمام شروط باید روی کندل بسته‌شده محاسبه شوند.
- امتیاز 85 یک امتیاز طراحی‌شده است، نه احتمال برد یا نتیجه بک‌تست.
- هدف 2–3 ستاپ، سهمیه اجباری نیست؛ ممکن است بعضی روزها هیچ ستاپی ندهد.
- GitHub Actions ممکن است اجرا را با تأخیر انجام دهد و برای اعلان لحظه‌ای یا داشبورد زنده مناسب نیست.
- قبل از معامله واقعی، حداقل 50 سیگنال را ثبت و با کارمزد/اسلیپیج بررسی کنید.
