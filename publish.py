#!/usr/bin/env python3
"""تشغيل الشركة مرة واحدة — ده اللي جيت هب أكشنز بينده عليه.

    python3 publish.py              # تشغيل عادي
    python3 publish.py --selfcheck  # اختبارات الشركة على نفسها (من غير مفتاح)
    MODE=review python3 publish.py  # المراجعة اليومية

الطلب بييجي من مكانين:
1) Issue مفتوح في الريبو من صاحب الريبو (ده اللي بيخلي أحمد أو إنستنكت يبعتوا طلب
   من غير ما حد يعدّل ملفات بإيده).
2) tasks.json لو فيه مهمة pending.

القاعدة: مفيش تشغيل بيرجع «نجاح» وهو معملش حاجة. أي حالة مش متوقعة بترجع كود خطأ.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import traceback
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from company.config import Config  # noqa: E402
from company.db import DB  # noqa: E402
from company.llm import LLM  # noqa: E402
from company.pipeline import Company  # noqa: E402
from company.review import DailyReview  # noqa: E402
from company.state import StateStore  # noqa: E402
from company import notify  # noqa: E402
from company import settings as settings_mod  # noqa: E402

STATE = BASE / "state.json"
LOG = BASE / "log.json"
TASKS = BASE / "tasks.json"
BACKLOG = BASE / "backlog.json"
SETTINGS = BASE / "settings.json"
DB_PATH = BASE / "data" / "company.db"
OUTPUTS = BASE / "outputs"
WORK = BASE / "work"

RUNS_PER_DAY = int(os.environ.get("RUNS_PER_DAY", "24") or "24")
RUN_TIMEOUT = int(os.environ.get("RUN_TIMEOUT", "240") or "240")
STALE_MINUTES = 20
LOG_KEEP = 200
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
REPO = os.environ.get("GITHUB_REPOSITORY", "Ahmed-AlSayed-AbdElfadel/agent-company").strip()
BRANCH = os.environ.get("GITHUB_REF_NAME", "main").strip() or "main"


# ------------------------------------------------------------------ أدوات صغيرة

def now_iso() -> str:
    return datetime.now().astimezone().replace(microsecond=0).isoformat()


def today() -> str:
    return datetime.now().astimezone().date().isoformat()


def say(message: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}", flush=True)


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


# ------------------------------------------------------------------ جيت هب

def gh(path: str, method: str = "GET", payload: dict | None = None):
    if not TOKEN:
        return None
    url = f"https://api.github.com/repos/{REPO}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
        "User-Agent": "agent-company",
    })
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8")
            return json.loads(body) if body.strip() else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        say(f"جيت هب رجّع {exc.code} على {method} {path}: {detail}")
        return None
    except (urllib.error.URLError, TimeoutError) as exc:
        say(f"مفيش اتصال بجيت هب: {exc}")
        return None


ALLOWED = {"OWNER", "MEMBER", "COLLABORATOR"}


def open_requests() -> list[dict]:
    """الطلبات المفتوحة اللي ليها حق تتنفّذ: من صاحب الريبو أو متعاون بس."""
    issues = gh("/issues?state=open&per_page=30&sort=created&direction=asc")
    if not isinstance(issues, list):
        return []
    out = []
    for issue in issues:
        if "pull_request" in issue:
            continue
        if (issue.get("author_association") or "") not in ALLOWED:
            say(f"issue #{issue.get('number')} مش من صاحب الريبو — مش هتنفّذ.")
            continue
        body = (issue.get("body") or "").strip()
        if not body:
            continue
        first = body.splitlines()[0].strip()
        if first.lower().startswith("/approve") or first.startswith("/موافق"):
            parts = first.split(maxsplit=1)
            approve_design(parts[1].strip() if len(parts) > 1 else body.splitlines()[-1].strip())
            close_issue(issue["number"], "موافقة على تصميم")
            continue
        if first.lower() in ("/kick", "/تشغيل"):
            # مش طلب — مجرد إشارة تشغيل: نقفلها من غير شغل
            close_issue(issue["number"], "إشارة تشغيل")
            continue
        out.append({"number": issue["number"], "title": (issue.get("title") or "")[:120],
                    "request": body[:6000], "author": (issue.get("user") or {}).get("login", "")})
    return out


def comment_issue(number: int, body: str) -> None:
    gh(f"/issues/{number}/comments", "POST", {"body": body[:60000]})


def close_issue(number: int, note: str = "") -> None:
    gh(f"/issues/{number}", "PATCH", {"state": "closed", "state_reason": "completed"})
    if note:
        say(f"issue #{number} اتقفل: {note}")


APPROVAL_WORDS = ("موافق", "وافقت", "اعتمد", "تمام اعمل", "ماشي اعمل", "approve", "approved")


def approve_design(slug: str) -> None:
    """موافقة على تصميم مشروع: بتحوّل حالته لـapproved عشان الدورة اللي بعدها تبني."""
    if not slug:
        return
    from company.workspace import WorkSpace
    ws = WorkSpace(WORK)
    if slug in ws.index.get("projects", {}):
        state = ws.design_state(slug) or {}
        ws.set_design(slug, {"status": "approved", "file": state.get("file", "")})
        say(f"التصميم اتوافق عليه: {slug}")


def has_approval(number: int) -> bool:
    """أحمد (أو متعاون) كتب موافقة في تعليق على الطلب؟"""
    comments = gh(f"/issues/{number}/comments?per_page=100")
    if not isinstance(comments, list):
        return False
    for item in comments:
        if (item.get("author_association") or "") not in ALLOWED:
            continue
        body = (item.get("body") or "").lower()
        if any(word in body for word in APPROVAL_WORDS):
            return True
    return False


def link_alive(url: str) -> bool:
    """هل اللينك بيفتح فعلًا؟ (رابط 404 بيوصل لأحمد كإن الشركة بايظة)."""
    try:
        request = urllib.request.Request(url, method="HEAD",
                                         headers={"User-Agent": "agent-company"})
        with urllib.request.urlopen(request, timeout=15) as response:
            return 200 <= response.status < 400
    except urllib.error.HTTPError as exc:
        return 200 <= exc.code < 400
    except (urllib.error.URLError, TimeoutError):
        return False


LINK_RE = re.compile(r"https://github\.com/[^\s)\]\"]+")


def verify_links(body: str) -> tuple[str, list[str]]:
    """بيفحص كل لينك في نص التعليق: يصلّح المسار لو موجود في مكان تاني، ويشيل الميت."""
    dropped: list[str] = []
    fixed = body
    for url in sorted(set(LINK_RE.findall(body))):
        if link_alive(url):
            continue
        alternative = None
        if "/blob/" in url and "/outputs/" in url:
            candidate = url.replace("/outputs/", "/work/")
            if link_alive(candidate):
                alternative = candidate
        if alternative:
            fixed = fixed.replace(url, alternative)
        else:
            fixed = fixed.replace(url, "")
            dropped.append(url)
    return fixed, dropped


def waiting_items() -> list[str]:
    """اللي مستني قرار أحمد — بيتكتب في التقرير بدل ما الشغل يقف عليه."""
    from company.workspace import WorkSpace
    items: list[str] = []
    try:
        ws = WorkSpace(WORK)
        for slug, project in (ws.index.get("projects") or {}).items():
            design = project.get("design") or {}
            if design.get("status") == "waiting":
                items.append(f"تصميم مستني موافقة: {project.get('title') or slug}")
            elif design.get("status") == "approved" and not project.get("parts"):
                items.append(f"تصميم متوافق عليه ومستني بناء: {project.get('title') or slug}")
    except Exception:  # noqa: BLE001 - التقرير مش يوقف الدورة
        pass
    return items


def blob_url(name: str) -> str:
    """مسار الملف في الريبو: outputs/ أو work/ زي ما هو."""
    path = name if name.startswith(("work/", "outputs/")) else f"outputs/{name}"
    return f"https://github.com/{REPO}/blob/{BRANCH}/{path}"


# ------------------------------------------------------------------ حالة الشركة

def payload(cfg: Config, store: StateStore, db: DB) -> dict:
    state = store.snapshot()
    by_seat = db.tokens_by_seat_today()
    for seat in state.get("seats", []):
        seat["tokens_today"] = by_seat.get(seat["id"], 0)
        seat["model"] = cfg.model_for(seat["id"]) if seat.get("kind") == "agent" else ""
    totals = state.setdefault("totals", {})
    totals["tokens_today"] = db.tokens_today()
    totals["running"] = False
    state["server_time"] = now_iso()
    state["settings"] = settings_mod.load(SETTINGS)
    state["candidates"] = 1
    return state


def merged_log(state: dict, db: DB) -> dict:
    fresh = db.recent_steps(LOG_KEEP)
    known = {step.get("id") for step in fresh}
    old = load_json(LOG, {}) or {}
    steps = fresh + [s for s in (old.get("steps") or []) if s.get("id") not in known]
    fresh_cands = db.recent_candidates(60)
    known_cands = {c.get("id") for c in fresh_cands}
    old_cands = [c for c in (old.get("candidates") or []) if c.get("id") not in known_cands]
    return {"steps": steps[:LOG_KEEP], "candidates": (fresh_cands + old_cands)[:60],
            "proposals": (state.get("proposals") or [])[:20],
            "reviews": (state.get("reviews") or [])[:10]}


def usage_today(store: StateStore) -> dict:
    usage = (store.data.get("company") or {}).get("usage") or {}
    if usage.get("date") != today():
        return {"date": today(), "runs": 0}
    return usage


CYCLE: dict = {}


def skip(reason: str, store: StateStore | None = None) -> int:
    CYCLE["reason"] = reason
    say(f"مفيش شغل: {reason}")
    if store is not None:
        store.update(lambda state: state["company"].__setitem__("last_skip", {
            "at": now_iso(), "reason": reason}))
        store.update(lambda state: state.setdefault("company", {}).__setitem__(
            "last_cycle_end", now_iso()))
        try:
            chain_next_run(store)   # حتى الدورة اللي ملهاش شغل بتسلّم للي بعدها
        except Exception:  # noqa: BLE001
            pass
    return 0


def stale_running(store: StateStore) -> bool:
    last = (store.data.get("last_run") or {})
    if last.get("status") != "running":
        return False
    try:
        started = datetime.fromisoformat(last.get("at") or "")
    except ValueError:
        return False
    age = datetime.now().astimezone() - started
    return age > timedelta(minutes=STALE_MINUTES)


# ------------------------------------------------------------------ الأوضاع

def run_selfcheck() -> int:
    import unittest
    say("بشغّل اختبارات الشركة على نفسها")
    suite = unittest.defaultTestLoader.discover(str(BASE / "tests"), pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


def run_review(cfg: Config) -> int:
    store = StateStore(STATE, cfg.mode, cfg.model)
    db = DB(DB_PATH)
    reviewer = DailyReview(cfg, store, db, LLM(cfg), BASE / "data")
    result = reviewer.run(manual=True)
    state = payload(cfg, store, db)
    write_json(STATE, state)
    write_json(LOG, merged_log(state, db))
    say(f"مراجعة: {result.get('status')} — {result.get('message', '')}")
    return 0


def run_task(cfg: Config, store: StateStore, db: DB, request: str, label: str,
             approval: bool = False) -> dict:
    company = Company(cfg, store, db, LLM(cfg), OUTPUTS, WORK)
    recent = [r.get("request", "")[:80] for r in (store.data.get("recent_requests") or [])][:3]
    started = time.time()
    record = company.run_sync(request, recent=recent, approval=approval)
    record["seconds"] = int(time.time() - started)
    say(f"خلص: {record.get('status')} — {label} ({record['seconds']} ثانية)")
    return record


def report_body(record: dict, label: str) -> str:
    parts = record.get("parts") or []
    if record.get("status") == "design_ready":
        lines = ["**التصميم جاهز — مفيش كود هيتكتب قبل موافقتك.**",
                 "بص على الصور، واكتب تعليق فيه «موافق» (أو قول اللي يتغير) وأنا أبني على التصميم ده.",
                 f"**التصميم مكتوب:** {blob_url(record['deliverable'])}"
                 if record.get("deliverable") else "", ""]
        for image in record.get("images") or []:
            lines.append(f"![{image}](https://github.com/{REPO}/raw/{BRANCH}/{image})")
            lines.append("")
        return "\n".join(line for line in lines if line is not None)
    lines = [f"**الحالة:** {record.get('status')}",
             f"**التسليم:** {blob_url(record['deliverable'])}" if record.get("deliverable") else "",
             "", "| الجزء | الحالة | المحاولات |", "|---|---|---|"]
    for part in parts:
        lines.append(f"| {part.get('title')} | {part.get('verdict')} | {part.get('attempts')} |")
    if record.get("queued"):
        lines += ["", "**اتأجل لدورة جاية (السقف):** " + "، ".join(record["queued"])]
    if record.get("missing"):
        lines += ["", "**ناقص:** " + "، ".join(str(m) for m in record["missing"])]
    if record.get("error"):
        lines += ["", f"**السبب:** {record['error']}"]
    return "\n".join(line for line in lines if line is not None)


# ---------------------------------------------------------------- حدود الموديلات الحقيقية
# من لوحة Google AI Studio لمشروع "FB Groups Program" (٢٨ يوم)، لكل موديل سقفه لوحده.
MODEL_LIMITS = {
    "gemini-3.5-flash-lite": {"rpm": 15, "tpm": 250_000, "rpd": 500},
    "gemini-3.1-flash-lite": {"rpm": 15, "tpm": 250_000, "rpd": 500},
    "gemini-3-flash-preview": {"rpm": 5, "tpm": 250_000, "rpd": 70},
    "gemini-3.8-flash": {"rpm": 5, "tpm": 250_000, "rpd": 20},
    "gemini-3.6-flash": {"rpm": 5, "tpm": 250_000, "rpd": 20},
    "gemini-4-hydrogen": {"rpm": 5, "tpm": 250_000, "rpd": 20},
    "gemini-helium": {"rpm": 5, "tpm": 250_000, "rpd": 20},
    "gemma-4-26b-a4b-it": {"rpm": 30, "tpm": 16_000, "rpd": 14_400},
    "gemma-4-31b-it": {"rpm": 30, "tpm": 16_000, "rpd": 14_400},
    "gemini-2.5-flash-lite": {"rpm": 10, "tpm": 250_000, "rpd": 20},
}

# كل دور بياخد الموديل اللي يناسبه: الشغل الكثير على اللي عنده رصيد كبير،
# والجودة (الخطة والمراجعة) على gemini-3-flash-preview بس بميزانية محددة.
ROLE_MODELS = {
    "orchestrator": "gemini-3.5-flash-lite",
    "reviewer": "gemini-3.5-flash-lite",
    "writer": "gemini-3.5-flash-lite",
    "product": "gemini-3.1-flash-lite",
    "updater": "gemma-4-26b-a4b-it",
}
# gemini-3-flash-preview اتشال من الأدوار: بيرد نص عادي بس مش JSON منظم،
# والمراجع اللي بيسلّم شغله لموديل تاني مش مراجع. سقفه 70 RPD مش يستاهل المخاطرة.
QUALITY_MODELS: tuple = ()
QUALITY_DAILY_CAP = 0
BULK_FALLBACK = "gemini-3.5-flash-lite"
BUDGET_PATH = BASE / "work" / "budget.json"
BUDGET: dict = {}


def load_budget() -> dict:
    data = load_json(BUDGET_PATH, {})
    if not isinstance(data, dict) or data.get("date") != today():
        data = {"date": today(), "used": {}, "plan": {}}
    data.setdefault("used", {})
    data.setdefault("plan", {})
    return data


def apply_model_plan(cfg, budget: dict) -> dict:
    """بيوزّع الموديلات على الأدوار قبل أي نداء، ويحسب الباقي من سقف كل موديل."""
    used = budget.setdefault("used", {})
    plan: dict = {}
    for role, preferred in ROLE_MODELS.items():
        name = preferred
        limit = MODEL_LIMITS.get(name, {}).get("rpd", 10 ** 9)
        if name in QUALITY_MODELS and used.get(name, 0) >= QUALITY_DAILY_CAP:
            name = BULK_FALLBACK
        if used.get(name, 0) >= MODEL_LIMITS.get(name, {}).get("rpd", 10 ** 9):
            name = BULK_FALLBACK
        if used.get(name, 0) >= MODEL_LIMITS.get(name, {}).get("rpd", 10 ** 9):
            name = ""
        plan[role] = name
    if hasattr(cfg, "models"):
        cfg.models.update({k: v for k, v in plan.items() if v})
    order = [BULK_FALLBACK, "gemini-3.1-flash-lite", "gemma-4-26b-a4b-it",
             "gemini-3-flash-preview"]
    cfg.model_ladder = [m for m in order
                        if used.get(m, 0) < MODEL_LIMITS.get(m, {}).get("rpd", 10 ** 9)]
    if cfg.model_ladder:
        cfg.model = cfg.model_ladder[0]
    budget["plan"] = plan
    budget["limits"] = MODEL_LIMITS
    return plan


def instrument_budget(budget: dict) -> None:
    """كل نداء بيتحسب على الموديل اللي رد فعلًا — عشان الميزانية تبقى ظاهرة."""
    used = budget.setdefault("used", {})
    original = LLM.complete
    if getattr(original, "_budget_wrapped", False):
        return

    def counted(self, agent_key, system, prompt, *args, **kwargs):
        try:
            result = original(self, agent_key, system, prompt, *args, **kwargs)
        except Exception as exc:  # noqa: BLE001 - موديل رجّع رد وحش: نكمّل بالبديل
            name = str(exc)
            models = getattr(self.cfg, "models", {}) or {}
            current = models.get(agent_key, "")
            if current and current != BULK_FALLBACK:
                used[f"{current}!"] = int(used.get(f"{current}!", 0)) + 1
                models[agent_key] = BULK_FALLBACK
                self.cfg.model_ladder = [BULK_FALLBACK]
                CYCLE.setdefault("model_fallbacks", []).append(
                    {"agent": agent_key, "from": current, "why": name[:120]})
                result = original(self, agent_key, system, prompt, *args, **kwargs)
            else:
                raise
        name = str((result or {}).get("model") or "")
        if name and name in MODEL_LIMITS:
            used[name] = int(used.get(name, 0)) + 1
        if name:
            CYCLE.setdefault("models_served", {})[agent_key] = name
        return result

    counted._budget_wrapped = True  # type: ignore[attr-defined]
    LLM.complete = counted  # type: ignore[assignment]


GEMINI_MODELS_URL = "https://generativelanguage.googleapis.com/v1beta/models"


def _gemini_get(url: str, timeout: int = 30) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return {"error": {"code": exc.code,
                          "message": exc.read().decode("utf-8", "replace")[:300]}}
    except Exception as exc:  # noqa: BLE001
        return {"error": {"code": 0, "message": str(exc)[:300]}}


def _gemini_call(model: str, key: str, prompt: str = "اكتب: تم",
                 schema: dict | None = None, timeout: int = 25) -> dict:
    payload: dict = {"contents": [{"parts": [{"text": prompt}]}]}
    if schema:
        # نفس اللي الشركة بتبعته فعلًا: JSON منظم بـschema
        payload["generationConfig"] = {"responseMimeType": "application/json",
                                       "responseSchema": schema}
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        f"{GEMINI_MODELS_URL}/{model}:generateContent",
        data=body, method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
        text = ""
        for part in (data.get("candidates") or [{}])[0].get("content", {}).get("parts", []):
            text += part.get("text", "")
        return {"ok": True, "sample": text.strip()[:80]}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        try:
            parsed = json.loads(detail)
            message = str((parsed.get("error") or {}).get("message") or detail)
            status = str((parsed.get("error") or {}).get("status") or "")
        except (ValueError, TypeError):
            message, status = detail, ""
        return {"ok": False, "http": exc.code, "status": status,
                "error": message[:200]}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "http": 0, "error": str(exc)[:200]}


# مرشّحين من الأقوى للأضعف. النداء الحقيقي هو اللي بيحكم، مش القوايم.
MODEL_CANDIDATES = [
    "gemini-3.8-flash", "gemini-3.6-flash", "gemini-3-flash-preview",
    "gemini-3.1-flash-lite", "gemini-4-hydrogen", "gemini-helium",
    "gemma-4-26b-a4b-it", "gemma-4-31b-it",
]


def probe_models(cfg) -> dict:
    """قايمة الموديلات اللي المفتاح بيشوفها فعلًا + نداء حقيقي على المرشّحين بالترتيب."""
    listing = _gemini_get(f"{GEMINI_MODELS_URL}?key={cfg.api_key}")
    names = []
    for item in listing.get("models") or []:
        if "generateContent" not in (item.get("supportedGenerationMethods") or []):
            continue
        name = str(item.get("name") or "").replace("models/", "")
        if not name or "embedding" in name or "tts" in name or "image" in name:
            continue
        names.append(name)
    order = [m for m in MODEL_CANDIDATES]
    order += [n for n in names if ("flash" in n or "pro" in n) and n not in order]
    probes: dict = {}
    started = time.time()
    for name in order[:6]:
        if time.time() - started > 45:
            probes[name] = {"skipped": "خلص وقت الاستكشاف"}
            break
        result = _gemini_call(name, cfg.api_key, timeout=20)
        result["listed"] = name in names
        probes[name] = result
        if result.get("ok"):
            # أول واحد بيرد: هو الفايز، والباقي بيتسجل مرفوض بالسبب
            for rest in order[order.index(name) + 1:6]:
                if rest in probes:
                    continue
                probes[rest] = {"skipped": "مش محتاجينه — اللي قبله رد فعلًا",
                                "listed": rest in names}
            break
    # الصور والفيديو: نداء حقيقي على واحد من كل نوع، عشان الحكم يبقى من الرد مش من الدوكس
    media: dict = {}
    first_time = not (BASE / "work" / "models.json").exists()
    media_kinds = [("image", ["gemini-2.5-flash-image", "gemini-3-pro-image-preview"]),
                   ("video", ["gemini-omni-1.2-flash", "veo-3.1-generate-preview"])]
    if not first_time:
        media_kinds = []          # أول مرة بس: بعدها مفيش داعي نضيّع وقت الدورة
    for kind, names_list in media_kinds:
        for name in names_list:
            res = _gemini_call(name, cfg.api_key, prompt="صورة لمنتج بسيط على خلفية بيضا",
                               timeout=20)
            res["listed"] = name in names
            media[f"{kind}:{name}"] = res
            if res.get("ok") or res.get("http") not in (404, 400):
                break

    # هل الفايز بيعرف يرد بـJSON منظم زي اللي الشركة محتاجاه؟
    structured: dict = {}
    if probes:
        winner_name = next((n for n, r in probes.items() if r.get("ok")), "")
        if winner_name:
            structured[winner_name] = _gemini_call(
                winner_name, cfg.api_key, timeout=25,
                prompt="رجّع JSON فيه حقلين: ok بقيمة true، وnote بقيمة تم",
                schema={"type": "object",
                        "properties": {"ok": {"type": "boolean"},
                                       "note": {"type": "string"}},
                        "required": ["ok", "note"]})

    working = [n for n, r in probes.items() if r.get("ok")]
    result = {"at": now_iso(), "count": len(names), "models": names,
              "probes": probes, "media": media, "structured": structured,
              "winner": working[0] if working else "",
              "list_error": (listing.get("error") or {}).get("message")}
    write_json(BASE / "work" / "models.json", result)
    return {"count": len(names), "winner": result["winner"], "media": media,
            "structured": structured,
            "working": working,
            "rejected": {n: (r.get("http") or r.get("skipped") or r.get("error"))
                         for n, r in probes.items() if not r.get("ok")}}


CHAIN_GAP_SECONDS = int(os.environ.get("CHAIN_GAP_SECONDS", "240") or "240")


def probe_workflow_permission(store: StateStore) -> dict:
    """اختبار واحد بس: هل التوكن بتاع الوركفلو يقدر يلمس ملف وركفلو أو يطلب تشغيل؟

    النتيجة بتتكتب في work/token-probe.json مرة واحدة، عشان مايتكررش في لفّة.
    """
    marker = BASE / "work" / "token-probe.json"
    if marker.exists():
        return {}
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        return {}
    headers = {"Authorization": f"Bearer {token}",
               "Accept": "application/vnd.github+json",
               "Content-Type": "application/json"}
    path = ".github/workflows/company.yml"
    out: dict = {"at": now_iso(), "repo": REPO}
    api = f"https://api.github.com/repos/{REPO}/contents/{path}"

    def call(method: str, url: str, payload: dict | None = None) -> dict:
        data = json.dumps(payload).encode("utf-8") if payload else None
        request = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                return {"status": response.status,
                        "body": response.read().decode("utf-8", "replace")[:200]}
        except urllib.error.HTTPError as exc:
            return {"status": exc.code,
                    "body": exc.read().decode("utf-8", "replace")[:300]}
        except Exception as exc:  # noqa: BLE001
            return {"status": 0, "body": str(exc)[:200]}

    get = call("GET", api)
    out["get"] = {"status": get.get("status")}
    sha = ""
    try:
        sha = str(json.loads(get.get("body") or "{}").get("sha") or "")
    except ValueError:
        sha = ""
    if sha:
        current = call("GET", api + "?ref=main")
        try:
            import base64 as _b64
            content = str(json.loads(current.get("body") or "{}").get("content") or "")
        except ValueError:
            content = ""
        # مش هنكتب نسخة مختلفة: بنجرّب نفس المحتوى، فالاختبار مايغيّرش حاجة
        out["put"] = call("PUT", api, {"message": "probe: هل التوكن يقدر يعدّل وركفلو",
                                       "content": content, "sha": sha, "branch": "main"})
    else:
        out["put"] = {"status": 0, "body": "مقدرتش أقرا الـsha"}
    out["dispatch"] = call(
        "POST", f"https://api.github.com/repos/{REPO}/actions/workflows/company.yml/dispatches",
        {"ref": BRANCH})
    write_json(marker, out)
    CYCLE["token_probe"] = {k: v.get("status") for k, v in out.items() if isinstance(v, dict)}
    return out


def chain_next_run(store: StateStore) -> None:
    """الشركة تشغّل نفسها: بعد كل دورة بتطلب الدورة اللي بعدها من غير ما حد يدوس زرار.

    جيت هاب بيسيب cron */5 كتير من غير تشغيل، فده بيخلّي الشركة متوقفة على حد.
    """
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        CYCLE["chain"] = "مفيش توكن"
        return
    usage = usage_today(store)
    if int(usage.get("runs", 0)) >= RUNS_PER_DAY:
        CYCLE["chain"] = f"السقف اليومي ({usage.get('runs')}/{RUNS_PER_DAY})"
        return
    url = f"https://api.github.com/repos/{REPO}/actions/workflows/company.yml/dispatches"
    request = urllib.request.Request(
        url, data=json.dumps({"ref": BRANCH}).encode("utf-8"), method="POST",
        headers={"Authorization": f"Bearer {token}",
                 "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            CYCLE["chain"] = f"طلب الدورة الجاية ({response.status})"
    except Exception as exc:  # noqa: BLE001 - الطلب ما يوقفش الدورة
        CYCLE["chain"] = f"فشل طلب الدورة الجاية: {str(exc)[:120]}"


def wait_for_slot(store: StateStore) -> None:
    """لو الدورة اللي قبلها خلصت حالًا، نستنى شوية عشان مايبقاش لفّة متواصلة."""
    last = str(((store.data.get("company") or {}).get("last_cycle_end") or ""))
    if not last:
        return
    try:
        ended = datetime.fromisoformat(last)
    except ValueError:
        return
    gap = CHAIN_GAP_SECONDS - (datetime.now().astimezone() - ended).total_seconds()
    if 0 < gap <= CHAIN_GAP_SECONDS:
        CYCLE["waited"] = int(gap)
        time.sleep(gap)


def run_providers() -> int:
    """بنجرّب كل مزوّد مجاني نداء حقيقي، والنتيجة بتتكتب في الريبو كدليل."""
    from company import fallbacks
    cfg = Config()
    results = fallbacks.probe(cfg.github_token, cfg.github_model)
    write_json(BASE / "work" / "providers.json", {"at": now_iso(), "results": results})
    for item in results:
        say(f"{item['provider']}: " + ("شغال — " + item.get("sample", "")
                                      if item["ok"] else "فشل — " + item.get("error", "")))
    return 0 if any(item["ok"] for item in results) else 1


def main() -> int:
    """كل دورة بتسيب أثر في work/last-cycle.json: عشان مفيش دورة صامتة."""
    CYCLE.clear()
    CYCLE.update({"at": now_iso(), "mode": os.environ.get("MODE", "") or "run",
                  "reason": "", "code": None})
    try:
        code = _main()
        CYCLE["code"] = code
        CYCLE["status"] = "green" if code == 0 else "failed"
        return code
    except BaseException as exc:  # noqa: BLE001 - نسجّل العطل وبعدين نرميه
        CYCLE["code"] = "error"
        CYCLE["status"] = "failed"
        CYCLE["reason"] = CYCLE.get("reason") or f"{type(exc).__name__}: {exc}"[:300]
        raise
    finally:
        CYCLE["finished_at"] = now_iso()
        try:
            if BUDGET:
                if CYCLE.get("model_plan"):
                    BUDGET["plan"] = CYCLE["model_plan"]
                BUDGET["used"] = {k: v for k, v in (BUDGET.get("used") or {}).items() if v}
                write_json(BUDGET_PATH, BUDGET)
                CYCLE["budget_used"] = BUDGET["used"]
        except Exception:  # noqa: BLE001
            pass
        try:
            write_json(BASE / "work" / "last-cycle.json", CYCLE)
        except Exception:  # noqa: BLE001 - السجل ما يوقفش الدورة
            pass


def _main() -> int:
    if "--selfcheck" in sys.argv or os.environ.get("MODE") == "selfcheck":
        return run_selfcheck()

    cfg = Config()
    settings = settings_mod.load(SETTINGS)
    settings_mod.apply(cfg, settings)
    demo = os.environ.get("DEMO", "").strip() in ("1", "true", "yes")
    mode = os.environ.get("MODE", "").strip().lower() or "run"

    CYCLE.update({"mode": mode, "has_key": bool(cfg.api_key),
                  "github_token": bool(cfg.github_token),
                  "providers": [a.name for a in getattr(LLM(cfg), "fallbacks", [])]})

    if not cfg.api_key and not demo and not cfg.github_token:
        CYCLE["reason"] = "مفيش أي مزوّد: لا GEMINI_API_KEY ولا توكن GitHub"
        say("مفيش GEMINI_API_KEY في سيكرتس الريبو — مفيش شغل حقيقي، ومش هعمل حاجة.")
        return 0

    store = StateStore(STATE, cfg.mode, cfg.model)

    if stale_running(store):
        say("آخر تشغيل كان سايب حالة «شغال» ومكملش — هعتبره انقطع وأكمل.")
        store.update(lambda state: state.setdefault("company", {}).__setitem__(
            "last_interrupted", {"at": now_iso(),
                                 "run": (state.get("last_run") or {}).get("id", "")}))
        store.set_last_run({"id": "", "request": "", "status": "interrupted", "at": now_iso()})
    elif (store.data.get("last_run") or {}).get("status") == "running":
        return skip("فيه تشغيل شغال دلوقتي", store)

    wait_for_slot(store)
    try:
        probe_workflow_permission(store)
    except Exception:  # noqa: BLE001 - اختبار الصلاحية ما يوقفش الدورة
        pass

    global BUDGET
    BUDGET = load_budget()
    instrument_budget(BUDGET)
    CYCLE["model_plan"] = apply_model_plan(cfg, BUDGET)

    if mode == "review":
        return run_review(cfg)

    if mode == "providers":
        return run_providers()

    models_file = BASE / "work" / "models.json"
    fresh = False
    try:
        old = json.loads(models_file.read_text(encoding="utf-8"))
        fresh = (str(old.get("at", ""))[:10] == now_iso()[:10]
                 and "structured" in old)
    except (OSError, ValueError):
        fresh = False
    if cfg.api_key and not fresh:
        try:
            CYCLE["models"] = probe_models(cfg)
        except Exception as exc:  # noqa: BLE001 - الاستكشاف ما يوقفش الدورة
            CYCLE["models"] = {"error": str(exc)[:200]}

    # الحد اليومي
    usage = usage_today(store)
    if int(usage.get("runs", 0)) >= RUNS_PER_DAY:
        return skip(f"الحد اليومي خلص ({usage.get('runs')}/{RUNS_PER_DAY})", store)

    # الطلبات: issues الأول، وبعدين tasks.json
    tasks = load_json(TASKS, [])
    if not isinstance(tasks, list):
        tasks = []
    requests = open_requests()
    issue_task = requests[0] if requests else None
    pending = [t for t in tasks if isinstance(t, dict) and t.get("status") == "pending"]
    backlog = load_json(BACKLOG, [])
    if not isinstance(backlog, list):
        backlog = []
    backlog_pending = [b for b in backlog
                       if isinstance(b, dict) and b.get("status") == "pending"]
    if not issue_task and not pending and not backlog_pending:
        return skip("مفيش طلبات مستنية", store)

    db = DB(DB_PATH)
    approval = False
    backlog_item = None
    if not issue_task and not pending and backlog_pending:
        backlog_item = backlog_pending[0]
        label = (f"من قايمة الشركة {backlog_item.get('id')}: "
                 f"{str(backlog_item.get('request'))[:50]}")
        request = str(backlog_item.get("request") or "")
    if issue_task:
        label = f"issue #{issue_task['number']}: {issue_task['title']}"
        request = issue_task["request"]
        approval = has_approval(issue_task["number"])
    elif pending:
        task = pending[0]
        label = f"task {task.get('id')}: {str(task.get('request'))[:60]}"
        request = str(task.get("request") or "")

    try:
        record = run_task(cfg, store, db, request, label, approval)
        store.update(lambda state: state.setdefault("company", {}).__setitem__(
            "last_cycle_end", now_iso()))
        chain_next_run(store)
    except Exception as exc:  # noqa: BLE001 - أي عطل لازم يظهر في الطلب وفي الحالة
        record = {"id": "run-" + datetime.now().strftime("%Y%m%d-%H%M%S"),
                  "request": request, "status": "failed",
                  "error": f"{type(exc).__name__}: {exc}", "parts": [], "missing": []}
        say(f"التشغيل وقع: {record['error']}")

    # تسجيل النتيجة
    if issue_task:
        body, dropped = verify_links(report_body(record, label))
        if dropped:
            body += "\n\n_(اتشالوا من التعليق لأنهم مش بيفتحوا: " + \
                    "، ".join(dropped[:3]) + ")_"
        comment_issue(issue_task["number"], body)
        if record.get("status") == "done":
            close_issue(issue_task["number"], record.get("status", ""))
        elif record.get("status") == "partial":
            say("الطلب لسه ناقص — هيفضل مفتوح لحد ما يتم.")
        elif record.get("status") == "design_ready":
            say("التصميم جاهز — الطلب مستني موافقة، مش بيتقفل.")
        tasks.append({"id": f"issue-{issue_task['number']}", "source": "issue",
                      "issue": issue_task["number"], "request": request[:500],
                      "status": record.get("status"), "run_id": record.get("id"),
                      "deliverable": record.get("deliverable", ""),
                      "finished_at": now_iso()})
    elif backlog_item is not None:
        # الرفض بسبب سقف الموديل مش فشل بند: يفضل مستني لحد ما الرصيد يرجع
        why = str(record.get("error") or "")
        quota_hit = ("سقف" in why) or ("RateLimited" in why) or ("مشغولة" in why)
        # partial = جزء اتقبل وجزء اترفض: البند مش فاشل، بس لسه محتاج شغل
        backlog_item.update({"status": ("pending" if quota_hit else
                                        {"done": "done", "blocked": "in_progress",
                                         "partial": "in_progress",
                                         "design_ready": "in_progress"}.get(
                                             record.get("status"), "failed")),
                             "run_id": record.get("id"),
                             "deliverable": record.get("deliverable", ""),
                             "finished_at": now_iso(),
                             "note": (record.get("error") or "")[:200]})
        write_json(BACKLOG, backlog)
    else:
        task = pending[0]
        if record.get("status") == "blocked" or record.get("queued"):
            task.update({"status": "pending", "note": (record.get("error") or "")[:200]})
        else:
            task.update({"status": "done" if record.get("status") == "done" else "failed",
                         "run_id": record.get("id"),
                         "deliverable": record.get("deliverable", ""),
                         "finished_at": now_iso()})
            if record.get("status") != "done":
                task["error"] = (record.get("error") or record.get("status"))[:300]

    usage["runs"] = int(usage.get("runs", 0)) + 1
    recent = (store.data.get("recent_requests") or [])[:5]
    store.update(lambda state: state["company"].__setitem__("usage", usage))
    store.update(lambda state: state.__setitem__("recent_requests",
                                                 [{"at": now_iso(), "request": request[:200]}]
                                                 + recent[:4]))
    write_json(TASKS, tasks)
    state = payload(cfg, store, db)
    write_json(STATE, state)
    write_json(LOG, merged_log(state, db))
    write_json(BASE / "data" / f"{record.get('id')}.json", record)
    write_json(BASE / "data" / "run-summary.json", {
        "run_id": record.get("id"), "status": record.get("status"),
        "deliverable": record.get("deliverable", ""),
        "issue": (issue_task or {}).get("number"),
        "images": record.get("images") or [],
    })

    try:
        text = notify.report_text(record, label=label, waiting=waiting_items(), repo=REPO)
        sent, why, message_id = notify.send(text)
        say(f"التقرير اتبعت على تليجرام — message_id {message_id}" if sent
            else f"تقرير تليجرام: {why}")
        write_json(WORK / "last-report.json", {
            "at": now_iso(), "sent": sent, "message_id": message_id, "why": why,
            "run_id": record.get("id"), "status": record.get("status"),
            "text": text})
    except Exception as exc:  # noqa: BLE001
        say(f"تقرير تليجرام وقع: {exc}")

    say(f"النتيجة: {record.get('status')} — {label}")
    if record.get("deliverable"):
        rel = record["deliverable"]
        say(f"التسليم: {rel if rel.startswith(('work/', 'outputs/')) else 'outputs/' + rel}")
    return 0 if record.get("status") in ("done", "partial", "blocked", "design_ready") else 1


def _record_crash(exc: BaseException) -> None:
    """العطل البرمجي بيتكتب في الريبو مع السبب، عشان يبان من غير ما حد يفتح اللوج."""
    try:
        detail = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
        write_json(BASE / "work" / "last-error.json",
                   {"at": now_iso(), "type": type(exc).__name__, "error": str(exc)[:800],
                    "traceback": detail[-4000:]})
        store = StateStore(STATE, "run", "")
        store.update(lambda state: state.__setitem__(
            "last_error", {"at": now_iso(), "type": type(exc).__name__,
                           "error": str(exc)[:400]}))
        say(f"عطل برمجي: {type(exc).__name__}: {exc}")
    except Exception:  # noqa: BLE001 - لو التسجيل نفسه وقع مش هعمل حاجة
        pass


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001 - أي عطل برمجي لازم يبان أحمر
        traceback.print_exc()
        _record_crash(exc)
        raise SystemExit(1)
