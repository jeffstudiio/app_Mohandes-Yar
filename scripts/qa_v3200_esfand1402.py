#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QA ادغام اسفند ۱۴۰۲ (V3.20.0) — کلیدها مستقلاً از متن پیام کاربر خارج شده‌اند (منبع دوم مستقل از پارسر).

چک‌ها:
  A) آرشیو: ۷۴ آزمون، ۱۰ ورودی 1402-esfand-* با فیلدهای درست (سال/دوره/periodOrder/کلید/حذف/صفحات/منبع)
  B) فایل‌های سؤالات: schemaVersion 2، شماره‌گذاری ۱..N، ۴ گزینهٔ پر، method=user-typed-text، qPage={}"
  C) کلید رسمی هر ۵۴۰ سؤال ⇔ جدول کلید مستقل (رونویسی از پیام کاربر)
  D) اسپات‌چک‌های انتساب مقدمه/شکل و اصلاحات تایپی منبع
"""
import json
import pathlib
import sys

ROOT = pathlib.Path('/home/z/my-project')
DBQ = ROOT / 'db' / 'exam-questions'
ARCH = ROOT / 'db' / 'official-exams.json'

fails = []
oks = 0


def check(cond, msg):
    global oks
    if cond:
        oks += 1
    else:
        fails.append(msg)


# ── کلیدها: استخراج مستقل از فایل خام (روش split — مسیر کد متفاوت از KEY_RE پارسر).
# یادداشت: محتوای استخراج‌شدهٔ پیام کاربر در بازهٔ q50..54 برق-طراحی بلوک جابه‌جایی دارد
# (۵۰|۲ ۵۱|۱ ۵۲|۳ ۵۳|۴ ۵۴|۳)؛ فایل خام مرجع است (۵۰|۳ ۵۱|۳ ۵۲|۱ ۵۳|۱ ۵۴|۲) — دو منبع مقایسه شد.
def extract_keys_independent(src):
    txt = (ROOT / 'upload' / src).read_text(encoding='utf-8').replace('\r\n', '\n')
    kpos = txt.index('کلید سوالات')
    keys = {}
    for ln in txt[kpos:].split('\n')[1:]:
        s = ln.strip()
        if '|' not in s:
            continue
        a, b = s.split('|')
        a, b = a.strip(), b.strip()
        if a and b and all(c in '۰۱۲۳۴۵۶۷۸۹0123456789' for c in a + b):
            fa = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')
            keys[int(a.translate(fa))] = int(b.translate(fa))
    return keys

META_EXPECT = {
    '1402-esfand-civil-supervision': dict(src='عمران-نظارت.txt', n=60, date='1402/12/18', dur=150, series='A',
        disc='عمران', dc='CIVIL', qual='نظارت', qc='SUPERVISION', title='عمران (نظارت)'),
    '1402-esfand-civil-rehab': dict(src='omran-behsazi.txt', n=30, date='1402/12/18', dur=120, series='F',
        disc='عمران', dc='CIVIL', qual='بهسازی و بازسازی', qc='REHAB', title='عمران — بهسازی (ارزیابی، طرح و اجرا)'),
    '1402-esfand-elec-execution': dict(src='برق-اجرا.txt', n=60, date='1402/12/17', dur=150, series='A',
        disc='تاسیسات برقی', dc='ELEC', qual='اجرا', qc='EXECUTION', title='تاسیسات برقی (اجرا)'),
    '1402-esfand-elec-design': dict(src='برق-طراحی.txt', n=60, date='1402/12/18', dur=225, series='A',
        disc='تاسیسات برقی', dc='ELEC', qual='طراحی', qc='DESIGN', title='تاسیسات برقی (طراحی)'),
    '1402-esfand-elec-supervision': dict(src='برق-نظارت.txt', n=60, date='1402/12/17', dur=150, series='A',
        disc='تاسیسات برقی', dc='ELEC', qual='نظارت', qc='SUPERVISION', title='تاسیسات برقی (نظارت)'),
    '1402-esfand-traffic': dict(src='ترافیک.txt', n=60, date='1402/12/17', dur=135, series='E',
        disc='ترافیک', dc='TRAFFIC', qual=None, qc=None, title='ترافیک'),
    '1402-esfand-urban': dict(src='شهرسازی.txt', n=60, date='1402/12/17', dur=135, series='E',
        disc='شهرسازی', dc='URBAN', qual=None, qc=None, title='شهرسازی'),
    '1402-esfand-civil-execution': dict(src='عمران-اجرا.txt', n=60, date='1402/12/17', dur=150, series='A',
        disc='عمران', dc='CIVIL', qual='اجرا', qc='EXECUTION', title='عمران (اجرا)'),
    '1402-esfand-civil-excavation': dict(src='عمران-گودبرداری.txt', n=30, date='1402/12/18', dur=120, series='F',
        disc='عمران', dc='CIVIL', qual='گودبرداری', qc='EXCAVATION', title='عمران (طرح و اجرای گود، پی و سازه نگهبان)'),
    '1402-esfand-civil-design': dict(src='عمران-محاسبات.txt', n=60, date='1402/12/17', dur=270, series='A',
        disc='عمران', dc='CIVIL', qual='محاسبات', qc='CALC', title='عمران (محاسبات)'),
}

KEYS = {eid: extract_keys_independent(me['src']) for eid, me in META_EXPECT.items()}

# ── A) آرشیو ───────────────────────────────────────────────────────────────────
arch = json.loads(ARCH.read_text(encoding='utf-8'))
exams = {e['id']: e for e in arch['exams']}
# پچ V3.21.0: آرشیو با موج ۲ به ۸۰ رسید؛ این QA کف را چک می‌کند
check(len(arch['exams']) >= 74, f"A1 تعداد کل آرشیو {len(arch['exams'])} < 74")
esf_ids = sorted(i for i in exams if i.startswith('1402-esfand-'))
# پچ V3.21.0: پس از موج ۲، اسفند ۱۶ آزمون است؛ این QA فقط موج ۱ را پوشش می‌دهد
check(len(esf_ids) >= 10, f"A2 تعداد اسفند {len(esf_ids)} < 10")
for eid, me in META_EXPECT.items():
    e = exams.get(eid)
    check(e is not None, f"A3 {eid} در آرشیو نیست")
    if not e:
        continue
    check(e['year'] == 1402, f"A4 {eid} year={e['year']}")
    check(e['period'] == 'اسفند', f"A5 {eid} period={e['period']}")
    check(e['periodOrder'] == 0, f"A6 {eid} periodOrder={e['periodOrder']}")
    check(e['series'] == me['series'], f"A7 {eid} series={e['series']} ≠ {me['series']}")
    check(e['sourceFile'] == me['src'], f"A8 {eid} sourceFile={e['sourceFile']}")
    check(e['questionCount'] == me['n'], f"A9 {eid} questionCount={e['questionCount']}")
    check(e['examDate'] == me['date'], f"A10 {eid} examDate={e['examDate']}")
    check(e['durationMin'] == me['dur'], f"A11 {eid} durationMin={e['durationMin']}")
    check(e['discipline'] == me['disc'] and e['disciplineCode'] == me['dc'], f"A12 {eid} discipline")
    check(e['qualification'] == me['qual'] and e['qualificationCode'] == me['qc'], f"A13 {eid} qualification")
    check(e['officialTitle'] == me['title'], f"A14 {eid} officialTitle={e['officialTitle']}")
    check(e['negativeMark'] == '1/3', f"A15 {eid} negativeMark")
    check(e['cancelled'] == [], f"A16 {eid} cancelled")
    check(e['paperPages'] == [], f"A17 {eid} paperPages خالی نیست")
    ans = e['answers']
    check(len(ans) == me['n'], f"A18 {eid} کلید {len(ans)} ≠ {me['n']}")
    check(all(str(k) in ans for k in range(1, me['n'] + 1)), f"A19 {eid} کلید ناقص")
    check(all(v in (1, 2, 3, 4) for v in ans.values()), f"A20 {eid} کلید خارج از ۱..۴")
    check(all(ans[str(k)] == v for k, v in KEYD.items()) if (KEYD := KEYS.get(eid)) else False,
          f"A21 {eid} کلید ⇔ جدول مستقل نمی‌خواند")

# ── B+C) فایل‌های سؤالات ───────────────────────────────────────────────────────
for eid in [i for i in esf_ids if i in META_EXPECT]:  # پچ V3.21.0: فقط موج ۱
    p = DBQ / f'{eid}.json'
    check(p.exists(), f"B1 {eid}.json نیست")
    if not p.exists():
        continue
    d = json.loads(p.read_text(encoding='utf-8'))
    me = META_EXPECT[eid]
    check(d['schemaVersion'] == 2, f"B2 {eid} schemaVersion")
    check(d['examId'] == eid, f"B3 {eid} examId")
    check(d['method'] == 'user-typed-text', f"B4 {eid} method={d['method']}")
    check(d['questionCount'] == me['n'], f"B5 {eid} questionCount")
    check(d['qPage'] == {}, f"B6 {eid} qPage خالی نیست")
    check(d['sourceFile'] == me['src'], f"B7 {eid} sourceFile")
    qs = d['questions']
    check(len(qs) == me['n'], f"B8 {eid} questions {len(qs)}")
    check([q['n'] for q in qs] == list(range(1, me['n'] + 1)), f"B9 {eid} شماره‌گذاری")
    for q in qs:
        check(len(q['opts']) == 4 and all(isinstance(o, str) and o.strip() for o in q['opts']),
              f"B10 {eid} q{q['n']} گزینه‌های ناقص: {q['opts']}")
        check(isinstance(q.get('fig'), bool), f"B11 {eid} q{q['n']} fig نوع")
    check(d['figures'] == sum(1 for q in qs if q['fig']), f"B12 {eid} figures≠شمارش fig")
    # کلید فایل سؤالات در خود فایل نیست — در آرشیو است؛ اینجا هم‌خوانی فایل↔آرشیو تعداد
    k = KEYS[eid]
    for q in qs:
        check(q['n'] in k, f"C1 {eid} q{q['n']} در جدول مستقل نیست")
    check(len(k) == me['n'], f"C2 {eid} جدول مستقل {len(k)} ≠ {me['n']}")

# ── D) اسپات‌چک‌ها ──────────────────────────────────────────────────────────────
def Q(eid, n):
    d = json.loads((DBQ / f'{eid}.json').read_text(encoding='utf-8'))
    return next(q for q in d['questions'] if q['n'] == n)

# برق-طراحی q28: گزینه‌های تکراری منبع → ۴ گزینهٔ ترتیبی
q28 = Q('1402-esfand-elec-design', 28)
check(q28['opts'] == ['211.6', '209.5', '209.1', '211.9'], f"D1 elec-design q28 opts={q28['opts']}")
check(exams['1402-esfand-elec-design']['answers']['28'] == 4, 'D2 elec-design q28 کلید=4')

# برق-طراحی q35: شکل موتورخانه → مقدمهٔ q36/q37 (override)
q35 = Q('1402-esfand-elec-design', 35)
check('TR 1250 KVA' not in q35['stem'], 'D3 elec-design q35 شکل موتورخانه ندارد')
q36 = Q('1402-esfand-elec-design', 36)
q37 = Q('1402-esfand-elec-design', 37)
check('تابلوی برق موتورخانه شامل 8 موتور 90kW' in q36['stem'], "D4 elec-design q36 مقدمهٔ موتورخانه")
check('تابلوی برق موتورخانه شامل 8 موتور 90kW' in q37['stem'], "D5 elec-design q37 مقدمهٔ موتورخانه (تکرار گروه)")
check(q36['fig'] and q37['fig'], 'D6 elec-design q36/q37 fig=True')

# برق-نظارت q36→q37: شکل مدار → سؤال بعدی (peek)
qs36 = Q('1402-esfand-elec-supervision', 36)
qs37 = Q('1402-esfand-elec-supervision', 37)
check('[شکل' not in qs36['stem'] and not qs36['fig'], 'D7 elec-sup q36 بدون شکل')
check(qs37['fig'] and qs37['stem'].startswith('[شکل: مدار برقی'), 'D8 elec-sup q37 شکل در ابتدای stem')

# برق-نظارت q51: هر دو شکل بعد از گزینه‌ها → خودش
qs51 = Q('1402-esfand-elec-supervision', 51)
check('تابلوی نیمه اصلی' in qs51['stem'] and 'مصارف روشنایی و پریز' in qs51['stem'], 'D9 elec-sup q51 دو شکل')
# برق-نظارت q16/q17: مقدمهٔ دیاگرام مقاومت ویژه خاک تکرار شده
qs16 = Q('1402-esfand-elec-supervision', 16)
qs17 = Q('1402-esfand-elec-supervision', 17)
check('دیاگرام مقاومت ویژه خاک' in qs16['stem'] and 'دیاگرام مقاومت ویژه خاک' in qs17['stem'],
      'D10 elec-sup q16/17 مقدمهٔ مشترک')

# برق-اجرا: جدول ضرایب در q1..q3؛ UPS در q9/q10؛ MPCB در q23..25
qe1 = Q('1402-esfand-elec-execution', 1)
qe3 = Q('1402-esfand-elec-execution', 3)
check('ضریب اصلاح' in qe1['stem'] and 'ضریب اصلاح' in qe3['stem'], 'D11 elec-exec q1/3 جدول ضرایب')
qe9 = Q('1402-esfand-elec-execution', 9)
qe10 = Q('1402-esfand-elec-execution', 10)
check('OFF LINE' in qe9['stem'] and 'OFF LINE' in qe10['stem'], 'D12 elec-exec q9/10 مقدمهٔ UPS')
qe23 = Q('1402-esfand-elec-execution', 23)
qe25 = Q('1402-esfand-elec-execution', 25)
check('MPCB' in qe23['stem'] and 'MPCB' in qe25['stem'], 'D13 elec-exec q23/25 مقدمهٔ MPCB')
qe48 = Q('1402-esfand-elec-execution', 48)
check('خزانه پول' in qe48['stem'], 'D14 elec-exec q48 مقدمهٔ بانک (گروه ۴۵..۴۸)')

# عمران-محاسبات: q46 کپشن از گزینهٔ ۴ حذف؛ «5 m» وارد q47 نشده؛ شکل q12 خودش
qd46 = Q('1402-esfand-civil-design', 46)
check(qd46['opts'][3] == 'PL 250×20 mm 675 kN.m', f"D15 civil-design q46 opt4={qd46['opts'][3]}")
qd47 = Q('1402-esfand-civil-design', 47)
check(not qd47['stem'].startswith('5 m'), 'D16 civil-design q47 بدون نویز «5 m»')
qd12 = Q('1402-esfand-civil-design', 12)
qd13 = Q('1402-esfand-civil-design', 13)
check(qd12['fig'] and 'پی مستطیلی با ابعاد 4 متر و 4 متر' in qd12['stem'], 'D17 civil-design q12 شکل خودش')
check('پی مستطیلی با ابعاد 4 متر و 4 متر' not in qd13['stem'], 'D18 civil-design q13 بدون شکل q12')
qd48 = Q('1402-esfand-civil-design', 48)
check(qd48['stem'].count('[شکل') == 2, 'D19 civil-design q48 دو شکل بعد از گزینه‌ها')

# عمران-نظارت q13: شکل تیر AB → خودش؛ q14 بدون شکل
qn13 = Q('1402-esfand-civil-supervision', 13)
qn14 = Q('1402-esfand-civil-supervision', 14)
check(qn13['fig'] and 'تیر AB در یک نیم‌طبقه' in qn13['stem'], 'D20 civil-sup q13 شکل خودش')
check('[شکل' not in qn14['stem'], 'D21 civil-sup q14 بدون شکل q13')

# گودبرداری q23/24/25: هر یک شکل خودش (هر دو سؤال متوالی ارجاع شکل دارند)
gx23 = Q('1402-esfand-civil-excavation', 23)
gx24 = Q('1402-esfand-civil-excavation', 24)
gx25 = Q('1402-esfand-civil-excavation', 25)
check('بار معادل 200 kPa' in gx23['stem'], 'D22 excavation q23 شکل خودش')
check('ترک کششی' not in gx23['stem'] or 'ابعاد 2 m و 3 m' not in gx23['stem'], 'D23 excavation q23 شکل q24 را ندارد')
check('ابعاد 2 m و 3 m' in gx24['stem'], 'D24 excavation q24 شکل خودش')
check('خاکریز ماسه‌ای' in gx25['stem'], 'D25 excavation q25 شکل خودش')
gx30 = Q('1402-esfand-civil-excavation', 30)
check(gx30['fig'] and 'پی سطحی نواری' in gx30['stem'], 'D26 excavation q30 شکل قبل از کلید')

# شهرسازی q18 (تصویر کفپوش) → خودش؛ q19 بدون شکل
qu18 = Q('1402-esfand-urban', 18)
qu19 = Q('1402-esfand-urban', 19)
check(qu18['fig'] and 'کفپوش' in qu18['stem'], 'D27 urban q18 شکل خودش')
check('[شکل' not in qu19['stem'], 'D28 urban q19 بدون شکل q18')

# بهسازی q22: جدول داخل stem؛ q30 شکل میراگرها
qb22 = Q('1402-esfand-civil-rehab', 22)
check('| تراز سقف سه |' in qb22['stem'], 'D29 behsazi q22 جدول در stem')
qb30 = Q('1402-esfand-civil-rehab', 30)
check(qb30['fig'] and 'میراگر' in qb30['stem'], 'D30 behsazi q30 شکل خودش')

# ترافیک q23: جدول فازبندی داخل stem
qt23 = Q('1402-esfand-traffic', 23)
check('زمان سبز موثر' in qt23['stem'], 'D31 traffic q23 جدول فازبندی')

# عمران-اجرا q36: شکل چهار شکل مربعی → خودش
qj36 = Q('1402-esfand-civil-execution', 36)
check('چهار شکل مربعی' in qj36['stem'], 'D32 civil-exec q36 شکل خودش')

# کلیدهای چند سلول مشخص (خوانش مستقیم از پیام کاربر)
for eid, n, v in [('1402-esfand-civil-supervision', 1, 3), ('1402-esfand-civil-supervision', 60, 1),
                  ('1402-esfand-elec-execution', 60, 2), ('1402-esfand-urban', 60, 3),
                  ('1402-esfand-civil-design', 60, 3), ('1402-esfand-civil-rehab', 30, 2),
                  ('1402-esfand-civil-excavation', 30, 3), ('1402-esfand-traffic', 60, 1)]:
    check(exams[eid]['answers'][str(n)] == v, f"D33 {eid} q{n} کلید={exams[eid]['answers'][str(n)]} ≠ {v}")

# ── گزارش ──────────────────────────────────────────────────────────────────────
print(f'QA esfand-1402: {oks} PASS, {len(fails)} FAIL')
for f in fails:
    print(' ✗', f)
sys.exit(1 if fails else 0)
