#!/usr/bin/env python3
"""پاس رونویسی سوم (با زنجیرهٔ فکری) برای ممیزی کیفیت پاس اول + گزارش تفاوت‌ها.

هر صفحهٔ هر آزمون دوباره با --thinking رونویسی می‌شود (کش جدا scripts/ocr-cacheC).
مقایسهٔ سؤال‌به‌سؤال با پاس A؛ تفاوت‌های معنادار گزارش و در pasB ذخیره می‌شود.
Usage: python3 scripts/ocr_exam_passB.py [--budget 500] [--only <examId>] [--diff-only]
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ocr_exam_questions import (  # noqa: E402
    CACHE, EXAMS, PROMPT, fa_to_int, normalize_text, page_checkpoint, parse_model_json,
)

CACHE_B = Path(__file__).resolve().parent / "ocr-cacheC"


def ckB(exam_id: str, idx: int) -> Path:
    return CACHE_B / exam_id / f"idx-{idx:02d}.json"


def call_vision_thinking(img_path: Path, out_json: Path):
    for attempt in range(5):
        try:
            r = subprocess.run(
                ["z-ai", "vision", "-p", PROMPT, "-i", str(img_path), "-o", str(out_json), "-t"],
                capture_output=True, text=True, timeout=600,
            )
            if r.returncode != 0 or not out_json.exists():
                blob = (r.stderr or "")[-200:]
                raise RuntimeError("429" if "429" in blob else f"rc={r.returncode} {blob}")
            d = json.loads(out_json.read_text(encoding="utf-8"))
            content = d["choices"][0]["message"]["content"]
            data = parse_model_json(content)
            qs = []
            for q in data.get("questions", []):
                n = fa_to_int(str(q["n"]))
                stem = normalize_text(q.get("stem", ""))
                opts = [normalize_text(o) for o in q.get("opts", []) if normalize_text(o)]
                if stem or opts:
                    qs.append({"n": n, "stem": stem, "opts": opts, "fig": bool(q.get("fig", False))})
            return qs
        except Exception as e:  # noqa: BLE001
            wait = 25 * (attempt + 1) if "429" in str(e) else 8 * (attempt + 1)
            sys.stderr.write(f"[retry {attempt + 1}] {img_path.name}: {e} — wait {wait}s\n")
            time.sleep(wait)
    raise RuntimeError(f"passB failed: {img_path.name}")


def sim(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b).ratio()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--budget", type=int, default=0)
    ap.add_argument("--diff-only", action="store_true")
    ap.add_argument("--report", default="/tmp/passB-diff.json")
    args = ap.parse_args()
    ids = [args.only] if args.only else list(EXAMS.keys())
    deadline = (time.time() + args.budget) if args.budget else None
    flagged = {}

    for exam_id in ids:
        exam = EXAMS[exam_id]
        n_pages = len(exam["paperPages"])
        for i in range(n_pages):
            ckA = page_checkpoint(exam_id, i)
            if not ckA.exists():
                continue
            outB = ckB(exam_id, i)
            img = Path(__file__).resolve().parent / "ocr-pages" / exam_id / f"p{i + 1:02d}.jpg"
            if outB.exists() and not args.diff_only:
                qsB = json.loads(outB.read_text(encoding="utf-8"))
            else:
                if deadline is not None and time.time() > deadline:
                    print("budget تمام — ادامه در اجرای بعدی")
                    return _report(args.report, flagged)
                qsB = call_vision_thinking(img, outB.with_suffix(".tmp.json"))
                outB.parent.mkdir(parents=True, exist_ok=True)
                outB.write_text(json.dumps(qsB, ensure_ascii=False, indent=1), encoding="utf-8")
            # مقایسه با A
            qsA = json.loads(ckA.read_text(encoding="utf-8"))
            mapA = {q["n"]: q for q in qsA}
            for b in qsB:
                a = mapA.get(b["n"])
                if not a:
                    continue
                rs = sim(a["stem"], b["stem"])
                opt_sims = [sim(x, y) for x, y in zip(a["opts"], b["opts"])]
                worst = min(opt_sims) if opt_sims else 1.0
                if rs < 0.985 or worst < 0.985 or len(a["opts"]) != len(b["opts"]):
                    flagged.setdefault(exam_id, []).append({
                        "page": i + 1, "n": b["n"],
                        "stem_sim": round(rs, 4),
                        "A": a, "B": b,
                    })
        print(f"== {exam_id}: flagged={len(flagged.get(exam_id, []))}")
    _report(args.report, flagged)


def _report(path: str, flagged: dict):
    Path(path).write_text(json.dumps(flagged, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(len(v) for v in flagged.values())
    print(f"=== flagged: {total} سؤال → {path}")


if __name__ == "__main__":
    main()
