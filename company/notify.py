"""تقرير الشركة على تليجرام: كل دورة بتقول اتعمل إيه بالظبط في ٥ دقايق.

القاعدة: لو التوكن أو الشات مش موجودين، بنسكت من غير أي عطل — الشركة مش بتقف
عشان قناة تقرير. التقرير قصير: الحالة، الطلب، الأجزاء، اللينك، واللي مستني أحمد.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

API = "https://api.telegram.org/bot{token}/sendMessage"
LIMIT = 3800


def _env(name: str) -> str:
    return (os.environ.get(name) or "").strip()


def enabled() -> bool:
    return bool(_env("TG_BOT_TOKEN") and _env("TG_CHAT_ID"))


def send(text: str) -> tuple[bool, str, int]:
    """بيبعت رسالة. بيرجع (اتبعتت؟، السبب، رقم الرسالة في تليجرام)."""
    token, chat = _env("TG_BOT_TOKEN"), _env("TG_CHAT_ID")
    if not token or not chat:
        return False, "مفيش TG_BOT_TOKEN أو TG_CHAT_ID — التقرير اتخطى.", 0
    body = json.dumps({
        "chat_id": chat,
        "text": text[:LIMIT],
        "disable_web_page_preview": True,
    }).encode("utf-8")
    request = urllib.request.Request(API.format(token=token), data=body, method="POST",
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8") or "{}")
        message_id = int(((data.get("result") or {}).get("message_id")) or 0)
        return True, "", message_id
    except urllib.error.HTTPError as exc:
        return False, f"تليجرام رفض الرسالة ({exc.code})", 0
    except (urllib.error.URLError, TimeoutError) as exc:
        return False, f"مفيش اتصال بتليجرام: {exc}", 0


def waiting_list(designs: list[dict], pending: list[str]) -> list[str]:
    items = []
    for design in designs:
        title = design.get("title") or design.get("slug")
        items.append(f"تصميم مستني موافقة: {title}")
    for item in pending:
        items.append(item)
    return items


def report_text(record: dict, label: str = "", waiting: list[str] | None = None,
                repo: str = "") -> str:
    status = str(record.get("status") or "")
    marks = {"done": "تم ✅", "partial": "جزئي ⚠️", "failed": "فشل ❌",
             "blocked": "متوقف (السقف)", "design_ready": "تصميم جاهز 🎨",
             "waiting_wabi": "مستني وابي ⏳"}
    parts = record.get("parts") or []
    approved = [p for p in parts if p.get("verdict") == "approved"]
    rejected = [p for p in parts if p.get("verdict") == "rejected"]
    queued = [p for p in parts if p.get("verdict") == "queued"]
    lines = [f"شركة الوكلاء — {marks.get(status, status)}"]
    if label:
        lines.append(f"الطلب: {label[:90]}")
    elif record.get("request"):
        lines.append(f"الطلب: {str(record['request']).splitlines()[0][:90]}")
    if parts:
        lines.append(f"الأجزاء: {len(approved)} مقبول · {len(rejected)} مرفوض · "
                     f"{len(queued)} مؤجل")
        for part in approved[:4]:
            lines.append(f"• {part.get('title')} — {part.get('score')}/10")
        for part in rejected[:3]:
            reason = (part.get("reasons") or ["اترفض"])[0]
            lines.append(f"✗ {part.get('title')}: {reason[:80]}")
    deliverable = record.get("deliverable")
    if deliverable and repo:
        path = deliverable if str(deliverable).startswith(("work/", "outputs/")) \
            else f"outputs/{deliverable}"
        lines.append(f"التسليم: https://github.com/{repo}/blob/main/{path}")
    images = record.get("images") or []
    if images:
        lines.append(f"صور التصميم: {len(images)} صورة في الريبو")
    if record.get("error"):
        lines.append(f"السبب: {str(record['error'])[:200]}")
    if waiting:
        lines.append("مستني أحمد:")
        for item in waiting[:5]:
            lines.append(f"• {item[:90]}")
    return "\n".join(lines)
