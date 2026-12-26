#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""رندر صفحات دفترچه برای نمایش در اپ: PDF → public/exams/<examId>/pNN.jpg
Usage: python3 scripts/admin_render_pages.py <pdf> <out_dir> [scale_dpi]
"""
import sys
from pathlib import Path

import pypdfium2 as pdfium

pdf_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 150
out_dir.mkdir(parents=True, exist_ok=True)
pdf = pdfium.PdfDocument(str(pdf_path))
for i in range(len(pdf)):
    out = out_dir / f"p{i + 1:02d}.jpg"
    img = pdf[i].render(scale=dpi / 72).to_pil()
    img.convert("RGB").save(out, "JPEG", quality=80)
print(f"rendered {len(pdf)} pages -> {out_dir}")
