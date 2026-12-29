"""المشرف: بياخد طلب، بيقسّمه، بينفّذ الأجزاء بالتوازي، وبيفحص كل جزء قبل ما يقبله.

القاعدة الأساسية: مفيش تسليم بيطلع «ناجح» وهو ناقص.
كل جزء بيمر على ٤ بوابات: الشغل → فحص آلي → تقييم معايير → مراجعة نهائية.
لو جزء اترفض بعد المحاولات، التشغيل بيخلص بحالة «جزئي» والتسليم بيقول الناقص صريح.
"""
from __future__ import annotations

import json
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from . import agents, design as design_mod, gate, render as render_mod, wabi as wabi_mod
from .llm import RateLimited
from .seats import DEPARTMENTS, SEAT_BY_ID, SEATS
from .workspace import WorkSpace

MAX_ATTEMPTS = 3
MAX_PARTS = 20


class BudgetHold(Exception):
    """السقف اليومي مش هيسمح بالخطوة الجاية: الشغل يستنى مش يتعدى."""


class RunFailed(Exception):
    """التشغيل فشل فشل حقيقي — لازم يبان أحمر."""


def now_iso() -> str:
    return datetime.now().astimezone().replace(microsecond=0).isoformat()


class Budget:
    def __init__(self, cfg, db) -> None:
        self.cfg = cfg
        self.db = db
        self.lock = threading.Lock()

    def check(self, seat_id: str = "", estimate: int = 0) -> tuple[bool, str]:
        day_cap = int(getattr(self.cfg, "per_day_cap", 0) or 0)
        agent_cap = int(getattr(self.cfg, "per_agent_cap", 0) or 0)
        with self.lock:
            spent = self.db.tokens_today()
            mine = self.db.tokens_today(seat_id) if (seat_id and agent_cap) else 0
        if day_cap and spent + estimate > day_cap:
            return False, f"الحد اليومي للتوكن ({day_cap}) خلص — اتصرّف {spent}. الشركة تكمل بكرة."
        if agent_cap and mine + estimate > agent_cap:
            return False, f"سقف الموظف اليومي ({agent_cap}) خلص للكرسي {seat_id}."
        return True, ""


