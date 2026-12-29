"""الوكلاء: كل برومبت ونظامه ومخططه في مكان واحد.

كل دالة هنا بترجع {"data": ..., "raw": ..., "summary": ..., "usage": ...}
عشان المشرف يسجّل التوكنز والملخص من غير ما يعرف تفاصيل الموديل.
"""
from __future__ import annotations

import json
import os

from .seats import DEPARTMENTS, SEAT_BY_ID

DEPT_IDS = [d["id"] for d in DEPARTMENTS]

KINDS = ["text", "list", "table", "steps", "code", "shop_post"]

KIND_HINT = {
    "text": "نص مترابط (مقال/رسالة/شرح) بعناوين لو طويل",
    "list": "قايمة نقط أو مرقّمة، كل بند سطر",
    "table": "جدول Markdown بأعمدة واضحة",
    "steps": "خطوات مرقّمة بالترتيب، كل خطوة قابلة للتنفيذ",
    "code": "ملف بايثون شغّال جوه بلوك ```python```، ولو مطلوب اختبارات يبقى بلوك تاني فيه assert",
    "shop_post": "بوست جاهز للنشر: براند بحروف لاتينية، اسم المنتج، كود، سعر بالجنيه، وصف عربي قصير",
}


def _extra(key: str) -> str:
    """تعليمات إضافية من البيئة (بتتغير من غير كود)."""
    return os.environ.get("EXTRA_" + key.upper(), "").strip()


def _safe_json(text: str, fallback):
    raw = (text or "").strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:]
    start, end = raw.find("{"), raw.rfind("}")
    if start >= 0 and end > start:
        try:
            return json.loads(raw[start:end + 1])
        except ValueError:
            return fallback()
    return fallback()


# ================================================================ التخطيط

PLAN_SCHEMA = {
    "type": "object",
    "properties": {
        "goal": {"type": "string"},
        "parts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "title": {"type": "string"},
                    "dept": {"type": "string", "enum": DEPT_IDS},
                    "kind": {"type": "string", "enum": KINDS},
                    "brief": {"type": "string"},
                    "acceptance": {"type": "array", "items": {"type": "string"}},
                    "min_items": {"type": "integer"},
                    "lang": {"type": "string", "enum": ["ar", "en", "mixed"]},
                    "run_tests": {"type": "boolean"},
                    "owner": {"type": "string", "enum": ["company", "wabi"]},
                },
                "required": ["id", "title", "dept", "kind", "brief", "acceptance", "lang"],
            },
        },
        "risks": {"type": "array", "items": {"type": "string"}},
        "out_of_scope": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["goal", "parts", "risks"],
}

