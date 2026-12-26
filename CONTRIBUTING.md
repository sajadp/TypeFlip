# Contributing to TypeFlip

Use Windows x64 and follow the build steps in README.md. Branch from main and keep each pull request focused on one behavior.

- For a layout change, identify the Windows layout and physical keys, include a minimal synthetic example in both directions, and add regression tests under tests. Keep shared mappings in extension/layouts.json. Do not silently replace ambiguous characters.
- For desktop changes, test focus changes, a missing selection and clipboard preservation. Run the unit suite, isolated Windows control test and hotkey test before submitting. Include Windows version, destination editor and expected versus actual results.
- For interface changes, check both languages, both themes and high DPI. Screenshots must use synthetic examples.
- Never attach clipboard dumps, personal documents or account details. Report security issues using SECURITY.md.

Contributions are accepted under GPL-3.0-only. Please confirm you have the right to submit code and artwork.

## مشارکت

تغییر را در یک شاخه جدا انجام دهید و برای هر ایراد یک نمونه ساختگی و تست بازگشت اضافه کنید. برای تغییر چیدمان، نام کیبورد و کلید فیزیکی را بنویسید. خروجی آزمون‌ها، نسخه ویندوز و نام ویرایشگر را در درخواست ادغام ذکر کنید. اطلاعات واقعی کلیپ‌بورد و اسناد شخصی را منتشر نکنید.
