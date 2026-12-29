# تسليم: شركة الوكلاء (agent-company)

آخر تحديث: ٢٩ ديسمبر ٢٠٢٦. الملف ده مكتوب للوكيل اللي بعدي: اقرأه هو، مش محادثة اللي كتبه.

## إيه اللي الشركة بتعمله

الشركة بتاخد طلب (issue في الريبو، أو مهمة في `tasks.json`، أو بند من `backlog.json`)، تقسّمه لأجزاء،
تبني كل جزء بكود حقيقي، تراجعه ببوابات آلية + مراجع موديل، وتكتب تسليم في `outputs/<run>.md`
وتقرير في Telegram (لو `TG_BOT_TOKEN` و `TG_CHAT_ID` موجودين). صفحة المكتب في `index.html`.

**قاعدة مهمة:** مفيش مشاريع من عند الشركة. المشروع بيبدأ بس لما أحمد يطلب حاجة.
`work/proj-c-*` (برنامج بوستات من ملف الموردين) أحمد رفضه: مش تسليم، وموجود كـfixture للاختبار بس.

## إزاي دورة واحدة بتشتغل

- الوركفلو: `.github/workflows/company.yml` — جوبين: `selftest` (الاختبارات) و `run` (دورة واحدة).
- المشغّل: `publish.py` (نقطة الدخول). الأوضاع: `run` (افتراضي)، `review`، `selfcheck`، `providers`.
- المحرّك: `company/pipeline.py` — موجة أولى (الأجزاء الأساسية بالتوازي) وبعدها موجة تانية (الجزء الرئيسي/`main.py`).
- الوكلاء: `company/agents.py` — plan / plan_repair / work / grade / review / summarize / updater.
- البوابات: `company/gate.py` — فحص آلي قبل أي قبول (كود مقطوع، GUI وقت الاستيراد، نسبة العربي، إلخ).
- الموديل: `company/llm.py` + `company/fallbacks.py`.
- الإعدادات: `settings.json` (الموديل والسقوف) + `company/settings.py`.

## الموديلات: الأدوار والحدود الحقيقية

الحدود من لوحة Google AI Studio لمشروع «FB Groups Program» (٢٨ يوم)، ومسجّلة كأرقام في `publish.py`
تحت `MODEL_LIMITS` و `ROLE_MODELS`. الجدول في اللوحة peak/limit، يعني الرقم اللي بعد الشرطة هو السقف.

| الموديل | RPM | TPM | RPD |
| --- | --- | --- | --- |
| gemini-3.5-flash-lite | 15 | 250K | 500 |
| gemini-3.1-flash-lite | 15 | 250K | 500 |
| gemini-3-flash-preview | 5 | 250K | 70 |
| gemini-3.8-flash / 3.6-flash | 5 | 250K | 20 |
| gemini-4-hydrogen / helium | 5 | 250K | 20 |
| gemma-4-26b-a4b-it | 30 | 16K | 14,400 |
| gemma-4-31b-it | 30 | 16K | 14,400 |
| gemini-2.5-flash-lite | 10 | 250K | 20 |
| كل موديلات الصور والفيديو | 0 | 0 | 0 |

التوزيع الحالي (`ROLE_MODELS`):

- `orchestrator` (الخطة) → `gemini-3.5-flash-lite`
- `reviewer` (المراجعة) → `gemini-3.5-flash-lite`
- `writer` (كتابة الأجزاء) → `gemini-3.5-flash-lite`
- `product` → `gemini-3.1-flash-lite` (توزيع الحمل على سقفين)
- `updater` (تلخيص/تحديث) → `gemma-4-26b-a4b-it` (14,400 RPD، بس سياق صغير بسبب 16K TPM)

**ليه مش gemini-3-flash-preview؟** جرّبناه بنداء حقيقي: بيرد نص عادي، لكن لما الشركة تطلب JSON منظم
بيرجّع رد مش JSON، فدورة كاملة فشلت بـ`LLMError`. اتشال من كل الأدوار. لو رجع في السلّم، حاسب.

**لو موديل رجّع رد وحش:** `instrument_budget` في `publish.py` بيعيد النداء على `gemini-3.5-flash-lite`
في نفس اللحظة وبيسجّل التبديل في `work/last-cycle.json` تحت `model_fallbacks`، بدل ما الدورة تفشل.

**الميزانية:** `work/budget.json` فيه تاريخ اليوم + الخطة + عدد النداءات لكل موديل.
`apply_model_plan` بيشيل من السلّم أي موديل خلص سقفه قبل النداء، مش بعده.