PLAN_SYSTEM = (
    "انت مدير مشاريع في شركة وكلاء. بتاخد طلب من صاحب الشركة — أي طلب، مهما كان صعب — "
    "وتحوّله لخطة تنفيذ حقيقية يقدر فريق ينفّذها بالتوازي ويتحاسب عليها.\n"
    "قواعد إلزامية:\n"
    "1) قسّم الطلب لأجزاء مستقلة، كل جزء يسلم حاجة ملموسة لوحده. من ٢ لـ ١٠ أجزاء حسب حجم الطلب:\n"
    "   الطلب الصغير ٢–٣، المتوسط ٤–٦، الكبير ٧–١٠. الأجزاء بتشتغل مع بعض في نفس الوقت.\n"
    "2أ) معايير القبول تخص الجزء ده لوحده: ممنوع معيار عن «التطبيق كامل» أو «الواجهة» أو "
    "«باقي الأجزاء» في جزء مش هو. كل معيار يتحقق من المخرج اللي الجزء ده بيسلمه.\n"
    "2) كل جزء لازم يكون له ٢–٤ معايير قبول (acceptance) قابلة للفحص: حاجة تتعرف بالعين أو بالكود، "
    "مش كلام عام زي «يكون حلو» أو «جودة عالية». مثال كويس: «الجدول فيه ٧ صفوف وعمودين على الأقل».\n"
    "3) حدّد نوع التسليم (kind) بدقة: text / list / table / steps / code / shop_post.\n"
    "4) حدّد اللغة المطلوبة فعليًا (lang): عربي ar، إنجليزي en، أو mixed.\n"
    "5) لو الجزء جدول أو قايمة، حدّد min_items برقم صريح.\n"
    "6) لو الجزء كود، خلي run_tests=true لو محتاج اختبارات تتشغّل.\n"
    "6ب) جزء الكود لازم يكون صغير ومحدد: ٨٠ سطر كحد أقصى، وظيفة واحدة (شاشة واحدة، دالة واحدة، "
    "ملف واحد). لو البرنامج كبير قسّمه شاشة/وظيفة في كل جزء — الجزء الكبير بيتقطع ومش بيتقبل.\n"
    "6ج) أي برنامج لازم يكون فيه جزء صغير اسمه main.py بيشغّل البرنامج من سطر الأوامر (CLI) "
    "ويستدعي باقي الأجزاء، عشان البرنامج يشتغل حتى قبل الواجهة الرسومية.\n"
    "7) اكتب brief تفصيلي لكل جزء (سطرين على الأقل): إيه المطلوب بالظبط، ومين اللي بيقراه، وأي قيود.\n"
    "8) لو الطلب فيه جزء مستحيل أو محتاج معلومة مش موجودة، حطه في out_of_scope بدل ما تخترع.\n"
    "8ب) لو الطلب بيقول إن جزء معين يتسند لوابي، حدّد owner=\"wabi\" للجزء ده.\n"
    "9) ممنوع تخترع أرقام أو أسماء أو مصادر. اللي مش معروف يتكتب إنه محتاج تأكيد.\n"
    "ردّك JSON فقط بالشكل المطلوب."
)


def _dry_plan(request: str, max_parts: int) -> dict:
    """خطة محلية بدون موديل — للاختبارات والوضع التجريبي بس."""
    words = [w for w in request.split() if len(w) > 3][:12]
    topic = " ".join(words[:6]) or request[:60]
    return {
        "goal": f"تنفيذ طلب: {topic}",
        "parts": [
            {"id": "p1", "title": "المحتوى الأساسي", "dept": "marketing", "kind": "text",
             "brief": f"اكتب المحتوى الأساسي المطلوب في الطلب: {request[:120]}",
             "acceptance": ["المحتوى بالعربي وواضح", "فيه تفاصيل كافية مش كلام عام"],
             "min_items": 0, "lang": "ar"},
            {"id": "p2", "title": "الملخص التنفيذي", "dept": "marketing", "kind": "list",
             "brief": "لخّص المحتوى في نقاط تنفيذية يقدر صاحب الطلب يمشي عليها.",
             "acceptance": ["٣ نقاط على الأقل", "كل نقطة فيها فعل واضح"],
             "min_items": 3, "lang": "ar"},
        ],
        "risks": ["خطة محلية مبسطة (مفيش موديل)"],
        "out_of_scope": [],
    }


def plan(llm, request: str, max_parts: int = 6, recent: list[str] | None = None) -> dict:
    prompt = [f"الطلب:\n{request.strip()}\n"]
    if recent:
        prompt.append("شغل الشركة اللي فات (متكررش نفسه، اكمّل عليه لو مفيد):\n"
                      + "\n".join(f"- {r}" for r in recent[:3]))
    prompt.append(f"الحد الأقصى للأجزاء: {max_parts}. ردّك JSON فقط.")
    out = llm.complete("orchestrator", PLAN_SYSTEM + _extra("orchestrator"), "\n\n".join(prompt),
                       dry_fn=lambda: json.dumps(_dry_plan(request, max_parts), ensure_ascii=False),
                       temperature=0.35, max_output_tokens=1600, schema=PLAN_SCHEMA)
    data = out.get("json") or _safe_json(out["text"], lambda: _dry_plan(request, max_parts))
    return {"data": data, "raw": out["text"], "summary": "خطة", "usage": out}


