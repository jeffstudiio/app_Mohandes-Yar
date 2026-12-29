#!/usr/bin/env python3
"""QA نسخهٔ V3.15.0 — افزودن ۱۰ آزمون مرداد ۱۴۰۳ از متن تایپی کاربر (بدون دفترچهٔ تصویری).

چک‌ها روی dev:3000 (دادهٔ public/data) و فایل‌های واقعی:
۱) آرشیو سرو‌شده ۵۸ آزمون با ۱۰ آزمون ۱۴۰۳-mordad (periodOrder=0)
۲) صحت فیلدها: سال/دوره/periodOrder/رشته/کدها/عنوان/سری/تاریخ/مدت/تعداد/منبع (txt)
۳) کلید: پوشش کامل ۱..N بدون تکرار؛ مقادیر ۱..۴؛ بدون حذف‌ها (متن تایپی کلید کامل دارد)
۴) فایل سؤالات: schemaVersion 2، همهٔ سؤال‌ها ۴ گزینهٔ غیرخالی، qPage={)، paperPages=[]
۵) چک‌های مشخص کلید (مقابل جدول کلید دفترچهٔ تایپی)
۶) اپ: ریشهٔ dev و نسخهٔ 0.3.15.0 در package.json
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


st, blob = http_get(f'{BASE}/data/official-exams.json')
check('GET /data/official-exams.json = 200', st == 200)
arch = json.loads(blob)
exams = {e['id']: e for e in arch['exams']}
check('آرشیو ۵۸ آزمون', len(arch['exams']) == 58, f'got {len(arch["exams"])}')
mordad = [e for e in arch['exams'] if e['id'].startswith('1403-mordad-')]
check('۱۰ آزمون مرداد', len(mordad) == 10, f'got {len(mordad)}')

EXPECT = {
    '1403-mordad-elec-execution': dict(disc='تاسیسات برقی', code='ELEC', qual='اجرا', qcode='EXECUTION',
                                       title='تاسیسات برقی (اجرا)', date='1403/05/04', dur=150, n=60, series='A',
                                       src='برق-اجرا-مرداد-1403.txt'),
    '1403-mordad-elec-design': dict(disc='تاسیسات برقی', code='ELEC', qual='طراحی', qcode='DESIGN',
                                    title='تاسیسات برقی (طراحی)', date='1403/05/05', dur=225, n=60, series='A',
                                    src='برق-طراحی-مرداد-1403.txt'),
    '1403-mordad-elec-supervision': dict(disc='تاسیسات برقی', code='ELEC', qual='نظارت', qcode='SUPERVISION',
                                         title='تاسیسات برقی (نظارت)', date='1403/05/04', dur=150, n=60, series='A',
                                         src='برق-نظارت-مرداد-1403.txt'),
    '1403-mordad-traffic': dict(disc='ترافیک', code='TRAFFIC', qual=None, qcode=None,
                                title='ترافیک', date='1403/05/04', dur=135, n=60, series='E',
                                src='ترافیک-مرداد-1403.txt'),
    '1403-mordad-urban': dict(disc='شهرسازی', code='URBAN', qual=None, qcode=None,
                              title='شهرسازی', date='1403/05/04', dur=135, n=60, series='E',
                              src='شهرسازی-مرداد-1403.txt'),
    '1403-mordad-civil-execution': dict(disc='عمران', code='CIVIL', qual='اجرا', qcode='EXECUTION',
                                        title='عمران (اجرا)', date='1403/05/04', dur=150, n=60, series='A',
                                        src='عمران-اجرا-مرداد-1403.txt'),
    '1403-mordad-civil-rehab': dict(disc='عمران', code='CIVIL', qual='بهسازی و بازسازی', qcode='REHAB',
                                    title='عمران — بهسازی (ارزیابی، طرح و اجرا)', date='1403/05/05', dur=120, n=30, series='F',
                                    src='عمران-بهسازی-مرداد-1403.txt'),
    '1403-mordad-civil-excavation': dict(disc='عمران', code='CIVIL', qual='گودبرداری', qcode='EXCAVATION',
                                         title='عمران (طرح و اجرای گود، پی و سازه نگهبان)', date='1403/05/05', dur=120, n=30, series='F',
                                         src='عمران-گودبرداری-مرداد-1403.txt'),
    '1403-mordad-civil-design': dict(disc='عمران', code='CIVIL', qual='محاسبات', qcode='CALC',
                                     title='عمران (محاسبات)', date='1403/05/04', dur=270, n=60, series='A',
                                     src='عمران-محاسبات-مرداد-1403.txt'),
    '1403-mordad-civil-supervision': dict(disc='عمران', code='CIVIL', qual='نظارت', qcode='SUPERVISION',
                                          title='عمران (نظارت)', date='1403/05/05', dur=150, n=60, series='A',
                                          src='عمران-نظارت-مرداد-1403.txt'),
}

for eid, x in EXPECT.items():
    e = exams.get(eid)
    if not e:
        check(f'{eid} موجود', False)
        continue
    check(f'{eid} · متادیتا (۱۴۰۳/مرداد/order0/رشته/کد/عنوان)',
          e['year'] == 1403 and e['period'] == 'مرداد' and e['periodOrder'] == 0
          and e['discipline'] == x['disc'] and e['disciplineCode'] == x['code']
          and e.get('qualification') == x['qual'] and e.get('qualificationCode') == x['qcode']
          and e['officialTitle'] == x['title'])
    check(f'{eid} · تاریخ/مدت/تعداد/سری/منبع', e['examDate'] == x['date'] and e['durationMin'] == x['dur']
          and e['questionCount'] == x['n'] and e['series'] == x['series'] and e['sourceFile'] == x['src'])
    ans = e['answers']
    val_ok = all(isinstance(v, int) and 1 <= v <= 4 for v in ans.values())
    coverage = sorted(int(q) for q in ans) == list(range(1, x['n'] + 1))
    check(f'{eid} · کلید کامل {x["n"]}تایی (۱..۴ + پوشش بدون حذف)',
          val_ok and coverage and e['cancelled'] == [] and len(ans) == x['n'])
    check(f'{eid} · بدون دفترچهٔ تصویری', e['paperPages'] == [])
    # فایل سؤالات
    qf = ROOT / 'db' / 'exam-questions' / f'{eid}.json'
    qd = json.loads(qf.read_text(encoding='utf-8'))
    qs_ok = (qd['schemaVersion'] == 2 and qd['examId'] == eid
             and qd['questionCount'] == x['n'] and len(qd['questions']) == x['n']
             and all(len([o for o in q['opts'] if o and o.strip()]) == 4 for q in qd['questions'])
             and all(q['stem'].strip() for q in qd['questions'])
             and [q['n'] for q in qd['questions']] == list(range(1, x['n'] + 1))
             and qd.get('qPage') == {} and qd.get('method') == 'user-typed-text')
    figs = sum(1 for q in qd['questions'] if q['fig'])
    check(f'{eid} · فایل سؤالات سالم (sv2/{x["n"]} سؤال/۴ گزینه/ترتیبی، {figs} شکل)',
          qs_ok and qd['figures'] == figs)
    # کلید فایل سؤالاتی ≠ آرشیو: قیاس با متادیتا
    st2, blob2 = http_get(f'{BASE}/data/exam-questions/{eid}.json')
    check(f'{eid} · GET /data/exam-questions 200', st2 == 200)

# ── چک‌های مشخص کلید (از جدول کلید دفترچهٔ تایپی)
spot = {
    '1403-mordad-elec-execution': {1: 3, 30: 1, 60: 2},
    '1403-mordad-elec-design': {1: 3, 30: 3, 60: 1},
    '1403-mordad-elec-supervision': {1: 3, 30: 2, 60: 3},
    '1403-mordad-traffic': {1: 4, 30: 4, 60: 4},
    '1403-mordad-urban': {1: 1, 30: 4, 60: 1},
    '1403-mordad-civil-execution': {1: 3, 30: 4, 60: 4},
    '1403-mordad-civil-rehab': {1: 2, 15: 3, 30: 4},
    '1403-mordad-civil-excavation': {1: 1, 15: 3, 30: 4},
    '1403-mordad-civil-design': {1: 3, 30: 1, 60: 4},
    '1403-mordad-civil-supervision': {1: 2, 30: 2, 60: 4},
}
for eid, mp in spot.items():
    ans = exams[eid]['answers']
    good = all(ans.get(str(k)) == v for k, v in mp.items())
    check(f'{eid} · کلید نمونه {mp}', good, f'got { {k: ans.get(str(k)) for k in mp} }')

# متن سؤال نمونه: q1 برق-اجرا بدون سربرگ و با ۴ گزینه
q1 = json.loads((ROOT / 'db' / 'exam-questions' / '1403-mordad-elec-execution.json').read_text(encoding='utf-8'))['questions'][0]
check('برق-اجرا q1 · بدون سربرگ + شروع درست',
      q1['stem'].startswith('در محل ورودی برق') and 'TNC' in q1['opts'][0])

# درخت: دوره‌ها
periods = sorted({(e['periodOrder'], e['period']) for e in arch['exams']})
check('دوره‌های آرشیو = مرداد0/خرداد1/دی2/آبان3', periods == [(0, 'مرداد'), (1, 'خرداد'), (2, 'دی'), (3, 'آبان')], f'got {periods}')

# اپ
pkg = json.loads((ROOT / 'package.json').read_text(encoding='utf-8'))
check('package.json = 0.3.15.0', pkg['version'] == '0.3.15.0')
st, _ = http_get(f'{BASE}/')
check('ریشهٔ dev = 200', st == 200)

print(f'\n=== qa_v3150_mordad: {ok} PASS / {fail} FAIL ===')
sys.exit(1 if fail else 0)
