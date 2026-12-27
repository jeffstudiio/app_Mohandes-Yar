#!/usr/bin/env python3
"""Probe: render first/last pages of the 10 Aban 1403 PDFs to inspect structure."""
import pypdfium2 as pdfium
import pathlib, sys

UP = pathlib.Path('/home/z/my-project/upload')
OUT = pathlib.Path('/tmp/aban-probe')
OUT.mkdir(exist_ok=True)

files = sorted(UP.glob('*آبان-1403-v2.pdf'))
print(f'{len(files)} files')
for f in files:
    pdf = pdfium.PdfDocument(str(f))
    n = len(pdf)
    for tag, idx in [('first', 0), ('last', n - 1)]:
        page = pdf[idx]
        bmp = page.render(scale=1.5)  # ~108 dpi
        img = bmp.to_pil()
        out = OUT / f'{f.stem.replace("-آبان-1403-v2","")}-{tag}.jpg'
        img.save(str(out), quality=70)
        print(f'{f.name}: {n}p -> {out.name} {img.size}')
    pdf.close()