def plan_repair(llm, request: str, bad_plan: dict, issues: list[str]) -> dict:
    prompt = (
        f"الطلب:\n{request.strip()}\n\n"
        "الخطة دي اترفضت من بوابة الفحص:\n"
        + json.dumps(bad_plan, ensure_ascii=False, indent=2)
        + "\n\nالأخطاء اللي لازم تتصلح:\n"
        + "\n".join(f"- {i}" for i in issues)
        + "\n\nرجّع الخطة كاملة مصححة. JSON فقط."
    )
    out = llm.complete("orchestrator", PLAN_SYSTEM + _extra("orchestrator"), prompt,
                       dry_fn=lambda: json.dumps(_dry_plan(request, 6), ensure_ascii=False),
                       temperature=0.25, max_output_tokens=1600, schema=PLAN_SCHEMA)
    data = out.get("json") or _safe_json(out["text"], lambda: bad_plan)
    return {"data": data, "raw": out["text"], "summary": "خطة مصححة", "usage": out}


# ================================================================ الشغل

WORK_SYSTEM = (
    "قاعدة إلزامية: أي كود لازم يبقى جوه بلوك ``` ولازم تقفل البلوك في الآخر. "
    "لو الكود طويل، اكتب أهم الأجزاء كاملة واقفل البلوك — الكود المقطوع مرفوض.\n"
    "الكود لازم يشتغل في بيئة بايثون نضيفة: مكتبات المنصة القياسية بس (tkinter, csv, json, "
    "sqlite3, urllib) — مفيش pip ومفيش PyQt/PySide. أي جزء عادي لازم يشتغل لوحده من غير "
    "استيراد ملفات المشروع التانية. الملف الرئيسي (main/CLI) هو الوحيد اللي مسموح له "
    "يستورد ملفات المشروع، وبعد ما باقي الأجزاء تخلص.\n"
    "جوه بلوك الكود كود بس: ممنوع أي جملة شرح أو عنوان عربي أو تعليق نصي طويل بين السطور — "
    "أي كلام بره الكود بيتحط قبل البلوك، مش جواه.\n"
    "أي واجهة رسومية (tkinter) تتفتح جوه دالة أو تحت if __name__ == \"__main__\" بس — "
    "ممنوع إنشاء نافذة أو mainloop وقت الاستيراد، لأن بيئة الفحص من غير شاشة.\n"
    "انت موظف في شركة وكلاء، ومهمتك تنتج التسليم نفسه — مش تشرح إزاي تعمله.\n"
    "قواعد:\n"
    "1) اكتب التسليم كامل جاهز للاستخدام فورًا. ممنوع مقدمة عن نفسك أو اعتذار أو «تحت أمرك».\n"
    "2) التزم بنوع التسليم المطلوب حرفيًا (جدول Markdown / قايمة / خطوات مرقّمة / كود في بلوك).\n"
    "3) كل معيار قبول مكتوب في المهمة لازم يكون ظاهر في المخرج بشكل يبان للعين.\n"
    "4) ممنوع تخترع أرقام أو أسماء أو روابط أو مصادر. اللي مش متأكد منه اكتبه صريح إنه محتاج تأكيد.\n"
    "5) اكتب باللغة المطلوبة. لو عربي، اكتب عربي مصري واضح.\n"
    "6) لو الكود مطلوب: كود بايثون كامل شغّال بمكتبات ستاندرد بس، ولو مطلوب اختبارات حطها في بلوك تاني.\n"
    "7) متكررش نص المهمة في المخرج."
)


def _seat_persona(seat: dict) -> str:
    return (f"اسمك في الشركة: {seat.get('name')} — {seat.get('role')} "
            f"(قسم {seat.get('dept')}).\nشغلك المحدد: {seat.get('duty', '')}\n")


