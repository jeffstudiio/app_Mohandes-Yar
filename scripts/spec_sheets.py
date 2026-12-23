#!/usr/bin/env python3
"""Build 2 contact sheets of the 'مشخصات آزمون' band from each cover page (10 exams).

Each crop: page 0, y in [0.375, 0.585], width scaled to 860 → stacked vertically
with labels. Text stays legible for exact reading of تاریخ/تعداد/زمان.
"""
import os

import pypdfium2 as pdfium
from PIL import Image, ImageDraw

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

CROPS = []
for fname in FILES:
    pdf = pdfium.PdfDocument(os.path.join(UP, fname))
    page = pdf[0]
    pil = page.render(scale=2.0).to_pil().convert("L")
    w, h = pil.size
    y0, y1 = int(h * 0.375), int(h * 0.585)
    crop = pil.crop((0, y0, w, y1))
    # scale to width 860
    nw = 860
    nh = int(crop.height * nw / crop.width)
    crop = crop.resize((nw, nh), Image.LANCZOS)
    CROPS.append((fname, crop))
    page.close()
    pdf.close()

os.makedirs("/tmp/exam_keys/img", exist_ok=True)
for half in (0, 1):
    group = CROPS[half * 5: half * 5 + 5]
    label_h = 26
    total_h = sum(c.height + label_h + 8 for _, c in group)
    sheet = Image.new("L", (880, total_h + 10), 255)
    dr = ImageDraw.Draw(sheet)
    y = 5
    for fname, crop in group:
        dr.text((8, y), fname[:60], fill=0)
        y += label_h
        sheet.paste(crop, (10, y))
        y += crop.height + 8
        dr.line((0, y - 4, 880, y - 4), fill=180, width=2)
    out = f"/tmp/exam_keys/img/spec_sheet_{half+1}.jpg"
    sheet.save(out, quality=80)
    print(f"{out}: {sheet.size}")
