#!/usr/bin/env python3
"""مقایسهٔ محلی پاس اول (A) با ممیزی‌های پاس دوم/سوم (B/C) — فقط از کش‌های موجود، بدون شبکه.
خروجی: سؤالاتی که شباهت متنشان زیر آستانه است (کاندیدای خطای رونویسی)."""
import difflib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "db"
A = ROOT / "scripts" / "ocr-cache"
B = ROOT / "scripts" / "ocr-cacheB"
C = ROOT / "scripts" / "ocr-cacheC"
THRESH = 0.985


def sim(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b).ratio()


def main():
    total_flagged = 0
    for exam_dir in sorted(A.iterdir()):
        exam_id = exam_dir.name
        flagged = []
        for ckA in sorted(exam_dir.glob("idx-*.json")):
            i = int(ckA.stem.split("-")[1])
            qsA = {q["n"]: q for q in json.loads(ckA.read_text(encoding="utf-8"))}
            for tag, cache in (("B", B), ("C", C)):
                ck = cache / exam_id / ckA.name
                if not ck.exists():
                    continue
                try:
                    qsB = {q["n"]: q for q in json.loads(ck.read_text(encoding="utf-8"))}
                except Exception as e:
                    flagged.append((i, tag, "?", f"badjson {e}"))
                    continue
                for n, b in qsB.items():
                    a = qsA.get(n)
                    if not a:
                        continue
                    rs = sim(a["stem"], b["stem"])
                    opt_sims = [sim(x, y) for x, y in zip(a["opts"], b["opts"])] if len(a["opts"]) == len(b["opts"]) else [0]
                    worst = min(opt_sims)
                    if rs < THRESH or worst < THRESH:
                        flagged.append((i, tag, n, f"stem={rs:.3f} worstOpt={worst:.3f}"))
                        # جزئیات برای بررسی دستی
                        detail = {"exam": exam_id, "page": i + 1, "n": n, "tag": tag,
                                  "A": {"stem": a["stem"], "opts": a["opts"]},
                                  "B": {"stem": b["stem"], "opts": b["opts"]}}
                        out = ROOT / "scripts" / "audit-diff" / f"{exam_id}-p{i+1:02d}-q{n}-{tag}.json"
                        out.parent.mkdir(parents=True, exist_ok=True)
                        out.write_text(json.dumps(detail, ensure_ascii=False, indent=1), encoding="utf-8")
        nA = len(list(exam_dir.glob("idx-*.json")))
        nB = len(list((B / exam_id).glob("idx-*.json"))) if (B / exam_id).exists() else 0
        nC = len(list((C / exam_id).glob("idx-*.json"))) if (C / exam_id).exists() else 0
        print(f"{exam_id}: pagesA={nA} B={nB} C={nC} flagged={len(flagged)}")
        total_flagged += len(flagged)
    print(f"=== total flagged: {total_flagged}")


if __name__ == "__main__":
    sys.exit(main())