def work(llm, seat: dict, part: dict, request: str, attempt: int = 1,
         feedback: list[str] | None = None, previous: str = "") -> dict:
    lines = [
        f"الطلب الأصلي من صاحب الشركة:\n{request.strip()}\n",
        f"الجزء المطلوب منك (رقم {part.get('id')}): {part.get('title')}",
        f"نوع التسليم: {part.get('kind')} — {KIND_HINT.get(part.get('kind'), '')}",
        f"اللغة: {part.get('lang')}",
        f"التفاصيل:\n{part.get('brief')}",
        "معايير القبول (لازم كلها تتحقق):\n"
        + "\n".join(f"- {c}" for c in (part.get("acceptance") or [])),
    ]
    if int(part.get("min_items") or 0):
        lines.append(f"أقل عدد عناصر مطلوب: {part.get('min_items')}")
    if attempt > 1 and feedback:
        lines.append("المحاولة اللي فاتت اترفضت. الأسباب:\n"
                     + "\n".join(f"- {f}" for f in feedback[:6]))
        if previous:
            lines.append("المحاولة اللي فاتت (متكررهاش زي ما هي):\n" + previous[:2000])
        lines.append("اكتب نسخة جديدة تصلّح كل سبب من الأسباب دي.")
    out = llm.complete("writer", _seat_persona(seat) + WORK_SYSTEM + _extra("writer"),
                       "\n\n".join(lines), dry_fn=lambda: "",
                       temperature=0.5, max_output_tokens=4000)
    return {"data": {"text": out["text"].strip()}, "raw": out["text"],
            "summary": f"{part.get('title')} (محاولة {attempt})", "usage": out}


def continue_code(llm, part: dict, so_far: str, tail: int = 1200) -> dict:
    """الكود اتقطع: نطلب باقيه من غير ما يعيد اللي كتبه."""
    prompt = (
        "الكود ده اتقطع في النص وأنت بتكتبه. اكتب باقي الكود بس — من آخر سطر، "
        "من غير أي إعادة لللي فات، ومن غير شرح. لازم تقفل كل الدوال وتخلي الملف يشتغل.\n\n"
        f"الجزء: {part.get('title')}\n\nآخر اللي اتكتب:\n{so_far[-tail:]}")
    out = llm.complete("writer", _seat_persona({"id": "writer", "name": "كاتب الكود"})
                       + "انت بتكمل كود بايثون مقطوع. ردّك كود بس، من غير ``` ولا شرح.\n",
                       prompt, dry_fn=lambda: "", temperature=0.3, max_output_tokens=3000)
    return {"data": {"text": out["text"].strip()}, "raw": out["text"],
            "summary": f"تكملة كود {part.get('title')}", "usage": out}


# ================================================================ التقييم

GRADE_SCHEMA = {
    "type": "object",
    "properties": {
        "criteria": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "criterion": {"type": "string"},
                    "met": {"type": "boolean"},
                    "evidence": {"type": "string"},
                },
                "required": ["criterion", "met", "evidence"],
            },
        },
        "notes": {"type": "string"},
    },
    "required": ["criteria", "notes"],
}

GRADE_SYSTEM = (
    "انت مفتش جودة. بتاخد معايير قبول ومخرج، وبتحكم على كل معيار لوحده.\n"
    "قواعد:\n"
    "1) معيار يتحسب met=true بس لو فيه دليل ظاهر في المخرج نفسه.\n"
    "2) الدليل لازم يكون اقتباس حرفي قصير من المخرج (٥–٢٠ كلمة). لو مش لاقي اقتباس، يبقى met=false.\n"
    "3) ممنوع تجامل. مخرج ضعيف أو ناقص = met=false.\n"
    "4) ردّك JSON فقط."
)