**بدائل بسقوف منفصلة** (`company/fallbacks.py`): GitHub Models (بتوكن الريبو، محتاج صلاحية `models: read`)
وبعده Pollinations (من غير مفتاح، بس رد واحد كل ٤٥ ثانية للشبكة). بوليناشنز للصور مجرّب كمان:
768×768 JPEG، صورة كل ٤٥ ثانية، وفيها علامة مائية، والنص اللي فيها بيطلع بايظ.

## تشغيل دورة بإيدك

1. افتح `https://github.com/Ahmed-AlSayed-AbdElfadel/agent-company/actions/workflows/company.yml`
2. دوس **Run workflow** ثم **Run workflow** في الديالوج (الوضع الافتراضي `run`).
3. استنى ~٢-٣ دقايق، وبعدها اقرا `work/last-cycle.json` — لازم يكون فيه `status: green` و`at` جديد.

بمتصفح السحابة: استخدم **config-b** (مسجّل بحساب `Ahmed-AlSayed-AbdElfadel` صاحب الريبو).
`config-a` مسجّل بحساب تاني (`mohamedelsayedabdelfadel4-source`) ومالوش صلاحية كتابة — ما تستخدمهوش للرفع.

## فين الدليل

- `work/last-cycle.json` — نتيجة آخر دورة: `status` (green/failed)، `code`، `model_plan`، `models_served`
  (مين رد فعلًا لكل دور)، `budget_used`، `model_fallbacks`، `chain`.
- `work/budget.json` — عدّاد النداءات لكل موديل النهاردة.
- `work/last-report.json` — نص تقرير Telegram وآخر تشغيل.
- `work/models.json` — قايمة الموديلات الحقيقية من الـAPI + نتيجة نداء كل مرشّح + الصور والفيديو.
- `work/providers.json` — نتيجة نداء حقيقي لكل مزوّد بديل (لو الوضع `providers` اشتغل).
- `outputs/run-<id>.md` — التسليم نفسه.
- `work/last-error.json` — آخر عطل.

## المشاكل المعروفة والحلول

1. **cron مش موثوق.** `*/5` في جيت هاب بيسيب دورات كتير من غير تشغيل. الشركة بتقف من غير ما حد يدوس.
2. **الشركة مش بتشغّل نفسها.** فيه كود جاهز (`chain_next_run` في `publish.py`) بيطلب الدورة اللي بعدها
   من API، بس بيرجع **403** لأن توكن الوركفلو معرّف بصلاحيات `contents/issues/models` بس ومفيش `actions: write`.
   الإصلاح سطر واحد في `.github/workflows/company.yml`، ومحتاج توكن فيه `Workflows: write` عشان تعدّل ملف وركفلو.
3. **محرّر ملفات جيت هاب مش بيفتح** (صفحة التعديل ما بتحمّلش CodeMirror). البديل اللي شغال:
   صفحة `upload/main` + حقن الملفات بالجافاسكربت كـdrag-drop. بترفع ملفات **جذر الريبو بس**
   (المسارات المتداخلة بتطلع باسم الملف لوحده). أي تعديل في `company/*` أو `.github/*` محتاج حل تاني.
4. **دورة عالقة** ماسكة قناة الـconcurrency بتخلّي كل التشغيلات بعده «Waiting». الحل: افتح التشغيل العالق
   واقفله (Cancel workflow). الاستكشاف بقى محدود بـ٤٥ ثانية عشان ما يعلّقش تاني.

## الطلب اللي مستني (لما يبقى فيه شغل حقيقي)

Fine-grained PAT من أحمد:

- الريبو: `Ahmed-AlSayed-AbdElfadel/agent-company` فقط
- الصلاحيات: Actions = Read and write، Contents = Read and write، Workflows = Read and write
- التخزين: GitHub secret باسم `CLOCK_TOKEN` (أحمد يحطه بنفسه، ممنوع في رسالة أو في الريبو)
- الاستخدام: (أ) الشركة تطلب دورتها الجاية بنفسها، (ب) تعديل سطر `actions: write` في الوركفلو

مش مطلوب دلوقتي: الشركة مفيهاش شغل، والساعة ملهاش لازمة قبل ما يبقى فيه طلب حقيقي.

## حالة الريبو عند التسليم

- الكود على `main`، الاختبارات ٢٩ خضرا (`python3 tests/test_company.py`).
- `settings.json`: `model` = `gemini-3.5-flash-lite`، و`model_previous` = `gemini-3-flash-preview`.
- آخر دورة خضرا موثّقة في `work/last-cycle.json`.
