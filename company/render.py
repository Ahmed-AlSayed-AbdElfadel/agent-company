"""رسم التصميم: من مواصفة الشاشات لصور حقيقية لشكل البرنامج.

كل شاشة بتترسم كتطبيق حقيقي (هيدر، سايدبار، محتوى بعناصر بمقاسات معقولة، بيانات
عربية واقعية)، وكل حالة (عادي/فاضي/تحميل/خطأ/نجاح) بتترسم لوحدها كصورة.

قاعدتان مهمتان:
- الصورة اللي بتطلع للمراجعة هي الصورة على الموبايل (٣٩٠ بكسل) وكمان الديسكتوب.
- الشاشة اللي معظمها فاضي بترفض: بنقيس نسبة اللي اترسم فعلًا على الصورة.
"""
from __future__ import annotations

import html
import re
import shutil
import struct
import subprocess
import zlib
from pathlib import Path

BROWSERS = (
    ("google-chrome", ["--headless=new", "--disable-gpu", "--no-sandbox",
                       "--hide-scrollbars", "--force-device-scale-factor=1"]),
    ("chromium", ["--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars"]),
    ("chromium-browser", ["--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars"]),
)

VERSION = 3

PHONE = (390, 844)
DESKTOP = (1280, 860)

# أقل نسبة رسم مقبولة للشاشة العادية (شاشة شبه فاضية = تصميم مرفوض)
MIN_INK = 0.10

STATE_KEYS = {
    "عادي": "normal", "طبيعي": "normal", "normal": "normal", "افتراضي": "normal",
    "فاضي": "empty", "فارغ": "empty", "empty": "empty", "لا يوجد": "empty",
    "تحميل": "loading", "loading": "loading", "جاري": "loading",
    "خطأ": "error", "error": "error", "فشل": "error",
    "نجاح": "success", "success": "success", "تم": "success",
}

SAMPLE_ROWS = (
    ("شنطة كتف جلد طبيعي", "TS-1042", "450 ج.م", "جاهز"),
    ("حزام جلد كلاسيك", "TS-2210", "180 ج.م", "جاهز"),
    ("محفظة رجالي", "TS-3301", "260 ج.م", "مراجعة"),
    ("شنطة لابتوب 15 بوصة", "TS-1180", "690 ج.م", "جاهز"),
)