def grade(llm, part: dict, text: str) -> dict:
    prompt = (
        f"الجزء: {part.get('title')}\nنوع التسليم: {part.get('kind')}\n"
        f"معايير القبول:\n" + "\n".join(f"- {c}" for c in (part.get("acceptance") or []))
        + f"\n\nالمخرج:\n{text[:6000]}\n\nقيّم كل معيار. JSON فقط."
    )
    fallback = lambda: {"criteria": [{"criterion": c, "met": False, "evidence": ""}
                                     for c in (part.get("acceptance") or [])],
                        "notes": "التقييم مرجعش من الموديل."}
    out = llm.complete("reviewer", GRADE_SYSTEM + _extra("reviewer"), prompt,
                       dry_fn=lambda: json.dumps(fallback(), ensure_ascii=False),
                       temperature=0.1, max_output_tokens=700, schema=GRADE_SCHEMA)
    data = out.get("json") or _safe_json(out["text"], fallback)
    criteria = data.get("criteria") or []
    met = sum(1 for c in criteria if c.get("met"))
    return {"data": {"criteria": criteria, "notes": str(data.get("notes") or "")[:400],
                     "met": met, "total": len(criteria)},
            "raw": out["text"], "summary": f"{met}/{len(criteria)} معيار", "usage": out}


# ================================================================ المراجعة

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["approve", "reject"]},
        "reasons": {"type": "array", "items": {"type": "string"}},
        "score": {"type": "integer"},
        "fix_hint": {"type": "string"},
    },
    "required": ["verdict", "reasons", "score"],
}

REVIEW_SYSTEM = (
    "انت بوابة الجودة النهائية في الشركة. قرارك بيوقف التسليم أو يعدّيه.\n"
    "قواعد:\n"
    "1) approve بس لو كل معايير القبول متحققة بدليل، والفحص الآلي مفيهوش مشكلة حاجبة.\n"
    "2) لو فيه أي معيار متحققش، أو المخرج عام/قالب/ناقص، القرار reject.\n"
    "3) reasons لازم تكون محددة: إيه الناقص بالظبط، وإيه اللي يتعمل عشان يتحل.\n"
    "4) ممنوع توافق مجاملة. الرفض مش مشكلة — الموافقة على شغل وحش هي المشكلة.\n"
    "5) score من ١ لـ ١٠ (٧ = مقبول للتسليم).\n"
    "ردّك JSON فقط."
)


def review(llm, request: str, part: dict, text: str, grade_data: dict,
           issues: list[str]) -> dict:
    prompt = (
        f"الطلب الأصلي (للسياق بس — مش مطلوب إن الجزء يعمله كله):\n{request.strip()[:1200]}\n\n"
        f"الجزء اللي بتراجعه: {part.get('title')} ({part.get('kind')})\n"
        "قاعدة: قيّم الجزء ده لوحده مقابل مواصفته ومعاييره. ممنوع ترفضه لأنه مش التطبيق كامل "
        "أو لأن باقي الأجزاء لسه ما اتعملتش.\n"
        f"معايير القبول:\n" + "\n".join(f"- {c}" for c in (part.get("acceptance") or []))
        + "\n\nنتيجة تقييم المعايير:\n"
        + json.dumps(grade_data.get("criteria") or [], ensure_ascii=False)
        + f"\n\nمشاكل الفحص الآلي: {issues if issues else 'مفيش'}"
        + f"\n\nالمخرج:\n{text[:6000]}\n\nقرارك. JSON فقط."
    )
    fallback = lambda: {"verdict": "reject", "reasons": ["المراجعة مرجعتش من الموديل."], "score": 0}
    out = llm.complete("reviewer", REVIEW_SYSTEM + _extra("reviewer"), prompt,
                       dry_fn=lambda: json.dumps(fallback(), ensure_ascii=False),
                       temperature=0.1, max_output_tokens=600, schema=REVIEW_SCHEMA)
    data = out.get("json") or _safe_json(out["text"], fallback)
    verdict = str(data.get("verdict") or "reject").lower()
    if verdict not in ("approve", "reject"):
        verdict = "reject"
    reasons = [str(r)[:300] for r in (data.get("reasons") or []) if str(r).strip()][:6]
    try:
        score = int(data.get("score") or 0)
    except (TypeError, ValueError):
        score = 0
    return {"data": {"verdict": verdict, "reasons": reasons, "score": max(0, min(10, score)),
                     "fix_hint": str(data.get("fix_hint") or "")[:400]},
            "raw": out["text"], "summary": f"{verdict} — {score}/10", "usage": out}


