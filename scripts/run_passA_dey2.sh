#!/bin/bash
# درایور پاس A/B/C رونویسی آزمون‌های دی — هر آزمون تا اتمام کامل؛ چک‌پوینت مقاوم به قطعی.
# args: $1 = overall budget seconds (default 4700)
cd /home/z/my-project
# فهرست داینامیک: همهٔ آزمون‌های period=دی از آرشیو رسمی (۱۶ آزمون)
DEY_IDS=($(python3 -c "import json;print(' '.join(e['id'] for e in json.load(open('db/official-exams.json'))['exams'] if e.get('period')=='دی'))"))
END=$(( $(date +%s) + ${1:-4700} ))

pending() {
python3 - "$1" <<'EOF'
import json, pathlib, sys
eid = sys.argv[1]
arch = json.loads(pathlib.Path('db/official-exams.json').read_text(encoding='utf-8'))
ex = {e['id']: e for e in arch['exams']}[eid]
n = len(ex['paperPages'])
miss = [i + 1 for i in range(n) if not pathlib.Path(f'scripts/ocr-cache/{eid}/idx-{i:02d}.json').exists()]
print(len(miss))
EOF
}

while true; do
  REMAIN=$(( END - $(date +%s) ))
  [ $REMAIN -le 30 ] && { echo "BUDGET-UP"; break; }
  NEXT=""
  for id in "${DEY_IDS[@]}"; do
    P=$(pending "$id")
    if [ "$P" != "0" ]; then NEXT=$id; NP=$P; break; fi
  done
  if [ -z "$NEXT" ]; then echo "ALL-PAGES-DONE"; break; fi
  echo "== $NEXT: $NP صفحه باقی‌مانده (بودجهٔ باقی: ${REMAIN}s)"
  B=$(( REMAIN - 20 ))
  python3 scripts/ocr_exam_questions.py --only "$NEXT" --budget $B 2>&1 | grep -vE "^\[retry" | tail -4
done

echo "== وضعیت نهایی پاس A:"
for id in "${DEY_IDS[@]}"; do
  echo "  $id: $(pending "$id")"
done