STYLE = """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Segoe UI","Noto Naskh Arabic",Tahoma,sans-serif;background:#eef1f8;
     color:#141a2e;-webkit-font-smoothing:antialiased}
.app{min-height:100vh;display:flex;flex-direction:column}
.top{background:#151b33;color:#fff;padding:14px 18px;display:flex;align-items:center;gap:10px}
.logo{width:26px;height:26px;border-radius:8px;background:linear-gradient(135deg,#7c6bff,#3fb6ff)}
.brand{font-size:15px;font-weight:700}
.crumb{font-size:12px;color:#9aa3c7;margin-inline-start:auto}
.shell{flex:1;display:flex;min-height:0}
.side{width:180px;background:#fff;border-inline-end:1px solid #e2e6f2;padding:14px 10px}
.side .item{padding:9px 12px;border-radius:9px;font-size:13px;color:#4a5170;margin-bottom:4px}
.side .item.on{background:#eef0ff;color:#3b2f6b;font-weight:600}
.main{flex:1;padding:16px;min-width:0;display:flex;flex-direction:column;gap:12px}
.head{display:flex;align-items:center;gap:10px}
.head h1{font-size:18px}
.head .sub{font-size:12px;color:#6b7290}
.btn{border:0;border-radius:10px;padding:11px 16px;font-size:14px;font-family:inherit;
     background:#6b5bff;color:#fff;font-weight:600}
.btn.ghost{background:#fff;color:#3b2f6b;border:1px solid #d7dcf0}
.btn.wide{width:100%}
.card{background:#fff;border:1px solid #e4e8f4;border-radius:14px;padding:14px}
.drop{border:2px dashed #c3c9e6;border-radius:14px;background:#fafbff;min-height:170px;
      display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;
      text-align:center;padding:18px}
.drop .icon{width:46px;height:46px;border-radius:12px;background:#eef0ff;display:flex;
            align-items:center;justify-content:center;font-size:22px}
.drop .hint{font-size:12px;color:#6b7290}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{text-align:right;padding:11px 10px;border-bottom:1px solid #eef1f8}
th{color:#6b7290;font-size:12px;background:#fafbff}
.pill{display:inline-block;padding:3px 9px;border-radius:99px;font-size:11px;background:#e9fbf3;color:#0f7a54}
.pill.warn{background:#fff4e5;color:#a4620a}
.bar{height:8px;border-radius:99px;background:#e8ecf8;overflow:hidden}
.bar i{display:block;height:100%;width:62%;background:#6b5bff}
.alert{border-radius:12px;padding:12px 14px;font-size:13px;display:flex;gap:10px;align-items:center}
.alert.err{background:#fdecec;color:#a11b1b;border:1px solid #f6c9c9}
.alert.ok{background:#e9fbf3;color:#0f7a54;border:1px solid #bfeeda}
.empty{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;
       gap:12px;text-align:center;padding:30px;color:#5b6280}
.empty .big{width:64px;height:64px;border-radius:18px;background:#eef0ff;display:flex;
            align-items:center;justify-content:center;font-size:28px}
.sk{background:linear-gradient(90deg,#e9edf8,#f5f7fd,#e9edf8);border-radius:8px;height:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px}
.mini{background:#fff;border:1px solid #e4e8f4;border-radius:12px;padding:12px;font-size:13px}
.mini b{display:block;font-size:14px;margin-bottom:4px}
.foot{font-size:11px;color:#8b93b0;text-align:center;padding:6px}
.doc{width:34px;height:42px;border-radius:6px;background:#dfe4fb;position:relative}
.doc:before,.doc:after{content:"";position:absolute;left:7px;right:7px;height:3px;
                      background:#8f9bd6;border-radius:2px}
.doc:before{top:13px}.doc:after{top:22px}
.dot{width:22px;height:22px;border-radius:50%;flex:0 0 auto}
.dot.err{background:#e05a5a}.dot.ok{background:#25a97a}.dot.load{background:#8f9bd6}
.ghostbox{width:64px;height:64px;border-radius:18px;border:2px dashed #c3c9e6;background:#f7f9ff}
.split{display:flex;gap:12px;align-items:flex-start}
.col-side{flex:0 0 220px}
.col-main{flex:1;min-width:0;display:flex;flex-direction:column;gap:12px}
.li{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:10px 11px;
    border-radius:9px;font-size:13px;color:#2a3050}
.li.on{background:#eef0ff;font-weight:600;color:#3b2f6b}
.li .p{color:#6b7290;font-size:12px}
.ed{border:1px solid #d7dcf0;border-radius:10px;padding:12px;font-size:13px;line-height:1.95;
    background:#fff;white-space:pre-line}
.prev{background:#eaf6ff;border:1px solid #cfe8ff;border-radius:12px;padding:12px;
      font-size:13px;line-height:1.9;white-space:pre-line}
.col-main .card{flex:0 0 auto}
@media (min-width:641px){.col-main .row .btn{width:auto;min-width:140px}}
.tgname{font-size:12px;color:#2b6ca3;font-weight:700;margin-bottom:6px}
@media (max-width:640px){
  .side{display:none}
  .main{padding:12px;gap:10px}
  .head{flex-direction:column;align-items:stretch}
  .head h1{font-size:17px}
  .head .sub{font-size:11px}
  .head .row{flex-direction:row;gap:8px}
  .head .row .btn{width:auto;flex:1}
  .ed{max-height:100px;overflow:hidden;
      -webkit-mask-image:linear-gradient(#000 78%,transparent);
      mask-image:linear-gradient(#000 78%,transparent)}
  .prev{max-height:124px;overflow:hidden;
      -webkit-mask-image:linear-gradient(#000 80%,transparent);
      mask-image:linear-gradient(#000 80%,transparent)}
  .col-side .card{max-height:206px;overflow:hidden}
  .row .btn{width:auto;flex:1}
  .main{gap:8px}
  .btn{width:100%;padding:12px 14px}
  .row{gap:8px}
  .drop{min-height:150px;padding:14px}
  table{font-size:12px}
  th,td{padding:9px 6px}
  .top{padding:12px 14px}
  .brand{font-size:14px}
  .crumb{display:none}
  .split{flex-direction:column}
  .col-side{flex:1 1 auto;width:100%}
}
"""


