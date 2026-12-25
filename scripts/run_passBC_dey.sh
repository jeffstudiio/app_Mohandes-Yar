#!/bin/bash
# درایور پاس B یا C (تفکری) برای آزمون‌های دی — هر آزمون تا اتمام؛ مقاوم به قطعی.
# args: $1 = pass letter (B|C), $2 = overall budget seconds (default 4700)
cd /home/z/my-project
PASS=${1:-B}
# فهرست داینامیک: همهٔ آزمون‌های period=دی از آرشیو رسمی (۱۶ آزمون)
DEY_IDS=($(python3 -c "import json;print(' '.join(e['id'] for e in json.load(open('db/official-exams.json'))['exams'] if e.get('period')=='دی'))"))
END=$(( $(date +%s) + ${2:-4700} ))
SCRIPT=scripts/ocr_exam_passB.py
[ "$PASS" = "C" ] && SCRIPT=scripts/ocr_exam_passC.py
CACHE_DIR=scripts/ocr-cacheB
[ "$PASS" = "C" ] && CACHE_DIR=scripts/ocr-cacheC

pending() {
python3 - "$1" "$CACHE_DIR" <<'EOF'
import json, pathlib, sys
eid, cache = sys.argv[1], sys.argv[2]
arch = json.loads(pathlib.Path('db/official-exams.json').read_text(encoding='utf-8'))
ex = {e['id']: e for e in arch['exams']}[eid]
n = len(ex['paperPages'])
miss = [i + 1 for i in range(n) if not pathlib.Path(f'{cache}/{eid}/idx-{i:02d}.json').exists()]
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
  if [ -z "$NEXT" ]; then echo "ALL-PAGES-DONE-$PASS"; break; fi
  echo "== پاس $PASS $NEXT: $NP صفحه باقی‌مانده (بودجهٔ باقی: ${REMAIN}s)"
  B=$(( REMAIN - 20 ))
  python3 $SCRIPT --only "$NEXT" --budget $B 2>&1 | grep -vE "^\[retry" | tail -3
done

echo "== وضعیت نهایی پاس $PASS:"
for id in "${DEY_IDS[@]}"; do
  echo "  $id: $(pending "$id")"
done
