#!/usr/bin/env python3
"""رونویسی تایپی سؤالات دفترچه‌های رسمی آزمون ورود به حرفه (V3.8.0).

روش: هر صفحهٔ دفترچه (از PDF رسمی کاربر) با ۳۰۰DPI رندر و با مدل vision
(z-ai CLI) عیناً رونویسی می‌شود → JSON ساختاریافته {n, stem, opts, fig}.
- چک‌پوینت هر صفحه در scripts/ocr-cache/<examId>/idx-<i>.json → مقاوم به قطعی
  (سیستم خاموش/اینترنت قطع → اسکریپت از همان‌جا ادامه می‌دهد)
- اعتبارسنجی سخت: شماره‌ها ۱..N بدون تکرار/حذف؛ گزینه‌ها = ۴؛ نگاشت سؤال→صفحه
- خروجی: db/exam-questions/<id>.json + کپی در public/data/exam-questions/
Usage:
  python3 scripts/ocr_exam_questions.py                 # همهٔ صفحات باقی‌مانده
  python3 scripts/ocr_exam_questions.py --only 1404-khordad-civil-execution
  python3 scripts/ocr_exam_questions.py --budget 540    # سقف زمان اجرا
  python3 scripts/ocr_exam_questions.py --check         # فقط merge/validate از کش
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "db"
PUB_DIR = ROOT / "public" / "data" / "exam-questions"
CACHE = ROOT / "scripts" / "ocr-cache"
RENDER = ROOT / "scripts" / "ocr-pages"
UPLOAD = ROOT / "upload"

ARCHIVE = json.loads((DB / "official-exams.json").read_text(encoding="utf-8"))
EXAMS = {e["id"]: e for e in ARCHIVE["exams"]}

FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹"

PROMPT = """این صفحه از دفترچهٔ آزمون ورود به حرفهٔ نظام مهندسی ایران است (اسکن‌شده). رونویسی دقیق انجام بده و فقط JSON برگردان:
{"questions": [{"n": <شماره سوال به عدد لاتین>, "stem": "متن کامل صورت سوال", "opts": ["متن گزینه ۱", "متن گزینه ۲", "متن گزینه ۳", "متن گزینه ۴"], "fig": true}]}
قواعد سخت:
- عیناً همان متن دفترچه را بنویس؛ هیچ خلاصه‌سازی، ترجمه یا اصلاح املایی ممنوع.
- شمارهٔ هر سؤال دقیقاً مطابق چاپ دفترچه (در JSON عدد لاتین). متن‌ها با ارقام فارسی مثل خود دفترچه.
- متن هر گزینه کامل و تا انتهای جمله؛ اگر گزینه چند خطی است کامل بنویس.
- اگر سؤال به شکل / نقشه / جدول / دیاگرام ارجاع دارد یا شکل و جدول روی صفحه برای آن سؤال هست fig=true وگرنه false.
- اگر این صفحه اصلاً سؤال ندارد (جلد، صفحهٔ تذکرات، صفحهٔ کلید) خروجی فقط {"questions": []}
- هیچ توضیح اضافه ننویس؛ فقط JSON."""


def fa_to_int(s: str) -> int:
    return int(str(s).translate(str.maketrans(FA_DIGITS, "0123456789")))


def normalize_text(t: str) -> str:
    if not isinstance(t, str):
        return ""
    t = unicodedata.normalize("NFC", t)
    t = t.replace("ي", "ی").replace("ك", "ک").replace("ۀ", "هٔ")
    t = t.replace("\u00a0", " ")
    t = re.sub(r"[ \t]{2,}", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def fa_digits_text(t: str) -> str:
    """ارقام ASCII → فارسی (مطابق چاپ دفترچه)؛ نقطهٔ بین دو رقم → ممیز فارسی."""
    t = re.sub(r"(?<=\d)\.(?=\d)", "٫", t)
    return t.translate(str.maketrans("0123456789", FA_DIGITS))


def parse_model_json(content: str):
    c = content.strip()
    c = re.sub(r"^```(?:json)?\s*", "", c)
    c = re.sub(r"```\s*$", "", c)
    c = c.strip()
    # شماره سوال با رقم فارسی → لاتین
    c = re.sub(r'"n"\s*:\s*([۰-۹]+)', lambda m: '"n": %d' % fa_to_int(m.group(1)), c)
    return json.loads(c)


def render_page(exam_id: str, pdf_path: Path, page_idx: int) -> Path:
    out = RENDER / exam_id / f"p{page_idx + 1:02d}.jpg"
    if out.exists() and out.stat().st_size > 20_000:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    pdf = pdfium.PdfDocument(str(pdf_path))
    img = pdf[page_idx].render(scale=300 / 72).to_pil()
    img.convert("RGB").save(out, "JPEG", quality=82)
    return out


def call_vision(img_path: Path) -> list:
    """یک صفحه را رونویسی می‌کند؛ خروجی: لیست questions (نرمال‌شده). 429 → بک‌آف طولانی."""
    tmp = img_path.with_suffix(".resp.json")
    last_err = None
    for attempt in range(6):
        try:
            r = subprocess.run(
                ["z-ai", "vision", "-p", PROMPT, "-i", str(img_path), "-o", str(tmp)],
                capture_output=True, text=True, timeout=420,
            )
            if r.returncode != 0 or not tmp.exists():
                blob = (r.stderr or "")[-300:]
                if "429" in blob or "Too many requests" in blob:
                    raise RuntimeError("rate-limited-429")
                raise RuntimeError(f"rc={r.returncode} {blob}")
            d = json.loads(tmp.read_text(encoding="utf-8"))
            content = d["choices"][0]["message"]["content"]
            data = parse_model_json(content)
            qs = data.get("questions", [])
            out = []
            for q in qs:
                n = fa_to_int(str(q["n"]))
                stem = normalize_text(q.get("stem", ""))
                opts = [normalize_text(o) for o in q.get("opts", []) if normalize_text(o)]
                fig = bool(q.get("fig", False))
                if stem or opts:
                    out.append({"n": n, "stem": stem, "opts": opts, "fig": fig})
            return out
        except Exception as e:  # noqa: BLE001 — retry with backoff
            last_err = e
            wait = 25 * (attempt + 1) if "429" in str(e) else 6 * (attempt + 1)
            sys.stderr.write(f"[retry {attempt + 1}] {img_path.name}: {e} — wait {wait}s\n")
            time.sleep(wait)
    raise RuntimeError(f"vision failed after retries: {img_path.name}: {last_err}")


def page_checkpoint(exam_id: str, idx: int) -> Path:
    return CACHE / exam_id / f"idx-{idx:02d}.json"


def transcribe_page(exam_id: str, pdf_path: Path, idx: int, budget_deadline: float | None):
    ck = page_checkpoint(exam_id, idx)
    if ck.exists():
        return idx, json.loads(ck.read_text(encoding="utf-8")), True
    if budget_deadline is not None and time.time() > budget_deadline:
        return idx, None, False
    img = render_page(exam_id, pdf_path, idx)
    qs = call_vision(img)
    ck.parent.mkdir(parents=True, exist_ok=True)
    tmp = ck.with_suffix(".tmp.json")
    tmp.write_text(json.dumps(qs, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.rename(ck)
    return idx, qs, False


def exam_pages(exam: dict) -> list[str]:
    return exam["paperPages"]  # p01..pNN بدون صفحهٔ کلید


def process_exam(exam_id: str, workers: int, budget_deadline, max_pages: int | None):
    exam = EXAMS[exam_id]
    pdf_path = UPLOAD / exam["sourceFile"]
    pages = exam_pages(exam)
    todo = list(range(len(pages)))
    if max_pages:
        todo = todo[:max_pages]
    print(f"== {exam_id}: {len(pages)} صفحه، {exam['questionCount']} سؤال، منبع {exam['sourceFile']}")
    failed = []
    for i in todo:
        try:
            idx, qs, was_cached = transcribe_page(exam_id, pdf_path, i, budget_deadline)
            head = "cache" if was_cached else f"{len(qs)}سؤال"
            ns = [q["n"] for q in qs] if qs else []
            print(f"  p{idx + 1:02d}: {head} {ns if ns else ''}", flush=True)
        except Exception as e:  # noqa: BLE001 — صفحهٔ خراب مانع بقیه نمی‌شود
            failed.append(i)
            sys.stderr.write(f"  FAIL p{i + 1:02d}: {e}\n")
            if budget_deadline is not None and time.time() > budget_deadline:
                break
    if failed:
        print(f"  !! {exam_id}: صفحات خراب: {[f + 1 for f in failed]}")
    return exam, pdf_path, pages


def merge_exam(exam_id: str, save: bool = True) -> dict | None:
    """از چک‌پوینت‌ها سؤالات را merge و اعتبارسنجی می‌کند؛ خروجی فایل نهایی.

    شماره‌گذاری ترتیبی: سؤالات هر صفحه با شمارهٔ چاپ‌شده مرتب و سپس پیوسته با
    ترتیب صفحات ۱..N شماره می‌خورند — در برابر خطای OCR در خواندن شماره‌ها مقاوم
    است (مثلاً شیفت +۱۰ در mech-design p07)؛ اعتبارسنجی محتوایی سخت: تعداد،
    گزینه‌ها = ۴، تکراری‌بودن متن صورت سؤال.
    """
    exam = EXAMS[exam_id]
    N = exam["questionCount"]
    page_count = len(exam_pages(exam))
    ordered: list[dict] = []
    pages_seen = 0
    empty_mid = []
    for i in range(page_count):
        ck = page_checkpoint(exam_id, i)
        if not ck.exists():
            continue
        qs = json.loads(ck.read_text(encoding="utf-8"))
        pages_seen += 1
        if not qs:
            if 0 < i < page_count - 1:
                empty_mid.append(i + 1)
            continue
        qs_sorted = sorted(qs, key=lambda q: q["n"])
        for q in qs_sorted:
            stem = fa_digits_text(q["stem"])
            opts = [fa_digits_text(o) for o in q["opts"]]
            ordered.append({"stem": stem, "opts": opts, "fig": q.get("fig", False), "src_page": i + 1, "printed_n": q["n"]})
    problems = []
    if len(ordered) != N:
        problems.append(f"count={len(ordered)} != {N}")
    # تکرار واقعی: متن سوال + گزینه‌ها عیناً یکسان، یا صورت طولانی تکراری (سوالات عمومی کوتاه مثل «کدامیک از گزینه‌های زیر صحیح است؟» مشروع‌اند)
    seen: dict[tuple, int] = {}
    real_dups = []
    for idx, q in enumerate(ordered):
        k = (q["stem"], tuple(q["opts"]))
        if k in seen:
            real_dups.append(f"q{idx + 1}=q{seen[k] + 1}")
        seen[k] = idx
    long_stems = [q["stem"] for q in ordered if len(q["stem"]) > 60]
    long_dup = {s[:40] for s in long_stems if long_stems.count(s) > 1}
    if real_dups:
        problems.append(f"dupQ={real_dups[:4]}")
    if long_dup:
        problems.append(f"dupLongStems={list(long_dup)[:3]}")
    bad_opts = {idx + 1: len(q["opts"]) for idx, q in enumerate(ordered) if len(q["opts"]) != 4}
    if bad_opts:
        problems.append(f"optCounts={bad_opts}")
    print(f"== merge {exam_id}: {len(ordered)}/{N} سؤال از {pages_seen}/{page_count} صفحه")
    if empty_mid:
        print(f"  (صفحات میانی بدون سؤال: {empty_mid})")
    # تطبیق شمارهٔ چاپ‌شده با شمارهٔ ترتیبی — گزارش شیفت‌های بزرگ (اطلاعی)
    shifts = []
    for idx, q in enumerate(ordered):
        if q["printed_n"] != idx + 1 and abs(q["printed_n"] - (idx + 1)) >= 3:
            shifts.append(f"q{idx + 1}↔چاپ{q['printed_n']}(p{q['src_page']})")
    if shifts:
        print("  شیفت شمارهٔ چاپی اصلاح شد:", "; ".join(shifts[:8]))
    if problems:
        print("  !! مشکلات:", "; ".join(problems))
        return None
    final = [{"n": idx + 1, "stem": q["stem"], "opts": q["opts"], "fig": q["fig"]} for idx, q in enumerate(ordered)]
    qpage = {}
    for idx, q in enumerate(ordered):
        qpage[idx + 1] = q["src_page"] - 1  # index در paperPages
    payload = {
        "schemaVersion": 1,
        "examId": exam_id,
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "method": "vision-ocr-300dpi",
        "questionCount": N,
        "figures": sum(1 for q in final if q["fig"]),
        "questions": final,
        "qPage": {str(n): qpage[n] for n in range(1, N + 1)},
        "sourceFile": exam["sourceFile"],
    }
    out_db = DB / "exam-questions"
    if not save:
        # حالت اعتبارسنجی صرف (--check): فایل نهایی (schemaVersion 2 از reconcile) دست‌نخورده می‌ماند
        return None
    out_db.mkdir(exist_ok=True)
    (out_db / f"{exam_id}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    PUB_DIR.mkdir(parents=True, exist_ok=True)
    (PUB_DIR / f"{exam_id}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"  -> ذخیره شد: {out_db / (exam_id + '.json')} ({payload['figures']} سؤال شکل‌دار)")
    return payload


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="فقط این examId")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--budget", type=int, default=0, help="سقف ثانیه اجرای vision؛ 0=نامحدود")
    ap.add_argument("--max-pages", type=int, default=None)
    ap.add_argument("--check", action="store_true", help="فقط merge/validate از چک‌پوینت‌ها")
    args = ap.parse_args()

    ids = [args.only] if args.only else list(EXAMS.keys())
    deadline = (time.time() + args.budget) if args.budget else None

    for exam_id in ids:
        if exam_id not in EXAMS:
            sys.exit(f"examId ناشناخته: {exam_id}")
        if args.check:
            merge_exam(exam_id, save=False)
            continue
        exam, pdf_path, pages = process_exam(exam_id, args.workers, deadline, args.max_pages)
        pending = [i for i in range(len(pages)) if not page_checkpoint(exam_id, i).exists()]
        if pending:
            print(f"  … {exam_id}: {len(pending)} صفحه باقی‌مانده — دوباره اجرا کنید")
        else:
            merge_exam(exam_id)


if __name__ == "__main__":
    main()
