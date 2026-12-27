"""كل وكيل = دالة واحدة: بتاخد مهمة وبترجع نتيجة.

عشان تعيّن موظف جديد: اكتب دالة هنا، وضيفها في REGISTRY، وخلّي hired=True في seats.py.
"""
from __future__ import annotations

import json
import re

from .config import ROOT

# ---------------------------------------------------------------- أدوات مساعدة

def _extra(key: str) -> str:
    """تعليمات معتمدة من أحمد بتحقن في الوظيفة (من المراجعة اليومية)."""
    path = ROOT / "data" / "prompts.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    items = data.get(key) or []
    if not isinstance(items, list) or not items:
        return ""
    lines = [str(x).strip() for x in items if str(x).strip()][-5:]
    if not lines:
        return ""
    return "\n\nتعليمات معتمدة من المالك:\n" + "\n".join("- " + line for line in lines)

def _json_block(text: str) -> dict:
    """بيستخرج أول JSON object من رد الموديل، حتى لو حاطه في ```."""
    text = (text or "").strip()
    text = re.sub(r"^```(?:json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    start = text.find("{")
    if start == -1:
        raise ValueError("مفيش JSON في الرد")
    depth = 0
    in_str = False
    escape = False
    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return json.loads(text[start:i + 1])
    raise ValueError("JSON ناقص")


# ---------------------------------------------------------------- مخططات المخرجات
# الـAPI بيرجّع JSON بالشكل ده بالظبط، فمفيش تحليل نصي باليد.

ORCH_SCHEMA = {
    "type": "object",
    "properties": {
        "goal": {"type": "string"},
        "tasks": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "brief": {"type": "string"},
                },
                "required": ["title", "brief"],
            },
        },
    },
    "required": ["goal", "tasks"],
}

WRITER_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "body": {"type": "string"},
        "notes": {"type": "string"},
    },
    "required": ["title", "body"],
}

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["pass", "revise"]},
        "score": {"type": "integer"},
        "notes": {"type": "string"},
    },
    "required": ["verdict", "score", "notes"],
}

UPDATER_SCHEMA = {
    "type": "object",
    "properties": {
        "proposals": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "why": {"type": "string"},
                    "body": {"type": "string"},
                },
                "required": ["title", "why", "body"],
            },
        },
    },
    "required": ["proposals"],
}

DAILY_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "kind": {"type": "string", "enum": ["prompt_fix", "extra_step", "tool", "model", "new_seat"]},
        "target": {"type": "string"},
        "body": {"type": "string"},
        "why": {"type": "string"},
    },
    "required": ["title", "kind", "target", "body", "why"],
}


def _safe_json(text: str, fallback):
    try:
        return _json_block(text)
    except (ValueError, json.JSONDecodeError):
        return fallback() if callable(fallback) else fallback


def _clean_list(value, limit=4) -> list[str]:
    if not isinstance(value, list):
        return []
    out = []
    for item in value:
        if isinstance(item, str) and item.strip():
            out.append(item.strip())
        if len(out) >= limit:
            break
    return out


# ---------------------------------------------------------------- مدير المشاريع

ORCH_SYSTEM = (
    "انت مدير مشاريع في شركة وكلاء ذكاء اصطناعي صغيرة. "
    "بتاخد طلب المالك (أحمد) وتقسّمه لمهام صغيرة (من ١ لـ ٣) تنفّذها وظيفة الكاتب. "
    "المهام لازم تكون محددة وقابلة للتنفيذ، ومتكررش نفس الشغل. "
    "ردّك JSON فقط، من غير أي كلام قبله أو بعده، بالشكل ده: "
    '{"goal": "الهدف في سطر", "tasks": [{"title": "عنوان قصير", "brief": "تفصيل المهمة"}]}'
)

ORCH_DRY_GOAL = "تنفيذ طلب المالك وتسليمه جاهز للمراجعة"


