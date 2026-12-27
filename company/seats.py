"""كراسي الشركة: ٣١ كرسي — أحمد وريو وإنستنكت + ٢٨ موظف وكيل."""

DEPARTMENTS = [
    {"id": "management", "name": "الإدارة", "color": "#8b7cff"},
    {"id": "design", "name": "التصميم", "color": "#ff6bb5"},
    {"id": "engineering", "name": "الهندسة", "color": "#3fb6ff"},
    {"id": "qa", "name": "الجودة والأمان", "color": "#ffb020"},
    {"id": "marketing", "name": "التسويق", "color": "#22d3a5"},
    {"id": "media", "name": "الميديا", "color": "#ff7a45"},
    {"id": "data", "name": "البيانات والذكاء", "color": "#5ad1ff"},
    {"id": "special", "name": "وحدات خاصة", "color": "#c084fc"},
]

DEPT_BY_ID = {d["id"]: d for d in DEPARTMENTS}

# kind: human (أحمد/ريو/إنستنكت) أو agent
# hired: True للاربع شغالين دلوقتي، والباقي رمادي لحد ما يثبت نفسه
SEATS = [
    # الإدارة
    {"id": "ahmed", "name": "أحمد", "role": "المالك", "dept": "management", "kind": "human",
     "hired": True, "duty": "صاحب الشركة. بياخد القرار النهائي وبيراجع التسليم."},
    {"id": "rio", "name": "ريو", "role": "شريك تقني", "dept": "management", "kind": "human",
     "hired": True, "duty": "بيصمم مع أحمد ويراجع الخطط التقنية."},
    {"id": "instinct", "name": "إنستنكت", "role": "المدير التنفيذي", "dept": "management", "kind": "human",
     "hired": True, "duty": "بينفّذ ويشغّل الشركة ويتابع كل حاجة بدل أحمد."},
    {"id": "orchestrator", "name": "مدير المشاريع", "role": "يستلم الطلب ويقسّمه", "dept": "management",
     "kind": "agent", "hired": True, "fn": "orchestrator",
     "duty": "بياخد طلب أحمد، يفهمه، ويقسّمه لمهام صغيرة على المتخصصين ويشغّلهم مع بعض."},
    {"id": "product", "name": "مدير المنتج", "role": "المراجعة اليومية", "dept": "management",
     "kind": "agent", "hired": True, "fn": "daily_review",
     "duty": "بيبص على سجل الشركة كل يوم ويطلع منه اقتراح واحد بس للتغيير، بالأرقام. "
             "شغال بسقف توكن يومي صريح، وعمره ما بيطبّق حاجة لوحده — أحمد اللي بيوافق أو يرفض."},

    # التصميم
    {"id": "ui", "name": "مصمم واجهات", "role": "شكل الشاشات", "dept": "design", "kind": "agent", "hired": False,
     "duty": "يصمم شكل الشاشات والأزرار والتناسق البصري."},
    {"id": "ux", "name": "مصمم تجربة", "role": "رحلة المستخدم", "dept": "design", "kind": "agent", "hired": False,
     "duty": "يرتّب خطوات المستخدم عشان يوصل لهدفه بأقل مجهود."},
    {"id": "graphic", "name": "مصمم جرافيك", "role": "بوسترات وهوية", "dept": "design", "kind": "agent", "hired": False,
     "duty": "يعمل بوسترات وهوية بصرية للبراندات."},
    {"id": "motion", "name": "مصمم موشن", "role": "حركة وأنيميشن", "dept": "design", "kind": "agent", "hired": False,
     "duty": "يعمل أنيميشن قصير وشاشات متحركة."},

    # الهندسة
    {"id": "backend", "name": "مهندس باك إند", "role": "السيرفر وقواعد البيانات", "dept": "engineering",
     "kind": "agent", "hired": False, "duty": "يكتب خدمات السيرفر وقواعد البيانات."},
    {"id": "frontend", "name": "مهندس فرونت إند", "role": "واجهات الويب", "dept": "engineering",
     "kind": "agent", "hired": False, "duty": "يبني واجهات الويب اللي المستخدم بيشوفها."},
    {"id": "mobile", "name": "مهندس موبايل", "role": "تطبيقات الموبايل", "dept": "engineering",
     "kind": "agent", "hired": False, "duty": "يبني تطبيقات الأندرويد والآيفون."},
    {"id": "devops", "name": "مهندس ديفوبس", "role": "تشغيل ونشر", "dept": "engineering",
     "kind": "agent", "hired": False, "duty": "يجهّز التشغيل والنشر والمتابعة."},
    {"id": "data_eng", "name": "مهندس بيانات", "role": "خطوط البيانات", "dept": "engineering",
     "kind": "agent", "hired": False, "duty": "ينقل البيانات ويجهّزها للتحليل."},
    {"id": "code_review", "name": "مراجع كود", "role": "مراجعة الكود", "dept": "engineering",
     "kind": "agent", "hired": False, "duty": "يراجع الكود قبل ما يدخل الشركة."},

    # الجودة والأمان
    {"id": "reviewer", "name": "بوابة الجودة", "role": "تراجع كل تسليم", "dept": "qa",
     "kind": "agent", "hired": True, "fn": "reviewer",
     "duty": "بتراجع كل نتيجة قبل ما توصل لأحمد، وترفض اللي مش جاهز مع ملاحظات واضحة."},
    {"id": "qa_tester", "name": "مختبر جودة", "role": "اختبار وظيفي", "dept": "qa",
     "kind": "agent", "hired": False, "duty": "يجرّب الميزات ويلاقي الأخطاء."},
    {"id": "security", "name": "مسؤول أمن", "role": "حماية البيانات", "dept": "qa",
     "kind": "agent", "hired": False, "duty": "يتأكد إن المفاتيح والبيانات محمية."},
    {"id": "pentest", "name": "فاحص ثغرات", "role": "اختبار اختراق", "dept": "qa",
     "kind": "agent", "hired": False, "duty": "يدوّر على الثغرات قبل غيرك ما يلاقيها."},

    # التسويق
    {"id": "writer", "name": "كاتب المحتوى", "role": "يكتب التسليم", "dept": "marketing",
     "kind": "agent", "hired": True, "fn": "writer",
     "duty": "بيكتب المحتوى والتسليمات بالعربي المصري الواضح، على قد المهمة بالظبط."},
    {"id": "social", "name": "مسؤول سوشيال", "role": "النشر والتفاعل", "dept": "marketing",
     "kind": "agent", "hired": False, "duty": "ينشر ويتفاعل على السوشيال ميديا."},
    {"id": "ads", "name": "مسؤول إعلانات", "role": "الحملات المدفوعة", "dept": "marketing",
     "kind": "agent", "hired": False, "duty": "يجّهز حملات الإعلانات ويقيس نتايجها."},
    {"id": "growth", "name": "محلل نمو", "role": "أرقام النمو", "dept": "marketing",
     "kind": "agent", "hired": False, "duty": "يقرا الأرقام ويقول إيه اللي بيجيب نتيجة."},

    # الميديا
    {"id": "video", "name": "منتج فيديو", "role": "فيديو وريلز", "dept": "media",
     "kind": "agent", "hired": False, "duty": "يخطط ويجهّز فيديوهات وريلز."},
    {"id": "audio", "name": "مهندس صوت", "role": "صوت وموسيقى", "dept": "media",
     "kind": "agent", "hired": False, "duty": "يظبط الصوت والموسيقى."},
    {"id": "photo", "name": "محرر صور", "role": "تعديل الصور", "dept": "media",
     "kind": "agent", "hired": False, "duty": "يعدّل الصور ويجهّزها للنشر."},

    # البيانات والذكاء
    {"id": "ai_eng", "name": "مهندس ذكاء اصطناعي", "role": "موديلات ووكلاء", "dept": "data",
     "kind": "agent", "hired": False, "duty": "يوصل الموديلات ويبني الوكلاء."},
    {"id": "analyst", "name": "محلل بيانات", "role": "تحليل الأرقام", "dept": "data",
     "kind": "agent", "hired": False, "duty": "يحلل البيانات ويطلع منها قرار."},
    {"id": "prompt_eng", "name": "مهندس برومبت", "role": "صياغة الأوامر", "dept": "data",
     "kind": "agent", "hired": False, "duty": "يحسّن صياغة الأوامر اللي بتوصل للموديلات."},

    # وحدات خاصة
    {"id": "updater", "name": "المحدّث", "role": "يدوّر على الجديد", "dept": "special",
     "kind": "agent", "hired": True, "fn": "updater",
     "duty": "بيدوّر على موديلات وأدوات مجانية جديدة ويقترحها. عمره ما بيستخدم حاجة لوحده — كل اقتراح بيتراجع الأول."},
    {"id": "researcher", "name": "الباحث الخارجي", "role": "بحث برّه الشركة", "dept": "special",
     "kind": "agent", "hired": False, "duty": "يبحث في المصادر الخارجية ويرجع بمعلومات موثقة."},
]

SEAT_BY_ID = {s["id"]: s for s in SEATS}
ACTIVE_SEATS = [s["id"] for s in SEATS if s.get("hired") and s["kind"] == "agent"]
assert len(SEATS) == 31, len(SEATS)
