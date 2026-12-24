#!/bin/bash
# زنجیرهٔ کامل رونویسی ۹ آزمون دی: پاس A → پاس B → پاس C → reconcile → گزارش
# هر مرحله تا اتمام؛ بودجهٔ کلی بین مراحل تقسیم می‌شود. مقاوم به قطعی (چک‌پوینت).
cd /home/z/my-project
TOTAL=${1:-12000}
START=$(date +%s)
END=$(( START + TOTAL ))

wait_budget_left() {
  local L=$(( END - $(date +%s) ))
  echo $L
}

echo "=== مرحلهٔ ۱: پاس A"
while true; do
  L=$(wait_budget_left); [ $L -le 60 ] && { echo BUDGET-UP; exit 0; }
  OUT=$(bash scripts/run_passA_dey2.sh $L 2>&1 | tail -12)
  echo "$OUT"
  echo "$OUT" | grep -q "ALL-PAGES-DONE" && break
done

echo "=== مرحلهٔ ۲: پاس B"
while true; do
  L=$(wait_budget_left); [ $L -le 60 ] && { echo BUDGET-UP; exit 0; }
  OUT=$(bash scripts/run_passBC_dey.sh B $L 2>&1 | tail -12)
  echo "$OUT"
  echo "$OUT" | grep -q "ALL-PAGES-DONE-B" && break
done

echo "=== مرحلهٔ ۳: پاس C"
while true; do
  L=$(wait_budget_left); [ $L -le 60 ] && { echo BUDGET-UP; exit 0; }
  OUT=$(bash scripts/run_passBC_dey.sh C $L 2>&1 | tail -12)
  echo "$OUT"
  echo "$OUT" | grep -q "ALL-PAGES-DONE-C" && break
done

echo "=== مرحلهٔ ۴: reconcile سه‌پاسه (۲۵ آزمون)"
python3 scripts/reconcile_questions.py 2>&1 | tail -30
echo "=== مرحلهٔ ۵: audit سه‌پاسه (گزارش محلی)"
python3 scripts/audit_pass_local.py 2>&1 | tail -8 || true
echo "=== CHAIN-COMPLETE"
