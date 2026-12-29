#!/usr/bin/env python3
"""QA نسخهٔ V3.16.0 — افزودن ۶ آزمون دوم مرداد ۱۴۰۳ از متن تایپی کاربر (معماری×۲، مکانیک×۳، نقشه‌برداری).

چک‌ها روی dev:3000 (دادهٔ public/data) و فایل‌های واقعی:
۱) آرشیو سرو‌شده ۶۴ آزمون با ۱۶ آزمون ۱۴۰۳-mordad (periodOrder=0)
۲) صحت فیلدهای متادیتای ۶ آزمون جدید
۳) کلید: پوشش کامل ۱..۶۰؛ مقادیر ۱..۴؛ نقشه‌برداری سؤال ۵۸ حذف (cancelled=[58], answer=None)
۴) فایل سؤالات: schemaVersion 2، همهٔ سؤال‌ها ۴ گزینهٔ غیرخالی، qPage={}، بدون جدول Markdown
۵) چک‌های مشخص کلید + متن سؤال نمونه
۶) اپ: ریشهٔ dev = 200 و نسخهٔ 0.3.16.0 در package.json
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
check('آرشیو ۶۴ آزمون', len(arch['exams']) == 64, f'got {len(arch["exams"])}')
mordad = [e for e in arch['exams'] if e['id'].startswith('1403-mordad-')]
check('۱۶ آزمون مرداد', len(mordad) == 16, f'got {len(mordad)}')

EXPECT = {
    '1403-mordad-arch-execution': dict(disc='معماری', code='ARCH', qual='اجرا', qcode='EXECUTION',
                                       title='معماری (اجرا)', date='1403/05/04', dur=150, n=60, series='A',
                                       src='معماری-اجرا-مرداد-1403.txt', cancelled=[]),
    '1403-mordad-arch-supervision': dict(disc='معماری', code='ARCH', qual='نظارت', qcode='SUPERVISION',
                                         title='معماری (نظارت)', date='1403/05/04', dur=150, n=60, series='A',
                                         src='معماری-نظارت-مرداد-1403.txt', cancelled=[]),
    '1403-mordad-mech-execution': dict(disc='تاسیسات مکانیکی', code='MECH', qual='اجرا', qcode='EXECUTION',
                                       title='تاسیسات مکانیکی (اجرا)', date='1403/05/04', dur=150, n=60, series='A',
                                       src='مکانیک-اجرا-مرداد-1403.txt', cancelled=[]),
    '1403-mordad-mech-design': dict(disc='تاسیسات مکانیکی', code='MECH', qual='طراحی', qcode='DESIGN',
                                    title='تاسیسات مکانیکی (طراحی)', date='1403/05/05', dur=225, n=60, series='A',
                                    src='مکانیک-طراحی-مرداد-1403.txt', cancelled=[]),
    '1403-mordad-mech-supervision': dict(disc='تاسیسات مکانیکی', code='MECH', qual='نظارت', qcode='SUPERVISION',
                                         title='تاسیسات مکانیکی (نظارت)', date='1403/05/04', dur=150, n=60, series='A',
                                         src='مکانیک-نظارت-مرداد-1403.txt', cancelled=[]),
    '1403-mordad-surveying': dict(disc='نقشه‌برداری', code='SURV', qual=None, qcode=None,
                                  title='نقشه‌برداری', date='1403/05/04', dur=195, n=60, series='A',
                                  src='نقشه-برداری-مرداد-1403.txt', cancelled=[58]),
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
    val_ok = all((v is None) or (isinstance(v, int) and 1 <= v <= 4) for v in ans.values())
    coverage = sorted(int(q) for q in ans) == list(range(1, x['n'] + 1))
    none_n = sorted(int(k) for k, v in ans.items() if v is None)
    check(f'{eid} · کلید کامل {x["n"]}تایی (۱..۴ + پوشش؛ حذفی: {x["cancelled"]})',
          val_ok and coverage and e['cancelled'] == x['cancelled'] and none_n == x['cancelled'] and len(ans) == x['n'])
    check(f'{eid} · بدون دفترچهٔ تصویری', e['paperPages'] == [])
    qf = ROOT / 'db' / 'exam-questions' / f'{eid}.json'
    qd = json.loads(qf.read_text(encoding='utf-8'))
    qs_ok = (qd['schemaVersion'] == 2 and qd['examId'] == eid
             and qd['questionCount'] == x['n'] and len(qd['questions']) == x['n']
             and all(len([o for o in q['opts'] if o and o.strip()]) == 4 for q in qd['questions'])
             and all(q['stem'].strip() for q in qd['questions'])
             and all('|' not in q['stem'] and all('|' not in o for o in q['opts']) for q in qd['questions'])
             and [q['n'] for q in qd['questions']] == list(range(1, x['n'] + 1))
             and qd.get('qPage') == {} and qd.get('method') == 'user-typed-text')
    figs = sum(1 for q in qd['questions'] if q['fig'])
    check(f'{eid} · فایل سؤالات سالم (sv2/{x["n"]} سؤال/۴ گزینه/بدون جدول، {figs} شکل)',
          qs_ok and qd['figures'] == figs)
    st2, blob2 = http_get(f'{BASE}/data/exam-questions/{eid}.json')
    ok200 = st2 == 200 and json.loads(blob2)['examId'] == eid if st2 == 200 else False
    check(f'{eid} · GET /data/exam-questions 200 + examId', ok200)

# چک‌های مشخص کلید (از جدول کلید دفترچهٔ تایپی)
spot = {
    '1403-mordad-arch-execution': {1: 2, 10: 2, 30: 2, 44: 2, 58: 1, 60: 4},
    '1403-mordad-arch-supervision': {1: 3, 15: 2, 30: 2, 45: 2, 60: 1},
    '1403-mordad-mech-execution': {1: 4, 15: 4, 30: 4, 44: 1, 60: 3},
    '1403-mordad-mech-design': {1: 3, 15: 2, 30: 2, 45: 2, 60: 3},
    '1403-mordad-mech-supervision': {1: 2, 15: 1, 30: 4, 45: 2, 60: 3},
    '1403-mordad-surveying': {1: 1, 15: 2, 30: 3, 45: 1, 57: 1, 58: None, 59: 3, 60: 4},
}
for eid, mp in spot.items():
    ans = exams[eid]['answers']
    good = all(ans.get(str(k)) == v for k, v in mp.items())
    check(f'{eid} · کلید نمونه {dict(list(mp.items())[:4])}…', good,
          f'got { {k: ans.get(str(k)) for k in mp} }')

# متن سؤال نمونه: q1 معماری-اجرا بدون سربرگ
q1 = json.loads((ROOT / 'db' / 'exam-questions' / '1403-mordad-arch-execution.json')
                .read_text(encoding='utf-8'))['questions'][0]
check('معماری-اجرا q1 · بدون سربرگ + گزینهٔ ۱',
      q1['stem'].startswith('مطابق مبحث دوازدهم') and 'بارندگی' in q1['opts'][0])

# جدول تبدیل‌شدهٔ نقشه‌برداری q18/q19
sq = json.loads((ROOT / 'db' / 'exam-questions' / '1403-mordad-surveying.json')
                .read_text(encoding='utf-8'))['questions']
q18 = [q for q in sq if q['n'] == 18][0]
check('نقشه‌برداری q18 · جدول→متن (A/B/1/2)',
      'A: قرائت عقب=1423' in q18['stem'] and 'B: قرائت جلو=3141' in q18['stem'] and '|' not in q18['stem'])

# گروه مسئلهٔ معماری-نظارت q50
aq = json.loads((ROOT / 'db' / 'exam-questions' / '1403-mordad-arch-supervision.json')
                .read_text(encoding='utf-8'))['questions']
q50 = [q for q in aq if q['n'] == 50][0]
check('معماری-نظارت q50 · مقدمهٔ مسئله + شکل + fig',
      q50['stem'].startswith('مسئله:') and '[شکل:' in q50['stem'] and q50['fig'])

# درخت دوره‌ها + ۱۰ مرداد قبلی دست‌نخورده
periods = sorted({(e['periodOrder'], e['period']) for e in arch['exams']})
check('دوره‌های آرشیو = مرداد0/خرداد1/دی2/آبان3', periods == [(0, 'مرداد'), (1, 'خرداد'), (2, 'دی'), (3, 'آبان')], f'got {periods}')
prev10 = all(f'{eid}' in exams for eid in ['1403-mordad-elec-execution', '1403-mordad-civil-supervision',
                                           '1403-mordad-traffic', '1403-mordad-urban'])
check('۱۰ آزمون مرداد قبلی حفظ شده', prev10)

pkg = json.loads((ROOT / 'package.json').read_text(encoding='utf-8'))
check('package.json = 0.3.16.0', pkg['version'] == '0.3.16.0')
st, _ = http_get(f'{BASE}/')
check('ریشهٔ dev = 200', st == 200)

print(f'\n=== qa_v3160_mordad2: {ok} PASS / {fail} FAIL ===')
sys.exit(1 if fail else 0)
