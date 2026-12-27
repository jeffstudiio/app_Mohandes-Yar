#!/usr/bin/env python3
"""تطبیق نهایی رونویسی سؤالات رسمی از سه پاس (A پایه + B/C با تفکر عمیق).

قاعدهٔ انتخاب هر رشتهٔ متن (صورت سؤال و هر گزینه):
- اگر ۲ یا ۳ پاس دقیقاً یکی باشند → همان (اکثریت)
- وگرنه نسخهٔ پاس تفکری: ترجیح C، بعد B، بعد A — و ثبت در گزارش اختلاف
- fig: اگر هر پاس دیده باشد true (سؤال شکل‌دار نباید از دست برود)
خروجی: بازنویسی db/exam-questions/<id>.json + public/data/exam-questions/ + گزارش db/exam-questions/reconcile-report.json
همهٔ صفحات باید از A موجود باشند؛ اعتبارسنجی سخت مثل merge_exam (تعداد/۴ گزینه/تکراری)."""
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "db"
PUB = ROOT / "public" / "data" / "exam-questions"
CACHE = {"A": ROOT / "scripts" / "ocr-cache", "B": ROOT / "scripts" / "ocr-cacheB", "C": ROOT / "scripts" / "ocr-cacheC"}

ARCHIVE = json.loads((DB / "official-exams.json").read_text(encoding="utf-8"))
EXAMS = {e["id"]: e for e in ARCHIVE["exams"]}
FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹"


def fa_digits_text(t: str) -> str:
    t = re.sub(r"(?<=\d)\.(?=\d)", "٫", t)
    return t.translate(str.maketrans("0123456789", FA_DIGITS))


def pick(cands: list[tuple[str, str]]) -> tuple[str, str]:
    """cands: [(tag, text)] به ترتیب A,B,C — خروجی (text, reason)."""
    real = [(tag, t) for tag, t in cands if isinstance(t, str) and t.strip()]
    if not real:
        return "", "none"
    cnt = Counter(t for _, t in real)
    top, n = cnt.most_common(1)[0]
    if n >= 2:
        return top, "majority"
    for tag in ("C", "B", "A"):
        for tag2, t in real:
            if tag2 == tag:
                return t, f"prefer-{tag}"
    return real[0][1], "first"


