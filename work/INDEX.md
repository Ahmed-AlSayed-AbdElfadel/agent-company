# فهرس الشغل

كل فولدر وكل ملف ووظيفته. الفهرس بيتولّد من INDEX.json — متعدّلوش بإيد.

## proj-c-c5cda5 — عايز برنامج صغير على اللاب بتاعي: أخده ملف أسعار الموردين (C

الطلب: عايز برنامج صغير على اللاب بتاعي: أخده ملف أسعار الموردين (CSV) ويطلع لي بوستات تليجرام جاهزة لكل منتج، وأنا أراجعها قبل النشر.

المطلوب في الطلب ده دلوقتي: التصميم بس — كل شاشة وكل حالة، عشان أوافق ق

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| وحدة قراءة ومعالجة ملفات الـ CSV | proj-c-c5cda5/csv_parser | android | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/csv_parser/test_part.py |
| وحدة معالجة ملفات CSV | proj-c-c5cda5/csv_processor | None | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/csv_processor/test_part.py |
| معالج ملفات CSV | proj-c-c5cda5/data_processor | None | queued | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/data_processor/test_part.py |
| اختبارات التكامل الشاملة | proj-c-c5cda5/integration_tests | cyber | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/integration_tests/test_part.py |
| نقطة الدخول الرئيسية | proj-c-c5cda5/main_cli | data_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/main_cli/test_part.py |
| مُحلل ملفات أسعار الموردين CSV | proj-c-c5cda5/part-1-csv-parser | frontend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part-1-csv-parser/test_part.py |
| مولد منشورات تليجرام التلقائي | proj-c-c5cda5/part-2-telegram-generator | data_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part-2-telegram-generator/test_part.py |
| برمجة واجهة رفع الملف والحالات | proj-c-c5cda5/part-3-desktop-ui-upload | devops | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part-3-desktop-ui-upload/test_part.py |
| برمجة واجهة مراجعة واعتماد البوستات | proj-c-c5cda5/part-4-desktop-ui-review | backend | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part-4-desktop-ui-review/test_part.py |
| وحدة معالجة ملفات الـ CSV وقراءة البيانات | proj-c-c5cda5/part_1 | android | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_1/test_part.py |
| وحدة قراءة ومعالجة ملفات الـ CSV | proj-c-c5cda5/part_1_csv_parser | data_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_1_csv_parser/test_part.py |
| وحدة توليد وتنسيق بوستات تليجرام | proj-c-c5cda5/part_2 | backend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_2/test_part.py |
| وحدة توليد نص بوستات تليجرام | proj-c-c5cda5/part_2_telegram_generator | windows | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_2_telegram_generator/test_part.py |
| شاشة رفع الملف واختيار الـ CSV | proj-c-c5cda5/part_3 | frontend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_3/test_part.py |
| واجهة المستخدم وشاشات التطبيق | proj-c-c5cda5/part_3_desktop_ui | devops | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_3_desktop_ui/test_part.py |
| شاشة مراجعة المنشورات والتعديل | proj-c-c5cda5/part_4 | mobile | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_4/test_part.py |
| الملف الرئيسي لتشغيل البرنامج من سطر الأوامر main.py | proj-c-c5cda5/part_5 | software_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_5/test_part.py |
| وحدة قراءة ومعالجة ملفات الـ CSV | proj-c-c5cda5/part_csv_parser | backend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_csv_parser/test_part.py |
| تطبيق سطح المكتب وشاشات الرفع والمراجعة | proj-c-c5cda5/part_desktop_ui | android | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_desktop_ui/test_part.py |
| مولد بوستات تليجرام | proj-c-c5cda5/part_generator | mobile | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_generator/test_part.py |
| نقطة الدخول الرئيسية للبرنامج | proj-c-c5cda5/part_main | frontend | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_main/test_part.py |
| معالج ملفات الـ CSV | proj-c-c5cda5/part_parser | frontend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_parser/test_part.py |
| وحدة توليد وتنسيق بوستات تليجرام | proj-c-c5cda5/part_telegram_formatter | android | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_telegram_formatter/test_part.py |
| واجهة سطح المكتب وشاشات الاستعراض | proj-c-c5cda5/part_ui | app_eng | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/part_ui/test_part.py |
| مولد نصوص تليجرام | proj-c-c5cda5/post_generator | backend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/post_generator/test_part.py |
| واجهة مراجعة المنشورات | proj-c-c5cda5/review_interface | software_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/review_interface/test_part.py |
| وحدة منطق المراجعة والتعديل | proj-c-c5cda5/review_logic | devops | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/review_logic/test_part.py |
| كود واجهة شاشة مراجعة المنشورات | proj-c-c5cda5/review_screen_code | software_eng | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/review_screen_code/test_part.py |
| محرك صياغة منشورات تليجرام | proj-c-c5cda5/telegram_formatter | windows | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/telegram_formatter/test_part.py |
| منطق واجهة المستخدم | proj-c-c5cda5/ui_logic | android | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/ui_logic/test_part.py |
| كود واجهة شاشة رفع الملف | proj-c-c5cda5/upload_screen_code | android | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-c-c5cda5/upload_screen_code/test_part.py |

