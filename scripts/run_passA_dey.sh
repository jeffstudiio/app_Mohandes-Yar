#!/bin/bash
# درایور پاس A رونویسی ۹ آزمون دی — هر اجرا تا سقف زمانی پیش می‌رود؛ چک‌پوینت‌ها مقاوم به قطعی.
# مهم: همیشه با --only (درس آموختهٔ Task 49: اجرای بدون --only فایل‌های قدیمی schema2 را بازنویسی می‌کند)
cd /home/z/my-project
DEY_IDS=(1404-dey-civil-execution 1404-dey-civil-rehab 1404-dey-civil-design 1404-dey-civil-supervision 1404-dey-elec-execution 1404-dey-elec-design 1404-dey-elec-supervision 1404-dey-traffic 1404-dey-urban)
BUDGET_PER_EXAM=${1:-115}
END=$(( $(date +%s) + ${2:-540} ))
for id in "${DEY_IDS[@]}"; do
  REMAIN=$(( END - $(date +%s) ))
  [ $REMAIN -le 10 ] && { echo "TIME UP — دوباره اجرا کنید ($id باقی است)"; exit 0; }
  PEND=$(python3 - <<EOF
import json, pathlib
arch = json.loads(pathlib.Path('db/official-exams.json').read_text(encoding='utf-8'))
ex = {e['id']: e for e in arch['exams']}['$id']
n = len(ex['paperPages'])
miss = sum(1 for i in range(n) if not pathlib.Path(f'scripts/ocr-cache/$id/idx-{i:02d}.json').exists())
print(miss)
EOF
)
  echo "== $id: $PEND صفحه باقی‌مانده"
  if [ "$PEND" = "0" ]; then continue; fi
  B=$(( REMAIN < BUDGET_PER_EXAM ? REMAIN : BUDGET_PER_EXAM ))
  python3 scripts/ocr_exam_questions.py --only "$id" --budget $B 2>&1 | tail -6
done
echo "PASSES-DONE-CHECK:"
for id in "${DEY_IDS[@]}"; do
  PEND=$(python3 - <<EOF
import json, pathlib
arch = json.loads(pathlib.Path('db/official-exams.json').read_text(encoding='utf-8'))
ex = {e['id']: e for e in arch['exams']}['$id']
n = len(ex['paperPages'])
miss = sum(1 for i in range(n) if not pathlib.Path(f'scripts/ocr-cache/$id/idx-{i:02d}.json').exists())
print(miss)
EOF
)
  echo "  $id: $PEND"
done
