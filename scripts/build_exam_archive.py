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
    exams_out = []
    total_bytes = 0
    for spec in EXAMS:
        path = os.path.join(UP, spec["file"])
        if not os.path.exists(path):
            fail(f"missing source file {spec['file']}")
        answers, cancelled = parse_key_page(path, spec["questionCount"])
        pages = render_paper_pages(path, spec["id"])
        size = sum(os.path.getsize(os.path.join(PUB_EXAMS, spec["id"], os.path.basename(p))) for p in pages)
        total_bytes += size
        exams_out.append({
            "id": spec["id"],
            "year": YEAR,
            "period": PERIOD,
            "periodOrder": PERIOD_ORDER,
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