## proj-html-css-js-6dbc42 — وكيل تصميم واجهات: يطلع HTML/CSS/JS شغال للشاشات بدل الوصف، 

الطلب: وكيل تصميم واجهات: يطلع HTML/CSS/JS شغال للشاشات بدل الوصف، ويتراجع بنفس البوابات.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| ملف التشغيل الرئيسي من سطر الأوامر | proj-html-css-js-6dbc42/main_cli | software_eng | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-html-css-js-6dbc42/main_cli/test_part.py |
| تنسيق الواجهة CSS | proj-html-css-js-6dbc42/ui_css | motion | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-html-css-js-6dbc42/ui_css/test_part.py |
| هيكلة الواجهة الرئيسية HTML | proj-html-css-js-6dbc42/ui_html | ui | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-html-css-js-6dbc42/ui_html/test_part.py |
| منطق التشغيل والتفاعل JS | proj-html-css-js-6dbc42/ui_js | android | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-html-css-js-6dbc42/ui_js/test_part.py |

## proj-project-00f09a — محرر جراحي: اتأكد إن أي تعديل على جزء بيمس ملف الجزء بس، واك

الطلب: محرر جراحي: اتأكد إن أي تعديل على جزء بيمس ملف الجزء بس، واكتب اختبار يثبت إن باقي الملفات ما اتلمستش.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| تطوير منطق التعديل الجراحي المعزول | proj-project-00f09a/part_1 | windows | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-00f09a/part_1/test_part.py |
| كتابة اختبار آلي للتحقق من عدم تأثر باقي الملفات | proj-project-00f09a/part_2 | cyber | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-00f09a/part_2/test_part.py |

## proj-project-101930 — ميزانية توكنز ظاهرة: كل وكيل صرف كام النهاردة وتنبيه قبل الس

الطلب: ميزانية توكنز ظاهرة: كل وكيل صرف كام النهاردة وتنبيه قبل السقف.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| هيكل قاعدة البيانات لتتبع استهلاك التوكنز | proj-project-101930/part_1 | ai_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-101930/part_1/test_part.py |
| دالة حساب الاستهلاك وإرسال التنبيهات | proj-project-101930/part_2 | frontend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-101930/part_2/test_part.py |
| ملف التشغيل الرئيسي للسيستم CLI | proj-project-101930/part_3 | frontend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-101930/part_3/test_part.py |
| واجهة عرض ميزانية التوكينز اليومية | proj-project-101930/part_4 | graphic | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-101930/part_4/test_part.py |

## proj-project-1d0e77 — توحيد اللغة: كل مخرج عربي مصري بنفس النبرة.

الطلب: توحيد اللغة: كل مخرج عربي مصري بنفس النبرة.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| دليل النبرة واللهجة المصرية الموحدة | proj-project-1d0e77/part_1 | social | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-1d0e77/part_1/test_part.py |
| تحديث بوابات الجودة بالمعايير المصرية | proj-project-1d0e77/part_2 | cyber | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-1d0e77/part_2/test_part.py |
| تعديل نظام مراقبة التوكنز ليعرض التنبيهات بالمصري | proj-project-1d0e77/part_3 | frontend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-1d0e77/part_3/test_part.py |
| ملف التشغيل الرئيسي للبرنامج (CLI) | proj-project-1d0e77/part_4 | mobile | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-1d0e77/part_4/test_part.py |

## proj-project-28d187 — استكمال بعد الانقطاع: دورة اتقطعت تكمّل من نفس النقطة مش من 