def _state_key(state: str) -> str:
    text = str(state).strip()
    for word, key in STATE_KEYS.items():
        if word in text:
            return key
    return "normal"


def _clean(text: str) -> str:
    """نشيل الأقواس الإنجليزية اللي بتيجي من المواصفة عشان الشاشة تبقى عربي."""
    out = re.sub(r"\s*[\(\（][^\)\）]*[\)\）]", "", str(text))
    out = re.sub(r"\s{2,}", " ", out).strip(" -—·")
    return out or str(text)


def _kind(element: str) -> str:
    low = str(element).strip()
    if low.startswith(("زر", "زرار", "button")):
        return "button"
    if any(w in low for w in ("شريط", "تقدم", "progress")):
        return "progress"
    if any(w in low for w in ("رسالة خطأ", "خطأ", "فشل", "error")):
        return "error"
    if any(w in low for w in ("رسالة نجاح", "نجاح", "اكتمال", "success")):
        return "success"
    if any(w in low for w in ("سحب", "إفلات", "drop")):
        return "drop"
    if any(w in low for w in ("منطقة نص", "محرر", "تحرير", "كتابة", "نص بوست", "textarea")):
        return "editor"
    if any(w in low for w in ("معاينة", "preview")):
        return "preview"
    if any(w in low for w in ("قائمة", "قايمة", "جدول", "منتجات", "list", "table")):
        return "list"
    if any(w in low for w in ("خانة", "إدخال", "بحث", "input")):
        return "input"
    return "text"


POST_TEXT = ("TS — شنطة كتف جلد طبيعي\n"
             "المقاس: ٣٠×٢٠ سم · اللون: أسود\n"
             "السعر: 450 ج.م\n"
             "الكود: TS-1042\n"
             "متاحة للطلب — التوصيل خلال ٣ أيام.")


