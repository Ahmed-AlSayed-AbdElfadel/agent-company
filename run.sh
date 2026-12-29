#!/usr/bin/env bash
# تشغيل شركة الوكلاء محليًا من غير GitHub Actions.
#
# الاستخدام:
#   GEMINI_API_KEY=... ./run.sh            # دورة واحدة
#   GEMINI_API_KEY=... ./run.sh review     # المراجعة اليومية
#   ./run.sh selfcheck                     # اختبارات بس (مش محتاجة مفتاح)
#
# المفتاح: حطّه في متغير GEMINI_API_KEY أو في ملف .env جنب السكربت.
set -uo pipefail

cd "$(dirname "$0")"

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi

MODE_ARG="${1:-run}"

if ! command -v python3 >/dev/null 2>&1; then
  echo "محتاج python3 على الجهاز."
  exit 1
fi

case "$MODE_ARG" in
  selfcheck) MODE=selfcheck ;;
  review) MODE=review ;;
  run|"") MODE=run ;;
  *) echo "استخدم: ./run.sh [run|review|selfcheck]"; exit 2 ;;
esac

if [ "$MODE" != "selfcheck" ] && [ -z "${GEMINI_API_KEY:-}" ]; then
  echo "مفيش GEMINI_API_KEY — حطّه في البيئة أو في .env، أو شغّل ./run.sh selfcheck."
  exit 1
fi

# نفس متغيرات بيئة التشغيل اللي في GitHub Actions، بنفس القيود
export MODE
export RUNS_PER_DAY="${RUNS_PER_DAY:-40}"
export RUN_TIMEOUT="${RUN_TIMEOUT:-240}"
export MODEL_LADDER="${MODEL_LADDER:-gemini-3.5-flash-lite,gemini-3.1-flash-lite,gemini-3.5-flash,gemini-3.1-flash,gemini-2.5-flash}"

echo "== شركة الوكلاء: وضع $MODE =="
python3 publish.py
code=$?

echo "== خلصت (exit $code) =="
echo "النتيجة في: state.json و outputs/ و work/ و data/run-summary.json"
exit $code
