"""رسم التصميم: من مواصفة الشاشات لصور PNG حقيقية يشوفها أحمد.

الطريق: كل شاشة تتحول HTML حقيقي (RTL، عناصر فعلية، كل الحالات)، وبعدين
كروم هيدلس بيصوّرها PNG. مفيش أي مكتبة خارجية: بنستخدم كروم اللي على الجهاز،
ولو مش موجود نجرب chromium، ولو الاتنين مش موجودين بنقولها صريح ونفشل.

تصميم من غير صور = تصميم ناقص، زي مخرج فاضي بالظبط.
"""
from __future__ import annotations

import html
import os
import shutil
import subprocess
from pathlib import Path

BROWSERS = (
    ("google-chrome", ["--headless=new", "--disable-gpu", "--no-sandbox",
                       "--hide-scrollbars", "--force-device-scale-factor=1"]),
    ("chromium", ["--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars"]),
    ("chromium-browser", ["--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars"]),
)

STYLE = """
:root { color-scheme: light; }
* { box-sizing: border-box; }
body { margin:0; font-family: "Segoe UI", "Noto Naskh Arabic", Tahoma, sans-serif;
       background:#0f1220; color:#0b1020; }
.wrap { padding:24px; }
.app { background:#f7f8fc; border-radius:18px; overflow:hidden;
       box-shadow:0 20px 60px rgba(0,0,0,.45); }
.titlebar { background:linear-gradient(90deg,#1f2544,#3b2f6b); color:#fff;
            padding:18px 24px; display:flex; align-items:center; gap:14px; }
.dot { width:10px; height:10px; border-radius:50%; background:#8b7cff; }
.titlebar h1 { font-size:20px; margin:0; font-weight:600; }
.titlebar .purpose { font-size:13px; opacity:.8; margin-inline-start:auto; }
.body { display:grid; grid-template-columns: 260px 1fr; min-height:520px; }
.states { background:#eceefb; padding:18px; border-inline-end:1px solid #dcdfef; }
.states h2 { font-size:13px; text-transform:uppercase; letter-spacing:.08em;
             color:#5b5f7a; margin:0 0 10px; }
.chip { display:block; background:#fff; border:1px solid #d9dcf0; border-radius:10px;
        padding:9px 12px; margin-bottom:8px; font-size:14px; }
.chip.active { border-color:#6b5bff; box-shadow:0 0 0 2px rgba(107,91,255,.18); }
.canvas { padding:26px; background:#fff; }
.canvas h3 { margin:0 0 16px; font-size:17px; color:#1f2544; }
.row { display:flex; gap:12px; flex-wrap:wrap; margin-bottom:14px; }
button { background:#6b5bff; color:#fff; border:0; border-radius:10px;
         padding:11px 18px; font-size:14px; font-family:inherit; }
button.ghost { background:#eef0ff; color:#3b2f6b; }
input { border:1px solid #d9dcf0; border-radius:10px; padding:11px 14px;
        font-size:14px; min-width:260px; font-family:inherit; background:#fff; }
table { width:100%; border-collapse:collapse; font-size:14px; }
th, td { text-align:right; padding:10px 12px; border-bottom:1px solid #eceefb; }
th { color:#5b5f7a; font-weight:600; background:#fafbff; }
.card { border:1px solid #eceefb; border-radius:12px; padding:14px; margin-bottom:10px;
        background:#fafbff; font-size:14px; }
.mock { background:#0f1220; color:#c9d1ff; border-radius:12px; padding:16px;
        font-family: ui-monospace, Menlo, monospace; font-size:12px; white-space:pre;
        direction:ltr; overflow:hidden; margin-top:16px; }
.foot { margin-top:18px; font-size:12px; color:#7a7f9a; }
"""