# ================================================================ التجميع

SUMMARY_SYSTEM = (
    "انت بتكتب لأحمد، صاحب الشركة، ملخص بسيط بالعربي المصري عن شغل حصل.\n"
    "قواعد: من غير مبالغة، من غير كلام تسويقي، قول اللي اتعمل واللي ناقص، "
    "ولو حاجة محتاجة قرار منه اكتبها في سطر. ٥ أسطر كحد أقصى."
)


def summarize(llm, request: str, parts: list[dict], missing: list[str]) -> dict:
    state = [
        {"العنوان": p.get("title"), "الحالة": p.get("verdict"), "السبب": p.get("reasons", [])[:2]}
        for p in parts
    ]
    prompt = (f"الطلب: {request[:800]}\n\nالأجزاء:\n"
              + json.dumps(state, ensure_ascii=False)
              + f"\n\nالناقص: {missing or 'مفيش'}\n\nاكتب الملخص.")
    out = llm.complete("writer", SUMMARY_SYSTEM, prompt, dry_fn=lambda: "",
                       temperature=0.4, max_output_tokens=400)
    return {"data": {"text": out["text"].strip()}, "raw": out["text"],
            "summary": "ملخص", "usage": out}


# ================================================================ المحدّث (اقتراحات)

UPDATER_SCHEMA = {
    "type": "object",
    "properties": {
        "proposals": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "body": {"type": "string"},
                    "why": {"type": "string"},
                },
                "required": ["title", "body", "why"],
            },
        }
    },
    "required": ["proposals"],
}

UPDATER_SYSTEM = (
    "انت المحدّث في شركة وكلاء. بتقترح تحسينات مجانية بس (موديلات مفتوحة، أدوات مجانية، "
    "خطوات أفضل). ممنوع تقترح أي حاجة بفلوس أو بمفتاح مدفوع. كل اقتراح لازم يقول ليه هو مفيد "
    "للشركة دي بالظبط. اقتراحين كحد أقصى."
)


def updater(llm) -> dict:
    out = llm.complete("updater", UPDATER_SYSTEM, "اقترح تحسينين مجانيين للشركة. JSON فقط.",
                       dry_fn=lambda: json.dumps({"proposals": []}, ensure_ascii=False),
                       temperature=0.6, max_output_tokens=500, schema=UPDATER_SCHEMA)
    data = out.get("json") or {"proposals": []}
    return {"data": data, "raw": out["text"], "summary": "اقتراحات", "usage": out}


# ================================================================ مدير المنتج (المراجعة اليومية)

DAILY_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "kind": {"type": "string"},
        "target": {"type": "string"},
        "body": {"type": "string"},
        "why": {"type": "string"},
    },
    "required": ["title", "kind", "target", "body", "why"],
}

DAILY_SYSTEM = (
    "انت مدير المنتج في شركة وكلاء صغيرة، ومهمتك كل يوم إنك تبص على سجل الشركة "
    "وتقترح تغيير واحد بس للنهاردة.\n"
    "قواعد صارمة:\n"
    "1) استخدم الأرقام اللي في الملخص بس. ممنوع تخترع رقم أو تخمن.\n"
    "2) اقتراح واحد، أهم حاجة، وقابل للتنفيذ بكرة. مش لستة أفكار.\n"
    "3) لو فيه اقتراحات مرفوضة قبل كده، متقترحهاش تاني إلا لو الأرقام اتغيرت جدًا.\n"
    "4) التغيير يكون من الأنواع دي: prompt_fix، extra_step، tool، model، new_seat.\n"
    "5) متقولش إن حاجة اتجربت. انت بتقترح، وأحمد اللي بيوافق.\n"
    "ردّك JSON فقط."
)


