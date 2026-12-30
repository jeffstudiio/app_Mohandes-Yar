#!/usr/bin/env python3
"""QA نسخهٔ V3.19.0 — PDF رسمی مرداد ۱۴۰۳ کامل شد: هر ۱۶ آزمون (موج دوم: معماری×۲، مکانیک×۳، نقشه‌برداری).

۱) آرشیو سرو‌شده ۶۴ آزمون؛ paperPages ۱۶ آزمون PDFدار = ۲۴۱ صفحه؛ sourceFile=PDF
۲) تصاویر عمومی public/exams/<id>/pNN.jpg (۲۴۱ فایل، سالم)
۳) فایل سؤالات: schemaVersion 2، ۴ گزینهٔ سالم، qPage پوشش کامل ۱..N + یکنوا، method=pdf-verified
۴) کلید رسمی PDF ⟂ answers آرشیو (۱۶ آزمون) + حذف رسمی (نقشه‌برداری q58)
۵) اپ: ریشهٔ dev = 200 و نسخهٔ 0.3.19.0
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
    '1403-mordad-arch-execution': 16, '1403-mordad-arch-supervision': 15,
    '1403-mordad-mech-execution': 12, '1403-mordad-mech-design': 14,
    '1403-mordad-mech-supervision': 13, '1403-mordad-surveying': 13,
}
NEW6 = ['1403-mordad-arch-execution', '1403-mordad-arch-supervision',
        '1403-mordad-mech-execution', '1403-mordad-mech-design',
        '1403-mordad-mech-supervision', '1403-mordad-surveying']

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

# کلید رسمی PDF ⟂ answers (چک سخت از کش OCR)
kd_bad = []
for eid in PAGES:
    kc = ROOT / 'scripts' / 'ocr-cache' / eid / 'key.json'
    if not kc.exists():
        kd_bad.append(f'{eid}:no-key-cache')
        continue
    k = json.loads(kc.read_text(encoding='utf-8'))
    answers = {int(a): v for a, v in (ex[eid].get('answers') or {}).items() if v is not None}
    for n, a in (k.get('keys') or {}).items():
        if n in answers and answers[n] != a:
            kd_bad.append(f'{eid}:q{n}:{answers[n]}≠{a}')
    canc = set(k.get('cancelled') or [])
    if canc != set(ex[eid].get('cancelled') or []):
        kd_bad.append(f'{eid}:canc{sorted(canc)}≠{sorted(ex[eid].get("cancelled") or [])}')
check('کلید PDF ⟂ answers هر ۱۶ آزمون', not kd_bad, str(kd_bad[:6]))
check('حذف رسمی نقشه‌برداری q58', ex.get('1403-mordad-surveying', {}).get('cancelled') == [58],
      str(ex.get('1403-mordad-surveying', {}).get('cancelled')))

img_missing = []
for eid, np in PAGES.items():
    for i in range(1, np + 1):
        p = ROOT / 'public' / 'exams' / eid / f'p{i:02d}.jpg'
        if not p.exists() or p.stat().st_size < 20000:
            img_missing.append(f'{eid}/p{i:02d}')
check('۲۴۱ تصویر عمومی صفحات', not img_missing, str(img_missing[:6]))

for eid, np in PAGES.items():
    st, blob = http_get(f'{BASE}/data/exam-questions/{eid}.json')
    check(f'فایل سؤالات سرو شده {eid}', st == 200)
    if st != 200:
        continue
    d = json.loads(blob)
    check(f'schemaVersion 2 {eid}', d.get('schemaVersion') == 2, str(d.get('schemaVersion')))
    bad = [q['n'] for q in d['questions'] if len(q.get('opts') or []) != 4 or any(not str(o).strip() for o in q['opts'])]
    check(f'۴ گزینهٔ سالم {eid}', not bad, str(bad[:5]))
    qp = d.get('qPage') or {}
    N = ex[eid]['questionCount']
    missing = [n for n in range(1, N + 1) if str(n) not in qp]
    oob = [n for n, v in qp.items() if not (isinstance(v, int) and 0 <= v < np)]
    vals_seq = [qp[str(n)] for n in range(1, N + 1) if str(n) in qp]
    nonmono = [i for i in range(1, len(vals_seq)) if vals_seq[i] < vals_seq[i - 1]]
    check(f'qPage پوشش کامل {eid}', not missing and len(qp) == N, f'missing={missing[:6]} len={len(qp)}')
    check(f'qPage محدوده+یکنوا {eid}', not oob and not nonmono, f'oob={oob[:4]} nonmono={nonmono[:4]}')
    check(f'method=pdf-verified {eid}', d.get('method') == 'user-typed-text+pdf-verified', str(d.get('method')))

# پرچم‌های شکل جدید موج دوم
for eid, ns in [('1403-mordad-arch-execution', [55, 56, 57]), ('1403-mordad-arch-supervision', [39, 51, 53]),
                ('1403-mordad-mech-supervision', [40]), ('1403-mordad-surveying', [18, 19, 21])]:
    st, blob = http_get(f'{BASE}/data/exam-questions/{eid}.json')
    d = json.loads(blob) if st == 200 else {'questions': []}
    qs = {q['n']: q for q in d['questions']}
    check(f'fig union {eid}', all(qs.get(n, {}).get('fig') for n in ns), str({n: qs.get(n, {}).get('fig') for n in ns}))

st, blob = http_get(f'{BASE}/')
check('ریشهٔ dev = 200', st == 200, f'st={st}')
pkg = json.loads((ROOT / 'package.json').read_text(encoding='utf-8'))
check('نسخهٔ 0.3.19.0', pkg['version'] == '0.3.19.0', pkg['version'])
stt = (ROOT / 'src' / 'components' / 'mhy' / 'settings.tsx').read_text(encoding='utf-8')
check('APP_VERSION V3.19.0', 'V3.19.0' in stt)

print(f'\n==== QA نتیجه: {ok} پاس / {fail} خطا ====')
sys.exit(1 if fail else 0)