def _control(element: str) -> str:
    text = html.escape(_clean(element))
    kind = _kind(element)
    if kind == "editor":
        return (f'<div class="card"><div style="font-size:12px;color:#6b7290;'
                f'margin-bottom:8px">{text}</div>'
                f'<div class="ed">{html.escape(POST_TEXT)}</div>'
                f'<div style="font-size:11px;color:#8b93b0;margin-top:8px">'
                f'عدّل النص قبل النشر — الحفظ تلقائي</div></div>')
    if kind == "preview":
        return ('<div class="card" style="padding:0;overflow:hidden">'
                '<div class="prev" style="border:0;border-radius:0">'
                '<div class="tgname">تليجرام · قناة الشركة</div>'
                f'{html.escape(POST_TEXT)}</div></div>')
    if kind == "drop":
        return (f'<div class="drop"><div class="doc"></div>'
                f'<div style="font-size:14px;font-weight:600">{text}</div>'
                f'<div class="hint">اسحب الملف هنا أو اضغط للاختيار · CSV حتى ٥ ميجا</div>'
                f'<button class="btn">اختر ملف</button></div>')
    if kind == "progress":
        return (f'<div class="card"><div style="font-size:12px;color:#6b7290;'
                f'margin-bottom:8px">{text} — 62% · ٤٨٠ من ٧٧٤ سطر</div>'
                f'<div class="bar"><i></i></div></div>')
    if kind == "error":
        return f'<div class="alert err"><span class="dot err"></span><span>{text}</span></div>'
    if kind == "success":
        return f'<div class="alert ok"><span class="dot ok"></span><span>{text}</span></div>'
    if kind == "list":
        rows = "".join(
            f'<div class="li{" on" if i == 0 else ""}"><span>{html.escape(name)}</span>'
            f'<span class="p">{html.escape(price)}</span></div>'
            for i, (name, _code, price, _st) in enumerate(SAMPLE_ROWS))
        return (f'<div class="card"><div style="font-size:12px;color:#6b7290;'
                f'margin-bottom:6px">{text} · ٤</div>{rows}</div>')
    if kind == "input":
        return (f'<input placeholder="{text}" style="border:1px solid #d7dcf0;'
                f'border-radius:10px;padding:11px 14px;font-size:14px;'
                f'font-family:inherit;width:100%" />')
    if kind == "button":
        ghost = " ghost" if any(w in str(element) for w in
                                ("تخطي", "إلغاء", "رجوع", "تعديل", "اختيار")) else ""
        return f'<button class="btn{ghost}">{text}</button>'
    return f'<div class="mini"><b>{text}</b><span style="color:#6b7290">جاهز للاستخدام</span></div>'


def _stack(elements: list) -> str:
    """الأزرار اللي ورا بعض تتحط في صف واحد، والباقي عناصر عادية."""
    out, buttons = [], []
    for element in elements:
        if _kind(element) == "button":
            buttons.append(element)
            continue
        if buttons:
            out.append('<div class="row">' + "".join(_control(b) for b in buttons) + '</div>')
            buttons = []
        out.append(_control(element))
    if buttons:
        out.append('<div class="row">' + "".join(_control(b) for b in buttons) + '</div>')
    return "".join(out)


def _layout(elements: list, kinds: list) -> str:
    """العناصر الجانبية (قايمة) تبقى عمود، والباقي المحتوى الأساسي."""
    sides = [e for e in elements if _kind(e) == "list"]
    rest = [e for e in elements if _kind(e) != "list"]
    if sides and rest:
        return ('<div class="split">'
                f'<div class="col-side">{"".join(_control(e) for e in sides)}</div>'
                f'<div class="col-main">{_stack(rest)}</div></div>')
    return _stack(elements)


def _body(state_key: str, screen: dict) -> str:
    elements = list(screen.get("elements") or [])
    kinds = [(e, _kind(e)) for e in elements]

    def pick(allow):
        return [e for e, k in kinds if k in allow]

    if state_key == "loading":
        return ('<div class="card" style="display:flex;align-items:center;gap:10px">'
                '<span class="dot load"></span>'
                '<span style="font-size:13px">بنجهّز البيانات…</span></div>'
                '<div class="card"><div class="sk" style="width:78%"></div>'
                '<div class="sk" style="width:92%;margin-top:9px"></div>'
                '<div class="sk" style="width:64%;margin-top:9px"></div>'
                '<div class="sk" style="width:86%;margin-top:9px"></div></div>')

    if state_key == "empty":
        keep = pick({"drop", "input", "editor", "button"})
        if any(k == "drop" for _e, k in kinds):
            keep = [e for e in keep if _kind(e) != "button"]
        body = "".join(_control(e) for e in keep)
        if any(k == "list" for _e, k in kinds):
            body += ('<div class="empty"><div class="ghostbox"></div>'
                     '<div style="font-size:16px;font-weight:700">مفيش حاجة هنا لسه</div>'
                     '<div style="font-size:13px">ارفع ملف الموردين الأول وكل اللي '
                     'هيظهر هنا على طول.</div></div>')
        return body

    if state_key == "error":
        alert = ('<div class="alert err"><span class="dot err"></span>'
                 '<span>الملف فيه ٣ سطور مش مفهومة. صلّحهم وجرّب تاني.</span>'
                 '<button class="btn ghost" style="margin-inline-start:auto">'
                 'جرّب تاني</button></div>')
        return alert + "".join(_control(e) for e in pick({"drop", "input", "editor"}))

    if state_key == "success":
        alert = ('<div class="alert ok"><span class="dot ok"></span>'
                 '<span>تم — اتقرأ ٧٧٤ سطر و٤ منتجات جديدة اتضافت.</span></div>')
        return alert + _layout(pick({"list", "preview", "editor", "button"}), kinds)

    keep = [e for e, k in kinds if k not in ("error", "success", "progress")]
    if any(k == "drop" for _e, k in kinds):
        keep = [e for e in keep if _kind(e) != "button"]
    return _layout(keep, kinds)