الطلب: استكمال بعد الانقطاع: دورة اتقطعت تكمّل من نفس النقطة مش من الأول.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| حفظ واستعادة حالة تقدم دورة العمل | proj-project-28d187/part_1 | frontend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-28d187/part_1/test_part.py |
| ربط نقطة الاستئناف بلوحة الطلبات وميزانية التوكنز | proj-project-28d187/part_2 | app_eng | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-28d187/part_2/test_part.py |

## proj-project-29df27 — ذاكرة المشاريع: كل طلب جديد يقرا شغل نفس المشروع القديم ويكم

الطلب: ذاكرة المشاريع: كل طلب جديد يقرا شغل نفس المشروع القديم ويكمّل عليه بدل ما يبدأ من الصفر.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| هيكل قاعدة بيانات الذاكرة | proj-project-29df27/part_1 | app_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-29df27/part_1/test_part.py |
| دالة قراءة الذاكرة في الطلب الجديد | proj-project-29df27/part_2 | android | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-29df27/part_2/test_part.py |
| برنامج التشغيل الرئيسي للذاكرة | proj-project-29df27/part_3 | frontend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-29df27/part_3/test_part.py |

## proj-project-2a8428 — لوحة مكتب: كل كرسي وحالته وآخر شغله ونتيجته.

الطلب: لوحة مكتب: كل كرسي وحالته وآخر شغله ونتيجته.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| هيكل بيانات الكراسي والحالة | proj-project-2a8428/part_1 | devops | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-2a8428/part_1/test_part.py |
| واجهة سطر الأوامر التشغيلية الرئيسية | proj-project-2a8428/part_2 | mobile | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-2a8428/part_2/test_part.py |
| قائمة متطلبات البيانات والمواصفات | proj-project-2a8428/part_3 | graphic | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-2a8428/part_3/test_part.py |

## proj-project-35a420 — عربي كامل: الطلب والمخرج والتقارير كلها عربي من غير خلط.

الطلب: عربي كامل: الطلب والمخرج والتقارير كلها عربي من غير خلط.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| قائمة اقتراح الأعمال الجديدة | proj-project-35a420/part_1 | data_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-35a420/part_1/test_part.py |
| توليد وصف وأفكار صور المنتجات | proj-project-35a420/part_2 | writer | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-35a420/part_2/test_part.py |
| مقارنة عروض الأدوات المجانية | proj-project-35a420/part_3 | analyst | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-35a420/part_3/test_part.py |
| برنامج التشغيل الرئيسي للأنظمة | proj-project-35a420/part_4 | data_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-35a420/part_4/test_part.py |

## proj-project-5bb74c — بوابة التصميم الأول: اتأكد إن كل طلب بناء بيطلع تصميم بصور ق

الطلب: بوابة التصميم الأول: اتأكد إن كل طلب بناء بيطلع تصميم بصور قبل أي كود، واكتب في التقرير إن ده حصل.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| إجراءات بوابة التصميم الأول وتوثيقها | proj-project-5bb74c/part_1 | ux | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-5bb74c/part_1/test_part.py |
| إعداد التقرير النهائي لبوابة التصميم الأول | proj-project-5bb74c/part_2 | ux | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-5bb74c/part_2/test_part.py |

## proj-project-68f1dc — تقرير يومي مختصر: إيه اللي اتعمل، إيه اللي اترفض وليه، وإيه 

الطلب: تقرير يومي مختصر: إيه اللي اتعمل، إيه اللي اترفض وليه، وإيه المستني قرار.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| قالب التقرير اليومي وتجميع البيانات | proj-project-68f1dc/part_1 | growth | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-68f1dc/part_1/test_part.py |
| استخراج حالة الطلبات والأجزاء المرفوضة من لوحة الطلبات | proj-project-68f1dc/part_2 | analyst | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-68f1dc/part_2/test_part.py |
| كود سكريبت لتوليد التقرير اليومي وتصديره | proj-project-68f1dc/part_3 | backend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-68f1dc/part_3/test_part.py |

## proj-project-6dd5d1 — مقارنة عروض: قارن أدوات وموديلات مجانية واختار الأصلح بالأرق

الطلب: مقارنة عروض: قارن أدوات وموديلات مجانية واختار الأصلح بالأرقام.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| تحديد قائمة الموديلات المجانية | proj-project-6dd5d1/part_1 | analyst | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-6dd5d1/part_1/test_part.py |
| جدول مقارنة المعايير والأرقام | proj-project-6dd5d1/part_2 | prompt_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-6dd5d1/part_2/test_part.py |
| اختيار الموديل الأصلح وكتابة التقرير النهائي | proj-project-6dd5d1/part_3 | software_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-6dd5d1/part_3/test_part.py |

