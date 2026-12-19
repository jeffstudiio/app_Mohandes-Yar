#!/bin/bash
# Atomic V3.1.1 commit: force-fix workflows → verify STAGED blobs → commit → push → verify remote
set -euo pipefail
cd /home/z/my-project

# 1) idempotent workflow fixes (last-line defense against worktree flakiness)
python3 - <<'PYEOF'
p = ".github/workflows/deploy-pages.yml"
s = open(p, encoding="utf-8").read()
if "branches: [main]" not in s:
    s = s.replace("branches: ain]", "branches: [main]")
if "gen_news.py" not in s:
    old = 'cp db/content.json db/regulations.json db/special-books.json public/data/ && ([ -f db/news.json ]'
    new = 'cp db/content.json db/regulations.json db/special-books.json public/data/ && python3 scripts/gen_news.py && ([ -f db/news.json ]'
    assert old in s, "stage pattern missing"
    s = s.replace(old, new)
assert "branches: [main]" in s and "gen_news.py" in s
open(p, "w", encoding="utf-8").write(s)
print("workflow content OK")
PYEOF

# 2) stage everything
git add -A

# 3) verify STAGED blobs (what will actually be committed)
echo "--- staged verification ---"
git show :.github/workflows/deploy-pages.yml | grep -q "branches: \[main\]" && echo "OK trigger [main] staged"
git show :.github/workflows/deploy-pages.yml | grep -q "gen_news.py" && echo "OK gen_news staged"
git show :.github/workflows/update-news.yml | grep -q "gh workflow run deploy-pages.yml" && echo "OK news dispatch staged"
git show :src/components/mhy/onboarding.tsx | grep -q "ویژه آزمون نظام مهندسی" && echo "OK badge staged"
git show :src/components/mhy/onboarding.tsx | grep -q "مشخصات خود را وارد کنید" && echo "OK title staged"
git show :src/components/mhy/onboarding.tsx | grep -q "ONB_GROUPS" && echo "OK spec table staged"
git show :src/components/mhy/shell.tsx | grep -q "setEntered(true)" && echo "OK login gate staged"
git show :src/lib/mhy/store.ts | grep -q "competencyLabels" && echo "OK store labels staged"
git show :src/components/mhy/settings.tsx | grep -q "V3.1.1" && echo "OK version staged"
git show :package.json | grep -q '"version": "3.1.1"' && echo "OK package staged"

# 4) commit + push + verify remote
git commit -m "feat(onboarding): V3.1.1 — login gate + 2-row disciplines + competency spec + ورود CTA

- badge «ویژه آزمون نظام مهندسی», title «مشخصات خود را وارد کنید», onboarding stats footer removed
- disciplines in 2 fixed rows: عمران/معماری/مکانیک/برق + شهرسازی/نقشه‌برداری/ترافیک
- competency spec: عمران اجرا/نظارت/محاسبات · معماری/مکانیک/برق اجرا/نظارت/طراحی · single «آزمون یکپارچه»
- CTA «ورود»; login screen on every app open with prefilled profile (session gate)
- store.competencyLabels for exact «رشته · صلاحیت» subtitle; finish() preserves exam target
- CI fix: deploy trigger «branches: ain]» → [main]; gen_news.py in deploy staging; news bot dispatches deploy
- version bump 3.1.1 (package.json + APP_VERSION)
- QA: qa_v31 (41 checks) / qa_onb_offline / qa_v3_static / qa_v3 — ALL PASS"
SHA=$(git rev-parse HEAD)
echo "COMMITTED: $SHA"
git push origin main
sleep 3
REMOTE=$(git ls-remote origin refs/heads/main | cut -f1)
echo "REMOTE: $REMOTE"
if [ "$SHA" = "$REMOTE" ]; then echo "REMOTE-VERIFY: OK"; else echo "REMOTE-VERIFY: MISMATCH"; exit 1; fi
