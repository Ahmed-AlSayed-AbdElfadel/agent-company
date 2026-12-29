#!/usr/bin/env python3
"""اختبارات الشركة على نفسها — من غير مفتاح ومن غير إنترنت.

دي اللي بتثبت إن الماكينة شغالة فعلًا:
- المسار السعيد: خطة → أجزاء → فحص → تقييم → مراجعة → تسليم → فولدرات وفهرس.
- الفشل المتعمّد: عامل بيرجع شغل بايظ، والمراجعة لازم ترفضه (مش تعتمده).
- الخطة الغلط: بتترفض ومفيش تسليم وهمي.
- السقف: بيوقف الشغل بدل ما يتعداه.
- بوست المتجر: من غير سعر أو كود = مرفوض.

    python3 tests/test_company.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from company import gate  # noqa: E402
from company import pipeline as pipeline_mod  # noqa: E402
from company import render as render_mod  # noqa: E402
from company.db import DB  # noqa: E402
from company.pipeline import Company  # noqa: E402
from company.state import StateStore  # noqa: E402
from company.workspace import WorkSpace  # noqa: E402


# ------------------------------------------------------------------ موديل مزيّف

GOOD_TABLE = """## خطة الأسبوع

| اليوم | الفكرة | نوع الميديا |
|-------|--------|-------------|
| السبت | عرض المنتج الجديد على القناة | صورة |
| الأحد | مقارنة بين المقاسين | فيديو قصير |
| الاثنين | رأي عميل حقيقي | صورة |
| الثلاثاء | سؤال للجمهور عن اللون | ستوري |

الجدول بيغطي أربع أيام عمل، وكل يوم له فكرة مستقلة ونوع ميديا واضح، والفكرة مكتوبة
بجملة واحدة يعرف ينفّذها أي حد في الفريق من غير تفسير زيادة."""

GOOD_LIST = """## نقاط التنفيذ

- نجهّز صور المنتج الخمسة على خلفية بيضا قبل السبت.
- نكتب كابشن كل يوم من الجدول ونراجعه قبل النشر بساعة.
- نقيس التفاعل بعد ٢٤ ساعة ونكتب الرقم في ملف المتابعة.
- نكرر الفكرة اللي جابت أعلى تفاعل في الأسبوع اللي بعده.

