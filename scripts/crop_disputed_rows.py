#!/usr/bin/env python3
"""کراپ قطعی ردیف‌های اختلافی کلید برق — شبکهٔ خطوط جدول با درون‌یابی + شمارهٔ سؤال داخل کراپ."""
from PIL import Image, ImageOps
from pathlib import Path
import numpy as np

OUT = Path('/tmp/dey-verify')

def detect_lines(im, x0=240, x1=660, y0=300, y1=3000):
    band = im.crop((x0, x1 and x0, x1, y1)) if False else im.crop((x0, y0, x1, y1))
    band = ImageOps.autocontrast(band, cutoff=0.5)
    a = np.array(band)
    dark = (a < 170).mean(axis=1)
    cand = np.where(dark > 0.45)[0]
    lines = []
    for r in cand:
        if not lines or r - lines[-1] > 6:
            lines.append(int(r) + y0)
    return lines

def row_geometry(lines):
    """خطوط هر ۴ ردیف → گام ردیف = میانگین گام/۴. اولین خط = پایان هدر."""
    g = (lines[-1] - lines[0]) / (len(lines) - 1) / 4.0
    header_end = lines[0]
    return header_end, g

def crop_rows(src, rows_q, tag):
    im = Image.open(src)
    lines = detect_lines(im)
    header_end, g = row_geometry(lines)
    print(tag, 'lines', lines, 'rowH', round(g, 1), 'headerEnd', header_end)
    crops = []
    for q in rows_q:
        k = q - 31
        top = int(header_end + k * g)
        bot = int(header_end + (k + 1) * g)
        # کمی فاصله برای شمارهٔ کامل
        c = im.crop((240, top - 2, 700, bot + 2))
        c = c.resize((c.width * 4, c.height * 4), Image.LANCZOS)
        crops.append((q, c))
    W = max(c.width for _, c in crops)
    H = sum(c.height for _, c in crops) + 6 * (len(crops) + 1)
    sheet = Image.new('RGB', (W, H), 'white')
    y = 6
    for q, c in crops:
        sheet.paste(c, (0, y)); y += c.height + 6
    sheet.save(OUT / f'rows-{tag}.jpg', quality=90)
    print(tag, sheet.size)

crop_rows(OUT / 'hi-07.png', [44, 45, 53, 54, 57, 58, 59, 60], 'exec')
crop_rows(OUT / 'hi-08.png', [31, 50, 53, 54], 'design')