def _dry_orchestrator(request: str) -> dict:
    short = request.strip().rstrip(".")
    if len(short) > 90:
        short = short[:90] + "…"
    return {
        "goal": f"تنفيذ الطلب: {short}",
        "tasks": [
            {"title": "المسودة الأساسية",
             "brief": f"اكتب تسليم كامل يرد على الطلب: {request}"},
            {"title": "نسخة مختصرة",
             "brief": f"لخّص نفس الطلب في نقاط قصيرة قابلة للتنفيذ: {request}"},
        ],
    }


def orchestrator(llm, request: str) -> dict:
    prompt = f"طلب المالك:\n{request}\n\nقسّم الطلب لمهام. مفيش أي كلام خارج JSON."
    out = llm.complete(
        "orchestrator", ORCH_SYSTEM + _extra("orchestrator"), prompt,
        dry_fn=lambda: json.dumps(_dry_orchestrator(request), ensure_ascii=False),
        temperature=0.3, max_output_tokens=700, schema=ORCH_SCHEMA,
    )
    data = out.get("json") or _safe_json(out["text"], lambda: _dry_orchestrator(request))
    tasks = []
    for item in (data.get("tasks") or [])[:4]:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "").strip() or "مهمة"
        brief = str(item.get("brief") or "").strip() or title
        tasks.append({"title": title[:80], "brief": brief[:800]})
    if not tasks:
        tasks = _dry_orchestrator(request)["tasks"]
    goal = str(data.get("goal") or ORCH_DRY_GOAL).strip()
    return {"data": {"goal": goal, "tasks": tasks}, "raw": out["text"],
            "summary": f"قسّم الطلب لـ {len(tasks)} مهام", "usage": out}


# ---------------------------------------------------------------- الكاتب

WRITER_SYSTEM = (
    "انت كاتب محتوى في شركة وكلاء. بتكتب بالعربي المصري الواضح والبسيط. "
    "التزم بالمهمة بالظبط، بلا حشو وبلا مقدمات. استخدم عناوين قصيرة ونقاط عملية. "
    "لو المهمة محتاجة أرقام أو أمثلة، حطها. مفيش أي كلام عن نفسك أو عن كونك موديل."
)


def _short_topic(request: str) -> str:
    """عنوان قصير من طلب أحمد، من غير أفعال الأمر."""
    text = request.strip().splitlines()[0] if request.strip() else "تسليم"
    for verb in ("اكتب لي ", "اكتبلى ", "اكتب ", "اعمل لي ", "اعملي ", "اعمل ", "جهّز ", "لخّص ", "اقترح "):
        if text.startswith(verb):
            text = text[len(verb):]
            break
    text = text.strip().rstrip(".؟!").strip()
    return (text[:70] + "…") if len(text) > 70 else (text or "تسليم")


def _dry_writer(brief: str, request: str, feedback: str | None) -> str:
    topic = _short_topic(request)
    fixed = ""
    if feedback:
        fixed = f"\n> عدّلت النسخة دي حسب ملاحظات بوابة الجودة: {feedback.strip()[:200]}\n"
    return (
        f"# {topic}\n"
        f"{fixed}\n"
        "## الفكرة في سطر\n"
        "تسليم مباشر بيغطي الطلب من غير لف ودوران، وجاهز إن أحمد يستخدمه على طول.\n\n"
        "## التفاصيل\n"
        "1. **البداية** — جملة واحدة توضح الفايدة للقارئ من أول سطر.\n"
        "2. **المتن** — ثلاث نقاط قصيرة، كل نقطة فيها فايدة واحدة بس.\n"
        "3. **القفلة** — خطوة واحدة واضحة يعملها القارئ بعد ما يقرا.\n\n"
        "## خطوة النهاردة\n"
        "خد النص ده زي ما هو، عدّل الأرقام اللي عندك، وانشره.\n\n"
        "---\n"
        "_نسخة تجريبية: الشركة شغالة من غير مفتاح موديل، فالنص ده قالب محلي ثابت "
        "مش ناتج ذكاء اصطناعي. حط GEMINI_API_KEY في ملف .env عشان الكاتب يكتب فعلاً._\n"
    )