def _actions(state_key: str) -> str:
    if state_key == "normal":
        return ('<div style="margin-inline-start:auto" class="row">'
                '<button class="btn ghost">إعدادات</button><button class="btn">حفظ</button></div>')
    if state_key == "success":
        return ('<div style="margin-inline-start:auto" class="row">'
                '<button class="btn">التالي</button></div>')
    if state_key == "error":
        return '<div style="margin-inline-start:auto" class="row"></div>' 
    return '<div style="margin-inline-start:auto" class="row"></div>'


def screen_html(screen: dict, state: str, siblings: list[str], app_name: str) -> str:
    name = html.escape(_clean(str(screen.get("name") or "شاشة")))
    purpose = html.escape(_clean(str(screen.get("purpose") or "")))
    key = _state_key(state)
    nav = "".join(
        f'<div class="item{" on" if item == str(screen.get("name")) else ""}">{html.escape(item)}</div>'
        for item in (_clean(x) for x in siblings))
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>{name} — {html.escape(state)}</title><style>{STYLE}</style></head><body>
<div class="app">
  <div class="top"><div class="logo"></div><div class="brand">{html.escape(app_name)}</div>
    <div class="crumb">{name} · {html.escape(state)}</div></div>
  <div class="shell">
    <div class="side">{nav}</div>
    <div class="main">
      <div class="head"><div><h1>{name}</h1><div class="sub">{purpose}</div></div>
        {_actions(key)}</div>
      {_body(key, screen)}
      <div class="foot">تصميم قبل البناء — {html.escape(state)}</div>
    </div>
  </div>
