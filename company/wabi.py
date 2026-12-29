"""تسليم الجزء لوابي: رسالة جاهزة للنسخ، ومسار رجوع بيعدي على نفس البوابات.

وابي مش بيتنادى من هنا (مفيش API)، فالشغل بيتم في شات أحمد: إحنا بنجهّز الرسالة
بكل اللي وابي محتاجه، أحمد ينسخها، وابي يرد، وأحمد يلزق الرد كتعليق على الطلب،
والدورة اللي بعدها بتفحص رد وابي بنفس معايير القبول زي أي وكيل تاني.
"""
from __future__ import annotations

import re

REPLY_PREFIX = re.compile(r"^\s*/wabi\s+([A-Za-z0-9_-]+)\s*$", re.I)


def handoff_message(part: dict, request: str, repo: str, issue: int | None,
                    slug: str, mode: str = "code") -> str:
    """رسالة واحدة جاهزة ينسخها أحمد ويبعتها لوابي زي ما هي."""
    criteria = "\n".join(f"- {c}" for c in (part.get("acceptance") or []))
    permission = ("تقرأ وتراجع بس من غير أي تعديل أو نشر"
                  if mode == "review" else
                  "تكتب الكود/التسليم وترجّعه في الشات؛ ممنوع تدفع أو تنشر أو تعمل كوميت")
    lines = [
        f"مهمة لوابي — {part.get('title')}",
        "",
        f"الريبو: https://github.com/{repo}",
        f"الطلب: #{issue if issue is not None else '—'}",
        f"فولدر الجزء: work/{slug}/{part.get('id')}",
        "",
        f"المطلوب:\n{part.get('brief')}",
        "",
        f"معايير القبول (لازم كلها تتحقق):\n{criteria}",
        "",
        f"حدود الصلاحية: {permission}.",
        "",
        f"لما تخلص: ابعت التسليم كامل في الشات، وأول سطر فيه: /wabi {part.get('id')}",
        "وبعدها أحمد هيلزق ردك في تعليق على الطلب، وهيتفحص بنفس معايير القبول.",
    ]
    return "\n".join(lines)


def parse_reply(body: str) -> tuple[str | None, str]:
    """بيقرا رد وابي الملزوق: أول سطر /wabi p2 والباقي هو التسليم."""
    text = (body or "").strip()
    lines = text.splitlines()
    if not lines:
        return None, ""
    match = REPLY_PREFIX.match(lines[0])
    if not match:
        return None, ""
    return match.group(1), "\n".join(lines[1:]).strip()


def reply_block(part_id: str, text: str) -> str:
    return f"```\n/wabi {part_id}\n{text}\n```"
