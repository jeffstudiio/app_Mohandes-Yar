#!/usr/bin/env python3
"""استخراج اولیهٔ کلید ۹ PDF دی‌ماه ۱۴۰۴ — بدون hard-fail، فقط گزارش + مقایسه با متن پیام کاربر."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdfplumber
from build_exam_archive import is_cancel_token, DIGIT_RE, ROOT as _ROOT

ROOT = Path(_ROOT)
UP = ROOT / "upload"

FILES = {
    "عمران-اجرا2.pdf": (1, 60),
    "عمران-محاسبات2.pdf": (1, 60),
    "عمران-نظارت2.pdf": (1, 60),
    "عمران-بهسازی1.pdf": (1, 30),
    "برق-اجرا1.pdf": (1, 60),
    "برق-طراحی1.pdf": (1, 60),
    "برق-نظارت1.pdf": (1, 60),
    "ترافیک1.pdf": (1, 60),
    "شهرسازی1.pdf": (1, 60),
}

# استخراج متنی پیام کاربر (اختیاری برای مقایسه) — از پیام: فقط ۷ فایل برق نداشت
MSG = {
    "ترافیک1.pdf": {1:2,2:3,3:1,4:2,5:4,6:4,7:1,8:3,9:2,10:1,11:2,12:3,13:3,14:4,15:1,16:4,17:4,18:1,19:2,20:2,21:3,22:1,23:3,24:2,25:2,26:4,27:3,28:4,29:2,30:3,
                    31:1,32:1,34:2,35:4,37:1,38:3,40:4,41:1,42:4,43:2,44:1,45:4,46:3,47:2,48:1,49:4,50:2,51:1,52:4,53:3,54:2,55:1,56:2,57:3,58:1,59:3,60:4},
    "شهرسازی1.pdf": {1:4,2:4,3:3,4:1,5:2,6:1,7:4,8:3,9:2,10:2,11:1,12:4,13:4,14:3,15:1,16:3,17:1,18:2,19:2,20:3,21:4,22:1,23:4,24:3,25:2,26:3,27:1,28:4,29:2,30:1,
                     31:3,32:4,33:4,34:1,35:3,36:4,38:3,39:4,40:2,41:1,42:3,43:4,44:1,45:2,46:1,47:3,48:3,49:2,50:4,51:1,52:2,53:3,54:1,55:4,56:2,57:2,59:4,60:2},
    "عمران-اجرا2.pdf": {1:1,2:3,3:4,4:3,5:1,6:2,7:3,8:2,9:3,10:4,11:2,12:1,13:4,14:4,15:1,16:3,17:2,18:1,19:4,20:2,21:3,22:2,23:1,24:2,25:4,26:2,28:1,30:4,
                        31:3,32:1,33:3,34:2,35:1,36:4,37:2,38:3,39:1,40:4,41:3,42:1,43:3,44:4,45:1,46:3,47:2,48:2,49:3,50:1,51:1,52:4,53:4,54:2,55:3,57:3,58:1,59:2,60:4},
    "عمران-بهسازی1.pdf": {1:3,2:3,4:4,5:2,6:3,8:4,9:2,10:1,11:3,12:4,13:4,14:2,15:3,17:2,18:1,19:3,20:1,21:2,22:4,23:1,24:4,25:2,26:1,27:4,28:2,29:3,30:1},
    "عمران-محاسبات2.pdf": {1:3,2:1,3:4,4:2,5:3,6:2,7:3,8:1,9:4,10:4,11:2,12:3,13:2,14:1,15:4,16:1,17:3,18:4,19:2,20:1,21:3,22:1,23:2,24:4,25:1,26:2,27:3,28:1,29:4,30:4,
                           31:2,32:1,33:3,34:4,35:2,36:1,37:3,38:4,39:2,40:3,41:1,42:2,43:3,44:1,45:4,46:2,47:3,48:1,49:2,50:2,51:1,52:3,53:1,54:2,55:4,56:3,57:1,58:2,59:4,60:3},
    "عمران-نظارت2.pdf": {1:3,2:4,3:2,4:1,5:3,6:1,7:4,8:2,9:3,10:1,11:4,12:2,13:3,14:1,15:4,16:2,17:3,18:2,19:4,21:2,22:3,23:1,24:2,25:4,26:1,27:3,28:2,29:4,30:1,
                         31:2,32:3,33:1,34:2,35:4,36:1,37:3,38:2,40:4,41:3,42:2,43:4,44:1,45:2,46:4,47:3,49:2,51:4,52:1,53:4,54:3,55:2,56:2,57:4,58:1,59:3,60:1},
}

out = {}
for fname, (_, qmax) in FILES.items():
    path = UP / fname
    with pdfplumber.open(path) as pdf:
        text_pages = [i for i, p in enumerate(pdf.pages) if (p.extract_text() or "").strip()]
        info = {"pages": len(pdf.pages), "textPages": text_pages, "answers": {}, "cancelled": [], "badRows": []}
        if text_pages != [len(pdf.pages) - 1]:
            info["STRUCT"] = "UNEXPECTED"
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
    for row in rows:
        joined = " ".join(row)
        if re.search(r"دیلک|خساپ|تلااوس|هرامش|هتشر|دورو|نومزآ|هفرح|هب|1404", joined):
            continue
        non_digit = [t for t in row if not DIGIT_RE.match(t)]
        if non_digit and all(str(t).startswith("(cid:") for t in non_digit) and not any(DIGIT_RE.match(t) for t in row):
            continue
        toks = [t for t in row if DIGIT_RE.match(t) or is_cancel_token(t)]
        if not toks:
            continue
        if len(toks) == 4:
            pairs = ((toks[3], toks[2]), (toks[1], toks[0]))
        elif len(toks) == 2:
            pairs = ((toks[1], toks[0]),)
        else:
            info["badRows"].append(row)
            continue
        for q_tok, a_tok in pairs:
            qn = int(q_tok)
            if is_cancel_token(a_tok):
                info["cancelled"].append(qn)
            elif a_tok in {"1", "2", "3", "4"}:
                info["answers"][qn] = int(a_tok)
            else:
                info["badRows"].append(row)
    info["count"] = len(info["answers"])
    ns = sorted(info["answers"]) + info["cancelled"]
    info["missing"] = [q for q in range(1, qmax + 1) if q not in ns]
    info["beyond"] = [q for q in ns if q > qmax]
    msg = MSG.get(fname)
    if msg is not None:
        diff = {}
        for q, a in msg.items():
            pa = info["answers"].get(q)
            if pa is not None and pa != a:
                diff[q] = (a, pa)
        extra = sorted(set(info["answers"]) - set(msg))
        info["msgMismatch"] = diff
        info["msgMissingInMsg"] = extra  # در پیام مقدار نداشت (احتمالاً دراپ‌اوت استخراج)
    out[fname] = info

for f, info in out.items():
    print(f"\n== {f}: pages={info['pages']} textPages={info['textPages']} answers={info['count']} cancelled={sorted(info['cancelled'])}")
    if info.get("STRUCT"):
        print("   STRUCT:", info["STRUCT"])
    if info["badRows"]:
        print("   badRows:", info["badRows"][:6])
    if info["missing"]:
        print("   missing(<=qmax):", info["missing"])
    if info["beyond"]:
        print("   beyond qmax:", info["beyond"])
    if "msgMismatch" in info and info["msgMismatch"]:
        print("   msgMismatch {q: (msg, parse)}:", info["msgMismatch"])
    if "msgMissingInMsg" in info and info["msgMissingInMsg"]:
        print("   msgMissingInMsg (در استخراج پیام نبود):", info["msgMissingInMsg"])

(ROOT / "scripts" / "dey-keys-diag.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("\nsaved scripts/dey-keys-diag.json")
