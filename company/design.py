"""بوابة التصميم الأول: التصميم قبل البناء.

أي طلب بيبني برنامج أو موقع أو تطبيق: الشركة تطلع أول حاجة تصميم كامل لكل شاشة
وكل حالة، وتستنى موافقة أحمد. مفيش بناء قبل الموافقة، عشان التوكنز متتصرفش على
حاجة هو مش عايزها، وعشان أي تعديل بعد كده يقع على حاجة مرسومة أصلًا.
"""
from __future__ import annotations

import json

DESIGN_WORDS = (
    "برنامج", "تطبيق", "ابليكيشن", "أبلكيشن", "موقع", "واجهة", "شاشة", "صفحة",
    "لوحة تحكم", "داشبورد", "أداة", "اداه", "نظام", "منصة", "سكربت",
    "app", "website", "site", "web", "ui", "dashboard", "program", "tool", "system",
)

DESIGN_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "screens": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "purpose": {"type": "string"},
                    "states": {"type": "array", "items": {"type": "string"}},
                    "elements": {"type": "array", "items": {"type": "string"}},
                    "mockup": {"type": "string"},
                },
                "required": ["name", "purpose", "states", "elements", "mockup"],
            },
        },
        "flows": {"type": "array", "items": {"type": "string"}},
        "open_questions": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["summary", "screens", "flows", "open_questions"],
}

DESIGN_SYSTEM = (
    "انت مصمم واجهات وتجربة مستخدم. مهمتك تصميم كامل قبل أي كود.\n"
    "قواعد إلزامية:\n"
    "1) كل شاشة لازم تتكتب بحالاتها كلها: عادي، فاضي، تحميل، خطأ، ونجاح لو ليها.\n"
    "2) كل شاشة لازم يكون معاها رسم ASCII داخل mockup يبين مكان العناصر (استخدم + و - و |)،\n"
    "   والرسم لازم يكون أسطر متعددة (٥ أسطر على الأقل) كل سطر فيه جزء من الشاشة — مش سطر واحد طويل.\n"
    "3) اذكر كل عنصر في الشاشة بدوره: أزرار، خانات، جداول، رسايل.\n"
    "4) اذكر المسار: المستخدم بيدخل من فين وبيروح فين.\n"
    "5) أي حاجة مش واضحة في الطلب اكتبها في open_questions بدل ما تخترعها.\n"
    "6) ممنوع كود تنفيذي — ده تصميم بس. ردّك JSON فقط."
)


def needs_design(request: str) -> bool:
    text = (request or "").lower()
    return any(word in text for word in DESIGN_WORDS)


def _dry_design(request: str) -> dict:
    return {
        "summary": "تصميم مبدئي محلي (مفيش موديل)",
        "screens": [{
            "name": "الشاشة الرئيسية",
            "purpose": "المستخدم بيبدأ منها",
            "states": ["عادي", "فاضي", "خطأ"],
            "elements": ["خانة إدخال", "زرار تنفيذ", "منطقة النتيجة"],
            "mockup": "+---------------------------+\n|  العنوان                  |\n|  [ خانة الإدخال        ]  |\n|  [ تنفيذ ]                |\n|  النتيجة هنا              |\n+---------------------------+",
        }],
        "flows": ["المستخدم يكتب → يضغط تنفيذ → يشوف النتيجة"],
        "open_questions": ["إيه الشكل النهائي المطلوب؟"],
    }


def design(llm, request: str) -> dict:
    out = llm.complete("ux", DESIGN_SYSTEM, f"الطلب:\n{request.strip()}\n\nصمّم كل الشاشات "
                       "والحالات. JSON فقط.", dry_fn=lambda: json.dumps(_dry_design(request),
                                                                        ensure_ascii=False),
                       temperature=0.4, max_output_tokens=2200, schema=DESIGN_SCHEMA)
    data = out.get("json") or _dry_design(request)
    return {"data": data, "raw": out["text"], "summary": "تصميم", "usage": out}


def render_markdown(data: dict, request: str) -> str:
    lines = ["# تصميم قبل البناء", "", f"**الطلب:** {request.strip()}", "",
             f"**الملخص:** {data.get('summary', '')}", ""]
    for index, screen in enumerate(data.get("screens") or [], 1):
        lines += [f"## {index}) {screen.get('name')}", "",
                  f"**وظيفتها:** {screen.get('purpose', '')}", "",
                  "**الحالات:** " + "، ".join(screen.get("states") or []), "",
                  "**العناصر:**", ""]
        lines += [f"- {item}" for item in (screen.get("elements") or [])]
        lines += ["", "```text", str(screen.get("mockup") or "").strip(), "```", ""]
    if data.get("flows"):
        lines += ["## المسارات", ""] + [f"- {f}" for f in data["flows"]] + [""]
    if data.get("open_questions"):
        lines += ["## محتاج قرار", ""] + [f"- {q}" for q in data["open_questions"]] + [""]
    lines += ["---", "_مفيش كود هيتكتب قبل ما توافق على التصميم ده._"]
    return "\n".join(lines)


def check(data: dict) -> list[str]:
    """التصميم لازم يغطي شاشات وحالات، وإلا مايتعرضش على أحمد."""
    problems: list[str] = []
    screens = data.get("screens") or []
    if not screens:
        problems.append("التصميم مفيش فيه ولا شاشة.")
    for index, screen in enumerate(screens, 1):
        states = screen.get("states") or []
        if len(states) < 2:
            problems.append(f"الشاشة {index} فيها حالة واحدة بس.")
        mockup = str(screen.get("mockup") or "").strip()
        if not mockup:
            problems.append(f"الشاشة {index} مفيش لها رسم.")
        elif len([line for line in mockup.splitlines() if line.strip()]) < 4:
            problems.append(f"الشاشة {index} رسمها سطر واحد — لازم أسطر متعددة تبان كشاشة.")
        if not screen.get("elements"):
            problems.append(f"الشاشة {index} مفيش فيها عناصر.")
    return problems