def reconcile(exam_id: str) -> dict | None:
    exam = EXAMS[exam_id]
    N = exam["questionCount"]
    page_count = len(exam["paperPages"])
    rows = []          # [{"pages":[...],"cands":[(tag,qs)]}]
    pages_used = 0
    for i in range(page_count):
        cands = []
        for tag in ("A", "B", "C"):
            f = CACHE[tag] / exam_id / f"idx-{i:02d}.json"
            if f.exists():
                try:
                    qs = json.loads(f.read_text(encoding="utf-8"))
                    if isinstance(qs, list):
                        cands.append((tag, qs))
                except Exception as e:
                    print(f"  !! parse {tag} p{i+1}: {e}")
        if not cands:
            print(f"  !! {exam_id} p{i+1}: هیچ پاس مبنایی نیست")
            return None
        pages_used += 1
        rows.append((i, cands))

    questions: list[dict] = []
    diffs = []
    fallback_pages = []
    for i, cands in rows:
        # هر پاس صفحهٔ خودش را به ترتیب n مرتب می‌کند؛ ترتیب نهایی ترتیب صفحات است
        bytag = {tag: sorted(qs, key=lambda q: q["n"]) for tag, qs in cands}
        sizes = {tag: len(v) for tag, v in bytag.items()}
        if len(set(sizes.values())) > 1:
            # تعداد سؤالات صفحه در پاس‌ها یکی نیست — ادغامِ اسلاتی خطر جابه‌جایی دارد
            # → عیناً پاس پایهٔ A (که در merge قبلی اعتبارسنجی سخت شد) + ثبت برای گزارش
            fallback_pages.append({"page": i + 1, "sizes": sizes})
            bytag = {"A": bytag["A"]}
        maxq = max(len(v) for v in bytag.values())
        for j in range(maxq):
            stem_cands, opt_cands = [], []
            fig_any = False
            for tag, qs in bytag.items():
                if j >= len(qs):
                    continue
                q = qs[j]
                stem_cands.append((tag, q.get("stem", "")))
                opts = q.get("opts", [])
                for k in range(4):
                    opt_cands.append((tag, k, opts[k] if k < len(opts) else ""))
                fig_any = fig_any or bool(q.get("fig", False))
            stem, sreason = pick(stem_cands)
            opts, oreason = [], "majority"
            for k in range(4):
                cc = [(tag, t) for tag, kk, t in opt_cands if kk == k]
                t, r = pick(cc)
                opts.append(t)
                if r != "majority" and oreason == "majority":
                    oreason = r
            if sreason not in ("majority", "none") or oreason not in ("majority", "none"):
                diffs.append({"page": i + 1, "slot": j, "stem_reason": sreason, "opts_reason": oreason,
                              "A": stem_cands[0][1][:60] if stem_cands else ""})
            questions.append({"stem": stem, "opts": opts, "fig": fig_any, "src_page": i + 1,
                              "by": [t for t, _ in cands]})

    problems = []
    if len(questions) != N:
        problems.append(f"count={len(questions)} != {N}")
    seen = {}
    dups = []
    for idx, q in enumerate(questions):
        key = (q["stem"], tuple(q["opts"]))
        if key in seen and q["stem"]:
            dups.append(f"q{idx+1}=q{seen[key]+1}")
        seen[key] = idx
    bad_opts = {idx + 1: sum(1 for o in q["opts"] if not o.strip()) for idx, q in enumerate(questions)}
    empty_opts = {k: v for k, v in bad_opts.items() if v}
    if dups:
        problems.append(f"dupQ={dups[:5]}")
    if empty_opts:
        problems.append(f"emptyOpts={list(empty_opts.items())[:8]}")

    print(f"== {exam_id}: {len(questions)}/{N} سؤال از {pages_used}/{page_count} صفحه؛ اختلاف‌های تطبیق‌شده: {len(diffs)}؛ صفحات fallback→A: {len(fallback_pages)}")
    for d in diffs[:4]:
        print(f"   p{d['page']} q{d['slot']+1}: stem={d['stem_reason']} opts={d['opts_reason']}")
    if problems:
        print("  !! مشکلات:", "; ".join(problems))
        return None

    final = [{"n": idx + 1, "stem": fa_digits_text(q["stem"]), "opts": [fa_digits_text(o) for o in q["opts"]], "fig": q["fig"]}
             for idx, q in enumerate(questions)]
    qpage = {}
    for idx, q in enumerate(questions):
        qpage[idx + 1] = q["src_page"] - 1
    payload = {
        "schemaVersion": 2,
        "examId": exam_id,
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "method": "vision-ocr-3pass-majority",
        "questionCount": N,
        "figures": sum(1 for q in final if q["fig"]),
        "questions": final,
        "qPage": {str(n): qpage[n] for n in range(1, N + 1)},
        "sourceFile": exam["sourceFile"],
    }
    (DB / "exam-questions" / f"{exam_id}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    PUB.mkdir(parents=True, exist_ok=True)
    (PUB / f"{exam_id}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"  -> ذخیره شد ({payload['figures']} شکل‌دار)")
    return {"examId": exam_id, "diffCount": len(diffs), "diffs": diffs[:40], "fallbackPages": fallback_pages}


def main():
    report = {}
    skipped = []
    for exam_id in EXAMS:
        # آزمون‌هایی که هنوز هیچ OCR پایه‌ای ندارند (مثل ثبت‌شده‌های ۱۴۰۳) را رد کن، نه شکست کل
        exam_cache = CACHE["A"] / exam_id
        has_any_cache = exam_cache.exists() and any(exam_cache.glob("idx-*.json"))
        if not has_any_cache:
            print(f"-- skip {exam_id} (هنوز OCR ندارد)")
            skipped.append(exam_id)
            continue
        r = reconcile(exam_id)
        if r is None:
            print(f"شکست در {exam_id} — خروجی ننوشته شد")
            sys.exit(1)
        report[exam_id] = r
    (DB / "exam-questions" / "reconcile-report.json").write_text(
        json.dumps({"generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "rule": "2-of-3 majority; else thinking pass (C>B>A)",
                    "exams": report}, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(r["diffCount"] for r in report.values())
    print(f"=== کل اختلاف‌های تطبیق‌شده: {total} | skipped: {len(skipped)}")


if __name__ == "__main__":
    main()
