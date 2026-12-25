#!/usr/bin/env python3
"""Build the official exam archive (V3.7.0) — خرداد ۱۴۰۴ batch.

From the 10 user-provided official PDFs (دفترچهٔ سؤالات + کلید رسمی روی آخرین صفحه):
1. Parse the answer-key table from the LAST page (pdfplumber word positions).
   Verified layout (x0-sorted, left→right): [A(31-60), Q(31-60), A(1-30), Q(1-30)]
   — right pair is questions 1..30, left pair is 31..60. بهسازی has a single
   30-question column [A, Q]. Cancelled answers print «حذف» (extracted as فذح /
   reversed / CID glyphs). Dates/durations/counters come from the cover pages
   (read + verified visually from the scans; see worklog Task 47).
2. Render every page EXCEPT the key page to optimized grayscale JPEGs
   (public/exams/<id>/pNN.jpg) — the real دفترچهٔ سؤالات for the in-app viewer.
3. Write db/official-exams.json (+ copy to public/data for dev/build).

Hard-fails on any integrity mismatch (missing/duplicate question, unknown token,
key page not last, count mismatch with the cover).
"""
import json
import os
import re
import shutil

import pdfplumber
import pypdfium2 as pdfium
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = os.path.join(ROOT, "upload")
DB = os.path.join(ROOT, "db")
PUB_EXAMS = os.path.join(ROOT, "public", "exams")
PUB_DATA = os.path.join(ROOT, "public", "data")

YEAR = 1404
PERIOD = "خرداد"
PERIOD_ORDER = 1
EXAM_DATE = "1404/03/16"
ORGANIZER = "شرکت خدمات آموزشی سنجش آموزش کشور"