</div></body></html>"""


# ------------------------------------------------------------------ التصوير والقياس

def browser_command() -> list[str] | None:
    for name, flags in BROWSERS:
        path = shutil.which(name)
        if path:
            return [path] + flags
    return None


def render_page(page: Path, png: Path, width: int, height: int) -> tuple[bool, str]:
    command = browser_command()
    if command is None:
        return False, "مفيش كروم ولا chromium على الجهاز، فمش قادر أحوّل التصميم لصور."
    png.parent.mkdir(parents=True, exist_ok=True)
    args = command + [f"--screenshot={png}", f"--window-size={width},{height}",
                      "--virtual-time-budget=1500", f"file://{page}"]
    try:
        proc = subprocess.run(args, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"كروم مش عارف يصوّر: {exc}"
    if not png.exists() or png.stat().st_size < 1500:
        tail = ((proc.stderr or "") + (proc.stdout or "")).strip().splitlines()[-2:]
        return False, "الصورة متولدتش: " + " / ".join(tail)
    return True, ""


def _png_pixels(path: Path) -> tuple[int, int, bytes] | None:
    """فك PNG بسيط (8 بت، مش متشابك) عشان نقيس نسبة اللي اترسم."""
    raw = path.read_bytes()
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    pos, width, height, depth, color, data = 8, 0, 0, 8, 2, bytearray()
    while pos < len(raw):
        length = struct.unpack(">I", raw[pos:pos + 4])[0]
        kind = raw[pos + 4:pos + 8]
        chunk = raw[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, color = struct.unpack(">IIBB", chunk[:10])
            if depth != 8 or color not in (2, 6):
                return None
        elif kind == b"IDAT":
            data += chunk
        elif kind == b"IEND":
            break
        pos += 12 + length
    try:
        pixels = zlib.decompress(bytes(data))
    except zlib.error:
        return None
    channels = 4 if color == 6 else 3
    stride = width * channels
    out = bytearray(stride * height)
    previous = bytearray(stride)
    offset = 0
    for row in range(height):
        if offset >= len(pixels):
            break
        filter_type = pixels[offset]
        offset += 1
        line = bytearray(pixels[offset:offset + stride])
        offset += stride
        if filter_type == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif filter_type == 2:
            for i in range(stride):
                line[i] = (line[i] + previous[i]) & 0xFF
        elif filter_type == 3:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + previous[i]) >> 1)) & 0xFF
        elif filter_type == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = previous[i]
                c = previous[i - channels] if i >= channels else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[row * stride:(row + 1) * stride] = line
        previous = line
    return width, height, bytes(out)


def ink_ratio(path: Path) -> float:
    """نسبة البكسلات اللي مختلفة عن لون الخلفية السايد — مقياس إن الشاشة فيها محتوى.

    بناخد أكتر لون متكرر كخلفية، فالمقياس مش بيتأثر بلون الصفحة الافتراضي.
    """
    decoded = _png_pixels(path)
    if not decoded:
        return 0.0
    width, height, pixels = decoded
    channels = 3 if len(pixels) == width * height * 3 else 4
    histogram: dict[tuple[int, int, int], int] = {}
    samples = []
    for index in range(0, width * height, 3):
        offset = index * channels
        color = (pixels[offset] // 8, pixels[offset + 1] // 8, pixels[offset + 2] // 8)
        histogram[color] = histogram.get(color, 0) + 1
        samples.append(color)
    if not samples:
        return 0.0
    background = max(histogram, key=histogram.get)
    marked = sum(1 for color in samples if color != background)
    return marked / len(samples)


def render_screens(spec: dict, out_dir: Path, app_name: str = "برنامج أحمد") -> tuple[list[dict], list[str]]:
    """بيرسم كل شاشة في كل حالة: موبايل دايمًا + ديسكتوب للحالة العادية."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    screens = spec.get("screens") or []
    siblings = [str(s.get("name") or f"شاشة {i}") for i, s in enumerate(screens, 1)]
    images: list[dict] = []
    problems: list[str] = []
    for index, screen in enumerate(screens, 1):
        states = [str(s) for s in (screen.get("states") or ["عادي"])]
        for state_index, state in enumerate(states, 1):
            key = _state_key(state)
            page = out_dir / f"screen-{index}-{state_index}.html"
            page.write_text(screen_html(screen, state, siblings, app_name), encoding="utf-8")
            for label, (width, height) in (("phone", PHONE), ("desktop", DESKTOP)):
                if label == "desktop" and key != "normal":
                    continue
                png = out_dir / f"screen-{index}-{state_index}-{label}.png"
                ok, why = render_page(page, png, width, height)
                if not ok:
                    problems.append(f"الشاشة {index} ({state}): {why}")
                    continue
                ink = ink_ratio(png)
                images.append({"screen": screen.get("name") or f"شاشة {index}",
                               "state": state, "size": label, "file": png.name,
                               "bytes": png.stat().st_size, "ink": round(ink, 3)})
                if key == "normal" and ink < MIN_INK:
                    problems.append(
                        f"الشاشة {index} ({state}) شبه فاضية: التغطية {ink:.0%} والحد الأدنى {MIN_INK:.0%}.")
    return images, problems