النقاط دي مرتبة بالترتيب الزمني، وكل نقطة فيها فعل واضح ومسؤول واحد."""

LAZY = "حاضر، هعمل كده."


def default_work(prompt: str) -> str:
    """شغل مزيّف كويس، حسب نوع التسليم المطلوب في المهمة."""
    if "نوع التسليم: list" in prompt:
        return GOOD_LIST
    if "نوع التسليم: steps" in prompt:
        return GOOD_LIST
    return GOOD_TABLE


class FakeLLM:
    """موديل مزيّف بيمشي على سيناريو محدد، عشان نختبر الماكينة نفسها."""

    def __init__(self, plan: dict | None = None, work=None, grade=None, review=None,
                 summary: str = "خلصنا جزء كبير، والباقي مكتوب في التسليم."):
        self._plan = plan
        self._work = work or default_work
        self._grade = grade
        self._review = review
        self._summary = summary
        self.calls: list[str] = []

    # النداء الوحيد اللي المشرف بيستخدمه
    def complete(self, agent_key: str, system: str, prompt: str, dry_fn=None,
                 temperature: float = 0.6, max_output_tokens=None, schema=None) -> dict:
        parsed = None
        text = ""
        if "مدير مشاريع" in system:
            self.calls.append("plan")
            parsed = self._plan_for(prompt)
            text = json.dumps(parsed, ensure_ascii=False)
        elif "موظف في شركة وكلاء" in system:
            self.calls.append("work")
            text = self._work(prompt)
        elif "مفتش جودة" in system:
            self.calls.append("grade")
            parsed = self._grade_for(prompt)
            text = json.dumps(parsed, ensure_ascii=False)
        elif "بوابة الجودة النهائية" in system:
            self.calls.append("review")
            parsed = self._review_for(prompt)
            text = json.dumps(parsed, ensure_ascii=False)
        elif "بتكتب لأحمد" in system:
            self.calls.append("summary")
            text = self._summary
        else:
            self.calls.append("other")
            text = "نص"
        return {"text": text, "json": parsed, "in": 10, "out": 10, "mode": "fake",
                "model": "fake"}

    # السيناريوهات
    def _plan_for(self, prompt: str) -> dict:
        if callable(self._plan):
            return self._plan(prompt)
        return self._plan

    def _grade_for(self, prompt: str) -> dict:
        if callable(self._grade):
            return self._grade(prompt)
        criteria = []
        for line in prompt.splitlines():
            if line.strip().startswith("- "):
                criteria.append({"criterion": line.strip()[2:], "met": True,
                                 "evidence": "موجود في المخرج"})
        return {"criteria": criteria, "notes": "كل المعايير متحققة"}

    def _review_for(self, prompt: str) -> dict:
        if callable(self._review):
            return self._review(prompt)
        return {"verdict": "approve", "reasons": [], "score": 8}


def plan_two_parts() -> dict:
    return {
        "goal": "خطة محتوى أسبوع",
        "parts": [
            {"id": "p1", "title": "جدول الأسبوع", "dept": "marketing", "kind": "table",
             "brief": "اعمل جدول أربع أيام فيه اليوم والفكرة ونوع الميديا لكل يوم.",
             "acceptance": ["الجدول فيه ٤ صفوف", "كل صف فيه نوع ميديا"], "min_items": 3,
             "lang": "ar"},
            {"id": "p2", "title": "نقاط التنفيذ", "dept": "marketing", "kind": "list",
             "brief": "اكتب نقاط تنفيذ مرتبة زمنيًا يقدر الفريق يمشي عليها.",
             "acceptance": ["٤ نقاط على الأقل", "كل نقطة فيها فعل"], "min_items": 3,
             "lang": "ar"},
        ],
        "risks": ["مفيش"],
        "out_of_scope": [],
    }


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.store = StateStore(self.root / "state.json", "fake", "fake")
        self.db = DB(self.root / "data" / "company.db")
        self.company = Company(_Cfg(), self.store, self.db, FakeLLM(),
                               self.root / "outputs", self.root / "work")

    def tearDown(self) -> None:
        self.tmp.cleanup()


class _Cfg:
    mode = "fake"
    model = "fake"
    dry_run = False
    max_output_tokens = 1200
    per_day_cap = 0
    per_agent_cap = 0
    candidates = 1

    def model_for(self, key: str) -> str:
        return "fake"


# ------------------------------------------------------------------ الاختبارات

class HappyPath(Base):
    def test_full_run_produces_real_files(self):
        self.company.llm = FakeLLM(plan=plan_two_parts())
        record = self.company.run_sync("اعمل خطة محتوى أسبوع لمتجر ملابس")
        self.assertEqual(record["status"], "done", record)
        self.assertEqual(len(record["parts"]), 2)
        for part in record["parts"]:
            self.assertEqual(part["verdict"], "approved")

        deliverable = self.root / record["deliverable"]
        text = deliverable.read_text(encoding="utf-8")
        self.assertIn("جدول الأسبوع", text)
        self.assertIn("نقاط التنفيذ", text)

        # فولدر لكل جزء + ملفات كل ملف ليه وظيفة
        folders = [p for p in (self.root / "work").iterdir() if p.is_dir()]
        self.assertEqual(len(folders), 1)
        project = folders[0]
        part_dirs = sorted([p for p in project.iterdir() if p.is_dir()])
        self.assertEqual(len(part_dirs), 2)
        for part_dir in part_dirs:
            names = {p.name for p in part_dir.iterdir()}
            self.assertEqual(names, {"part.md", "part.spec.json", "part.meta.json",
                                     "test_part.py"})

        index = json.loads((self.root / "work" / "INDEX.json").read_text(encoding="utf-8"))
        self.assertEqual(len(index["projects"]), 1)
        project_entry = next(iter(index["projects"].values()))
        self.assertEqual(len(project_entry["parts"]), 2)
        self.assertTrue((self.root / "work" / "CHANGELOG.md").exists())

        # اختبار الملف بيتشغّل لوحده وبيعدّي
        for part_dir in part_dirs:
            proc = subprocess.run([sys.executable, str(part_dir / "test_part.py")],
                                  capture_output=True, text=True,
                                  env={**os.environ, "AGENT_COMPANY_ROOT": str(ROOT)})
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_rerun_only_touches_its_own_file(self):
        self.company.llm = FakeLLM(plan=plan_two_parts())
        first = self.company.run_sync("اعمل خطة محتوى أسبوع لمتجر ملابس")
        folders = [p for p in (self.root / "work").iterdir() if p.is_dir()]
        part_one = folders[0] / "p1" / "part.md"
        before = part_one.read_text(encoding="utf-8")
        mtime_before = part_one.stat().st_mtime_ns

        # تشغيل تاني بنفس الطلب ونفس المخرج: مفيش ملف اتغيّر
        self.company.llm = FakeLLM(plan=plan_two_parts())
        second = self.company.run_sync("اعمل خطة محتوى أسبوع لمتجر ملابس")
        self.assertEqual(first["status"], "done")
        self.assertEqual(second["status"], "done")
        self.assertEqual(part_one.read_text(encoding="utf-8"), before)
        self.assertEqual(part_one.stat().st_mtime_ns, mtime_before)


class DeliberateFailure(Base):
    """الجزء المهم: عامل بيرجع شغل بايظ — لازم يترفض، ومحدش يعتبره تسليم."""

    def test_lazy_output_is_rejected_not_approved(self):
        def work(prompt: str) -> str:
            return LAZY if "جدول الأسبوع" in prompt else GOOD_LIST

        self.company.llm = FakeLLM(plan=plan_two_parts(), work=work)
        record = self.company.run_sync("اعمل خطة محتوى أسبوع")
        verdicts = {p["title"]: p["verdict"] for p in record["parts"]}
        self.assertEqual(verdicts["جدول الأسبوع"], "rejected")
        self.assertEqual(verdicts["نقاط التنفيذ"], "approved")
        self.assertEqual(record["status"], "partial")
        text = (self.root / record["deliverable"]).read_text(encoding="utf-8")
        self.assertIn("أجزاء مرفوضة", text)
        self.assertIn("جزئي", text)
        # المحاولة التانية اتعملت فعلًا
        self.assertEqual(record["parts"][0]["attempts"], pipeline_mod.MAX_ATTEMPTS)

    def test_reviewer_rejection_blocks_approval(self):
        def review(prompt: str) -> dict:
            return {"verdict": "reject", "reasons": ["المحتوى عام مش محدد"], "score": 3}

        self.company.llm = FakeLLM(plan=plan_two_parts(), review=review)
        record = self.company.run_sync("اعمل خطة محتوى أسبوع")
        self.assertEqual(record["status"], "partial")
        self.assertTrue(all(p["verdict"] == "rejected" for p in record["parts"]))
        self.assertIn("المحتوى عام مش محدد", record["parts"][0]["reasons"])

    def test_unmet_criterion_blocks_approval(self):
        def grade(prompt: str) -> dict:
            return {"criteria": [{"criterion": "الجدول فيه ٤ صفوف", "met": False,
                                  "evidence": ""}], "notes": "ناقص"}

        self.company.llm = FakeLLM(plan=plan_two_parts(), grade=grade)
        record = self.company.run_sync("اعمل خطة محتوى أسبوع")
        self.assertEqual(record["status"], "partial")


class DesignFirst(Base):
    """التصميم قبل البناء: أول تشغيل بيقف عند التصميم، والتاني بعد الموافقة يبني."""

    def setUp(self) -> None:
        super().setUp()
        from company import render
        self.render = render
        self._real_render = render.render_screens
        render.render_screens = lambda spec, out_dir, app_name="": (
            [{"screen": "شاشة 1", "file": "screen-1.png", "bytes": 9000, "ink": 0.4}], [])

    def tearDown(self) -> None:
        self.render.render_screens = self._real_render
        super().tearDown()

    def test_design_without_images_fails(self):
        self.render.render_screens = lambda spec, out_dir, app_name="": (
            [], ["مفيش كروم على الجهاز"])
        self.company.llm = FakeLLM(plan=plan_two_parts())
        record = self.company.run_sync("اعمل برنامج صغير يحول سطر منتج لبوست")
        self.assertEqual(record["status"], "failed")
        self.assertIn("من غير صور", record["error"])

    def test_build_request_stops_at_design_until_approved(self):
        self.company.llm = FakeLLM(plan=plan_two_parts())
        first = self.company.run_sync("اعمل برنامج صغير يحول سطر منتج لبوست")
        self.assertEqual(first["status"], "design_ready", first)
        self.assertTrue(first["deliverable"].endswith("design/design.md"))
        design_file = self.root / first["deliverable"]
        self.assertTrue(design_file.exists())
        text = design_file.read_text(encoding="utf-8")
        self.assertIn("تصميم قبل البناء", text)
        self.assertTrue(first.get("images"), first)
        self.assertTrue(first["images"][0].endswith("screen-1.png"))
        # مفيش أي جزء اتنفّذ قبل الموافقة
        self.assertEqual(first.get("parts"), [])

        second = self.company.run_sync("اعمل برنامج صغير يحول سطر منتج لبوست", approval=True)
        self.assertIn(second["status"], ("done", "partial"), second)
        self.assertTrue(second.get("parts"))


class QueuedPart(Base):
    """السقف خلص لجزء: يتأجل ويتقال، مش يفشّل الشركة ولا يعدّي كإنه تم."""

    def test_quota_queues_one_part_instead_of_failing_the_run(self):
        from company.pipeline import BudgetHold

        class HalfBlocked(Company):
            def _run_part_inner(self, run_id, index, part, request, title):
                if index == 1:
                    raise BudgetHold("سقف الموظف اليومي خلص")
                return super()._run_part_inner(run_id, index, part, request, title)

        company = HalfBlocked(_Cfg(), self.store, self.db, FakeLLM(plan=plan_two_parts()),
                              self.root / "outputs", self.root / "work")
        record = company.run_sync("اعمل خطة محتوى أسبوع")
        verdicts = {p["title"]: p["verdict"] for p in record["parts"]}
        self.assertEqual(verdicts["نقاط التنفيذ"], "queued")
        self.assertEqual(verdicts["جدول الأسبوع"], "approved")
        self.assertEqual(record["status"], "partial")
        self.assertIn("نقاط التنفيذ", record["queued"])
        text = (self.root / record["deliverable"]).read_text(encoding="utf-8")
        self.assertIn("اتأجلت", text)


class EmptyScreenGate(unittest.TestCase):
    """الشاشة اللي معظمها فاضي بتترفض: بنقيس اللي اترسم فعلًا.

    محتاج كروم حقيقي، فبيشتغل لما ALLOW_RENDER_TESTS=1 (اختبار الماكينة في
    السيلف تست بتاع الأكشنز بيفضل منطق بس، والرسم بيتفحص في بوابة التصميم).
    """

    def setUp(self) -> None:
        if os.environ.get("ALLOW_RENDER_TESTS") != "1":
            self.skipTest("اختبار الرسم بيتشغّل بـALLOW_RENDER_TESTS=1")

    def test_blank_page_is_measured_as_empty(self):
        from company import render
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "p.html"
            page.write_text("<html><body style='background:#eef1f8'></body></html>",
                            encoding="utf-8")
            png = Path(tmp) / "p.png"
            ok, why = render.render_page(page, png, 390, 844)
            if not ok:
                self.skipTest("مفيش كروم هنا: " + why)
            self.assertLess(render.ink_ratio(png), render.MIN_INK)

    def test_full_page_passes_the_ink_threshold(self):
        from company import render
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "p.html"
            page.write_text(render.screen_html(
                {"name": "شاشة", "purpose": "اختبار", "states": ["عادي"],
                 "elements": ["جدول المنتجات", "زر اعتماد ونشر", "منطقة سحب وإفلات"]},
                "عادي", ["شاشة"], "برنامج"), encoding="utf-8")
            png = Path(tmp) / "p.png"
            ok, why = render.render_page(page, png, 390, 844)
            if not ok:
                self.skipTest("مفيش كروم هنا: " + why)
            self.assertGreaterEqual(render.ink_ratio(png), render.MIN_INK)


class BadPlan(Base):
    def test_plan_without_acceptance_fails_loudly(self):
        bad = {"goal": "خطة", "parts": [
            {"id": "p1", "title": "جزء", "dept": "marketing", "kind": "text",
             "brief": "قصير", "acceptance": [], "lang": "ar"}], "risks": []}
        self.company.llm = FakeLLM(plan=bad)
        record = self.company.run_sync("اعمل حاجة")
        self.assertEqual(record["status"], "failed")
        self.assertIn("الخطة", record["error"])


class Budget(Base):
    def test_daily_cap_stops_instead_of_overspending(self):
        cfg = _Cfg()
        cfg.per_day_cap = 1
        self.company = Company(cfg, self.store, self.db, FakeLLM(plan=plan_two_parts()),
                               self.root / "outputs", self.root / "work")
        record = self.company.run_sync("اعمل خطة محتوى أسبوع")
        self.assertEqual(record["status"], "blocked")
        self.assertIn("الحد اليومي", record["error"])


class ShopPost(unittest.TestCase):
    def test_post_without_price_or_code_is_blocked(self):
        part = {"kind": "shop_post", "lang": "ar", "acceptance": ["السعر مكتوب", "الكود موجود"],
                "title": "بوست", "min_items": 0}
        bad = "شنطة جلد طبيعي جميلة جدًا ومناسبة لكل المناسبات، متاحة دلوقتي في المتجر."
        issues = gate.blocking(gate.check_output(part, bad))
        codes = {i.code for i in issues}
        self.assertIn("code", codes)
        self.assertIn("price", codes)

    def test_complete_post_passes(self):
        part = {"kind": "shop_post", "lang": "ar", "title": "بوست", "min_items": 0,
                "acceptance": ["فيه كود منتج", "فيه سعر"]}
        good = ("TS — شنطة كتف جلد طبيعي\n\n"
                "المقاس: ٣٠×٢٠ سم · اللون: أسود\n"
                "السعر: 450 ج.م بدل 600 ج.م\n"
                "الكود: TS-1042\n\n"
                "متاحة للطلب دلوقتي، والتوصيل خلال ٣ أيام لكل المحافظات.")
        issues = gate.blocking(gate.check_output(part, good))
        self.assertEqual(issues, [], [i.message for i in issues])


class Assembly(unittest.TestCase):
    def test_missing_part_in_deliverable_is_caught(self):
        parts = [{"title": "جدول", "verdict": "approved", "chars": 400},
                 {"title": "نقاط", "verdict": "approved", "chars": 400}]
        issues = gate.blocking(gate.check_assembly(parts, "# تسليم\n\n## جدول\nمحتوى كفاية"))
        self.assertTrue(any(i.code == "assembly_missing" for i in issues))

    def test_hidden_rejection_is_caught(self):
        parts = [{"title": "جدول", "verdict": "approved", "chars": 400},
                 {"title": "نقاط", "verdict": "rejected", "chars": 400}]
        text = "# تسليم\n\n## جدول\nمحتوى كافٍ جدًا" + "ا" * 400 + "\n\n## نقاط\nمحتوى"
        issues = gate.blocking(gate.check_assembly(parts, text))
        self.assertTrue(any(i.code == "assembly_hidden" for i in issues))


class TruncatedCode(unittest.TestCase):
    def test_unclosed_code_block_is_named_as_truncation(self):
        part = {"kind": "code", "lang": "python"}
        text = "## كود\n```python\nimport csv\nclass App:\n    pass\n" + "x = 1\n" * 50
        issues = gate.check_code(part, text)
        self.assertTrue(issues)
        self.assertEqual(issues[0].code, "code_truncated")
        self.assertIn("مقطوع", issues[0].message)


class FallbackChain(unittest.TestCase):
    """سقف مزوّد ما يوقفش الشركة: لازم يكمّل على البديل اللي بعده."""

    def _llm(self, adapters):
        from types import SimpleNamespace
        from company.llm import LLM
        cfg = SimpleNamespace(api_key="", dry_run=False, model_ladder=[], model="m",
                              max_output_tokens=500, github_token="", github_model="x",
                              groq_api_key="", groq_model="", step_delay=0)
        cfg.model_for = lambda key: ""
        cfg.max_output_tokens = 500
        llm = LLM(cfg)
        llm.fallbacks = adapters
        llm.groq = SimpleNamespace(available=lambda: False)
        return llm

    def test_first_provider_fails_second_answers(self):
        class Broken:
            name = "broken"

            def complete(self, *a, **k):
                raise RuntimeError("سقف خلص")

        class Works:
            name = "works"

            def complete(self, *a, **k):
                return "تم"

        out = self._llm([Broken(), Works()]).complete("writer", "s", "p")
        self.assertEqual(out["text"], "تم")
        self.assertEqual(out["model"], "works")

    def test_all_providers_down_is_a_clear_error(self):
        from company.llm import RateLimited

        class Broken:
            name = "broken"

            def complete(self, *a, **k):
                raise RuntimeError("سقف خلص")

        with self.assertRaises(RateLimited) as ctx:
            self._llm([Broken()]).complete("writer", "s", "p")
        self.assertIn("كل الموديلات", str(ctx.exception))


class StripTests(unittest.TestCase):
    def test_tests_are_removed_from_the_shipped_file(self):
        code = ("import csv\n\ndef parse(p):\n    return p\n\n"
                "import unittest\n\nclass TestX(unittest.TestCase):\n    pass\n")
        self.assertEqual(gate.strip_tests(code), "import csv\n\ndef parse(p):\n    return p\n")

    def test_code_without_tests_is_untouched(self):
        code = "def f():\n    return 1\n"
        self.assertEqual(gate.strip_tests(code), code)


class CodeLanguage(unittest.TestCase):
    def test_code_part_is_not_judged_by_arabic_ratio(self):
        code = "```python\ndef add(a, b):\n    return a + b\n```\n"
        issues = gate.check_output({"kind": "code", "lang": "ar"}, code)
        self.assertFalse([i for i in issues if i.code == "language"])


class LanguageAlign(unittest.TestCase):
    def test_arabic_request_forces_arabic_parts(self):
        import types
        pipe = pipeline_mod.Company.__new__(pipeline_mod.Company)
        pipe._effective_request = "عايز برنامج صغير يقرأ ملف أسعار ويطلع بوستات تليجرام"
        parts = [{"id": "a", "lang": "en"}, {"id": "b", "lang": "ar"}]
        pipe._align_language(parts)
        self.assertEqual([p["lang"] for p in parts], ["ar", "ar"])


class GuiHeadless(unittest.TestCase):
    """كود الواجهة لازم يتفحص من غير شاشة (ستَب tkinter)."""

    def test_gui_code_with_tests_passes_headless(self):
        code = (
            "```python\nimport tkinter as tk\nfrom tkinter import ttk\n\n"
            "class App(tk.Tk):\n"
            "    def __init__(self):\n"
            "        super().__init__()\n"
            "        self.var = tk.StringVar(value=\"hi\")\n"
            "        ttk.Button(self, text=\"ok\", command=self.run).pack()\n"
            "    def run(self):\n"
            "        self.var.set(\"done\")\n"
            "        return self.var.get()\n\n"
            "def add(a, b):\n    return a + b\n```\n"
            "```python\nimport unittest\n\nclass T(unittest.TestCase):\n"
            "    def test_add(self):\n        self.assertEqual(add(2, 3), 5)\n"
            "    def test_app(self):\n        self.assertTrue(App().run() is not None)\n```\n")
        issues = gate.check_code({"kind": "code", "lang": "python", "run_tests": True}, code)
        self.assertEqual([i.code for i in issues], [])


class GuiAtImport(unittest.TestCase):
    def test_module_level_tk_is_rejected_with_a_clear_reason(self):
        code = "```python\nimport tkinter as tk\nroot = tk.Tk()\nroot.mainloop()\n```\n"
        issues = gate.check_code({"kind": "code", "lang": "python"}, code)
        self.assertTrue(issues)
        self.assertEqual(issues[0].code, "gui_at_import")

    def test_window_under_main_guard_is_fine(self):
        code = ("```python\nimport tkinter as tk\n\n"
                "def build():\n    return tk.Tk()\n\n"
                "if __name__ == \"__main__\":\n    build().mainloop()\n```\n")
        self.assertFalse(gate.gui_opens_on_import(gate.extract_code(code)))


class RenderStates(unittest.TestCase):
    """كل حالة لازم تطلع شاشة مختلفة، والنص يطلع عربي مش مواصفة."""

    SCREEN = {"name": "شاشة رفع الملف (Upload Screen)",
              "purpose": "استقبال الملف (Import)",
              "states": ["عادي", "فاضي", "خطأ", "نجاح"],
              "elements": ["منطقة سحب وإفلات الملف (Drop Zone)",
                           "شريط تقدم (Progress Bar)",
                           "رسالة خطأ عند اختيار صيغة خاطئة",
                           "رسالة نجاح عند اكتمال الرفع"]}

    def test_english_spec_words_do_not_reach_the_screen(self):
        html = render_mod.screen_html(self.SCREEN, "عادي", ["شاشة رفع الملف (Upload Screen)"],
                                      "برنامج")
        self.assertNotIn("Upload Screen", html)
        self.assertNotIn("Drop Zone", html)
        self.assertNotIn("Progress Bar", html)

    def test_each_state_shows_only_its_own_message(self):
        normal = render_mod.screen_html(self.SCREEN, "عادي", [], "برنامج")
        error = render_mod.screen_html(self.SCREEN, "خطأ", [], "برنامج")
        success = render_mod.screen_html(self.SCREEN, "نجاح", [], "برنامج")
        self.assertNotEqual(normal, error)
        self.assertNotIn("alert ok", normal)
        self.assertNotIn("alert err", normal)
        self.assertIn("alert err", error)
        self.assertNotIn("alert ok", error)
        self.assertIn("alert ok", success)


class Workspace(unittest.TestCase):
    def test_same_request_reuses_the_same_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = WorkSpace(Path(tmp) / "work")
            first = ws.project("اعمل خطة محتوى", title="خطة")
            second = ws.project("اعمل خطة محتوى", title="خطة")
            self.assertEqual(first["slug"], second["slug"])
            other = ws.project("طلب تاني خالص", title="تاني")
            self.assertNotEqual(first["slug"], other["slug"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