EXAMS = [
    dict(id="1404-khordad-civil-execution", file="عمران-اجرا-خرداد-1404-3.pdf",
         discipline="عمران", disciplineCode="CIVIL", qualification="اجرا", qualificationCode="EXECUTION",
         officialTitle="عمران (اجرا)", series="A", durationMin=150, questionCount=60, examDate="1404/03/16"),
    dict(id="1404-khordad-civil-rehab", file="عمران-بهسازی-خرداد1404-1.pdf",
         discipline="عمران", disciplineCode="CIVIL", qualification="بهسازی و بازسازی", qualificationCode="REHAB",
         officialTitle="عمران — بهسازی (ارزیابی، طرح و اجرا)", series=None, durationMin=120, questionCount=30, examDate="1404/03/16"),
    dict(id="1404-khordad-civil-design", file="عمران-محاسبات-خرداد1404-3.pdf",
         discipline="عمران", disciplineCode="CIVIL", qualification="محاسبات", qualificationCode="CALC",
         officialTitle="عمران (محاسبات)", series="A", durationMin=220, questionCount=60, examDate="1404/03/08"),
    dict(id="1404-khordad-civil-supervision", file="عمران-نظارت-خرداد1404-3.pdf",
         discipline="عمران", disciplineCode="CIVIL", qualification="نظارت", qualificationCode="SUPERVISION",
         officialTitle="عمران (نظارت)", series="A", durationMin=150, questionCount=60, examDate="1404/03/09"),
    dict(id="1404-khordad-civil-excavation", file="عمران-گود-خرداد1404.pdf",
         discipline="عمران", disciplineCode="CIVIL", qualification="گودبرداری", qualificationCode="EXCAVATION",
         officialTitle="عمران — گودبرداری (طرح و اجرای گود، بی و سازه نگهبان)", series="F", durationMin=120, questionCount=30, examDate="1404/03/09"),
    dict(id="1404-khordad-arch-execution", file="معماری-اجرا-خرداد-1404-3.pdf",
         discipline="معماری", disciplineCode="ARCH", qualification="اجرا", qualificationCode="EXECUTION",
         officialTitle="معماری (اجرا)", series="A", durationMin=150, questionCount=60, examDate="1404/03/08"),
    dict(id="1404-khordad-arch-supervision", file="معماری-نظارت-خرداد1404-3.pdf",
         discipline="معماری", disciplineCode="ARCH", qualification="نظارت", qualificationCode="SUPERVISION",
         officialTitle="معماری (نظارت)", series="A", durationMin=150, questionCount=60, examDate="1404/03/08"),
    dict(id="1404-khordad-surveying", file="نقشه-برداری-خرداد1404-1.pdf",
         discipline="نقشه‌برداری", disciplineCode="SURV", qualification=None, qualificationCode=None,
         officialTitle="نقشه‌برداری", series="A", durationMin=145, questionCount=60, examDate="1404/03/08"),
    dict(id="1404-khordad-elec-execution", file="تاسیسات-برقی-اجرا-خرداد1404-1.pdf",
         discipline="تاسیسات برقی", disciplineCode="ELEC", qualification="اجرا", qualificationCode="EXECUTION",
         officialTitle="تاسیسات برقی (اجرا)", series="A", durationMin=150, questionCount=60, examDate="1404/03/16"),
    dict(id="1404-khordad-elec-design", file="تاسیسات-برقی-طراحی-خرداد1404.pdf",
         discipline="تاسیسات برقی", disciplineCode="ELEC", qualification="طراحی", qualificationCode="DESIGN",
         officialTitle="تاسیسات برقی (طراحی)", series="A", durationMin=225, questionCount=60, examDate="1404/03/16"),
    dict(id="1404-khordad-elec-supervision", file="تاسیسات-برقی-نظارت-خرداد1404.pdf",
         discipline="تاسیسات برقی", disciplineCode="ELEC", qualification="نظارت", qualificationCode="SUPERVISION",
         officialTitle="تاسیسات برقی (نظارت)", series="A", durationMin=150, questionCount=60, examDate="1404/03/16"),
    dict(id="1404-khordad-mech-execution", file="تاسیسات-مکانیکی-اجرا-خرداد1404.pdf",
         discipline="تاسیسات مکانیکی", disciplineCode="MECH", qualification="اجرا", qualificationCode="EXECUTION",
         officialTitle="تاسیسات مکانیکی (اجرا)", series="A", durationMin=150, questionCount=60, examDate="1404/03/16"),
    dict(id="1404-khordad-mech-design", file="تاسیسات-مکانیکی-طراحی-خرداد1404-1.pdf",
         discipline="تاسیسات مکانیکی", disciplineCode="MECH", qualification="طراحی", qualificationCode="DESIGN",
         officialTitle="تاسیسات مکانیکی (طراحی)", series="A", durationMin=225, questionCount=60, examDate="1404/03/16"),
    dict(id="1404-khordad-mech-supervision", file="تاسیسات-مکانیکی-نظارت-خرداد1404.pdf",
         discipline="تاسیسات مکانیکی", disciplineCode="MECH", qualification="نظارت", qualificationCode="SUPERVISION",
         officialTitle="تاسیسات مکانیکی (نظارت)", series="A", durationMin=150, questionCount=60, examDate="1404/03/16"),
    dict(id="1404-khordad-traffic", file="ترافیک-خرداد1404-1.pdf",
         discipline="ترافیک", disciplineCode="TRAFFIC", qualification=None, qualificationCode=None,
         officialTitle="ترافیک", series=None, durationMin=135, questionCount=60, examDate="1404/03/16"),
    dict(id="1404-khordad-urban", file="شهرسازی-خرداد1404.pdf",
         discipline="شهرسازی", disciplineCode="URBAN", qualification=None, qualificationCode=None,
         officialTitle="شهرسازی", series=None, durationMin=170, questionCount=60, examDate="1404/03/16"),
    # ─── دورهٔ دی ۱۴۰۴ (دستهٔ سوم — کلیدهای رسمی کاربر) ───
    # سه فایل برق کلیدِ تصویری دارند (بدون لایهٔ متنی) → کلید به‌صورت literal (خوانش
    # بصری وریفای‌شده با شبکهٔ ردیف‌های جدول + تطبیق vision) در literalKey آمده است.
    dict(id="1404-dey-civil-execution", file="عمران-اجرا2.pdf", year=1404, period="دی", periodOrder=2,
         discipline="عمران", disciplineCode="CIVIL", qualification="اجرا", qualificationCode="EXECUTION",
         officialTitle="عمران (اجرا)", series="A", durationMin=150, questionCount=60, examDate="1404/10/04"),
    dict(id="1404-dey-civil-rehab", file="عمران-بهسازی1.pdf", year=1404, period="دی", periodOrder=2,
         discipline="عمران", disciplineCode="CIVIL", qualification="بهسازی و بازسازی", qualificationCode="REHAB",
         officialTitle="عمران (ارزیابی، طرح و اجرای بهسازی)", series="F", durationMin=120, questionCount=30, examDate="1404/10/05"),
    dict(id="1404-dey-civil-design", file="عمران-محاسبات2.pdf", year=1404, period="دی", periodOrder=2,
         discipline="عمران", disciplineCode="CIVIL", qualification="محاسبات", qualificationCode="CALC",
         officialTitle="عمران (محاسبات)", series="A", durationMin=220, questionCount=60, examDate="1404/10/04"),
    dict(id="1404-dey-civil-supervision", file="عمران-نظارت2.pdf", year=1404, period="دی", periodOrder=2,
         discipline="عمران", disciplineCode="CIVIL", qualification="نظارت", qualificationCode="SUPERVISION",
         officialTitle="عمران (نظارت)", series="A", durationMin=150, questionCount=60, examDate="1404/10/05"),
    dict(id="1404-dey-elec-execution", file="برق-اجرا1.pdf", year=1404, period="دی", periodOrder=2,
         discipline="تاسیسات برقی", disciplineCode="ELEC", qualification="اجرا", qualificationCode="EXECUTION",
         officialTitle="تاسیسات برقی (اجرا)", series="A", durationMin=150, questionCount=60, examDate="1404/10/04",
         literalKey=(
             {1: 2, 2: 3, 3: 4, 4: 4, 5: 4, 6: 3, 7: 4, 8: 3, 9: 2, 10: 2, 11: 4, 12: 4, 13: 1, 14: 3, 15: 4,
              16: 1, 17: 1, 18: 2, 19: 3, 20: 4, 21: 1, 22: 3, 23: 1, 24: 4, 25: 2, 26: 3, 27: 2, 28: 4, 29: 1, 30: 3,
              31: 1, 32: 3, 33: 2, 34: 4, 35: 1, 36: 4, 37: 4, 38: 2, 39: 3, 40: 1, 41: 2, 42: 4, 43: 1, 44: 3, 45: 2,
              46: 4, 47: 2, 48: 2, 49: 3, 50: 2, 51: 3, 52: 3, 53: 4, 54: 1, 55: 4, 56: 2, 57: 1, 58: 1, 59: 2, 60: 1},
             [])),
    dict(id="1404-dey-elec-design", file="برق-طراحی1.pdf", year=1404, period="دی", periodOrder=2,
         discipline="تاسیسات برقی", disciplineCode="ELEC", qualification="طراحی", qualificationCode="DESIGN",
         officialTitle="تاسیسات برقی (طراحی)", series="A", durationMin=220, questionCount=60, examDate="1404/10/05",
         literalKey=(
             {1: 2, 2: 3, 3: 4, 4: 3, 5: 4, 6: 4, 7: 2, 8: 3, 9: 2, 10: 1, 11: 3, 12: 1, 13: 1, 14: 4, 15: 2,
              16: 3, 17: 2, 18: 1, 19: 2, 20: 1, 21: 4, 22: 4, 23: 2, 24: 1, 25: 2, 26: 1, 27: 4, 28: 1, 29: 2, 30: 4,
              31: 1, 32: 2, 33: 2, 34: 2, 35: 1, 36: 3, 37: 4, 38: 4, 39: 3, 40: 3, 41: 4, 42: 4, 43: 3, 44: 2, 45: 3,
              46: 2, 47: 1, 48: 3, 49: 1, 50: 3, 51: 2, 52: 4, 53: 3, 54: 4, 55: 1, 56: 4, 57: 1, 58: 4, 59: 1, 60: 3},
             [])),
    dict(id="1404-dey-elec-supervision", file="برق-نظارت1.pdf", year=1404, period="دی", periodOrder=2,
         discipline="تاسیسات برقی", disciplineCode="ELEC", qualification="نظارت", qualificationCode="SUPERVISION",
         officialTitle="تاسیسات برقی (نظارت)", series="A", durationMin=150, questionCount=60, examDate="1404/10/04",
         literalKey=(
             {1: 2, 2: 1, 3: 4, 4: 2, 5: 3, 6: 3, 7: 2, 8: 1, 9: 2, 10: 1, 11: 3, 12: 1, 13: 2, 14: 3, 15: 4,
              16: 1, 17: 3, 18: 1, 19: 4, 20: 4, 21: 2, 22: 1, 23: 3, 24: 2, 25: 4, 26: 1, 27: 3, 28: 4, 29: 2, 30: 4,
              31: 4, 32: 4, 33: 4, 34: 2, 35: 3, 36: 1, 37: 3, 38: 4, 39: 4, 40: 3, 41: 4, 42: 2, 43: 1, 44: 4, 45: 4,
              46: 4, 47: 4, 48: 4, 49: 3, 50: 1, 51: 3, 52: 2, 53: 4, 54: 1, 55: 2, 56: 4, 57: 1, 58: 3, 59: 2, 60: 1},
             [])),
    dict(id="1404-dey-traffic", file="ترافیک1.pdf", year=1404, period="دی", periodOrder=2,
         discipline="ترافیک", disciplineCode="TRAFFIC", qualification=None, qualificationCode=None,
         officialTitle="ترافیک", series="E", durationMin=125, questionCount=60, examDate="1404/10/04"),
    dict(id="1404-dey-urban", file="شهرسازی1.pdf", year=1404, period="دی", periodOrder=2,
         discipline="شهرسازی", disciplineCode="URBAN", qualification=None, qualificationCode=None,
         officialTitle="شهرسازی", series="A", durationMin=125, questionCount=60, examDate="1404/10/04"),
    # ─── دورهٔ دی ۱۴۰۴ — دستهٔ دوم (۷ فایل جدید کاربر) ───
    # «حذف»های سه‌گلیفی CID (گودبرداری ۳/۱۰/۲۸، مکانیک طراحی ۳، مکانیک نظارت ۳۰) و
    # حذف‌های معماری (اجرا ۵۲، نظارت ۴۳/۵۴) همه با کراپ بزرگ‌نمایی بصری وریفای شدند.
    # نقشه‌برداری کلیدِ تصویری دارد (بدون لایهٔ متنی) → literalKey از خوانش بصری صفحهٔ کلید.
    dict(id="1404-dey-civil-excavation", file="گودبرداری1.pdf", year=1404, period="دی", periodOrder=2,
         discipline="عمران", disciplineCode="CIVIL", qualification="گودبرداری", qualificationCode="EXCAVATION",
         officialTitle="عمران — گودبرداری (طرح و اجرای گود، بی و سازه نگهبان)", series="F", durationMin=120, questionCount=30, examDate="1404/10/05"),
    dict(id="1404-dey-arch-execution", file="معماری-اجرا2.pdf", year=1404, period="دی", periodOrder=2,
         discipline="معماری", disciplineCode="ARCH", qualification="اجرا", qualificationCode="EXECUTION",
         officialTitle="معماری (اجرا)", series="A", durationMin=150, questionCount=60, examDate="1404/10/04"),
    dict(id="1404-dey-arch-supervision", file="معماری-نظارت2.pdf", year=1404, period="دی", periodOrder=2,
         discipline="معماری", disciplineCode="ARCH", qualification="نظارت", qualificationCode="SUPERVISION",
         officialTitle="معماری (نظارت)", series="A", durationMin=150, questionCount=60, examDate="1404/10/04"),
    dict(id="1404-dey-mech-execution", file="مکانیک-اجرا1.pdf", year=1404, period="دی", periodOrder=2,
         discipline="تاسیسات مکانیکی", disciplineCode="MECH", qualification="اجرا", qualificationCode="EXECUTION",
         officialTitle="تاسیسات مکانیکی (اجرا)", series="A", durationMin=150, questionCount=60, examDate="1404/10/04"),
    dict(id="1404-dey-mech-design", file="مکانیک-طراحی1.pdf", year=1404, period="دی", periodOrder=2,
         discipline="تاسیسات مکانیکی", disciplineCode="MECH", qualification="طراحی", qualificationCode="DESIGN",
         officialTitle="تاسیسات مکانیکی (طراحی)", series="A", durationMin=225, questionCount=60, examDate="1404/10/05"),
    dict(id="1404-dey-mech-supervision", file="مکانیک-نظارت1.pdf", year=1404, period="دی", periodOrder=2,
         discipline="تاسیسات مکانیکی", disciplineCode="MECH", qualification="نظارت", qualificationCode="SUPERVISION",
         officialTitle="تاسیسات مکانیکی (نظارت)", series="A", durationMin=150, questionCount=60, examDate="1404/10/04"),
    dict(id="1404-dey-surveying", file="نقشه-برداری1.pdf", year=1404, period="دی", periodOrder=2,
         discipline="نقشه‌برداری", disciplineCode="SURV", qualification=None, qualificationCode=None,
         officialTitle="نقشه‌برداری", series="A", durationMin=195, questionCount=60, examDate="1404/10/04",
         literalKey=(
             {1: 1, 2: 3, 3: 2, 4: 4, 5: 3, 6: 3, 7: 2, 9: 2, 10: 4, 11: 4, 12: 3, 13: 2, 14: 1, 15: 3,
              16: 1, 17: 4, 18: 2, 19: 3, 20: 1, 21: 2, 22: 4, 23: 3, 24: 1, 25: 3, 26: 4, 27: 2, 28: 4, 29: 3, 30: 1,
              31: 4, 32: 2, 33: 3, 34: 1, 35: 4, 36: 1, 37: 3, 38: 2, 39: 4, 40: 3, 41: 4, 42: 1, 43: 2, 44: 3, 45: 2,
              46: 4, 47: 1, 48: 2, 49: 4, 50: 1, 51: 3, 52: 4, 53: 1, 54: 2, 55: 4, 56: 2, 57: 1, 58: 3, 59: 2, 60: 4},
             [8])),
]