## proj-project-819a20 — مراجعة تجربة المستخدم: تراجع الخطوات وتقول فين الزحمة قبل ال

الطلب: مراجعة تجربة المستخدم: تراجع الخطوات وتقول فين الزحمة قبل البناء.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| تحليل خطوات رحلة المستخدم الحالية | proj-project-819a20/part_1 | ux | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-819a20/part_1/test_part.py |
| تحديد نقاط الزحمة والاحتقان في الواجهة | proj-project-819a20/part_2 | cyber | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-819a20/part_2/test_part.py |
| سكريبت بايثون للتحقق من تدفق البيانات الرئيسي | proj-project-819a20/part_3 | data_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-819a20/part_3/test_part.py |

## proj-project-89f9f8 — تنبيه تليجرام: أول ما تسليم يخلص أو جزء يترفض.

الطلب: تنبيه تليجرام: أول ما تسليم يخلص أو جزء يترفض.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| إعداد بوت تليجرام ووظيفة الإرسال الأساسية | proj-project-89f9f8/part_1 | data_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-89f9f8/part_1/test_part.py |
| قائمة أحداث النظام المطلوبة للتنبيه | proj-project-89f9f8/part_2 | backend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-89f9f8/part_2/test_part.py |
| تكامل التنبيهات مع حالة لوحة المكتب والتسليمات | proj-project-89f9f8/part_3 | devops | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-89f9f8/part_3/test_part.py |

## proj-project-9a525a — متابعة الطلبات الناقصة: تفتح الطلبات اللي اتقفلت ناقصة وتكمّ

الطلب: متابعة الطلبات الناقصة: تفتح الطلبات اللي اتقفلت ناقصة وتكمّلها.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| فحص وتحديد الطلبات الناقصة | proj-project-9a525a/part-1 | analyst | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-9a525a/part-1/test_part.py |
| ملف التشغيل الرئيسي للطلبات الناقصة main.py | proj-project-9a525a/part-2 | frontend | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-9a525a/part-2/test_part.py |

## proj-project-9bcfff — بوابات جودة لكل نوع تسليم: كود، جدول، تصميم، بوست متجر، دليل

الطلب: بوابات جودة لكل نوع تسليم: كود، جدول، تصميم، بوست متجر، دليل.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| إطار عمل بوابات الجودة لأنواع التسليم المختلفة | proj-project-9bcfff/part_1 | cyber | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-9bcfff/part_1/test_part.py |
| نظام استكمال المهام بعد الانقطاع | proj-project-9bcfff/part_2 | windows | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-9bcfff/part_2/test_part.py |
| مراقبة ميزانية التوكِنز اليومية والتنبيهات | proj-project-9bcfff/part_3 | devops | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-9bcfff/part_3/test_part.py |
| تنسيق التقرير اليومي المختصر | proj-project-9bcfff/part_4 | cyber | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-9bcfff/part_4/test_part.py |
| الملف الرئيسي للتشغيل CLI | proj-project-9bcfff/part_5 | None | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-9bcfff/part_5/test_part.py |

## proj-project-abad4f — لوحة طلبات: صفحة تعرض كل طلب وحالته والأجزاء المرفوضة، تفتح 

الطلب: لوحة طلبات: صفحة تعرض كل طلب وحالته والأجزاء المرفوضة، تفتح من الموبايل.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|

## proj-project-b17c71 — وصف صور المنتج: من بيانات المنتج تطلع أفكار صور ووصف جاهز لل

الطلب: وصف صور المنتج: من بيانات المنتج تطلع أفكار صور ووصف جاهز للنشر.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| هيكل بيانات المنتج وتحليل المدخلات | proj-project-b17c71/part-1 | ai_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-b17c71/part-1/test_part.py |
| توليد أفكار صور المنتج | proj-project-b17c71/part-2 | ads | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-b17c71/part-2/test_part.py |
| كتابة وصف المنتج الجاهز للنشر | proj-project-b17c71/part-3 | ads | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-b17c71/part-3/test_part.py |
| برنامج التشغيل الرئيسي للصور والأوصاف | proj-project-b17c71/part-4 | app_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-b17c71/part-4/test_part.py |

