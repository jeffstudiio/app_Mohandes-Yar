#!/bin/bash
# زنجیرهٔ رونویسی تایپی آزمون‌های آبان ۱۴۰۳: پاس A → reconcile → audit
# مقاوم به قطعی (چک‌پوینت هر صفحه در scripts/ocr-cache/<id>/) — ورودی: بودجه بر حسب ثانیه.
# args: $1 = overall budget seconds (default 10800)
cd /home/z/my-project
TOTAL=${1:-10800}
START=$(date +%s)
END=$(( START + TOTAL ))

wait_budget_left() {
  local L=$(( END - $(date +%s) ))
  echo $L
}

ABAN_IDS=($(python3 -c "import json;print(' '.join(e['id'] for e in json.load(open('db/official-exams.json'))['exams'] if e.get('period')=='آبان'))"))
echo "== زنجیرهٔ آبان: ${#ABAN_IDS[@]} آزمون: ${ABAN_IDS[*]}"

echo "=== مرحلهٔ ۱: پاس A (رونویسی پایه)"
while true; do
  L=$(wait_budget_left); [ $L -le 60 ] && { echo BUDGET-UP; exit 0; }
  # اولین آزمونی که صفحهٔ باقی‌مانده دارد
  NEXT=""
  for id in "${ABAN_IDS[@]}"; do
    NP=$(python3 - "$id" <<'PYEOF'
import json, pathlib, sys
eid = sys.argv[1]
arch = json.loads(pathlib.Path('db/official-exams.json').read_text(encoding='utf-8'))
ex = {e['id']: e for e in arch['exams']}[eid]
n = len(ex['paperPages'])
miss = [i for i in range(n) if not pathlib.Path(f'scripts/ocr-cache/{eid}/idx-{i:02d}.json').exists()]
print(len(miss))
PYEOF
)
    if [ "$NP" != "0" ]; then NEXT=$id; break; fi
  done
  if [ -z "$NEXT" ]; then echo "ALL-PAGES-DONE-A"; break; fi
  echo "== $NEXT: $NP صفحه باقی‌مانده (بودجهٔ باقی: ${L}s)"
  B=$(( L - 20 ))
  python3 scripts/ocr_exam_questions.py --only "$NEXT" --budget $B 2>&1 | grep -vE "^\[retry" | tail -4
done

echo "=== مرحلهٔ ۲: reconcile (ساخت/به‌روزرسانی فایل‌های تایپی از کش)"
python3 scripts/reconcile_questions.py 2>&1 | tail -25

echo "=== مرحلهٔ ۳: audit محلی"
python3 scripts/audit_pass_local.py 2>&1 | tail -8 || true

echo "== وضعیت نهایی:"
python3 - <<'PYEOF'
import json, pathlib
arch = json.loads(pathlib.Path('db/official-exams.json').read_text(encoding='utf-8'))
for e in arch['exams']:
    if e.get('period') != 'آبان':
        continue
    eid = e['id']
    n = len(e['paperPages'])
    miss = sum(1 for i in range(n) if not pathlib.Path(f'scripts/ocr-cache/{eid}/idx-{i:02d}.json').exists())
    has_q = pathlib.Path(f'db/exam-questions/{eid}.json').exists()
    print(f"  {eid}: cache {n - miss}/{n} pages · typed file: {has_q}")
PYEOF
echo "=== CHAIN-COMPLETE-ABAN"