CANCEL_RE = re.compile(r"^(فذح|حذف)$")
CID_RE = re.compile(r"^\(cid:")
DIGIT_RE = re.compile(r"^\d+$")


def is_cancel_token(t):
    """«حذف» as plain text (often glyph-reversed by RTL extraction) or as a
    3-glyph CID sequence (برقی-طراحی font). Longer CID runs are header words."""
    if CANCEL_RE.match(t):
        return True
    if CID_RE.match(t) and len(re.findall(r"\(cid:\d+\)", t)) == 3:
        return True
    return False


def fail(msg):
    raise SystemExit(f"FAIL: {msg}")


def parse_key_page(pdf_path, question_count):
    """Parse the answer key from the last (text) page. Returns dict qnum→answer(1-4),
    list of cancelled qnums. Hard-fails on any inconsistency."""
    with pdfplumber.open(pdf_path) as pdf:
        text_pages = [i for i, p in enumerate(pdf.pages) if (p.extract_text() or "").strip()]
        if len(text_pages) != 1 or text_pages[0] != len(pdf.pages) - 1:
            fail(f"{os.path.basename(pdf_path)}: key page must be the only text page and last "
                 f"(found text on {text_pages} of {len(pdf.pages)})")
        page = pdf.pages[-1]
        words = page.extract_words(use_text_flow=False, keep_blank_chars=False)
    lines = {}
    for w in words:
        key = round(w["top"] / 6) * 6
        lines.setdefault(key, []).append((w["x0"], w["text"]))
    rows = []
    for key in sorted(lines):
        ws = sorted(lines[key], key=lambda t: t[0])
        rows.append([t for _, t in ws])

    answers, cancelled = {}, []
    for row in rows:
        joined = " ".join(row)
        # title / table-header noise lines — skip entirely
        if re.search(r"دیلک|خساپ|تلااوس|هرامش|هتشر|دورو|نومزآ|هفرح|هب|1404", joined):
            continue
        # pure-CID lines with no digits = (CID-encoded) sub-header «شماره سوال | پاسخ» — skip
        non_digit = [t for t in row if not DIGIT_RE.match(t)]
        if non_digit and all(CID_RE.match(t) for t in non_digit) and not any(DIGIT_RE.match(t) for t in row):
            continue
        toks = [t for t in row if DIGIT_RE.match(t) or is_cancel_token(t)]
        if not toks:
            continue
        if len(toks) == 4:
            a60, q60, a30, q30 = toks  # x0 order: [A(31-60), Q(31-60), A(1-30), Q(1-30)]
        elif len(toks) == 2:
            a30, q30 = toks[0], toks[1]  # single-column (بهسازی): [A, Q]
            a60, q60 = None, None
        else:
            fail(f"{os.path.basename(pdf_path)}: unexpected token row {row!r}")
        for q_tok, a_tok in ((q30, a30), (q60, a60)):
            if q_tok is None:
                continue
            qn = int(q_tok)
            if is_cancel_token(a_tok):
                cancelled.append(qn)
            elif DIGIT_RE.match(a_tok) and a_tok in {"1", "2", "3", "4"}:
                answers[qn] = int(a_tok)
            else:
                fail(f"{os.path.basename(pdf_path)}: bad answer token {a_tok!r} for Q{qn} (row {row!r})")

    all_q = sorted(answers.keys()) + cancelled
    if sorted(all_q) != list(range(1, question_count + 1)):
        missing = [q for q in range(1, question_count + 1) if q not in all_q]
        dupes = {q for q in all_q if all_q.count(q) > 1}
        fail(f"{os.path.basename(pdf_path)}: key integrity broken — missing={missing} dupes={dupes}")
    return answers, sorted(cancelled)