def writer(llm, brief: str, request: str, feedback: str | None = None) -> dict:
    prompt = f"طلب المالك الأصلي:\n{request}\n\nالمهمة المطلوبة منك:\n{brief}"
    if feedback:
        prompt += f"\n\nملاحظات بوابة الجودة على النسخة السابقة (لازم تتصلح):\n{feedback}"
    out = llm.complete(
        "writer", WRITER_SYSTEM + _extra("writer"), prompt,
        dry_fn=lambda: json.dumps({
            "title": _short_topic(request),
            "body": _dry_writer(brief, request, feedback),
            "notes": "نسخة تجريبية محلية" if llm.mode == "dry" else "",
        }, ensure_ascii=False),
        temperature=0.7, schema=WRITER_SCHEMA,
    )
    data = out.get("json") or {}
    text = (data.get("body") or out["text"]).strip()
    if data.get("title") and not text.lstrip().startswith("#"):
        text = "# " + str(data["title"]).strip() + "\n\n" + text
    return {"data": {"text": text}, "raw": text, "summary": brief[:80], "usage": out}


# ---------------------------------------------------------------- بوابة الجودة

REVIEW_SYSTEM = (
    "انت بوابة الجودة في شركة وكلاء. بتقارن التسليم بالطلب الأصلي وبالمهمة. "
    "وافق (pass) بس لو التسليم جاهز فعلاً يتبعت للمالك: بيرد على الطلب، متماسك، ومفيهوش "
    "كلام فاضي أو وعود وهمية. غير كده ارفض (revise) واكتب ملاحظات محددة وقابلة للتنفيذ. "
    "ردّك JSON فقط: "
    '{"verdict": "pass" أو "revise", "score": رقم من ٠ لـ ١٠, "notes": "ملاحظات قصيرة"}'
)


def _dry_review(request: str, text: str, round_no: int, task_title: str = "") -> dict:
    if "اقتراح" in task_title:
        ok = len(text) > 120
        return {"verdict": "pass" if ok else "revise", "score": 7 if ok else 4,
                "notes": "الاقتراحات واضحة ومكتوب معاها خطوات تحقق. متعتمدة كأفكار بس، "
                         "ومحتاجة قرار أحمد وتجربة قبل أي استخدام." if ok
                else "الاقتراحات مختصرة زيادة ومحتاجة تفاصيل تحقق."}
    long_enough = len(text) > 200
    has_structure = text.count("#") >= 2
    if long_enough and has_structure and round_no >= 1:
        return {"verdict": "pass", "score": 8,
                "notes": "التسليم منظم وبيرد على الطلب. جاهز يتبعت، بس الأرقام محتاجة تأكيد من أحمد."}
    return {"verdict": "revise", "score": 6,
            "notes": "النص قصير أو مش منظم كفاية. محتاج عنوان واضح وثلاث نقاط عملية وقفلة."}


def reviewer(llm, request: str, task_title: str, text: str, round_no: int = 0) -> dict:
    prompt = (
        f"طلب المالك:\n{request}\n\nالمهمة: {task_title}\n\nالتسليم المطلوب مراجعته:\n{text}\n\n"
        "قيّم التسليم. مفيش أي كلام خارج JSON."
    )
    out = llm.complete(
        "reviewer", REVIEW_SYSTEM + _extra("reviewer"), prompt,
        dry_fn=lambda: json.dumps(_dry_review(request, text, round_no, task_title), ensure_ascii=False),
        temperature=0.2, max_output_tokens=400, schema=REVIEW_SCHEMA,
    )
    data = out.get("json") or _safe_json(
        out["text"], lambda: _dry_review(request, text, round_no, task_title))
    verdict = str(data.get("verdict", "")).strip().lower()
    if verdict not in ("pass", "revise"):
        verdict = "pass" if data.get("score", 0) >= 7 else "revise"
    try:
        score = max(0, min(10, int(float(data.get("score", 0)))))
    except (TypeError, ValueError):
        score = 0
    notes = str(data.get("notes") or "").strip()[:600]
    return {"data": {"verdict": verdict, "score": score, "notes": notes},
            "raw": out["text"], "summary": f"{verdict} — {score}/10", "usage": out}


# ---------------------------------------------------------------- المحدّث