def _dry_daily(digest: dict, rejections: list[str]) -> dict:
    failures = digest.get("failures") or []
    if failures:
        seat = failures[0].get("seat") or "الوكيل"
        title = f"نصلّح فشل {seat} قبل أي حاجة تانية"
        kind, target = "prompt_fix", "reviewer" if "جودة" in seat else "writer"
        body = ("الخطوة اللي فشلت: " + str(failures[0].get("task")) +
                ". نضيف تعليمات واضحة للوكيل إنه يتحقق من المخرجات قبل ما يسلّم.")
        why = f"في {len(failures)} خطوة فشلت النهاردة من أصل {digest.get('steps_total')} خطوة."
    elif digest.get("runs_failed"):
        title = "نتعامل مع الطلبات اللي بتفشل من أول مرة"
        kind, target = "extra_step", "orchestrator"
        body = "خطوة تحقق بعد التقسيم: لو المهمة ناقصة تفاصيل، نسأل سؤال واحد قبل التشغيل."
        why = f"{digest.get('runs_failed')} تشغيل فشل النهاردة من {digest.get('runs_total')}."
    else:
        title = "نقلل توكن المراجعة نفسها"
        kind, target = "prompt_fix", "product"
        body = "نقصّر ملخص المراجعة اليومية لأرقام أساسية بس."
        why = f"المراجعة النهاردة كلّفت جزء من {digest.get('tokens_total')} توكن."
    if any(title == r for r in rejections):
        title += " (نسخة معدّلة)"
    return {"title": title, "kind": kind, "target": target, "body": body, "why": why}


def daily_review(llm, digest: dict, past_rejections: list[str]) -> dict:
    prompt = (
        "ملخص سجل اليوم (أرقام حقيقية من قاعدة البيانات):\n"
        + json.dumps(digest, ensure_ascii=False, indent=2)
        + "\n\nاقتراحات اترفضت قبل كده (متكررهاش):\n"
        + (("\n".join("- " + t for t in past_rejections)) if past_rejections else "مفيش.")
        + "\n\nاقترح تغيير واحد بس. JSON فقط."
    )
    out = llm.complete("product", DAILY_SYSTEM + _extra("product"), prompt,
                       dry_fn=lambda: json.dumps(_dry_daily(digest, past_rejections),
                                                 ensure_ascii=False),
                       temperature=0.4, max_output_tokens=320, schema=DAILY_SCHEMA)
    data = out.get("json") or _safe_json(out["text"],
                                         lambda: _dry_daily(digest, past_rejections))
    clean = {
        "title": str(data.get("title") or "").strip()[:140],
        "kind": str(data.get("kind") or "prompt_fix").strip()[:40],
        "target": str(data.get("target") or "").strip()[:40],
        "body": str(data.get("body") or "").strip()[:1200],
        "why": str(data.get("why") or "").strip()[:600],
    }
    if not clean["title"]:
        clean = _dry_daily(digest, past_rejections)
    return {"data": clean, "raw": out["text"], "summary": clean["title"][:80], "usage": out}


REGISTRY = {
    "plan": plan,
    "work": work,
    "grade": grade,
    "review": review,
    "updater": updater,
    "daily_review": daily_review,
}

SEATS_BY_DEPT: dict[str, list[dict]] = {}
for _seat in SEAT_BY_ID.values():
    if _seat.get("kind") == "agent":
        SEATS_BY_DEPT.setdefault(_seat["dept"], []).append(_seat)
