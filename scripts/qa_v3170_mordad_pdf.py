#!/usr/bin/env python3
"""QA نسخهٔ V3.17.0 — فاز ۱: صفحات رسمی PDF مرداد ۱۴۰۳ آنلاین شد (۱۰ آزمون).

۱) آرشیو سرو‌شده ۶۴ آزمون؛ paperPages ده آزمون PDFدار = شمار واقعی صفحات؛ sourceFile=PDF
۲) تصاویر عمومی public/exams/<id>/pNN.jpg (۱۵۸ فایل، سالم)
۳) فایل سؤالات: schemaVersion 2، ۴ گزینهٔ سالم؛ qPage اگر پُر شد مقادیر در محدودهٔ paperPages
۴) اپ: ریشهٔ dev = 200 و نسخهٔ 0.3.17.0
(وریفای کامل qPage/کلید/شکل در فاز ۲ با OCR — qa_v3180)
"""
import json
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path('/home/z/my-project')
BASE = 'http://localhost:3000'
ok = fail = 0


def check(name, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'PASS [{ok:02d}] {name}')
    else:
        fail += 1
        print(f'FAIL {name} {detail}')


def http_get(url):
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return r.status, r.read()
    except Exception as e:  # noqa: BLE001
        return 0, str(e).encode()


PAGES = {
    '1403-mordad-elec-execution': 17, '1403-mordad-elec-design': 21,
    '1403-mordad-elec-supervision': 15, '1403-mordad-traffic': 12,
    '1403-mordad-urban': 19, '1403-mordad-civil-execution': 14,
    '1403-mordad-civil-rehab': 11, '1403-mordad-civil-excavation': 10,
    '1403-mordad-civil-design': 24, '1403-mordad-civil-supervision': 15,
}

st, blob = http_get(f'{BASE}/data/official-exams.json')
check('آرشیو سرو شده', st == 200, f'st={st}')
arch = json.loads(blob) if st == 200 else {'exams': []}
check('۶۴ آزمون در آرشیو', len(arch['exams']) == 64, str(len(arch['exams'])))
check('۱۶ آزمون مرداد', sum(1 for e in arch['exams'] if e['period'] == 'مرداد') == 16)
ex = {e['id']: e for e in arch['exams']}
for eid, np in PAGES.items():
    e = ex.get(eid, {})
    check(f'paperPages {eid}={np}', len(e.get('paperPages', [])) == np, str(len(e.get('paperPages', []))))
    check(f'sourceFile=PDF {eid}', str(e.get('sourceFile', '')).endswith('.pdf'), str(e.get('sourceFile')))
    answers = e.get('answers') or {}
    vals = [int(v) for k, v in answers.items() if v is not None]
    check(f'کلید کامل ۱..۴ {eid}', len(answers) >= 28 and all(1 <= v <= 4 for v in vals), f'{len(answers)} keys')

img_missing = []
for eid, np in PAGES.items():
    for i in range(1, np + 1):
        p = ROOT / 'public' / 'exams' / eid / f'p{i:02d}.jpg'
        if not p.exists() or p.stat().st_size < 20000:
            img_missing.append(f'{eid}/p{i:02d}')
check('۱۵۸ تصویر عمومی صفحات', not img_missing, str(img_missing[:6]))

for eid in PAGES:
    st, blob = http_get(f'{BASE}/data/exam-questions/{eid}.json')
    check(f'فایل سؤالات سرو شده {eid}', st == 200)
    if st != 200:
        continue
    d = json.loads(blob)
    check(f'schemaVersion 2 {eid}', d.get('schemaVersion') == 2, str(d.get('schemaVersion')))
    bad = [q['n'] for q in d['questions'] if len(q.get('opts') or []) != 4 or any(not str(o).strip() for o in q['opts'])]
    check(f'۴ گزینهٔ سالم {eid}', not bad, str(bad[:5]))
    qp = d.get('qPage') or {}
    np = PAGES[eid]
    check(f'qPage محدودهٔ صحیح {eid}', all(isinstance(v, int) and 0 <= v < np for v in qp.values()), str(qp))

st, blob = http_get(f'{BASE}/')
check('ریشهٔ dev = 200', st == 200, f'st={st}')
pkg = json.loads((ROOT / 'package.json').read_text(encoding='utf-8'))
check('نسخهٔ 0.3.18.0', pkg['version'] == '0.3.18.0', pkg['version'])
stt = (ROOT / 'src' / 'components' / 'mhy' / 'settings.tsx').read_text(encoding='utf-8')
check('APP_VERSION V3.18.0', 'V3.18.0' in stt)

print(f'\n==== QA نتیجه: {ok} پاس / {fail} خطا ====')
sys.exit(1 if fail else 0)