## proj-project-b8fe64 — اختبار انقطاع متعمد: الشركة تفشّل نفسها وتتأكد إن الفشل بيبا

الطلب: اختبار انقطاع متعمد: الشركة تفشّل نفسها وتتأكد إن الفشل بيبان.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| تصميم سيناريو الانقطاع المتعمد | proj-project-b8fe64/part_1 | analyst | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-b8fe64/part_1/test_part.py |
| تنفيذ سكريبت اختبار الفشل | proj-project-b8fe64/part_2 | android | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-b8fe64/part_2/test_part.py |
| تقرير رصد الفشل | proj-project-b8fe64/part_3 | cyber | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-b8fe64/part_3/test_part.py |

## proj-project-d5cb08 — تسليم جاهز للطباعة: التسليم يطلع ملف نهائي بضغطة.

الطلب: تسليم جاهز للطباعة: التسليم يطلع ملف نهائي بضغطة.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| إعداد وحدة التصدير البرمجية لملفات الطباعة | proj-project-d5cb08/part_1 | data_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-d5cb08/part_1/test_part.py |
| ملف التشغيل الرئيسي وتكامل النظام | proj-project-d5cb08/part_2 | windows | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-d5cb08/part_2/test_part.py |
| قائمة متطلبات التنسيق الجاهز للطباعة | proj-project-d5cb08/part_3 | motion | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-d5cb08/part_3/test_part.py |
| جدول معايير فحص جودة ملف الطباعة | proj-project-d5cb08/part_4 | cyber | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-d5cb08/part_4/test_part.py |

## proj-project-e82670 — بحث من جيت هب: الشركة تدوّر على مشاريع مفتوحة شبه اللي بتعمل

الطلب: بحث من جيت هب: الشركة تدوّر على مشاريع مفتوحة شبه اللي بتعمله وتاخد منها أفكار أو كود مفيد.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| استراتيجية وكيل الأمن للمشاريع المفتوحة | proj-project-e82670/part-1 | None | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-e82670/part-1/test_part.py |
| مستودعات واجهات المستخدم | proj-project-e82670/part-2 | ux | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-e82670/part-2/test_part.py |
| أداة فحص الصلاحيات الأساسية | proj-project-e82670/part-3 | None | rejected | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-e82670/part-3/test_part.py |
| ملف التشغيل الرئيسي للبحث والتحليل | proj-project-e82670/part-4 | app_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-e82670/part-4/test_part.py |

## proj-project-f3a4f6 — حماية من التكرار: نفس الطلب مرتين مايعملش شغل مكرر ولا يحرق 

الطلب: حماية من التكرار: نفس الطلب مرتين مايعملش شغل مكرر ولا يحرق توكنز.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| تصميم خوارزمية فحص التكرار | proj-project-f3a4f6/part_1 | windows | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-f3a4f6/part_1/test_part.py |
| واجهة سطر الأوامر الرئيسية لنظام الحماية | proj-project-f3a4f6/part_2 | data_eng | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-f3a4f6/part_2/test_part.py |
| دليل الاستخدام وسياسة التعامل مع الطلبات المكررة | proj-project-f3a4f6/part_3 | ads | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-f3a4f6/part_3/test_part.py |

## proj-project-fef44a — قايمة شغل الشركة: الشركة تقترح شغلها الجاي لوحدها والمدير يو

الطلب: قايمة شغل الشركة: الشركة تقترح شغلها الجاي لوحدها والمدير يوافق أو يرفض.

| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |
|-------|---------|--------|--------|-------|--------|
| اقتراح مهام جديدة للشركة | proj-project-fef44a/part_1 | pentest | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-fef44a/part_1/test_part.py |
| آلية موافقة وترخيص المدير | proj-project-fef44a/part_2 | ads | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-fef44a/part_2/test_part.py |
| تطبيق سطر الأوامر الرئيسي | proj-project-fef44a/part_3 | android | approved | part.md، part.meta.json، part.spec.json، test_part.py | proj-project-fef44a/part_3/test_part.py |

## وظيفة كل ملف

- `part.md` — التسليم نفسه — المحتوى اللي بيتقرا
- `part.spec.json` — مواصفة الجزء: معايير القبول والنوع واللغة
- `part.meta.json` — حالة الجزء: مين عمله، المحاولات، نتيجة المراجعة
- `test_part.py` — اختبار صغير للجزء ده لوحده — بيرجع 0 لو عدّى
