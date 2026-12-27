#!/usr/bin/env python3
"""رندر همهٔ صفحات ۱۰ دفترچهٔ آبان ۱۴۰۳ → public/exams/<id>/pNN.jpg
مطابق سبک ۱۴۰۴: عرض ~900px، JPEG. خروجی: فهرست صفحات برای آرشیو."""
import json
import pathlib
import sys

import pypdfium2 as pdfium

ROOT = pathlib.Path('/home/z/my-project')
UP = ROOT / 'upload'
PUB = ROOT / 'public' / 'exams'

# examId -> source PDF (نام در upload/)
EXAMS = {
    '1403-aban-elec-execution': 'برق-اجرا-آبان-1403-v2.pdf',
    '1403-aban-elec-design': 'برق-طراحی-آبان-1403-v2.pdf',
    '1403-aban-elec-supervision': 'برق-نظارت-آبان-1403-v2.pdf',
    '1403-aban-traffic': 'ترافیک-آبان-1403-v2.pdf',
    '1403-aban-urban': 'شهرسازی-آبان-1403-v2.pdf',
    '1403-aban-civil-execution': 'عمران-اجرا-آبان-1403-v2.pdf',
    '1403-aban-civil-rehab': 'عمران-بهسازی-آبان-1403-v2.pdf',
    '1403-aban-civil-excavation': 'عمران-گودبرداری-آبان-1403-v2.pdf',
    '1403-aban-civil-design': 'عمران-محاسبات-آبان-1403-v2.pdf',
    '1403-aban-civil-supervision': 'عمران-نظارت-آبان-1403-v2.pdf',
}

TARGET_W = 900.0

result = {}
for eid, fname in EXAMS.items():
    pdf_path = UP / fname
    if not pdf_path.exists():
        print(f'MISSING PDF: {fname}', file=sys.stderr)
        sys.exit(1)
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

report = ROOT / 'scripts' / 'aban1403_pages.json'
report.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
print(f'total pages: {sum(v["nPages"] for v in result.values())} — report: {report}')
