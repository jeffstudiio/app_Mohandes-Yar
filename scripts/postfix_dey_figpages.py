#!/usr/bin/env python3
"""اصلاح نگاشت صفحهٔ سؤال‌های شکل‌دار که صورتِ مسئله/شکلشان در صفحهٔ قبل است.
idempotent — پس از هر reconcile دوباره اجرا شود."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# {exam_id: {q_num: page_index_0based}}
FIXES = {
    "1404-dey-arch-supervision": {57: 14, 58: 14},  # شکل مسئلهٔ ۵۷/۵۸ در صفحهٔ ۱۵ (ایندکس ۱۴)
}


def fix(path: Path) -> bool:
    d = json.loads(path.read_text(encoding="utf-8"))
    qp = d.get("qPage") or {}
    changed = False
    for qn, pi in FIXES.get(d.get("examId", ""), {}).items():
        cur = qp.get(str(qn))
        if cur != pi:
            qp[str(qn)] = pi
            changed = True
    if changed:
        d["qPage"] = qp
        path.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return changed


def main():
    targets = [
        ROOT / "db" / "exam-questions",
        ROOT / "public" / "data" / "exam-questions",
    ]
    for t in targets:
        for eid in FIXES:
            f = t / f"{eid}.json"
            if f.exists():
                print(("FIXED " if fix(f) else "ok    ") + str(f.relative_to(ROOT)))


if __name__ == "__main__":
    main()
