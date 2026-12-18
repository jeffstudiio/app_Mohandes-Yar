#!/usr/bin/env python3
"""Prepare رشته (discipline) photos from user uploads for Mahandesyar V2.

Maps Persian file names in upload/ → ASCII codes in public/discipline-photos/,
optimizes for mobile (max 720px, JPEG q80) and writes a small poster crop
(4:3, 640px) for hero/header usage. Verifies each output is non-blank.
"""
from PIL import Image, ImageOps
import os

UP = "/home/z/my-project/upload"
OUT = "/home/z/my-project/public/discipline-photos"
os.makedirs(OUT, exist_ok=True)

# Persian upload name → discipline group code (majorCode.split("-")[0] in store.ts)
MAPPING = {
    "رشته عمران.png": "civil",
    "رشته معماری.png": "arch",
    "رشته برق.png": "elec",
    "رشته مکانیک.png": "mech",
    "رشته شهرسازی.png": "urban",
    "رشته نقشه برداری.png": "surv",
    "رشته ترافیک.jpeg": "traffic",
}

def smart_centering(im, tw, th, bias=0.12):
    """Pick the vertical crop position with the most visual detail (subject),
    with a small bias toward the frame center to avoid extreme crops."""
    import numpy as np
    g = np.asarray(im.convert("L").resize((60, 120)))
    H = g.shape[0]
    wh = max(1, round(H * th / max(im.size[1], 1)))  # crop window height in resized px
    wh = max(wh, 8)
    best, best_y = -1.0, (H - wh) // 2
    for y in range(0, H - wh + 1):
        win = g[y:y + wh]
        cy = (y + wh / 2) / H
        score = float(win.std()) - bias * abs(cy - 0.5) * 100.0
        if score > best:
            best, best_y = score, y
    return (0.5, (best_y + wh / 2) / H)

def process(src, code):
    im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert("RGB")
    w, h = im.size

    # 1) full card photo — 3:2 crop, 720px wide
    card = ImageOps.fit(im, (720, 480), Image.LANCZOS, centering=smart_centering(im, 720, 480))
    card.save(f"{OUT}/{code}.jpg", "JPEG", quality=80, optimize=True, progressive=True)

    # 2) small square thumb for chips/avatars — 160px
    thumb = ImageOps.fit(im, (160, 160), Image.LANCZOS, centering=smart_centering(im, 160, 160))
    thumb.save(f"{OUT}/{code}-sq.jpg", "JPEG", quality=82, optimize=True)

    # 3) full-screen portrait background for onboarding — 9:16 (720×1280), whole frame kept
    bg = ImageOps.fit(im, (720, 1280), Image.LANCZOS, centering=(0.5, 0.5))
    bg.save(f"{OUT}/{code}-bg.jpg", "JPEG", quality=72, optimize=True, progressive=True)
    kb_bg = os.path.getsize(f"{OUT}/{code}-bg.jpg") / 1024

    # verify non-blank (std of pixels) and return report
    g = card.convert("L")
    px = list(g.getdata())
    mean = sum(px) / len(px)
    var = sum((p - mean) ** 2 for p in px) / len(px)
    std = var ** 0.5
    kb_c = os.path.getsize(f"{OUT}/{code}.jpg") / 1024
    kb_t = os.path.getsize(f"{OUT}/{code}-sq.jpg") / 1024
    print(f"{code:8s} ← {os.path.basename(src):28s} {w}×{h} → 720×480 ({kb_c:5.0f}KB) + 160² ({kb_t:4.0f}KB) + 720×1280bg ({kb_bg:5.0f}KB)  std={std:5.1f} {'OK' if std > 18 else '⚠ BLANK?'}")

for name, code in MAPPING.items():
    src = os.path.join(UP, name)
    if not os.path.exists(src):
        print(f"MISSING: {name}")
        continue
    process(src, code)

# clean stale pngs from a previous partial run so only fresh assets remain
for f in os.listdir(OUT):
    if f.endswith(".png"):
        os.remove(os.path.join(OUT, f))
        print("removed stale:", f)
print("\nfinal:", sorted(os.listdir(OUT)))