def render_paper_pages(pdf_path, exam_id, target_width=900, quality=62):
    """Render pages 0..N-2 (key page excluded) to grayscale JPEGs. Returns page list."""
    out_dir = os.path.join(PUB_EXAMS, exam_id)
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    doc = pdfium.PdfDocument(pdf_path)
    n = len(doc)
    pages = []
    for i in range(n - 1):  # last page = key (structured in JSON already)
        pil = doc[i].render(scale=max(1.0, target_width / 596.0)).to_pil().convert("L")
        pil = ImageOps.autocontrast(pil, cutoff=1)
        if pil.width > target_width:
            pil = pil.resize((target_width, int(pil.height * target_width / pil.width)), Image.LANCZOS)
        name = f"p{i+1:02d}.jpg"
        pil.save(os.path.join(out_dir, name), quality=quality, optimize=True, progressive=True)
        pages.append(f"/exams/{exam_id}/{name}")
    doc.close()
    return pages


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None,
                    help="build only these exam ids and merge into existing db/official-exams.json")
    args = ap.parse_args()
    only = set(args.only) if args.only else None
    specs = [s for s in EXAMS if only is None or s["id"] in only]
    if only:
        prev_path = os.path.join(DB, "official-exams.json")
        prev = json.loads(open(prev_path, encoding="utf-8").read()) if os.path.exists(prev_path) else {"exams": []}
        # همهٔ آزمون‌های قبلی به‌جز idهایی که الان بازساخته می‌شوند حفظ می‌شوند
        prev_keep = [e for e in prev["exams"] if e["id"] not in only]
    else:
        prev_keep = []
    exams_out = []
    total_bytes = 0
    for spec in specs:
        path = os.path.join(UP, spec["file"])
        if not os.path.exists(path):
            fail(f"missing source file {spec['file']}")
        if "literalKey" in spec:
            # کلید تصویری (بدون لایهٔ متنی در PDF) — از خوانش بصری وریفای‌شده
            answers, cancelled = spec["literalKey"]
        else:
            answers, cancelled = parse_key_page(path, spec["questionCount"])
        pages = render_paper_pages(path, spec["id"])
        size = sum(os.path.getsize(os.path.join(PUB_EXAMS, spec["id"], os.path.basename(p))) for p in pages)
        total_bytes += size
        exams_out.append({
            "id": spec["id"],
            "year": spec.get("year", YEAR),
            "period": spec.get("period", PERIOD),
            "periodOrder": spec.get("periodOrder", PERIOD_ORDER),
            "series": spec["series"],
            "discipline": spec["discipline"],
            "disciplineCode": spec["disciplineCode"],
            "qualification": spec["qualification"],
            "qualificationCode": spec["qualificationCode"],
            "officialTitle": spec["officialTitle"],
            "examDate": spec.get("examDate", EXAM_DATE),
            "durationMin": spec["durationMin"],
            "questionCount": spec["questionCount"],
            "organizer": ORGANIZER,
            "negativeMark": "1/3",
            "answers": {str(q): a for q, a in sorted(answers.items())},
            "cancelled": cancelled,
            "paperPages": pages,
            "sourceFile": spec["file"],
        })
        print(f"{spec['id']}: {len(answers)} answers, {len(cancelled)} cancelled {cancelled}, "
              f"{len(pages)} paper pages, {size/1024:.0f} KB")

    exams_out = prev_keep + exams_out
    archive = {
        "schemaVersion": 1,
        "generatedAt": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
        "note": "آرشیو آزمون‌های رسمی ورود به حرفه — ساختار: سال → دوره → رشته → صلاحیت → سوالات. "
                "کلیدها عیناً از PDF رسمی استخراج و بصری وریفای شده‌اند؛ نمرهٔ منفی ۱/۳ طبق تذکرات دفترچه.",
        "exams": exams_out,
    }
    db_path = os.path.join(DB, "official-exams.json")
    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, separators=(",", ":"))
    os.makedirs(PUB_DATA, exist_ok=True)
    shutil.copyfile(db_path, os.path.join(PUB_DATA, "official-exams.json"))
    print(f"\nTOTAL: {len(exams_out)} exams, images {total_bytes/1024/1024:.1f} MB")
    print(f"WROTE {db_path} ({os.path.getsize(db_path)//1024} KB) + public/data copy")


if __name__ == "__main__":
    main()
