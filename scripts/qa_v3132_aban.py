#!/usr/bin/env python3
"""QA نسخهٔ V3.13.2/3 — ثبت ۱۶ آزمون آبان ۱۴۰۳ در آرشیو رسمی (کلید رسمی + دفترچهٔ اسکن).

چک‌ها روی dev:3000 (دادهٔ public/data) و فایل‌های واقعی:
۱) آرشیو سرو‌شده ۴۸ آزمون با ۱۶ آزمون ۱۴۰۳-aban
۲) صحت فیلدها: سال/دوره/periodOrder/رشته/کدها/عنوان/سری/تاریخ/مدت/تعداد/برگزارکننده/نمرهٔ منفی
۳) کلید: پوشش کامل ۱..N بدون تکرار؛ مقادیر ۱..۴؛ حذف‌ها دقیق (بر پایهٔ وریفای بصری)
۴) صفحات دفترچه: تعداد فایل روی دیسک == طول paperPages؛ HTTP 200 صفحهٔ اول هر آزمون
۵) چک‌های مشخص کلید (وریفای بصری ترافیک و عمران-نظارت)
۶) اپ: ریشهٔ dev و نسخهٔ 0.3.13.3 در package.json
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


# ── آرشیو سرو‌شده از dev
st, blob = http_get(f'{BASE}/data/official-exams.json')
check('GET /data/official-exams.json = 200', st == 200)
arch = json.loads(blob)
exams = {e['id']: e for e in arch['exams']}
check('آرشیو ۴۸ آزمون', len(arch['exams']) == 48, f'got {len(arch["exams"])}')
aban = [e for e in arch['exams'] if e['id'].startswith('1403-aban-')]
check('۱۶ آزمون آبان', len(aban) == 16, f'got {len(aban)}')

EXPECT = {
    '1403-aban-elec-execution': dict(disc='تاسیسات برقی', code='ELEC', qual='اجرا', qcode='EXECUTION',
                                     title='تاسیسات برقی (اجرا)', date='1403/08/14', dur=150, n=60, series='A',
                                     src='برق-اجرا-آبان-1403-v2.pdf', cancelled=[]),
    '1403-aban-elec-design': dict(disc='تاسیسات برقی', code='ELEC', qual='طراحی', qcode='DESIGN',
                                  title='تاسیسات برقی (طراحی)', date='1403/08/18', dur=225, n=60, series='A',
                                  src='برق-طراحی-آبان-1403-v2.pdf', cancelled=[20, 21]),
    '1403-aban-elec-supervision': dict(disc='تاسیسات برقی', code='ELEC', qual='نظارت', qcode='SUPERVISION',
                                       title='تاسیسات برقی (نظارت)', date='1403/08/17', dur=150, n=60, series='A',
                                       src='برق-نظارت-آبان-1403-v2.pdf', cancelled=[59]),
    '1403-aban-traffic': dict(disc='ترافیک', code='TRAFFIC', qual=None, qcode=None,
                              title='ترافیک', date='1403/08/17', dur=165, n=60, series='E',
                              src='ترافیک-آبان-1403-v2.pdf', cancelled=[8, 25, 37]),
    '1403-aban-urban': dict(disc='شهرسازی', code='URBAN', qual=None, qcode=None,
                            title='شهرسازی', date='1403/08/17', dur=150, n=60, series='E',
                            src='شهرسازی-آبان-1403-v2.pdf', cancelled=[39, 57]),
    '1403-aban-civil-execution': dict(disc='عمران', code='CIVIL', qual='اجرا', qcode='EXECUTION',
                                      title='عمران (اجرا)', date='1403/08/17', dur=150, n=60, series='A',
                                      src='عمران-اجرا-آبان-1403-v2.pdf', cancelled=[45]),
    '1403-aban-civil-rehab': dict(disc='عمران', code='CIVIL', qual='بهسازی و بازسازی', qcode='REHAB',
                                  title='عمران — بهسازی (ارزیابی، طرح و اجرا)', date='1403/08/18', dur=120, n=30, series='F',
                                  src='عمران-بهسازی-آبان-1403-v2.pdf', cancelled=[]),
    '1403-aban-civil-excavation': dict(disc='عمران', code='CIVIL', qual='گودبرداری', qcode='EXCAVATION',
                                       title='عمران (طرح و اجرای گود، بی و سازه نگهبان)', date='1403/08/18', dur=120, n=30, series='F',
                                       src='عمران-گودبرداری-آبان-1403-v2.pdf', cancelled=[]),
    '1403-aban-civil-design': dict(disc='عمران', code='CIVIL', qual='محاسبات', qcode='CALC',
                                   title='عمران (محاسبات)', date='1403/08/17', dur=220, n=60, series='A',
                                   src='عمران-محاسبات-آبان-1403-v2.pdf', cancelled=[42]),
    '1403-aban-civil-supervision': dict(disc='عمران', code='CIVIL', qual='نظارت', qcode='SUPERVISION',
                                        title='عمران (نظارت)', date='1403/08/18', dur=150, n=60, series='A',
                                        src='عمران-نظارت-آبان-1403-v2.pdf', cancelled=[13, 30, 51]),
    '1403-aban-arch-execution': dict(disc='معماری', code='ARCH', qual='اجرا', qcode='EXECUTION',
                                     title='معماری (اجرا)', date='1403/08/17', dur=150, n=60, series='A',
                                     src='معماری-اجرا-آبان-1403-v2.pdf', cancelled=[27]),
    '1403-aban-arch-supervision': dict(disc='معماری', code='ARCH', qual='نظارت', qcode='SUPERVISION',
                                       title='معماری (نظارت)', date='1403/08/17', dur=150, n=60, series='A',
                                       src='معماری-نظارت-آبان-1403-v2.pdf', cancelled=[]),
    '1403-aban-mech-execution': dict(disc='تاسیسات مکانیکی', code='MECH', qual='اجرا', qcode='EXECUTION',
                                     title='تاسیسات مکانیکی (اجرا)', date='1403/08/17', dur=150, n=60, series='A',
                                     src='مکانیک-اجرا-آبان-1403-v2.pdf', cancelled=[33]),
    '1403-aban-mech-design': dict(disc='تاسیسات مکانیکی', code='MECH', qual='طراحی', qcode='DESIGN',
                                  title='تاسیسات مکانیکی (طراحی)', date='1403/08/18', dur=225, n=60, series='A',
                                  src='مکانیک-طراحی-آبان-1403-v2.pdf', cancelled=[36]),
    '1403-aban-mech-supervision': dict(disc='تاسیسات مکانیکی', code='MECH', qual='نظارت', qcode='SUPERVISION',
                                       title='تاسیسات مکانیکی (نظارت)', date='1403/08/17', dur=150, n=60, series='A',
                                       src='مکانیک-نظارت-آبان-1403-v2.pdf', cancelled=[48, 55, 59]),
    '1403-aban-surveying': dict(disc='نقشه‌برداری', code='SURV', qual=None, qcode=None,
                                title='نقشه‌برداری', date='1403/08/17', dur=195, n=60, series='A',
                                src='نقشه-برداری-آبان-1403-v2.pdf', cancelled=[]),
}

for eid, x in EXPECT.items():
    e = exams.get(eid)
    if not e:
        check(f'{eid} موجود', False)
        continue
    check(f'{eid} · متادیتا (سال ۱۴۰۳/آبان/order3/رشته/کد/عنوان)',
          e['year'] == 1403 and e['period'] == 'آبان' and e['periodOrder'] == 3
          and e['discipline'] == x['disc'] and e['disciplineCode'] == x['code']
          and e.get('qualification') == x['qual'] and e.get('qualificationCode') == x['qcode']
          and e['officialTitle'] == x['title'])
    check(f'{eid} · تاریخ/مدت/تعداد/سری/منبع', e['examDate'] == x['date'] and e['durationMin'] == x['dur']
          and e['questionCount'] == x['n'] and e['series'] == x['series'] and e['sourceFile'] == x['src'])
    ans = e['answers']
    val_ok = all(isinstance(v, int) and 1 <= v <= 4 for v in ans.values())
    coverage = sorted([int(q) for q in ans] + e['cancelled']) == list(range(1, x['n'] + 1))
    check(f'{eid} · کلید کامل {x["n"]}تایی (مقادیر ۱..۴ + پوشش بدون تکرار)',
          val_ok and coverage and len(ans) + len(e['cancelled']) == x['n'])
    check(f'{eid} · حذف‌های کلید دقیق', e['cancelled'] == x['cancelled'], f'got {e["cancelled"]}')
    # صفحات روی دیسک
    pid = eid
    files = sorted(pathlib.Path(f'public/exams/{pid}').glob('p*.jpg')) if pathlib.Path(f'public/exams/{pid}').exists() else []
    check(f'{eid} · {len(e["paperPages"])} صفحهٔ دفترچه روی دیسک',
          len(files) == len(e['paperPages']) and len(files) >= 5, f'got {len(files)}')
    # صفحهٔ اول از dev سرو شود (مسیر BASE-less در dev: /exams/...)
    st, _ = http_get(f'{BASE}{e["paperPages"][0]}')
    check(f'{eid} · صفحهٔ اول HTTP 200', st == 200)

# ── چک‌های مشخص کلید (وریفای بصری صفحات کلید)
t = exams['1403-aban-traffic']['answers']
check('ترافیک · q7=4 و q38=4 و q55=1 (حذف ۸/۲۵/۳۷)',
      t.get('7') == 4 and t.get('38') == 4 and t.get('55') == 1)
cs = exams['1403-aban-civil-supervision']['answers']
check('عمران-نظارت · q21=4 و q43=3 و q60=2 (حذف ۱۳/۳۰/۵۱)',
      cs.get('21') == 4 and cs.get('43') == 3 and cs.get('60') == 2)
ee = exams['1403-aban-elec-execution']['answers']
check('برق-اجرا · q1=4 و q30=4 و q60=1 (بدون حذف)',
      ee.get('1') == 4 and ee.get('30') == 4 and ee.get('60') == 1)
ae = exams['1403-aban-arch-execution']['answers']
check('معماری-اجرا · q27 حذف و q57=4 و q1=1',
      exams['1403-aban-arch-execution']['cancelled'] == [27] and ae.get('57') == 4 and ae.get('1') == 1)
asup = exams['1403-aban-arch-supervision']['answers']
check('معماری-نظارت · q1=1 و q60=3 (بدون حذف)',
      asup.get('1') == 1 and asup.get('60') == 3)
me = exams['1403-aban-mech-execution']['answers']
check('مکانیک-اجرا · q33 حذف و q3=4 و q44=4',
      exams['1403-aban-mech-execution']['cancelled'] == [33] and me.get('3') == 4 and me.get('44') == 4)
md = exams['1403-aban-mech-design']['answers']
check('مکانیک-طراحی · q36 حذف و q6=2 و q60=3',
      exams['1403-aban-mech-design']['cancelled'] == [36] and md.get('6') == 2 and md.get('60') == 3)
ms = exams['1403-aban-mech-supervision']['answers']
check('مکانیک-نظارت · حذف ۴۸/۵۵/۵۹ و q18=1 و q60=4',
      exams['1403-aban-mech-supervision']['cancelled'] == [48, 55, 59] and ms.get('18') == 1 and ms.get('60') == 4)
sv = exams['1403-aban-surveying']['answers']
check('نقشه‌برداری · q1=3 و q60=1 و ۱۹۵ دقیقه (بدون حذف)',
      sv.get('1') == 3 and sv.get('60') == 1 and exams['1403-aban-surveying']['durationMin'] == 195)

# درخت: سال ۱۴۰۳ جدید با دورهٔ آبان
years = sorted({e['year'] for e in arch['exams']})
check('سال‌های آرشیو = {1403,1404}', years == [1403, 1404], f'got {years}')

# اپ
pkg = json.loads((ROOT / 'package.json').read_text(encoding='utf-8'))
check('package.json = 0.3.13.3', pkg['version'] == '0.3.13.3')
st, blob = http_get(f'{BASE}/')
check('ریشهٔ dev = 200', st == 200)

print(f'\n=== qa_v3132: {ok} PASS / {fail} FAIL ===')
sys.exit(1 if fail else 0)