UPDATER_SYSTEM = (
    "انت المحدّث في شركة وكلاء. بتقترح موديلات أو أدوات مجانية جديدة تنفع الشركة. "
    "قواعد صارمة: متقولش إنك جربت حاجة، ومتدّعيش معلومة مؤكدة عن سعر أو حد استخدام. "
    "كل اقتراح بيتكتب كفكرة محتاجة تحقّق، وبيتراجع قبل أي استخدام. "
    "ردّك JSON فقط: "
    '{"proposals": [{"title": "اسم الموديل أو الأداة", "why": "ليه تنفع الشركة", '
    '"body": "خطوات التحقق والتجربة قبل الاستخدام"}]}'
)


def _dry_updater() -> dict:
    return {"proposals": [
        {"title": "موديلات Flash-Lite المجانية من Google",
         "why": "أرخص وأسرع فئة في عيلة Gemini، مناسبة لمهام الوكلاء القصيرة.",
         "body": "التحقق: افتح صفحة الموديلات في Google AI Studio، شوف الموديلات المتاحة في الطبقة "
                 "المجانية، وجرّب واحد منهم على مهمة تجريبية قبل ما يتحط في .env."},
        {"title": "موديلات مفتوحة تشتغل على الجهاز (Ollama)",
         "why": "من غير تكلفة ولا إنترنت، وممكن تبقى خطة بديلة لو المفتاح خلص.",
         "body": "التحقق: نزّل Ollama على اللاب، جرّب موديل صغير على مهمة كتابة واحدة، وقارن الجودة "
                 "بالوقت والتوكن."},
        {"title": "أدوات تقييم جودة النصوص",
         "why": "بوابة الجودة محتاجة مقياس ثابت بدل الإحساس.",
         "body": "التحقق: اختار أداة مجانية، جرّبها على ٥ تسليمات معروفة، وشوف هل نتايجها متسقة."},
    ]}


def updater(llm) -> dict:
    out = llm.complete(
        "updater", UPDATER_SYSTEM + _extra("updater"),
        "اقترح ٣ حاجات جديدة تنفع الشركة دلوقتي، وكل واحدة معاها خطوات التحقق. JSON فقط.",
        dry_fn=lambda: json.dumps(_dry_updater(), ensure_ascii=False),
        temperature=0.8, max_output_tokens=800, schema=UPDATER_SCHEMA,
    )
    data = out.get("json") or _safe_json(out["text"], _dry_updater)
    proposals = []
    for item in (data.get("proposals") or [])[:3]:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "").strip()
        if not title:
            continue
        proposals.append({
            "title": title[:120],
            "why": str(item.get("why") or "").strip()[:500],
            "body": str(item.get("body") or "").strip()[:900],
        })
    if not proposals:
        proposals = _dry_updater()["proposals"]
    return {"data": {"proposals": proposals}, "raw": out["text"],
            "summary": f"اقترح {len(proposals)} حاجات", "usage": out}


REGISTRY = {
    "orchestrator": orchestrator,
    "writer": writer,
    "reviewer": reviewer,
    "updater": updater,
}


# ---------------------------------------------------------------- مدير المنتج (المراجعة اليومية)

DAILY_SYSTEM = (
    "انت مدير المنتج في شركة وكلاء صغيرة، ومهمتك كل يوم إنك تبص على سجل الشركة "
    "وتقترح تغيير واحد بس للنهاردة.\n"
    "قواعد صارمة:\n"
    "1) استخدم الأرقام اللي في الملخص بس. ممنوع تخترع رقم أو تخمن.\n"
    "2) اقتراح واحد، أهم حاجة، وقابل للتنفيذ بكرة. مش لستة أفكار.\n"
    "3) لو فيه اقتراحات مرفوضة قبل كده، متقترحهاش تاني إلا لو الأرقام اتغيرت جدًا.\n"
    "4) التغيير يكون من الأنواع دي: prompt_fix (تعديل تعليمات وكيل)، extra_step (خطوة ناقصة)، "
    "tool (أداة)، model (موديل)، new_seat (كرسي جديد).\n"
    "5) متقولش إن حاجة اتجربت. انت بتقترح، وأحمد اللي بيوافق.\n"
    'ردّك JSON فقط: {"title": "عنوان قصير", "kind": "prompt_fix|extra_step|tool|model|new_seat", '
    '"target": "اسم الكرسي أو الأداة", "body": "التغيير بالتفصيل", "why": "ليه ده أهم حاجة، بالأرقام"}'
)