class Company:
    def __init__(self, cfg, store, db, llm, outputs_dir: Path,
                 work_dir: Path | None = None) -> None:
        self.cfg = cfg
        self.store = store
        self.db = db
        self.llm = llm
        self.outputs_dir = Path(outputs_dir)
        self.outputs_dir.mkdir(parents=True, exist_ok=True)
        self.work_dir = Path(work_dir) if work_dir else (self.outputs_dir.parent / "work")
        self.workspace = WorkSpace(self.work_dir)
        self.budget = Budget(cfg, db)
        self._lock = threading.Lock()
        self._touched: set[str] = set()

    # ------------------------------------------------------------------ عام
    def busy(self) -> bool:
        return self._lock.locked()

    def start(self, request: str, candidates: int | None = None) -> str:
        """تشغيل في الخلفية — للسيرفر المحلي على اللاب (عدد المرشحين بقى مش مستخدم)."""
        if not (request or "").strip():
            raise ValueError("اكتب طلب الأول.")
        if not self._lock.acquire(blocking=False):
            raise RuntimeError("الشركة شغالة على طلب دلوقتي.")
        run_id = self._new_run_id()
        threading.Thread(target=self._threaded, args=(run_id, request), daemon=True).start()
        return run_id

    def _threaded(self, run_id: str, request: str) -> None:
        try:
            self.run_sync(request, run_id=run_id)
        except Exception as exc:  # noqa: BLE001 - الحالة اتسجلت جوه
            print(f"[تشغيل] فشل: {exc}")
        finally:
            self._lock.release()

    def _new_run_id(self) -> str:
        return "run-" + datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:4]

    # ------------------------------------------------------------------ التشغيل الكامل
    def run_sync(self, request: str, run_id: str | None = None,
                 recent: list[str] | None = None, approval: bool = False,
                 issue: int | None = None, wabi_replies: dict | None = None) -> dict:
        request = (request or "").strip()
        if not request:
            raise ValueError("الطلب فاضي.")
        run_id = run_id or self._new_run_id()
        self._issue = issue
        self._wabi_replies = wabi_replies or {}
        self._touched = set()
        self.db.start_run(run_id, request, self.cfg.mode, self.cfg.model)
        self.store.set_totals(running=True)
        self.store.set_last_run({"id": run_id, "request": request, "status": "running",
                                 "at": now_iso(), "deliverable": ""})
        record: dict = {"id": run_id, "request": request, "started_at": now_iso(),
                        "mode": self.cfg.mode, "model": self.cfg.model,
                        "parts": [], "missing": [], "deliverable": "", "status": "running"}
        try:
            project = self.workspace.project(request, title=request.strip()[:60])
            self._project = project
            gate_result = self._design_gate(run_id, request, project["slug"], approval)
            if gate_result is not None:
                record.update(gate_result)
                self._record_end(run_id, record, failed=False)
                self.db.finish_run(run_id, record["status"], 0, record.get("error"))
                return record
            record.update(self._execute(run_id, request, recent, project))
        except BudgetHold as exc:
            record.update({"status": "blocked", "error": str(exc)})
            self._record_end(run_id, record, failed=False)
            self.db.finish_run(run_id, "blocked", 0, str(exc))
            print(f"[سقف] {exc}")
            return record
        except Exception as exc:  # noqa: BLE001 - أي عطل لازم يبان
            record.update({"status": "failed", "error": f"{type(exc).__name__}: {exc}"})
            self._record_end(run_id, record, failed=True)
            self.db.finish_run(run_id, "failed", 0, record["error"])
            print(f"[فشل] {record['error']}")
            return record
        self._record_end(run_id, record, failed=(record["status"] == "failed"))
        tokens = sum(int(s.get("tokens") or 0) for s in self.db.run_steps(run_id))
        record["tokens"] = tokens
        self.db.finish_run(run_id, record["status"], tokens, record.get("error"))
        return record

    # ------------------------------------------------------------------ الخطوات
    def _design_gate(self, run_id: str, request: str, slug: str,
                     approval: bool) -> dict | None:
        """لو الطلب بناء: التصميم الأول. بيرجع نتيجة جاهزة لو الشركة وقفت عند البوابة."""
        if not design_mod.needs_design(request):
            return None
        state = self.workspace.design_state(slug)
        if approval:
            if state.get("status") != "approved":
                self.workspace.set_design(slug, {"status": "approved",
                                                 "file": state.get("file", "")})
            # التصميم معتمد: المطلوب بقى كود حقيقي بينفّذ التصميم، مش تصميم تاني
            design_text = ""
            try:
                design_text = (self.workspace.root / slug / "design" / "design.md"
                               ).read_text(encoding="utf-8")
            except OSError:
                design_text = ""
            self._build_brief = (
                "التصميم معتمد من صاحب الشغل. المطلوب دلوقتي: كود حقيقي شغال بينفّذ "
                "التصميم ده (ملفات كود + اختبار لكل جزء)، مش تصميم ولا وصف.\n\n"
                "التصميم المعتمد:\n" + design_text[:3000])
            return None
        if state.get("status") == "approved":
            return None
        if state.get("status") == "waiting":
            stored = state.get("file") or ""
            if stored and not str(stored).startswith(("work/", "outputs/")):
                stored = f"work/{stored}"
            if state.get("images") and state.get("render") == render_mod.VERSION:
                return {"status": "design_ready", "deliverable": stored,
                        "images": state["images"],
                        "goal": "بانتظار موافقة أحمد على التصميم",
                        "missing": ["موافقة أحمد على التصميم قبل البناء"]}
            # تصميم قديم من غير صور: بنرسمه من المواصفة المحفوظة من غير أي نداء موديل
            spec_path = self.workspace.root / slug / "design" / "design.spec.json"
            try:
                spec = json.loads(spec_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                spec = {}
            images, problems = render_mod.render_screens(
                spec, self.workspace.root / slug / "design" / "screens",
                app_name=(request.strip().splitlines()[0][:40] or "البرنامج"))
            if not images or problems:
                return {"status": "failed",
                        "error": "التصميم من غير صور: " + " | ".join(problems[:3]),
                        "missing": problems or ["صور التصميم"]}
            paths = [f"work/{slug}/design/screens/{img['file']}" for img in images]
            self.workspace.set_design(slug, {"status": "waiting", "file": state.get("file", ""),
                                             "screens": len(images), "images": paths,
                                             "render": render_mod.VERSION})
            return {"status": "design_ready", "deliverable": stored,
                    "images": paths, "goal": "بانتظار موافقة أحمد على التصميم",
                    "missing": ["موافقة أحمد على التصميم قبل البناء"]}
        made = self._step(run_id, "ux", "بيصمم الشاشات والحالات",
                          lambda: design_mod.design(self.llm, request))
        data = made["data"]
        problems = design_mod.check(data)
        if problems:
            return {"status": "failed",
                    "error": "التصميم ناقص: " + " | ".join(problems[:4]),
                    "missing": problems}
        markdown = design_mod.render_markdown(data, request)
        path = self.workspace.write_design(slug, markdown, data)
        # التصميم لازم يبقى صور حقيقية يشوفها أحمد، مش نص بس
        images, problems = render_mod.render_screens(
            data, self.workspace.root / slug / "design" / "screens",
            app_name=(request.strip().splitlines()[0][:40] or "البرنامج"))
        if not images or problems:
            reason = ("التصميم من غير صور: " + " | ".join(problems[:3])) if problems \
                else "التصميم من غير صور: مفيش ولا صورة اتولدت."
            return {"status": "failed", "error": reason,
                    "missing": problems or ["صور التصميم"]}
        paths = [f"work/{slug}/design/screens/{img['file']}" for img in images]
        self.workspace.set_design(slug, {"status": "waiting", "file": path,
                                         "screens": len(images), "images": paths,
                                         "render": render_mod.VERSION})
        return {"status": "design_ready", "deliverable": path, "images": paths,
                "goal": "التصميم جاهز — مستني موافقة أحمد",
                "missing": ["موافقة أحمد على التصميم قبل البناء"]}

    def _execute(self, run_id: str, request: str, recent: list[str] | None,
                 project: dict | None = None) -> dict:
        # ١) الخطة
        plan_request = request
        brief = getattr(self, "_build_brief", "")
        if brief:
            plan_request = brief + "\n\nالطلب الأصلي:\n" + request
        self._effective_request = plan_request
        planned = self._step(run_id, "orchestrator", "بيقسّم الطلب لخطة",
                             lambda: agents.plan(self.llm, plan_request, MAX_PARTS, recent))
        plan = planned["data"]
        issues = gate.check_plan(plan, request, MAX_PARTS)
        if gate.blocking(issues):
            planned = self._step(run_id, "orchestrator", "يصلّح الخطة",
                                 lambda: agents.plan_repair(
                                     self.llm, request, plan,
                                     [i.message for i in gate.blocking(issues)]))
            plan = planned["data"]
            issues = gate.check_plan(plan, request, MAX_PARTS)
            if gate.blocking(issues):
                raise RunFailed("الخطة مش صالحة بعد محاولة إصلاح: "
                                + " | ".join(i.message for i in gate.blocking(issues)))
        parts = [dict(p) for p in plan["parts"]][:MAX_PARTS]
        self._align_language(parts)
        goal = str(plan.get("goal") or request[:120])
        out_of_scope = [str(x) for x in (plan.get("out_of_scope") or [])]
        self.store.set_seat("orchestrator",
                            last_summary=f"خطة {len(parts)} أجزاء: {goal}"[:160])

        # ٢) التنفيذ بالتوازي — على موجتين: الملف الرئيسي بعد الباقي عشان يلاقي ملفاتهم
        def is_entry(part: dict) -> bool:
            name = (str(part.get("id") or "") + " " + str(part.get("title") or "")).lower()
            return "main" in name or "رئيسي" in name or "cli" in name

        entry = [(i, p) for i, p in enumerate(parts) if is_entry(p)]
        core = [(i, p) for i, p in enumerate(parts) if not is_entry(p)]
        slots: list[dict | None] = [None] * len(parts)

        def run_wave(wave: list[tuple[int, dict]]) -> None:
            if not wave:
                return
            with ThreadPoolExecutor(max_workers=max(1, min(MAX_PARTS, len(wave)))) as pool:
                futures = {index: pool.submit(self._run_part, run_id, index, part, request)
                           for index, part in wave}
                for index, future in futures.items():
                    slots[index] = future.result()

        run_wave(core)
        run_wave(entry)
        results: list[dict] = [r if r is not None else
                               {"id": "part", "verdict": "rejected", "chars": 0,
                                "reasons": ["الجزء ماتنفذش"]} for r in slots]

        # ٣) كل جزء بيتكتب في فولدره — ملف واحد للجزء، والباقي زي ما هو
        project = project or self.workspace.project(request, title=goal)
        events: list[dict] = []
        for part, result in zip(parts, results):
            meta = {"seat": result.get("seat"), "verdict": result.get("verdict"),
                    "attempts": result.get("attempts"), "score": result.get("score"),
                    "reasons": result.get("reasons"), "kind": part.get("kind"),
                    "updated_at": now_iso()}
            info = self.workspace.write_part(project["slug"], part, result.get("text") or "", meta)
            result["folder"] = info["folder"]
            events.append({
                "project": project["slug"], "part": result.get("id"),
                "file": "، ".join(info["changed"]) or "من غير تغيير",
                "what": ("اتكتب" if result.get("verdict") == "approved" else "اتكتب واترفض")
                        + f" (محاولات {result.get('attempts')})",
                "why": (result.get("reasons") or ["عدّى كل البوابات"])[0],
            })
        self.workspace.save(events)

        # ٤) التجميع
        deliverable, text = self._compose(run_id, request, goal, results, out_of_scope,
                                          project["slug"])
        queued = [r["title"] for r in results if r["verdict"] == "queued"]
        handoffs = [r for r in results if r["verdict"] == "handoff"]
        missing = [r["title"] for r in results if r["verdict"] != "approved"] + out_of_scope
        assembly_issues = gate.check_assembly(results, text)
        blocking = gate.blocking(assembly_issues)
        if handoffs and not [r for r in results if r["verdict"] == "approved"] \
                and not [r for r in results if r["verdict"] not in ("approved", "handoff")]:
            status = "waiting_wabi"
        elif blocking:
            status = "failed"
        elif missing:
            status = "partial"
        else:
            status = "done"
        summary = ""
        try:
            summary = self._step(run_id, "writer", "بيكتب ملخص بسيط",
                                 lambda: agents.summarize(self.llm, request, results, missing)
                                 )["data"]["text"]
        except Exception as exc:  # noqa: BLE001 - الملخص مش يوقف التسليم
            summary = f"(الملخص ماكتبش: {exc})"
        if summary:
            deliverable.write_text(
                text + "\n\n## ملخص بسيط\n" + summary.strip() + "\n", encoding="utf-8")
        report = {"id": run_id, "request": request, "goal": goal, "status": status,
                  "parts": results, "missing": missing, "queued": queued,
                  "assembly_issues": [i.as_dict() for i in assembly_issues],
                  "out_of_scope": out_of_scope,
                  "deliverable": f"outputs/{deliverable.name}",
                  "finished_at": now_iso()}
        (self.outputs_dir / f"{run_id}.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if blocking:
            raise RunFailed("التسليم النهائي فشل الفحص: "
                            + " | ".join(i.message for i in blocking))
        return {"status": status, "goal": goal, "parts": results, "missing": missing,
                "queued": queued,
                "handoffs": [{"title": h["title"], "message": h.get("handoff", "")}
                             for h in handoffs],
                "deliverable": f"outputs/{deliverable.name}", "plan": parts,
                "assembly_issues": [i.as_dict() for i in assembly_issues],
                "out_of_scope": out_of_scope}

    def _run_part(self, run_id: str, index: int, part: dict, request: str) -> dict:
        title = str(part.get("title") or f"جزء {index + 1}")
        try:
            reply = (self._wabi_replies or {}).get(str(part.get("id")))
            if reply:
                return self._review_external(run_id, index, part, request, title, reply)
            if str(part.get("owner") or "company") == "wabi":
                return self._wabi_handoff(index, part, request, title)
            try:
                return self._run_part_inner(run_id, index, part, request, title)
            except BudgetHold:
                raise
            except RateLimited:
                return {"id": part.get("id") or f"p{index + 1}", "title": title,
                        "kind": part.get("kind"), "dept": part.get("dept"),
                        "verdict": "queued", "chars": 0, "attempts": 0,
                        "reasons": ["سقف الموديلات المجانية — الجزء بيتأجل لدورة جاية."]}
            except Exception as exc:  # noqa: BLE001 - عطل جزء مش يوقّع الدورة
                return {"id": part.get("id") or f"p{index + 1}", "title": title,
                        "kind": part.get("kind"), "dept": part.get("dept"),
                        "verdict": "rejected", "chars": 0, "attempts": 0,
                        "reasons": [f"{type(exc).__name__}: {exc}"[:300]]}
        except BudgetHold as exc:
            # السقف خلص: الجزء بيتأجل لدورة جاية، مش بيفشّل الشركة كلها
            return {"id": part.get("id") or f"p{index + 1}", "title": title,
                    "kind": part.get("kind"), "dept": part.get("dept"),
                    "seat": self._seat_for(part)["id"], "verdict": "queued",
                    "reasons": [str(exc)], "score": 0, "attempts": 0, "text": "",
                    "chars": 0, "attempts_log": []}

    def _wabi_handoff(self, index: int, part: dict, request: str, title: str) -> dict:
        """الجزء بيتجهّز كرسالة لوابي، ومحدش بيحاول يعمله هنا."""
        slug = self.workspace.project(request, title=request[:60])["slug"]
        message = wabi_mod.handoff_message(part, request, self._repo_slug(), self._issue, slug)
        folder = self.workspace.root / slug / str(part.get("id") or f"p{index + 1}")
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "handoff.md").write_text(message + "\n", encoding="utf-8")
        return {"id": part.get("id") or f"p{index + 1}", "title": title,
                "kind": part.get("kind"), "dept": part.get("dept"), "seat": "wabi",
                "verdict": "handoff", "reasons": ["مستني رد وابي"], "score": 0,
                "attempts": 0, "text": "", "chars": 0, "attempts_log": [],
                "handoff": message, "folder": f"{slug}/{part.get('id')}"}

    def _review_external(self, run_id: str, index: int, part: dict, request: str,
                         title: str, text: str) -> dict:
        """تسليم جاي من برّه (وابي): نفس الفحص، نفس التقييم، نفس المراجعة."""
        issues = gate.check_output(part, text)
        blocking = gate.blocking(issues)
        final = {"id": part.get("id") or f"p{index + 1}", "title": title,
                 "kind": part.get("kind"), "dept": part.get("dept"), "seat": "wabi",
                 "verdict": "rejected", "reasons": [], "score": 0, "attempts": 1,
                 "text": text, "chars": len(text), "attempts_log": [],
                 "source": "wabi"}
        if blocking:
            final["reasons"] = [i.message for i in blocking]
            return final
        graded = self._step(run_id, self._grader_for(part), f"تقييم رد وابي: {title}",
                            lambda: agents.grade(self.llm, part, text))
        gdata = graded["data"]
        review = self._step(run_id, "reviewer", f"مراجعة رد وابي: {title}",
                            lambda: agents.review(self.llm, getattr(self, "_effective_request", request), part, text, gdata,
                                                  [i.message for i in issues]))
        rdata = review["data"]
        grade_ok = gdata["total"] > 0 and gdata["met"] == gdata["total"]
        final["score"] = rdata["score"]
        if rdata["verdict"] == "approve" and grade_ok:
            final["verdict"] = "approved"
        else:
            final["reasons"] = ([f"المعيار اللي فشل: {c['criterion']}"
                                 for c in gdata["criteria"] if not c.get("met")]
                                + (rdata["reasons"] or []))
        return final

    def _repo_slug(self) -> str:
        import os
        return os.environ.get("GITHUB_REPOSITORY", "Ahmed-AlSayed-AbdElfadel/agent-company")

    def _run_part_inner(self, run_id: str, index: int, part: dict, request: str,
                        title: str) -> dict:
        seat = self._seat_for(part)
        grader_seat = self._grader_for(part)
        project = getattr(self, "_project", None) or {}
        slug = str(project.get("slug") or "")
        code_dir = (self.workspace.root / slug / "code") if slug else None
        if code_dir is not None and (part.get("kind") or "") == "code":
            part = dict(part)
            part["__siblings__"] = [str(p) for p in sorted(code_dir.glob("*.py"))] \
                if code_dir.exists() else []
        attempts: list[dict] = []
        feedback: list[str] = []
        previous = ""
        final = {"id": part.get("id") or f"p{index + 1}", "title": title,
                 "kind": part.get("kind"), "dept": part.get("dept"),
                 "seat": seat["id"], "verdict": "rejected", "reasons": [], "score": 0,
                 "attempts": 0, "text": "", "chars": 0}
        for attempt in range(1, MAX_ATTEMPTS + 1):
            work = self._step(
                run_id, seat["id"], f"شغل: {title} (محاولة {attempt})",
                lambda: agents.work(self.llm, seat, part,
                                            getattr(self, "_effective_request", request),
                                            attempt, feedback, previous))
            text = work["data"]["text"]
            # الكود المقطوع بنكمّله بدل ما نرفضه ونعيد من الأول
            if (part.get("kind") or "") == "code":
                text = self._extend_code(text, part)
            self.store.add_handoff("orchestrator", seat["id"], title)
            issues = gate.check_output(part, text)
            blocking = gate.blocking(issues)
            row = {"attempt": attempt, "chars": len(text),
                   "issues": [i.as_dict() for i in issues], "grade": None, "review": None}
            if blocking:
                # الفحص الآلي كفاية للرفض — مش بنصرف نداءات على مخرج بايظ
                reasons = [i.message for i in blocking]
                row["rejected_by"] = "الفحص الآلي"
                attempts.append(row)
                final.update({"text": text, "chars": len(text), "reasons": reasons,
                              "attempts": attempt})
                feedback, previous = reasons, text
                continue
            graded = self._step(run_id, grader_seat, f"تقييم: {title}",
                                lambda: agents.grade(self.llm, part, text))
            gdata = graded["data"]
            row["grade"] = {"met": gdata["met"], "total": gdata["total"],
                            "criteria": gdata["criteria"]}
            review = self._step(run_id, "reviewer", f"مراجعة: {title}",
                                lambda: agents.review(
                                    self.llm, getattr(self, "_effective_request", request),
                                    part, text, gdata, [i.message for i in issues]))
            rdata = review["data"]
            row["review"] = rdata
            grade_ok = gdata["total"] > 0 and gdata["met"] == gdata["total"]
            approve = (rdata["verdict"] == "approve") and grade_ok and not blocking
            attempts.append(row)
            final.update({"text": text, "chars": len(text), "score": rdata["score"],
                          "attempts": attempt,
                          "reasons": [] if approve else (
                              ([f"المعيار اللي فشل: {c['criterion']}"
                                for c in gdata["criteria"] if not c.get("met")]
                               + (rdata["reasons"] or []))
                              or [f"معايير متحققة: {gdata['met']}/{gdata['total']}"])})
            if approve:
                final["verdict"] = "approved"
                self._write_part_code(part, text)
                break
            failed_criteria = [f"المعيار اللي فشل: {c['criterion']}"
                               for c in gdata["criteria"] if not c.get("met")]
            feedback = failed_criteria + (rdata["reasons"] or [])
            previous = text
        final["attempts_log"] = attempts
        self.store.set_seat(seat["id"],
                            last_summary=(f"{title}: " +
                                          ("اتقبل" if final["verdict"] == "approved" else "اترفض"))[:160])
        return final

    # ------------------------------------------------------------------ الكراسي
    def _extend_code(self, text: str, part: dict, tries: int = 2) -> str:
        """لو الكود اتقطع (بلوك مفتوح من غير قفل) بنطلب باقيه ونكمّله."""
        for _ in range(tries):
            if text.count("```") % 2 == 0:
                break
            code = gate.extract_code(text)
            if not code.strip():
                break
            try:
                more = self._step(part.get("id") or "part", "writer",
                                  "بيكمّل الكود المقطوع",
                                  lambda: agents.continue_code(self.llm, part, code)
                                  )["data"]["text"]
            except Exception:  # noqa: BLE001 - التكملة مساعدة، مش شرط للدورة
                break
            more = more.strip()
            if more.startswith("```"):
                more = more.strip("`").replace("python", "", 1).strip()
            if not more:
                break
            code = code.rstrip("\n") + "\n" + more
            text = "```python\n" + code.rstrip("\n") + "\n```\n"
        return text

    def _align_language(self, parts: list) -> None:
        """لغة الأجزاء تتبع لغة الطلب نفسه: طلب عربي = مخرج عربي."""
        request = getattr(self, "_effective_request", "") or ""
        arabic = sum(1 for ch in request if "\u0600" <= ch <= "\u06ff")
        if request and arabic / max(len(request), 1) > 0.2:
            for part in parts:
                if str(part.get("lang") or "").lower() in ("en", "english"):
                    part["lang"] = "ar"

    def _write_part_code(self, part: dict, text: str) -> None:
        """كود الجزء اللي اتقبل بيتكتب ملف حقيقي في مجلد المشروع."""
        if (part.get("kind") or "") != "code":
            return
        project = getattr(self, "_project", None) or {}
        slug = str(project.get("slug") or "")
        if not slug:
            return
        code = gate.strip_tests(gate.extract_code(text))
        if not code.strip():
            return
        folder = self.workspace.root / slug / "code"
        folder.mkdir(parents=True, exist_ok=True)
        label = (str(part.get("id") or "") + " " + str(part.get("title") or "")).lower()
        is_entry = "main" in label or "رئيسي" in label or "cli" in label
        name = "main" if is_entry else str(part.get("id") or "part").replace("-", "_")
        (folder / f"{name}.py").write_text(code, encoding="utf-8")

    def _seat_for(self, part: dict) -> dict:
        dept = str(part.get("dept") or "marketing")
        pool = [s for s in SEATS if s["kind"] == "agent" and s.get("hired", True)
                and s.get("dept") == dept and s["id"] not in
                ("reviewer", "orchestrator", "product", "updater", "code_review",
                 "qa_tester", "security", "pentest")]
        if not pool:
            pool = [s for s in SEATS if s["kind"] == "agent" and s.get("hired", True)
                    and s["id"] not in ("reviewer", "orchestrator", "product", "updater")]
        seed = int(uuid.uuid4().hex[:6], 16)
        return pool[seed % len(pool)]

    def _grader_for(self, part: dict) -> str:
        if (part.get("kind") or "") == "code":
            return "code_review"
        return "qa_tester"

    def _step(self, run_id: str, seat_id: str, label: str, fn, estimate: int = 1200) -> dict:
        ok, why = self.budget.check(seat_id, estimate)
        if not ok:
            raise BudgetHold(why)
        seat = SEAT_BY_ID.get(seat_id) or {"name": seat_id, "role": ""}
        self._touched.add(seat_id)
        self.store.set_seat(seat_id, status="working", task=label[:80])
        step_id = "step-" + uuid.uuid4().hex[:10]
        self.db.add_step(step_id, run_id, seat_id, seat.get("name", seat_id),
                         seat.get("role", ""), label[:120], label[:80])
        try:
            result = fn()
        except Exception as exc:  # noqa: BLE001
            self.db.finish_step(step_id, f"خطأ: {exc}", 0, 0, self.cfg.mode, status="failed")
            self.store.set_seat(seat_id, status="idle", task="",
                                last_summary=f"وقف: {exc}"[:120])
            raise
        usage = result.get("usage") or {}
        self.db.finish_step(step_id, result.get("raw", ""), usage.get("in", 0),
                            usage.get("out", 0), usage.get("mode", self.cfg.mode),
                            model=usage.get("model", ""))
        self.store.add_tokens(seat_id, int(usage.get("in", 0)) + int(usage.get("out", 0)))
        if result.get("summary"):
            self.store.set_seat(seat_id, last_summary=str(result["summary"])[:160])
        self.store.set_seat(seat_id, status="idle", task="")
        return result

    # ------------------------------------------------------------------ التسليم
    def _compose(self, run_id: str, request: str, goal: str, results: list[dict],
                 out_of_scope: list[str], project_slug: str = "") -> tuple[Path, str]:
        approved = [r for r in results if r["verdict"] == "approved"]
        queued_parts = [r for r in results if r["verdict"] == "queued"]
        rejected = [r for r in results if r["verdict"] not in ("approved", "queued")]
        waiting = [r for r in results if r["verdict"] == "handoff"]
        if not (rejected or queued_parts or waiting):
            label = "تم بالكامل ✅"
        elif approved:
            label = "جزئي ⚠️ — فيه أجزاء اتأجلت أو اترفضت أو مستنية"
        elif waiting and not rejected:
            label = "مستني وابي ⏳"
        else:
            label = "فشل ❌ — مفيش جزء اتقبل"
        dept_names = {d["id"]: d["name"] for d in DEPARTMENTS}
        lines = [
            f"# تسليم الشركة — {request.strip().splitlines()[0][:80]}",
            "",
            f"**الطلب:** {request.strip()}",
            f"**الهدف:** {goal}",
            f"**الحالة:** {label}",
            f"**الوقت:** {now_iso()}",
            f"**الوضع:** {'تجربة بدون مفتاح' if self.cfg.dry_run else 'متصل بـ ' + self.cfg.model}",
            f"**فولدر الشغل:** `work/{project_slug}/` (فولدر لكل جزء + اختبار + فهرس)",
            "",
            "## الخطة",
            "",
            "| # | الجزء | القسم | نوع التسليم | الحالة | المحاولات |",
            "|---|-------|-------|-------------|--------|-----------|",
        ]
        for index, item in enumerate(results, 1):
            mark = "مقبول ✅" if item["verdict"] == "approved" else "مرفوض ❌"
            lines.append(f"| {index} | {item['title']} | {dept_names.get(item['dept'], item['dept'])} "
                         f"| {item.get('kind')} | {mark} | {item.get('attempts')} |")
        lines.append("")
        for index, item in enumerate(approved, 1):
            lines += [f"## {index}) {item['title']}", "", item["text"].strip(), "",
                      f"> فحص: مقبول · تقييم {item.get('score')}/10 · "
                      f"المحاولات: {item.get('attempts')}", ""]
        if queued_parts:
            lines += ["## أجزاء اتأجلت — السقف اليومي", ""]
            for item in queued_parts:
                lines.append(f"- {item['title']}: " +
                             (item.get("reasons") or ["مستنية دورها"])[0])
            lines.append("")
        if rejected:
            lines += ["## أجزاء مرفوضة — ناقصة", ""]
            for item in rejected:
                lines.append(f"### {item['title']}")
                for reason in (item.get("reasons") or ["اترفض من غير سبب مسجل"])[:4]:
                    lines.append(f"- {reason}")
                lines.append("")
        if out_of_scope:
            lines += ["## برّه نطاق الخطة", ""] + [f"- {x}" for x in out_of_scope] + [""]
        lines += ["---", "_كل جزء اتمر بفحص آلي، تقييم معايير، ومراجعة نهائية. "
                      "اللي اترفض مكتوب فوق باسمه._"]
        text = "\n".join(lines)
        path = self.outputs_dir / f"{run_id}.md"
        path.write_text(text, encoding="utf-8")
        return path, text

    def _record_end(self, run_id: str, record: dict, failed: bool) -> None:
        def mutate(state: dict) -> None:
            totals = state.setdefault("totals", {})
            totals["running"] = False
            key = "tasks_failed" if failed else "tasks_done"
            totals[key] = int(totals.get(key, 0)) + 1
            state["last_run"] = {
                "id": run_id, "request": record["request"],
                "goal": record.get("goal", ""), "status": record["status"],
                "at": now_iso(), "deliverable": record.get("deliverable", ""),
                "tokens": record.get("tokens", 0),
                "error": record.get("error", ""),
                "missing": record.get("missing", []),
                "parts": [{"title": p.get("title"), "verdict": p.get("verdict"),
                           "score": p.get("score"), "attempts": p.get("attempts"),
                           "seat": p.get("seat"), "kind": p.get("kind")}
                          for p in record.get("parts", [])],
            }
            if record["status"] == "blocked":
                state["company"]["blocked_reason"] = record.get("error", "")
            else:
                state["company"].pop("blocked_reason", None)
        self.store.update(mutate)
        for seat in SEATS:
            if seat["kind"] == "agent":
                try:
                    self.store.set_seat(seat["id"], status="idle", task="")
                except KeyError:
                    pass

    # ------------------------------------------------------------------ مسح المحدّث
    def start_scan(self) -> str:
        if not self._lock.acquire(blocking=False):
            raise RuntimeError("الشركة شغالة على طلب دلوقتي.")
        run_id = self._new_run_id()
        self.db.start_run(run_id, "مسح المحدّث", self.cfg.mode, self.cfg.model)
        threading.Thread(target=self._scan_thread, args=(run_id,), daemon=True).start()
        return run_id

    def _scan_thread(self, run_id: str) -> None:
        try:
            self.store.set_totals(running=True)
            out = self._step(run_id, "updater", "بيدوّر على أدوات مجانية",
                             lambda: agents.updater(self.llm))
            for item in (out["data"].get("proposals") or [])[:3]:
                pid = "prop-" + uuid.uuid4().hex[:8]
                self.db.add_proposal(pid, "updater", item["title"], item["body"],
                                     item["why"], "قيد المراجعة")
                self.store.add_proposal({"id": pid, "title": item["title"],
                                         "why": item["why"], "body": item["body"],
                                         "status": "قيد المراجعة", "by": "المحدّث",
                                         "created_at": now_iso()})
            self.store.set_totals(running=False)
            self.db.finish_run(run_id, "done", self.db.tokens_today())
        except Exception as exc:  # noqa: BLE001
            self.store.set_totals(running=False)
            self.db.finish_run(run_id, "failed", 0, str(exc))
        finally:
            for seat in SEATS:
                if seat["kind"] == "agent":
                    try:
                        self.store.set_seat(seat["id"], status="idle", task="")
                    except KeyError:
                        pass
            self._lock.release()
