#!/usr/bin/env python3
"""رندر تصاویر وریفای: جلد ۹ PDF + آخرین صفحه (کلید) ۳ فایل برق."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parent.parent
OUT = Path("/tmp/dey-verify")
OUT.mkdir(exist_ok=True)

FILES = ["ترافیک1.pdf", "شهرسازی1.pdf", "عمران-اجرا2.pdf", "عمران-بهسازی1.pdf",
         "عمران-محاسبات2.pdf", "عمران-نظارت2.pdf", "برق-اجرا1.pdf", "برق-طراحی1.pdf", "برق-نظارت1.pdf"]

# جلدها
for i, f in enumerate(FILES, 1):
    doc = pdfium.PdfDocument(str(ROOT / "upload" / f))
    pil = doc[0].render(scale=1100 / doc[0].get_size()[0]).to_pil()
    pil.save(OUT / f"cover-{i:02d}.jpg", quality=80)
    n = len(doc)
    # آخرین صفحه (کلید احتمالی)
    pil = doc[n - 1].render(scale=1500 / doc[n - 1].get_size()[0]).to_pil()
    pil.save(OUT / f"last-{i:02d}.jpg", quality=82)
    # قدم به آخر (برای اطمینان از اینکه کلید همان آخر است)
    if n >= 2:
        pil = doc[n - 2].render(scale=900 / doc[n - 2].get_size()[0]).to_pil()
        pil.save(OUT / f"penult-{i:02d}.jpg", quality=70)
    doc.close()
    print(f"{i:02d} {f}: pages={n} cover+last rendered")

print("done ->", OUT)