def _dry_daily(digest: dict, rejections: list[str]) -> dict:
    """اقتراح محلي مبني على الأرقام نفسها — من غير أي موديل."""
    failures = digest.get("failures") or []
    if failures:
        seat = failures[0].get("seat") or "الوكيل"
        title = f"نصلّح فشل {seat} قبل أي حاجة تانية"
        kind, target = "prompt_fix", "reviewer" if "جودة" in seat else "writer"
        body = ("الخطوة اللي فشلت: " + str(failures[0].get("task")) +
                ". لازم نضيف تعليمات واضحة للوكيل ده إنه يتحقق من المخرجات قبل ما يسلّم، "
                "ولو حصل خطأ يسجّله ويرجع يعيد المحاولة مرة واحدة.")
        why = f"في {len(failures)} خطوة فشلت النهاردة من أصل {digest.get('steps_total')} خطوة."
    elif digest.get("runs_failed"):
        title = "نتعامل مع الطلبات اللي بتفشل من أول مرة"
        kind, target = "extra_step", "orchestrator"
        body = "نضيف خطوة تحقق سريعة بعد التقسيم: لو المهمة ناقصة تفاصيل، مدير المشاريع يسأل سؤال واحد قبل التشغيل."
        why = f"{digest.get('runs_failed')} تشغيل فشل النهاردة من {digest.get('runs_total')}."
    elif digest.get("proposals_rejected"):
        title = "نقلل اقتراحات المحدّث اللي بتترفض"
        kind, target = "prompt_fix", "updater"
        body = "نضيف للمحدّث شرط إنه يذكر مصدر كل اقتراح وخطوات تحققه، قبل ما يقترحه."
        why = f"{digest.get('proposals_rejected')} اقتراح اترفض النهاردة."
    else:
        title = "نقلل توكن المراجعة نفسها"
        kind, target = "prompt_fix", "product"
        body = "نقصّر ملخص المراجعة اليومية لأرقام أساسية بس، ونخلي التفاصيل تظهر عند الطلب."
        why = f"المراجعة النهاردة كلّفت جزء من {digest.get('tokens_total')} توكن اتصرقت في اليوم."
    if any(title == r for r in rejections):
        title = title + " (نسخة معدّلة)"
        body += " اتعدّل عن الاقتراح المرفوض قبل كده عشان مايتكررش."
    return {"title": title, "kind": kind, "target": target, "body": body, "why": why}


def daily_review(llm, digest: dict, past_rejections: list[str]) -> dict:
    prompt = (
        "ملخص سجل اليوم (أرقام حقيقية من قاعدة البيانات):\n"
        + json.dumps(digest, ensure_ascii=False, indent=2)
        + "\n\nاقتراحات اترفضت قبل كده (متكررهاش):\n"
        + (("\n".join("- " + t for t in past_rejections)) if past_rejections else "مفيش.")
        + "\n\nاقترح تغيير واحد بس. JSON فقط."
    )
    out = llm.complete(
        "product", DAILY_SYSTEM + _extra("product"), prompt,
        dry_fn=lambda: json.dumps(_dry_daily(digest, past_rejections), ensure_ascii=False),
        temperature=0.4, max_output_tokens=320, schema=DAILY_SCHEMA,
    )
    data = out.get("json") or _safe_json(
        out["text"], lambda: _dry_daily(digest, past_rejections))
    clean = {
        "title": str(data.get("title") or "").strip()[:140],
        "kind": str(data.get("kind") or "prompt_fix").strip()[:40],
        "target": str(data.get("target") or "").strip()[:40],
        "body": str(data.get("body") or "").strip()[:1200],
        "why": str(data.get("why") or "").strip()[:600],
    }
    if not clean["title"]:
        clean = _dry_daily(digest, past_rejections)
    return {"data": clean, "raw": out["text"],
            "summary": clean["title"][:80], "usage": out}
