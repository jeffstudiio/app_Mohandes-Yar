#!/usr/bin/env python3
"""کراپ قطعی ردیف‌های اختلافی با شبکهٔ تصحیح‌شده (ردیف ۳۱ از پایینِ هدر) + ستون شماره."""
from PIL import Image, ImageOps
from pathlib import Path
import numpy as np

OUT = Path('/tmp/dey-verify')
ROW_H = 86.75
ROW31_TOP = 540.0  # برای hi-07؛ برای هر فایل جدا محاسبه می‌شود

def grid_for(src):
    im = Image.open(src).convert('L')
    band = ImageOps.autocontrast(im.crop((330, 380, 977, 3250)), cutoff=0.5)
    a = np.array(band)
    dark = (a < 150)
    col = dark[:, 40:(655 - 330 - 40)]
    rowdark = col.mean(axis=1)
    cand = np.where(rowdark > 0.01)[0]
    clusters = []
    for r in cand:
        if clusters and r - clusters[-1][-1] <= 12:
            clusters[-1].append(r)
        else:
            clusters.append([r])
    glyphs = [(c[0] + 380, c[-1] + 380) for c in clusters if 20 < c[-1] - c[0] <= 45]
    # گلیف اول بعد از هدر = ردیف ۳۱ (متن هدر بلندتر است و فیلتر شده)
    first = glyphs[0]
    center0 = (first[0] + first[1]) / 2
    top31 = center0 - ROW_H / 2
    print(f'  glyphs={len(glyphs)} (انتظار ۳۰) first_center={center0:.0f}')
    return im, top31

def rows_crop(src, rows_q, tag):
    im, top31 = grid_for(src)
    crops = []
    for q in rows_q:
        top = int(top31 + (q - 31) * ROW_H)
        bot = int(top31 + (q - 30) * ROW_H)
        c = im.crop((330, top - 1, 990, bot + 1))
        c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
        crops.append((q, c))
    W = max(c.width for _, c in crops)
    H = sum(c.height for _, c in crops) + 6 * (len(crops) + 1)
    sheet = Image.new('RGB', (W, H), 'white')
    y = 6
    for q, c in crops:
        sheet.paste(c.convert('RGB'), (0, y)); y += c.height + 6
    sheet.save(OUT / f'rows-{tag}-v2.jpg', quality=90)
    print(tag, sheet.size, 'top31', round(top31, 1))

rows_crop(OUT / 'hi-07.png', [31, 44, 45, 53, 54, 57, 59, 60], 'exec')
rows_crop(OUT / 'hi-08.png', [31, 50, 53, 54], 'design')
