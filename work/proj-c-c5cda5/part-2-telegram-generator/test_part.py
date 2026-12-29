#!/usr/bin/env python3
"""اختبار الجزء part-2-telegram-generator — بيشغّل بوابات الفحص على الملف بتاعه بس.

    python3 work/proj-c-c5cda5/part-2-telegram-generator/test_part.py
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
    print("{} مشكلة حاجبة في part-2-telegram-generator".format(len(blocking)))
    return 1 if blocking else 0


if __name__ == "__main__":
    raise SystemExit(main())
