#!/usr/bin/env python3
"""کراپ ردیف‌های حذف کلید معماری اجرا/نظارت دی — وریفای بصری جای‌گذاری ستون‌ها."""
from pathlib import Path
import re

import pdfplumber
import pypdfium2 as pdfium
from PIL import Image

UP = Path("/home/z/my-project/upload")
OUT = Path("/tmp/dey2-crops")
OUT.mkdir(exist_ok=True)
CANCEL_RE = re.compile(r"^(فذح|حذف)$")

for f in ["معماری-اجرا2.pdf", "معماری-نظارت2.pdf"]:
    with pdfplumber.open(UP / f) as pdf:
        page = pdf.pages[-1]
        words = page.extract_words(use_text_flow=False, keep_blank_chars=False)
    doc = pdfium.PdfDocument(UP / f)
    pil = doc[len(doc) - 1].render(scale=4).to_pil()
    doc.close()
    rows = {}
    for w in words:
        key = round(w["top"] / 6) * 6
        rows.setdefault(key, []).append(w)
    for key in sorted(rows):
        ws = sorted(rows[key], key=lambda t: t["x0"])
        cancels = [w for w in ws if CANCEL_RE.match(w["text"])]
        if not cancels:
            continue
        w = cancels[0]
        digits = sorted([v for v in ws if v["text"].isdigit()], key=lambda t: t["x0"])
        qs = [v["text"] for v in digits if len(v["text"]) <= 2]
        x0 = max(0, int(min(v["x0"] for v in ws) * 4) - 30)
        x1 = min(pil.width, int(max(v["x1"] for v in ws) * 4) + 30)
        top = max(0, int(w["top"] * 4) - 22)
        bot = min(pil.height, int(w["bottom"] * 4) + 22)
        c = pil.crop((x0, top, x1, bot))
        c = c.resize((int(c.width * 1.6), int(c.height * 1.6)), Image.LANCZOS)
        p = OUT / f"{f.replace('.pdf','')}-cancel-{qs}.png"
        c.save(p)
        print(f"{f}: cancel row nums={qs} -> {p.name}")
