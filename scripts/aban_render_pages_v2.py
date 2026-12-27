#!/usr/bin/env python3
"""رندر صفحات ۶ دفترچهٔ جدید آبان ۱۴۰۳ (معماری×۲، مکانیک×۳، نقشه‌برداری) → public/exams/<id>/pNN.jpg
مطابق سبک ۱۰ آزمون قبلی آبان (V3.13.2): عرض ~900px، JPEG، همهٔ صفحات شامل جلد و صفحهٔ کلید.
خروجی: merge در scripts/aban1403_pages.json (گزارش کامل ۱۶ آزمونی)."""
import json
import pathlib

import pypdfium2 as pdfium

ROOT = pathlib.Path('/home/z/my-project')
UP = ROOT / 'upload'
PUB = ROOT / 'public' / 'exams'

EXAMS = {
    '1403-aban-arch-execution': 'معماری-اجرا-آبان-1403-v2.pdf',
    '1403-aban-arch-supervision': 'معماری-نظارت-آبان-1403-v2.pdf',
    '1403-aban-mech-execution': 'مکانیک-اجرا-آبان-1403-v2.pdf',
    '1403-aban-mech-design': 'مکانیک-طراحی-آبان-1403-v2.pdf',
    '1403-aban-mech-supervision': 'مکانیک-نظارت-آبان-1403-v2.pdf',
    '1403-aban-surveying': 'نقشه-برداری-آبان-1403-v2.pdf',
}

TARGET_W = 900.0

report_path = ROOT / 'scripts' / 'aban1403_pages.json'
result = json.loads(report_path.read_text(encoding='utf-8'))

for eid, fname in EXAMS.items():
    pdf_path = UP / fname
    if not pdf_path.exists():
        raise SystemExit(f'MISSING PDF: {fname}')
    out_dir = PUB / eid
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf = pdfium.PdfDocument(str(pdf_path))
    paths = []
    for i in range(len(pdf)):
        img = pdf[i].render(scale=TARGET_W / pdf[i].get_size()[0]).to_pil().convert('RGB')
        out = out_dir / f'p{i + 1:02d}.jpg'
        img.save(str(out), 'JPEG', quality=80)
        paths.append(f'/exams/{eid}/p{i + 1:02d}.jpg')
    pdf.close()
    result[eid] = {'sourceFile': fname, 'nPages': len(paths), 'paperPages': paths}
    print(f'{eid}: {len(paths)} pages -> {out_dir}')

report_path.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
print(f'total exams in report: {len(result)} · total pages: {sum(v["nPages"] for v in result.values())} — report: {report_path}')
