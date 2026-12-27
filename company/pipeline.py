"""المشرف العام: بيشغّل الشركة على طلب، بيوازي الشغل، وبيسجّل كل حاجة."""
from __future__ import annotations

import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from . import agents
from .llm import RateLimited

DONE_HOLD_SECONDS = 14


def now_iso() -> str:
    return datetime.now().astimezone().replace(microsecond=0).isoformat()


def _verdict_ar(verdict: str) -> str:
    return "ناجح" if verdict == "pass" else "اترفض"


class Company:
    def __init__(self, cfg, store, db, llm, outputs_dir: Path) -> None:
        self.cfg = cfg
        self.store = store
        self.db = db
        self.llm = llm
        self.outputs_dir = Path(outputs_dir)
        self.outputs_dir.mkdir(parents=True, exist_ok=True)
        self._run_lock = threading.Lock()

    # ------------------------------------------------------------------ عام
    def busy(self) -> bool:
        return self._run_lock.locked()

    def start(self, request: str) -> str:
        request = (request or "").strip()
        if not request:
            raise ValueError("اكتب طلب الأول.")
        if not self._run_lock.acquire(blocking=False):
            raise RuntimeError("الشركة شغالة على مهمة دلوقتي. استنى تخلص.")
        run_id = "run-" + datetime.now().strftime("%Y%m%d-%H%M%S")
        self.db.start_run(run_id, request, self.cfg.mode, self.cfg.model)
        threading.Thread(target=self._guarded, args=(run_id, request), daemon=True).start()
        return run_id

    def start_scan(self) -> str:
        if not self._run_lock.acquire(blocking=False):
            raise RuntimeError("الشركة شغالة على مهمة دلوقتي. استنى تخلص.")
        run_id = "scan-" + datetime.now().strftime("%Y%m%d-%H%M%S")
        self.db.start_run(run_id, "مسح المحدّث", self.cfg.mode, self.cfg.model)
        threading.Thread(target=self._guarded_scan, args=(run_id,), daemon=True).start()
        return run_id

    # ------------------------------------------------------------------ تشغيل
    def _guarded(self, run_id: str, request: str) -> None:
        try:
            self._run(run_id, request)
        except RateLimited as exc:
            if exc.scope == "day":
                self._blocked(run_id, request, str(exc))
            else:
                self._fail(run_id, request, str(exc))
        except Exception as exc:  # noqa: BLE001 - أي خطأ لازم يظهر لأحمد
            self._fail(run_id, request, str(exc))
        finally:
            self._run_lock.release()

    def _blocked(self, run_id: str, request: str, message: str) -> None:
        """السقف اليومي خلص: بنوقف لليوم بدل ما نلف في محاولات بتاكل من الكوتة."""
        def mutate(state: dict) -> None:
            totals = state.setdefault("totals", {})
            totals["running"] = False
            totals["tasks_failed"] = int(totals.get("tasks_failed", 0)) + 1
            state["company"]["blocked_until"] = "غدًا"
            state["company"]["blocked_reason"] = message
            state["last_run"] = {"id": run_id, "request": request, "status": "blocked",
                                 "error": message, "at": now_iso(), "deliverable": ""}
        self.store.update(mutate)
        self.store.reset_statuses()
        self.db.finish_run(run_id, "blocked", 0, message)
        print(f"[سقف] {message}")

    def _guarded_scan(self, run_id: str) -> None:
        try:
            self.store.set_totals(running=True)
            self._updater_round(run_id)
            self.store.set_totals(running=False)
            self._finish_seats()
            self.db.finish_run(run_id, "done", self.db.tokens_today())
        except Exception as exc:  # noqa: BLE001
            self.store.set_totals(running=False)
            self.store.reset_statuses()
            self.db.finish_run(run_id, "failed", 0, str(exc))
            self.store.set_last_run({"id": run_id, "request": "مسح المحدّث", "status": "failed",
                                     "error": str(exc), "at": now_iso()})
        finally:
            self._run_lock.release()

    def _run(self, run_id: str, request: str) -> None:
        self.store.set_totals(running=True)
        self.store.set_last_run({"id": run_id, "request": request, "status": "running",
                                 "at": now_iso(), "deliverable": ""})
        # ١) مدير المشاريع يقسّم الطلب
        plan = self._step(run_id, "orchestrator", "بيخطّط للطلب",
                          lambda: agents.orchestrator(self.llm, request))
        goal = plan["data"]["goal"]
        tasks = plan["data"]["tasks"][: self.cfg.max_tasks]
        self.store.set_seat("orchestrator", last_summary=f"قسّم الطلب لـ {len(tasks)} مهام")
        for task in tasks:
            self.store.add_handoff("orchestrator", "writer", task["title"])

        # ٢) المتخصصين بالتوازي: الكاتب على كل مهمة + المحدّث بيدوّر في نفس الوقت
        results: list[dict] = []
        updater_block = None
        with ThreadPoolExecutor(max_workers=min(4, len(tasks) + 1)) as pool:
            writer_futures = [pool.submit(self._write_and_review, run_id, idx, task, request)
                              for idx, task in enumerate(tasks)]
            updater_future = None
            if self.cfg.updater_every_run:
                self.store.set_seat("updater", status="waiting", task="مستني دوره")
                updater_future = pool.submit(self._updater_round, run_id)
            for future in writer_futures:
                results.append(future.result())
            if updater_future is not None:
                try:
                    updater_block = updater_future.result()
                except Exception as exc:  # noqa: BLE001 - المحدّث مش يوقف التسليم
                    updater_block = {"proposals": [], "error": str(exc)}

        # ٣) تجميع التسليم
        deliverable_path, text = self._compose(run_id, request, goal, results, updater_block)
        total_tokens = sum(int(s["tokens"] or 0) for s in self.db.run_steps(run_id))

        def done(state: dict) -> None:
            state.setdefault("totals", {})
            state["company"].pop("blocked_until", None)
            state["company"].pop("blocked_reason", None)
            state["totals"]["running"] = False
            state["totals"]["tasks_done"] = int(state["totals"].get("tasks_done", 0)) + 1
            state["last_run"] = {
                "id": run_id, "request": request, "goal": goal, "status": "done",
                "at": now_iso(), "deliverable": deliverable_path.name, "tokens": total_tokens,
                "plan": tasks,
                "tasks": [{"title": r["title"], "verdict": r["verdict"], "score": r["score"]}
                          for r in results],
            }
        self.store.add_handoff("reviewer", "ahmed", "التسليم جاهز")
        self.store.update(done)
        self.db.finish_run(run_id, "done", total_tokens)
        self._finish_seats()

    def _fail(self, run_id: str, request: str, message: str) -> None:
        def mutate(state: dict) -> None:
            totals = state.setdefault("totals", {})
            totals["running"] = False
            totals["tasks_failed"] = int(totals.get("tasks_failed", 0)) + 1
            state["last_run"] = {"id": run_id, "request": request, "status": "failed",
                                 "error": message, "at": now_iso(), "deliverable": ""}
        self.store.update(mutate)
        self.store.reset_statuses()
        self.db.finish_run(run_id, "failed", 0, message)
        print(f"[فشل] {message}")

    # ------------------------------------------------------------------ خطوات
    def _step(self, run_id: str, seat_id: str, label: str, fn, task_key: str = ""):
        seat = self.store.seat(seat_id)
        self.store.set_seat(seat_id, status="working", task=label)
        step_id = "step-" + uuid.uuid4().hex[:10]
        self.db.add_step(step_id, run_id, seat_id, seat["name"], seat["role"], label, task_key)
        try:
            result = fn()
        except Exception as exc:  # noqa: BLE001
            self.db.finish_step(step_id, f"خطأ: {exc}", 0, 0, self.cfg.mode, status="failed")
            self.store.set_seat(seat_id, status="idle", task="", last_summary=f"وقف: {exc}"[:120])
            raise
        usage = result.get("usage") or {}
        self.db.finish_step(step_id, result.get("raw", ""), usage.get("in", 0), usage.get("out", 0),
                            usage.get("mode", self.cfg.mode), model=usage.get("model", ""))
        self.store.add_tokens(seat_id, int(usage.get("in", 0)) + int(usage.get("out", 0)))
        if result.get("summary"):
            self.store.set_seat(seat_id, last_summary=str(result["summary"])[:160])
        return result

    def _write_and_review(self, run_id: str, idx: int, task: dict, request: str) -> dict:
        title = task["title"]
        draft = self._step(run_id, "writer", f"يكتب: {title}",
                           lambda: agents.writer(self.llm, task["brief"], request), task_key=title)
        text = draft["data"]["text"]
        self.store.add_handoff("writer", "reviewer", f"مراجعة: {title}")
        review = self._step(run_id, "reviewer", f"يراجع: {title}",
                            lambda: agents.reviewer(self.llm, request, title, text, 0), task_key=title)
        verdict = review["data"]["verdict"]
        rounds = 1
        if verdict == "revise":
            notes = review["data"]["notes"]
            self.store.add_handoff("reviewer", "writer", f"تعديل: {title}")
            draft = self._step(run_id, "writer", f"يعدّل: {title}",
                               lambda: agents.writer(self.llm, task["brief"], request, notes), task_key=title)
            text = draft["data"]["text"]
            review = self._step(run_id, "reviewer", f"يراجع تاني: {title}",
                                lambda: agents.reviewer(self.llm, request, title, text, 1), task_key=title)
            verdict = review["data"]["verdict"]
            rounds = 2
        self.store.add_handoff("reviewer", "orchestrator", f"تم: {title}")
        return {"title": title, "text": text, "verdict": verdict,
                "score": review["data"]["score"], "notes": review["data"]["notes"],
                "rounds": rounds}

    def _updater_round(self, run_id: str) -> dict:
        out = self._step(run_id, "updater", "بيدوّر على موديلات وأدوات مجانية",
                         lambda: agents.updater(self.llm))
        proposals = out["data"]["proposals"]
        batch = []
        for item in proposals:
            pid = "prop-" + uuid.uuid4().hex[:8]
            self.db.add_proposal(pid, "updater", item["title"], item["body"], item["why"], "قيد المراجعة")
            self.store.add_proposal({"id": pid, "title": item["title"], "why": item["why"],
                                     "body": item["body"], "status": "قيد المراجعة",
                                     "by": "المحدّث", "created_at": now_iso()})
            batch.append(pid)

        self.store.add_handoff("updater", "reviewer", "مراجعة اقتراحات المحدّث")

        # كل اقتراح بيتراجع قبل ما يتحسب جاهز — والمحدّث عمره ما بيستخدمه لوحده
        text_for_review = "\n\n".join(f"- {p['title']}: {p['why']} | {p['body']}" for p in proposals)
        review = self._step(run_id, "reviewer", "يراجع اقتراحات المحدّث",
                            lambda: agents.reviewer(
                                self.llm,
                                "اقتراحات موديلات وأدوات مجانية جديدة للشركة",
                                "مراجعة اقتراحات المحدّث",
                                text_for_review, 1))
        status = "معتمد للمراجعة" if review["data"]["verdict"] == "pass" else "مرفوض"
        for pid in batch:
            self.db.set_proposal_status(pid, status)
            self.store.update_proposal(pid, status=status,
                                       notes=review["data"]["notes"][:300])
        self.store.set_seat("updater", last_summary=f"اقترح {len(proposals)} حاجات ({status})")
        return {"proposals": proposals, "status": status, "notes": review["data"]["notes"]}

    # ------------------------------------------------------------------ التسليم
    def _compose(self, run_id: str, request: str, goal: str, results: list[dict],
                 updater_block: dict | None):
        lines = ["# تسليم شركة الوكلاء", "",
                 f"**الطلب:** {request}",
                 f"**الهدف:** {goal}",
                 f"**الوقت:** {now_iso()}",
                 f"**الوضع:** {'تجربة بدون مفتاح' if self.cfg.dry_run else 'متصل بـ ' + self.cfg.model}",
                 ""]
        for i, item in enumerate(results, 1):
            lines.append(f"## {i}. {item['title']}")
            lines.append(f"*بوابة الجودة: {_verdict_ar(item['verdict'])} — {item['score']}/10 — "
                         f"{item['rounds']} مراجعة*")
            if item["notes"]:
                lines.append(f"> {item['notes']}")
            lines.append("")
            lines.append(item["text"])
            lines.append("")
        if updater_block and updater_block.get("proposals"):
            lines.append("## اقتراحات المحدّث (محتاجة قرار أحمد)")
            lines.append(f"*الحالة: {updater_block.get('status', 'قيد المراجعة')}*")
            lines.append("")
            for p in updater_block["proposals"]:
                lines.append(f"- **{p['title']}** — {p['why']}")
                lines.append(f"  - {p['body']}")
            lines.append("")
        if self.cfg.dry_run:
            lines.append("---")
            lines.append("_وضع التجربة: مفيش مفتاح موديل، فالنصوص دي قوالب محلية مش ناتج ذكاء اصطناعي._")
        text = "\n".join(lines)
        path = self.outputs_dir / f"{run_id}.md"
        path.write_text(text, encoding="utf-8")
        return path, text

    # ------------------------------------------------------------------ نهاية الشغل
    def _finish_seats(self) -> None:
        active = [s for s in self.store.data.get("seats", [])
                  if s.get("hired") and s.get("kind") == "agent"]
        for seat in active:
            self.store.set_seat(seat["id"], status="done", task="خلّص")
        def idle_later(seat_id: str) -> None:
            def reset() -> None:
                current = self.store.seat(seat_id)
                if current.get("status") == "done":
                    self.store.set_seat(seat_id, status="idle", task="")
            timer = threading.Timer(DONE_HOLD_SECONDS, reset)
            timer.daemon = True
            timer.start()
        for seat in active:
            idle_later(seat["id"])
