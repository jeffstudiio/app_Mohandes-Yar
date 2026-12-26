#!/bin/bash
# دیپلوی از پنل مدیریت: کامیت + پوش → GitHub Actions بیلد استاتیک و انتشار می‌کند
cd /home/z/my-project
MSG=${1:-"admin panel update"}
echo "=== deploy start $(date '+%F %T')"
git add -A
if git diff --cached --quiet; then
  echo "NOTHING-TO-COMMIT"
else
  git commit -m "$MSG" || echo "COMMIT-FAIL"
fi
if git push origin main; then
  echo "DEPLOY-OK"
else
  echo "DEPLOY-FAIL"
fi
echo "LOCAL:  $(git rev-parse HEAD)"
echo "REMOTE: $(git ls-remote origin refs/heads/main | cut -f1)"
echo "=== deploy end $(date '+%F %T')"
