#!/usr/bin/env python3
"""پروب کلید ۷ فایل جدید دی ۱۴۰۴: پارس متنی + شناسایی سطرهای مبهم با مختصات."""
import re
import pdfplumber

UP = "/home/z/my-project/upload"
CANCEL_RE = re.compile(r"^(فذح|حذف)$")
CID_RE = re.compile(r"^\(cid:")
DIGIT_RE = re.compile(r"^\d+$")

FILES = ["گودبرداری1.pdf", "معماری-اجرا2.pdf", "معماری-نظارت2.pdf",
         "مکانیک-اجرا1.pdf", "مکانیک-طراحی1.pdf", "مکانیک-نظارت1.pdf"]


def is_cancel(t):
    return CANCEL_RE.match(t) or (CID_RE.match(t) and len(re.findall(r"\(cid:\d+\)", t)) == 3)


for f in FILES:
    with pdfplumber.open(f"{UP}/{f}") as pdf:
        page = pdf.pages[-1]
        words = page.extract_words(use_text_flow=False, keep_blank_chars=False)
    lines = {}
    for w in words:
        key = round(w["top"] / 6) * 6
        lines.setdefault(key, []).append((w["x0"], w["top"], w["text"]))
    answers, cancelled, ambiguous = {}, [], []
    for key in sorted(lines):
        ws = sorted(lines[key], key=lambda t: t[0])
        toks = [(x, top, t) for x, top, t in ws if DIGIT_RE.match(t) or is_cancel(t)]
        joined = " ".join(t for _, _, t in ws)
        if re.search(r"دیلک|خساپ|تلااوس|هرامش|هتشر|دورو|نومزآ|هفرح|هب|1404", joined):
            continue
        nd = [t for _, _, t in toks if not DIGIT_RE.match(t)]
        if nd and all(CID_RE.match(t) for t in nd) and not any(DIGIT_RE.match(t) for _, _, t in toks):
            continue
        if len(toks) == 4:
            a60, q60, a30, q30 = toks
            pairs = [(q30, a30), (q60, a60)]
        elif len(toks) == 2:
            pairs = [(toks[0], toks[1])]
        else:
            ambiguous.append((key, [(t, round(top, 1), round(x, 1)) for x, top, t in ws]))
            continue
        for q_tok, a_tok in pairs:
            qn = int(q_tok[2])
            if is_cancel(a_tok[2]):
                cancelled.append(qn)
            elif a_tok[2] in {"1", "2", "3", "4"}:
                answers[qn] = int(a_tok[2])
            else:
                ambiguous.append((key, [(t, round(top, 1), round(x, 1)) for x, top, t in ws]))
    print(f"== {f}: answered={len(answers)} cancelled={sorted(cancelled)} ambiguous={len(ambiguous)}")
    for key, items in ambiguous:
        print(f"   y~{key}: {items}")
    if answers and not ambiguous:
        ks = sorted(answers)
        print(f"   q1..qN complete: {ks == list(range(1, max(ks)+1))}, max={max(ks)}")
