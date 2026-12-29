# فهرس الشغل

كل فولدر وكل ملف ووظيفته. الفهرس بيتولّد من INDEX.json — متعدّلوش بإيد.

## proj-c-c5cda5 — عايز برنامج صغير على اللاب بتاعي: أخده ملف أسعار الموردين (C

الطلب: عايز برنامج صغير على اللاب بتاعي: أخده ملف أسعار الموردين (CSV) ويطلع لي بوستات تليجرام جاهزة لكل منتج، وأنا أراجعها قبل النشر.

المطلوب في الطلب ده دلوقتي: التصميم بس — كل شاشة وكل حالة، عشان أوافق ق

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| تصميم الشاشة الرئيسية ورفع الملف | proj-c-c5cda5/part_1 | motion | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_1/test_part.py |
| تصميم شاشة مراجعة وتعديل البوستات | proj-c-c5cda5/part_2 | graphic | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_2/test_part.py |
| وحدة قراءة ومعالجة ملفات الـ CSV | proj-c-c5cda5/part_csv_parser | backend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_csv_parser/test_part.py |
| واجهة مستخدم سطح المكتب وشاشات التطبيق | proj-c-c5cda5/part_desktop_ui | backend | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_desktop_ui/test_part.py |
| وحدة توليد وتنسيق بوستات تليجرام | proj-c-c5cda5/part_telegram_formatter | data_eng | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_telegram_formatter/test_part.py |

## وظيفة كل ملف

- `part.md` — التسليم نفسه — المحتوى اللي بيتقرا
- `part.spec.json` — مواصفة الجزء: معايير القبول والنوع واللغة
- `part.meta.json` — حالة الجزء: مين عمله، المحاولات، نتيجة المراجعة
- `test_part.py` — اختبار صغير للجزء ده لوحده — بيرجع 0 لو عدّى
