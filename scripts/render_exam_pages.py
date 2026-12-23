#!/usr/bin/env python3
"""Render key pages of exam PDFs to JPEG for visual verification."""
import os

import pypdfium2 as pdfium

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = os.path.join(ROOT, "upload")

JOBS = [
    ("تاسیسات-برقی-اجرا-خرداد1404-1.pdf", 14, "elec_exec_key"),
    ("تاسیسات-برقی-طراحی-خرداد1404.pdf", 19, "elec_design_key"),
    ("عمران-بهسازی-خرداد1404-1.pdf", 9, "civil_rehab_key"),
    ("تاسیسات-برقی-طراحی-خرداد1404.pdf", 0, "elec_design_p0"),
    ("تاسیسات-برقی-طراحی-خرداد1404.pdf", 1, "elec_design_p1"),
    ("ترافیک-خرداد1404-1.pdf", 0, "traffic_p0"),
]

os.makedirs("/tmp/exam_keys/img", exist_ok=True)
for fname, page_idx, tag in JOBS:
    pdf = pdfium.PdfDocument(os.path.join(UP, fname))
    page = pdf[page_idx]
    bitmap = page.render(scale=1.6)
    pil = bitmap.to_pil()
    pil.convert("RGB").save(f"/tmp/exam_keys/img/{tag}.jpg", quality=72)
    print(f"{tag}: page {page_idx} of {fname} -> {pil.size}")
    page.close()
    pdf.close()
