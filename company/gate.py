"""بوابات الفحص: كل تسليم بيتفحص بكود الأول، وبعدين الموديل بيقول رأيه.

الفكرة: الكود بيمسك الأخطاء اللي بتتشاف بالعين (فاضي، قالب، مكرر، ناقص،
جدول مش جدول، كود مش بيكومپايل)، والموديل بيمسك المعنى. الاتنين لازم يوافقوا.

كل رسالة هنا بالعربي المصري عشان تتعرض لأحمد زي ما هي.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

# ------------------------------------------------------------------ أدوات عامة

PLACEHOLDERS = (
    "todo", "tbd", "lorem ipsum", "xxx", "placeholder", "اكتب هنا", "ضع النص",
    "هنا المحتوى", "نص تجريبي", "مثال هنا", "insert here", "your text here",
    "...", "…",
)
REFUSALS = (
    "لا أستطيع", "لا يمكنني", "كمساعد", "as an ai", "i cannot", "i can't",
    "أعتذر، لا", "مش قادر أساعد",
)
MIN_TEXT_CHARS = 160


@dataclass
class Issue:
    code: str
    message: str
    severity: str = "block"      # block = لازم يتصلح | warn = ملاحظة

    def as_dict(self) -> dict:
        return {"code": self.code, "message": self.message, "severity": self.severity}


def blocking(issues: list[Issue]) -> list[Issue]:
    return [i for i in issues if i.severity == "block"]


def _arabic_ratio(text: str) -> float:
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    arabic = [c for c in letters if "\u0600" <= c <= "\u06ff"]
    return len(arabic) / len(letters)


def _lines(text: str) -> list[str]:
    return [line.strip() for line in (text or "").splitlines() if line.strip()]


def _words(text: str) -> list[str]:
    return re.findall(r"[\w\u0600-\u06ff]{4,}", (text or "").lower())


def _bullets(text: str) -> list[str]:
    return [line for line in _lines(text) if re.match(r"^([-*•]|\d+[.)-])\s+", line)]


def _tables(text: str) -> list[list[str]]:
    """كل جدول Markdown: صفوف خلايا."""
    rows: list[list[str]] = []
    block: list[str] = []
    for line in _lines(text):
        if line.startswith("|") and line.endswith("|"):
            block.append(line)
        elif block:
            rows.append(block)
            block = []
    if block:
        rows.append(block)
    return rows


# ------------------------------------------------------------------ فحوص عامة

def check_generic(part: dict, text: str) -> list[Issue]:
    issues: list[Issue] = []
    body = (text or "").strip()
    if not body:
        return [Issue("empty", "المخرج فاضي خالص.")]
    floor = 80 if (part.get("kind") or "").lower() == "shop_post" else MIN_TEXT_CHARS
    if len(body) < floor:
        issues.append(Issue("short", f"المخرج قصير جدًا ({len(body)} حرف) — مش تسليم كامل."))
    low = body.lower()
    for token in PLACEHOLDERS:
        if token in low and len(token) > 3:
            issues.append(Issue("placeholder", f"فيه مكان فاضي/قالب: «{token}»."))
            break
    for token in REFUSALS:
        if token in low:
            issues.append(Issue("refusal", "المخرج بيرفض المهمة بدل ما يعملها."))
            break
    brief = (part.get("brief") or "").strip()
    if brief and body.strip() == brief:
        issues.append(Issue("echo", "المخرج بيرجع نص الطلب نفسه بدل شغل."))
    lang = (part.get("lang") or "ar").lower()
    # الكود مش نص: لغته إنجليزي بطبيعته، فمش بنقيس عليه نسبة العربي
    is_code = (part.get("kind") or "") == "code"
    if lang == "ar" and not is_code and _arabic_ratio(body) < 0.25:
        issues.append(Issue("language", "الجزء مطلوب بالعربي والمخرج مش عربي."))
    if lang == "en" and _arabic_ratio(body) > 0.35:
        issues.append(Issue("language", "الجزء مطلوب بالإنجليزي والمخرج عربي."))
    for name in find_secrets(body):
        issues.append(Issue("secret", f"فيه سر ظاهر في المخرج ({name}) — ممنوع يتحفظ في الريبو."))
    # نفس السطر متكرر كتير = حشو
    lines = _lines(body)
    if len(lines) >= 8:
        unique = len(set(lines))
        if unique / len(lines) < 0.55:
            issues.append(Issue("repeat", "المخرج فيه تكرار كتير لنفس السطور."))
    return issues


def check_min_items(part: dict, text: str, counter, label: str) -> list[Issue]:
    want = int(part.get("min_items") or 0)
    if not want:
        return []
    got = len(counter(text))
    if got < want:
        return [Issue("min_items", f"مطلوب {want} {label} على الأقل، الموجود {got}.")]
    return []


# ------------------------------------------------------------------ فحوص حسب النوع

def check_table(part: dict, text: str) -> list[Issue]:
    issues: list[Issue] = []
    tables = _tables(text)
    if not tables:
        return [Issue("table_missing", "مطلوب جدول Markdown ومفيش جدول.")]
    want = int(part.get("min_items") or 0)
    if want:
        rows = max(len(block) - 2 for block in tables)
        if rows < want:
            issues.append(Issue("min_items", f"مطلوب {want} صف بيانات على الأقل، الموجود {rows}."))
    for block in tables:
        if len(block) < 3:
            issues.append(Issue("table_rows", "الجدول فيه أقل من صفين بيانات."))
            break
        header_cells = block[0].count("|") - 1
        for row in block[1:]:
            if row.count("|") - 1 != header_cells:
                issues.append(Issue("table_shape", "صفوف الجدول مش بنفس عدد الأعمدة."))
                break
    return issues


def check_list(part: dict, text: str) -> list[Issue]:
    return check_min_items(part, text, _bullets, "عنصر في قايمة")


def check_steps(part: dict, text: str) -> list[Issue]:
    numbered = [line for line in _lines(text) if re.match(r"^\d+[.)-]\s+", line)]
    want = int(part.get("min_items") or 3)
    if len(numbered) < want:
        return [Issue("steps", f"مطلوب {want} خطوات مرقّمة على الأقل، الموجود {len(numbered)}.")]
    return []


CODE_BLOCK = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.S)


def extract_code(text: str) -> str:
    blocks = CODE_BLOCK.findall(text or "")
    return "\n\n".join(block for block in blocks if block.strip())


TK_STUB = '''"""ستَب لtkinter: بيسمح ببناء الواجهة في بيئة من غير شاشة."""


class _W:
    def __init__(self, *a, **k):
        pass

    def __call__(self, *a, **k):
        return self

    def __getattr__(self, name):
        return _W()

    def __getitem__(self, key):
        return _W()

    def __setitem__(self, key, value):
        pass

    def __iter__(self):
        return iter(())

    def __str__(self):
        return ""


def __getattr__(name):
    if name.isupper():
        return name
    return _W
'''


def _install_tk_stub(tmp: Path) -> None:
    """مفيش شاشة في الفحص: بندي tkinter وهمي عشان كود الواجهة يتبني ويتفحص منطقه."""
    package = tmp / "tkinter"
    package.mkdir(parents=True, exist_ok=True)
    (package / "__init__.py").write_text(TK_STUB, encoding="utf-8")
    for name in ("ttk", "filedialog", "messagebox", "simpledialog"):
        (package / f"{name}.py").write_text("from tkinter import _W  # noqa\n",
                                            encoding="utf-8")


GUI_AT_IMPORT = re.compile(
    r"\bTk\(\)|\bQApplication\(|\.mainloop\(\)|\.exec_\(\)|\bmainloop\(\)")


def gui_opens_on_import(code: str) -> bool:
    """الواجهة بتتفتح وقت الاستيراد؟ (سطر على المستوى الأول بينشئ نافذة أو بيشغّل الحلقة)."""
    for line in code.splitlines():
        if not line.strip() or line[:1] in (" ", "\t", "#"):
            continue
        if line.strip().startswith(("if ", "def ", "class ", "import ", "from ")):
            continue
        if GUI_AT_IMPORT.search(line):
            return True
    return False


TEST_MARK = re.compile(r"^(class Test|def test_|import unittest|from unittest|if __name__ == ['\"]__main__['\"]:\s*$)")


def strip_tests(code: str) -> str:
    """بنشيل بلوك الاختبارات من آخر الملف عشان ما يشتغلش مع البرنامج نفسه."""
    lines = (code or "").splitlines()
    for index, line in enumerate(lines):
        if TEST_MARK.match(line.strip()) and index > 0:
            head = "\n".join(lines[:index]).rstrip()
            # لو اللي فاضل كود حقيقي، نرجعه من غير الاختبارات
            if head.strip():
                return head + "\n"
            break
    return code


def check_code(part: dict, text: str) -> list[Issue]:
    issues: list[Issue] = []
    code = extract_code(text)
    if not code.strip():
        if text.count("```") % 2 == 1:
            return [Issue("code_truncated",
                          "الكود مقطوع: بلوك ``` اتفتح وماتقفلش. لازم تقفل البلوك "
                          "وتكتب الكود كامل أو أقصر.")]
        return [Issue("code_missing", "مطلوب كود بايثون في بلوك ``` ومفيش كود.")]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "part.py"
        path.write_text(code, encoding="utf-8")
        # الملف الرئيسي بيتحط كمان باسم main.py عشان أي جزء بيستورده يلاقيه
        label = (str(part.get("id") or "") + " " + str(part.get("title") or "")).lower()
        if "main" in label or "رئيسي" in label or "cli" in label:
            (Path(tmp) / "main.py").write_text(code, encoding="utf-8")
        # ملفات الأجزاء التانية من نفس المشروع لازم تبقى موجودة عشان الاستيراد يشتغل
        for sibling in (part.get("__siblings__") or []):
            try:
                source = Path(sibling)
                if source.is_file() and source.suffix == ".py":
                    target = Path(tmp) / source.name
                    if not target.exists():
                        target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
            except OSError:
                continue
        proc = subprocess.run([sys.executable, "-m", "py_compile", str(path)],
                              capture_output=True, text=True, timeout=60)
        if proc.returncode != 0:
            tail = (proc.stderr or "").strip().splitlines()[-3:]
            issues.append(Issue("code_syntax", "الكود مش بيكومپايل: " + " / ".join(tail)))
            return issues
        if gui_opens_on_import(code):
            issues.append(Issue(
                "gui_at_import",
                "الواجهة بتتفتح وقت الاستيراد: نافذة Tk/QApplication أو mainloop على مستوى "
                "الملف. حطها جوه دالة أو تحت if __name__ == \"__main__\" عشان الكود يبقى "
                "قابل للاختبار (بيئة الفحص من غير شاشة)."))
            return issues
        # لو الجزء طالب تشغيل اختبار، بنشغّله فعليًا
        if part.get("run_tests"):
            tests = extract_tests(text)
            if not tests.strip():
                issues.append(Issue("tests_missing", "الجزء طالب اختبارات ومفيش اختبارات في المخرج."))
                return issues
            test_path = Path(tmp) / "test_part.py"
            test_path.write_text(
                "import sys\nsys.path.insert(0, r'%s')\nfrom part import *  # noqa\n%s\n" % (tmp, tests),
                encoding="utf-8")
            if "tkinter" in code:
                _install_tk_stub(Path(tmp))
            env = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
            env["MPLBACKEND"] = "Agg"
            run = subprocess.run([sys.executable, "-m", "pytest", "-q", str(test_path)],
                                 capture_output=True, text=True, timeout=120, cwd=tmp,
                                 env=env)
            if run.returncode == 5 or "No module named pytest" in (run.stderr or ""):
                run = subprocess.run([sys.executable, str(test_path)],
                                     capture_output=True, text=True, timeout=120, cwd=tmp,
                                     env=env)
            if run.returncode != 0:
                tail = ((run.stdout or "") + (run.stderr or "")).strip().splitlines()[-4:]
                issues.append(Issue("tests_failed", "اختبارات الكود فشلت: " + " / ".join(tail)))
    return issues


TESTS_BLOCK = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.S)


def extract_tests(text: str) -> str:
    """بلوكات الكود اللي فيها assert أو unittest = اختبارات."""
    for block in TESTS_BLOCK.findall(text or ""):
        if "assert " in block or "unittest" in block or "def test_" in block:
            return block
    return ""


SHOP_BRAND = re.compile(r"\b[A-Z]{2,3}\b")
SHOP_CODE = re.compile(r"\b[A-Z]{2,4}-?\d{2,6}\b")
SHOP_PRICE = re.compile(r"(\d[\d.,]*)\s*(ج\.?\s?م|جنيه|EGP|LE)\b", re.I)


def check_shop_post(part: dict, text: str) -> list[Issue]:
    """بوست جاهز للنشر: براند بحروف لاتينية، كود، سعر، ونص عربي."""
    issues: list[Issue] = []
    body = text or ""
    if not SHOP_BRAND.search(body):
        issues.append(Issue("brand", "مفيش اختصار براند بحروف لاتينية (زي TS أو MB)."))
    if not SHOP_CODE.search(body):
        issues.append(Issue("code", "مفيش كود منتج (زي TS-1042)."))
    if not SHOP_PRICE.search(body):
        issues.append(Issue("price", "مفيش سعر مكتوب بالجنيه."))
    if _arabic_ratio(body) < 0.3:
        issues.append(Issue("language", "البوست لازم يكون بالعربي."))
    if len(_lines(body)) > 14:
        issues.append(Issue("too_long", "البوست طويل عن اللازم — خليه يتركب في شاشة واحدة."))
    return issues


# ------------------------------------------------------------------ أسرار ومفاتيح

SECRETS = (
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}")),
    ("github_pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}")),
    ("google_key", re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}")),
    ("openai_key", re.compile(r"\bsk-[A-Za-z0-9]{20,}")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}")),
    ("private_key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("bearer", re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{25,}")),
    ("api_key", re.compile(r"(?i)\b(api[_-]?key|secret|token|password)\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{16,}")),
    ("eg_phone", re.compile(r"(?:\+?20)?01[0125][0-9]{8}\b")),
)


def find_secrets(text: str) -> list[str]:
    """أسماء أي أسرار ظاهرة في النص — عشان محدش يرفع مفتاح على الريبو."""
    found = []
    for name, pattern in SECRETS:
        if pattern.search(text or ""):
            found.append(name)
    return found


def redact(text: str) -> str:
    out = text or ""
    for name, pattern in SECRETS:
        out = pattern.sub("«محذوف: " + name + "»", out)
    return out


CHECKERS = {
    "table": check_table,
    "list": check_list,
    "steps": check_steps,
    "code": check_code,
    "shop_post": check_shop_post,
}


def check_output(part: dict, text: str) -> list[Issue]:
    """كل فحوص الجزء: عام + حسب النوع + تغطية معايير القبول."""
    issues = check_generic(part, text)
    kind = (part.get("kind") or "text").lower()
    checker = CHECKERS.get(kind)
    if checker:
        issues.extend(checker(part, text))
    issues.extend(check_criteria_keywords(part, text))
    return issues


def check_criteria_keywords(part: dict, text: str) -> list[Issue]:
    """لو ولا كلمة مهمة من معيار قبول ظاهرة في المخرج، يبقى المعيار مش متغطي."""
    body = (text or "").lower()
    missing = []
    for criterion in part.get("acceptance") or []:
        keys = [w for w in _words(criterion) if w not in _STOP]
        if keys and not any(k in body for k in keys):
            missing.append(criterion[:60])
    if missing:
        return [Issue("criteria_keywords",
                      "معايير ملهاش أثر في المخرج: " + " | ".join(missing[:3]), "warn")]
    return []


_STOP = {
    "يكون", "تكون", "لازم", "فيه", "فيها", "على", "الأقل", "عشان", "كمان", "بس",
    "the", "and", "with", "that", "this", "must", "should", "have", "from",
    "مش", "كل", "أي", "اي", "بعد", "قبل", "زي", "أو", "او", "ثم",
}


# ------------------------------------------------------------------ فحص الخطة

def check_plan(plan: dict, request: str, max_parts: int = 8) -> list[Issue]:
    issues: list[Issue] = []
    parts = plan.get("parts") if isinstance(plan, dict) else None
    if not isinstance(parts, list) or not parts:
        return [Issue("plan_empty", "الخطة مفيش فيها ولا جزء.")]
    if len(parts) > max_parts:
        issues.append(Issue("plan_big", f"الخطة فيها {len(parts)} جزء، والحد {max_parts}."))
    seen = set()
    for index, part in enumerate(parts, 1):
        if not isinstance(part, dict):
            issues.append(Issue("plan_shape", f"الجزء {index} مش كائن JSON."))
            continue
        pid = str(part.get("id") or "").strip()
        if not pid or pid in seen:
            issues.append(Issue("plan_id", f"الجزء {index} معرّفه فاضي أو مكرر."))
        seen.add(pid)
        title = str(part.get("title") or "").strip()
        if len(title) < 4:
            issues.append(Issue("plan_title", f"الجزء {index} مفيش له عنوان واضح."))
        brief = str(part.get("brief") or "").strip()
        if len(brief) < 40:
            issues.append(Issue("plan_brief", f"الجزء «{title or index}» شرحه قصير — مش هيتبني عليه شغل."))
        acceptance = part.get("acceptance") or []
        if not isinstance(acceptance, list) or len(acceptance) < 2:
            issues.append(Issue("plan_acceptance",
                                f"الجزء «{title or index}» محتاج معيارين قبول على الأقل عشان يتحاسب."))
        kind = str(part.get("kind") or "text").lower()
        if kind not in ("text", "list", "table", "steps", "code", "shop_post"):
            issues.append(Issue("plan_kind", f"نوع الجزء «{kind}» مش معروف."))
    if len(parts) == 1 and len(request) > 400:
        issues.append(Issue("plan_split", "الطلب كبير والخطة فيه جزء واحد — لازم يتقسّم.", "warn"))
    return issues


def check_assembly(parts: list[dict], deliverable: str) -> list[Issue]:
    """التسليم لازم يحتوي كل جزء موافق عليه، ويعترف باللي اترفض."""
    issues: list[Issue] = []
    if not (deliverable or "").strip():
        return [Issue("assembly_empty", "ملف التسليم فاضي.")]
    for part in parts:
        title = part.get("title") or part.get("id")
        if title and title not in deliverable:
            issues.append(Issue("assembly_missing", f"الجزء «{title}» مش موجود في التسليم."))
        if part.get("verdict") == "approved" and (part.get("chars") or 0) < MIN_TEXT_CHARS:
            issues.append(Issue("assembly_thin", f"الجزء «{title}» موافق عليه بس محتواه ضعيف."))
    rejected = [p for p in parts if p.get("verdict") != "approved"]
    if rejected and "ناقص" not in deliverable and "مرفوض" not in deliverable:
        issues.append(Issue("assembly_hidden", "فيه أجزاء مرفوضة والتسليم مش بيقول كده."))
    return issues
