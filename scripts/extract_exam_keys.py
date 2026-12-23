#!/usr/bin/env python3
"""Extract exact answer keys from official exam key PDFs (خرداد ۱۴۰۴) with pdfplumber.

Outputs per file: page count + all words with positions (to reconstruct RTL columns)
+ extracted table cells, so the parsing step can be verified cell-by-cell.
"""
import json
import os
import sys

import pdfplumber

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = os.path.join(ROOT, "upload")

FILES = [
    "تاسیسات-برقی-اجرا-خرداد1404-1.pdf",
    "تاسیسات-برقی-طراحی-خرداد1404.pdf",
    "تاسیسات-برقی-نظارت-خرداد1404.pdf",
    "تاسیسات-مکانیکی-اجرا-خرداد1404.pdf",
    "تاسیسات-مکانیکی-طراحی-خرداد1404-1.pdf",
    "تاسیسات-مکانیکی-نظارت-خرداد1404.pdf",
    "ترافیک-خرداد1404-1.pdf",
    "شهرسازی-خرداد1404.pdf",
    "عمران-اجرا-خرداد-1404-3.pdf",
    "عمران-بهسازی-خرداد1404-1.pdf",
]

out = {}
for fname in FILES:
    path = os.path.join(UP, fname)
    rec = {"pages": []}
    with pdfplumber.open(path) as pdf:
        rec["n_pages"] = len(pdf.pages)
        for pi, page in enumerate(pdf.pages):
            words = page.extract_words(use_text_flow=False, keep_blank_chars=False)
            # group words into lines by top coordinate
            lines = {}
            for w in words:
                key = round(w["top"] / 4) * 4
                lines.setdefault(key, []).append((w["x0"], w["text"]))
            line_list = []
            for key in sorted(lines):
                ws = sorted(lines[key], key=lambda t: t[0])
                line_list.append(" | ".join(t for _, t in ws))
            rec["pages"].append({"index": pi, "lines": line_list})
    out[fname] = rec

os.makedirs("/tmp/exam_keys", exist_ok=True)
with open("/tmp/exam_keys/raw_extract.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

# print a compact view
for fname, rec in out.items():
    print("=" * 70)
    print(f"FILE: {fname}  pages={rec['n_pages']}")
    for p in rec["pages"]:
        print(f"  --- page {p['index']} ---")
        for ln in p["lines"]:
            print("   ", ln)
