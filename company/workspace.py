"""مساحة الشغل: كل جزء بياخد فولدر لوحده، وكل ملف ليه وظيفة واحدة ومحددة.

القواعد اللي الشغل ماشي عليها (من أحمد):
- فولدر كبير (work/) جواه فولدرات مشاريع، جوه كل واحد فولدر لكل جزء، وجوه الفولدر ملفات.
- ملف واحد = جزء واحد. مفيش ملف بيلم أكتر من جزء.
- الفولدرات ثابتة ومش بتتغير. اللي بيتغير هو الملف بتاع الجزء بس.
- أي تعديل على جزء = إعادة كتابة ملفه هو بس، من غير ما نلمس باقي الشغل.
- INDEX.json بيمشي على كل فولدر وملف ويقول وظيفته، وINDEX.md نسخة تتفقرا.
- CHANGELOG.md بيسجل كل تغيير: إيه اللي اتغير وليه.
- كل ملف جزء معاه test_part.py صغير بيتشغّل لوحده.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

INDEX_NAME = "INDEX.json"
INDEX_MD = "INDEX.md"
CHANGELOG = "CHANGELOG.md"

FILE_ROLES = {
    "part.md": "التسليم نفسه — المحتوى اللي بيتقرا",
    "part.spec.json": "مواصفة الجزء: معايير القبول والنوع واللغة",
    "part.meta.json": "حالة الجزء: مين عمله، المحاولات، نتيجة المراجعة",
    "test_part.py": "اختبار صغير للجزء ده لوحده — بيرجع 0 لو عدّى",
}

TEST_TEMPLATE = '''#!/usr/bin/env python3
"""اختبار الجزء {part_id} — بيشغّل بوابات الفحص على الملف بتاعه بس.

    python3 {rel}/test_part.py
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("AGENT_COMPANY_ROOT") or HERE)
while ROOT != ROOT.parent and not (ROOT / "company" / "gate.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))

from company import gate  # noqa: E402


def main() -> int:
    spec = json.loads((HERE / "part.spec.json").read_text(encoding="utf-8"))
    text = (HERE / "part.md").read_text(encoding="utf-8")
    issues = gate.check_output(spec, text)
    blocking = gate.blocking(issues)
    for issue in issues:
        print(("FAIL " if issue.severity == "block" else "WARN ") + issue.code + ": " + issue.message)
    print("{{}} مشكلة حاجبة في {part_id}".format(len(blocking)))
    return 1 if blocking else 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def now_iso() -> str:
    return datetime.now().astimezone().replace(microsecond=0).isoformat()


def request_hash(request: str) -> str:
    return hashlib.sha1((request or "").strip().encode("utf-8")).hexdigest()[:12]


def _ascii_slug(text: str, limit: int = 24) -> str:
    ascii_only = re.sub(r"[^A-Za-z0-9]+", "-", text or "").strip("-").lower()
    return ascii_only[:limit].strip("-")


def project_id(request: str, title: str = "") -> str:
    slug = _ascii_slug(title) or _ascii_slug(request) or "project"
    return f"proj-{slug}-{request_hash(request)[:6]}"


class WorkSpace:
    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.index_path = self.root / INDEX_NAME
        self.index = self._load_index()

    # ------------------------------------------------------------------ الفهرس
    def _load_index(self) -> dict:
        try:
            data = json.loads(self.index_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("projects"), dict):
                return data
        except (OSError, ValueError):
            pass
        return {"projects": {}, "updated_at": now_iso()}

    def project(self, request: str, title: str = "") -> dict:
        """فولدر المشروع ثابت: نفس الطلب بيرجع لنفس الفولدر، مش بيعمل واحد جديد."""
        key = request_hash(request)
        for slug, project in self.index["projects"].items():
            if project.get("request_hash") == key:
                return {"slug": slug, **project}
        slug = project_id(request, title)
        base, counter = slug, 2
        while slug in self.index["projects"]:
            slug = f"{base}-{counter}"
            counter += 1
        self.index["projects"][slug] = {
            "title": (title or request.strip().splitlines()[0])[:120],
            "request": request.strip()[:2000],
            "request_hash": key,
            "created_at": now_iso(),
            "parts": {},
        }
        return {"slug": slug, **self.index["projects"][slug]}

    def design_state(self, slug: str) -> dict:
        return (self.index["projects"].get(slug) or {}).get("design") or {}

    def set_design(self, slug: str, data: dict) -> None:
        self.index["projects"].setdefault(slug, {}).setdefault("parts", {})
        self.index["projects"][slug]["design"] = {**data, "at": now_iso()}
        self.index_path.write_text(json.dumps(self.index, ensure_ascii=False, indent=2) + "\n",
                                   encoding="utf-8")

    def write_design(self, slug: str, markdown: str, spec: dict) -> str:
        """ملف التصميم: فولدر واحد ثابت للمشروع، والملف بيتغيّر بس لما التصميم يتغيّر."""
        folder = self.root / slug / "design"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "design.md").write_text(markdown.rstrip() + "\n", encoding="utf-8")
        (folder / "design.spec.json").write_text(
            json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return f"work/{slug}/design/design.md"

    # ------------------------------------------------------------------ كتابة جزء
    def write_part(self, slug: str, part: dict, text: str, meta: dict) -> dict:
        """بيكتب ملفات الجزء ده بس. أي جزء تاني مش بيتلمس."""
        folder = self.root / slug / str(part.get("id") or "part")
        folder.mkdir(parents=True, exist_ok=True)
        spec = {k: part.get(k) for k in ("id", "title", "kind", "lang", "min_items",
                                         "acceptance", "brief", "run_tests")}
        files = {
            "part.md": text.rstrip() + "\n",
            "part.spec.json": json.dumps(spec, ensure_ascii=False, indent=2) + "\n",
            "part.meta.json": json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
            "test_part.py": TEST_TEMPLATE.format(
                part_id=part.get("id") or "part",
                rel=f"work/{slug}/{part.get('id')}"),
        }
        changed = []
        for name, body in files.items():
            path = folder / name
            old = path.read_text(encoding="utf-8") if path.exists() else None
            if old != body:
                path.write_text(body, encoding="utf-8")
                changed.append(name)
        entry = {
            "title": part.get("title"),
            "agent": meta.get("seat"),
            "dept": part.get("dept"),
            "kind": part.get("kind"),
            "status": meta.get("verdict"),
            "files": {name: FILE_ROLES[name] for name in files},
            "test": f"{slug}/{part.get('id')}/test_part.py",
            "updated_at": now_iso(),
        }
        self.index["projects"][slug].setdefault("parts", {})[str(part.get("id"))] = entry
        return {"folder": f"{slug}/{part.get('id')}", "changed": changed}

    # ------------------------------------------------------------------ الخاتمة
    def save(self, events: list[dict]) -> None:
        self.index["updated_at"] = now_iso()
        self.index_path.write_text(json.dumps(self.index, ensure_ascii=False, indent=2) + "\n",
                                   encoding="utf-8")
        (self.root / INDEX_MD).write_text(self.render_index_md(), encoding="utf-8")
        self.append_changelog(events)

    def render_index_md(self) -> str:
        lines = ["# فهرس الشغل", "",
                 "كل فولدر وكل ملف ووظيفته. الفهرس بيتولّد من INDEX.json — متعدّلوش بإيد.",
                 ""]
        for slug, project in sorted(self.index["projects"].items()):
            lines += [f"## {slug} — {project.get('title')}", "",
                      f"الطلب: {project.get('request', '')[:200]}", "",
                      "| الجزء | الفولدر | الوكيل | الحالة | ملفات | اختبار |",
                      "|-------|---------|--------|--------|-------|--------|"]
            for pid, part in sorted((project.get("parts") or {}).items()):
                files = "، ".join(sorted((part.get("files") or {}).keys()))
                lines.append(f"| {part.get('title')} | {slug}/{pid} | {part.get('agent')} "
                             f"| {part.get('status')} | {files} | {part.get('test')} |")
            lines.append("")
        lines += ["## وظيفة كل ملف", ""]
        for name, role in FILE_ROLES.items():
            lines.append(f"- `{name}` — {role}")
        return "\n".join(lines) + "\n"

    def append_changelog(self, events: list[dict]) -> None:
        path = self.root / CHANGELOG
        header = ("# سجل التغييرات\n\n"
                  "| الوقت | المشروع | الجزء | الملف | التغيير | ليه |\n"
                  "|-------|---------|-------|-------|---------|-----|\n")
        if not path.exists():
            path.write_text(header, encoding="utf-8")
        elif not path.read_text(encoding="utf-8").strip():
            path.write_text(header, encoding="utf-8")
        rows = []
        for event in events:
            rows.append("| {at} | {project} | {part} | {file} | {what} | {why} |".format(
                at=event.get("at", now_iso()), project=event.get("project", ""),
                part=str(event.get("part", "")).replace("|", "/"),
                file=event.get("file", ""), what=str(event.get("what", "")).replace("|", "/"),
                why=str(event.get("why", "")).replace("|", "/")[:160]))
        if rows:
            with path.open("a", encoding="utf-8") as handle:
                handle.write("\n".join(rows) + "\n")