def _control(element: str) -> str:
    text = html.escape(str(element))
    low = str(element)
    if any(word in low for word in ("زر", "زرار", "button", "اعتماد", "تنفيذ", "نشر", "تعديل")):
        ghost = " ghost" if any(word in low for word in ("تخطي", "إلغاء", "رجوع", "تعديل")) else ""
        return f'<button class="{ghost.strip()}">{text}</button>'
    if any(word in low for word in ("خانة", "إدخال", "بحث", "input", "مسار", "ملف")):
        return f'<input placeholder="{text}" />'
    if any(word in low for word in ("جدول", "قائمة", "قايمة", "table", "list")):
        rows = "".join(
            f"<tr><td>صف {index}</td><td>قيمة {index}</td><td>جاهز</td></tr>"
            for index in range(1, 4))
        return ("<table><thead><tr><th>العنصر</th><th>القيمة</th><th>الحالة</th></tr></thead>"
                f"<tbody>{rows}</tbody></table>")
    return f'<div class="card">{text}</div>'


def screen_html(screen: dict, index: int, total: int) -> str:
    name = html.escape(str(screen.get("name") or f"شاشة {index}"))
    purpose = html.escape(str(screen.get("purpose") or ""))
    states = [str(s) for s in (screen.get("states") or [])]
    chips = "".join(
        f'<span class="chip{" active" if position == 0 else ""}">{html.escape(state)}</span>'
        for position, state in enumerate(states))
    controls = "".join(_control(element) for element in (screen.get("elements") or []))
    mockup = html.escape(str(screen.get("mockup") or ""))
    return f"""<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{name}</title>
<style>{STYLE}</style></head><body><div class="wrap"><div class="app">
<div class="titlebar"><span class="dot"></span><h1>{name}</h1>
<span class="purpose">{purpose}</span></div>
<div class="body">
  <div class="states"><h2>الحالات</h2>{chips}</div>
  <div class="canvas"><h3>شكل الشاشة</h3><div class="row">{controls}</div>
  <div class="mock">{mockup}</div>
  <div class="foot">شاشة {index} من {total} — تصميم قبل البناء</div>
  </div>
</div></div></div></body></html>"""


def browser_command() -> list[str] | None:
    for name, flags in BROWSERS:
        path = shutil.which(name)
        if path:
            return [path] + flags
    return None


def render_html(page_path: Path, png_path: Path) -> tuple[bool, str]:
    """بيصوّر صفحة HTML لـPNG. بيرجع (نجح؟، السبب لو فشل)."""
    command = browser_command()
    if command is None:
        return False, "مفيش كروم ولا chromium على الجهاز، فمش قادر أحوّل التصميم لصور."
    png_path.parent.mkdir(parents=True, exist_ok=True)
    args = command + [
        f"--screenshot={png_path}",
        "--window-size=1280,860",
        "--virtual-time-budget=1200",
        f"file://{page_path}",
    ]
    try:
        proc = subprocess.run(args, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"كروم مش عارف يصوّر: {exc}"
    if not png_path.exists() or png_path.stat().st_size < 2000:
        tail = ((proc.stderr or "") + (proc.stdout or "")).strip().splitlines()[-2:]
        return False, "الصورة متولدتش: " + " / ".join(tail)
    return True, ""


def render_screens(spec: dict, out_dir: Path) -> tuple[list[dict], list[str]]:
    """بيرسم كل شاشة. بيرجع (قايمة الصور، المشاكل)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    screens = spec.get("screens") or []
    images: list[dict] = []
    problems: list[str] = []
    for index, screen in enumerate(screens, 1):
        page = out_dir / f"screen-{index}.html"
        page.write_text(screen_html(screen, index, len(screens)), encoding="utf-8")
        png = out_dir / f"screen-{index}.png"
        ok, why = render_html(page, png)
        if ok:
            images.append({"screen": screen.get("name") or f"شاشة {index}",
                           "file": str(png.name), "bytes": png.stat().st_size})
        else:
            problems.append(f"الشاشة {index} ({screen.get('name')}): {why}")
    return images, problems
