#!/usr/bin/env python3
"""کراپ سلول‌های مبهم (ران سه‌گلیفی CID) کلید ۳ فایل دی جدید + شمارهٔ سؤال کنارش."""
from pathlib import Path
import re

import pdfplumber
import pypdfium2 as pdfium
from PIL import Image

UP = Path("/home/z/my-project/upload")
OUT = Path("/tmp/dey2-crops")
OUT.mkdir(exist_ok=True)
CID3 = re.compile(r"^(?:\(cid:\d+\)){3}$")

FILES = {
    "گودبرداری1.pdf": None,      # همهٔ ردیف‌های CID
    "مکانیک-طراحی1.pdf": [3],
    "مکانیک-نظارت1.pdf": [30],
}

for f, only in FILES.items():
    with pdfplumber.open(UP / f) as pdf:
        page = pdf.pages[-1]
        words = page.extract_words(use_text_flow=False, keep_blank_chars=False)
    doc = pdfium.PdfDocument(UP / f)
    pil = doc[len(doc) - 1].render(scale=4).to_pil()  # 288 dpi
    doc.close()
    hits = []
    for w in words:
        if CID3.match(w["text"]):
            hits.append(w)
    for i, w in enumerate(hits, 1):
        qn = None
        for v in words:
            if v["text"].isdigit() and abs(v["top"] - w["top"]) < 4 and v["x0"] > w["x1"] and v["x0"] - w["x1"] < 120:
                qn = v["text"]
                break
        if only and (qn is None or int(qn) not in only):
            continue
        x0 = max(0, int(w["x0"] * 4) - 90)
        x1 = min(pil.width, int((w["x1"]) * 4) + 260)
        top = max(0, int(w["top"] * 4) - 26)
        bot = min(pil.height, int(w["bottom"] * 4) + 26)
        c = pil.crop((x0, top, x1, bot))
        c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
        p = OUT / f"{f.replace('.pdf','')}-row{i:02d}-q{qn}.png"
        c.save(p)
        print(f"{f}: cell q={qn} top={w['top']:.0f} -> {p.name} ({c.width}x{c.height})")
