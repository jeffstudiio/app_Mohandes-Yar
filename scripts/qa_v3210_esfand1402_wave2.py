#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QA ادغام موج ۲ اسفند ۱۴۰۲ (V3.21.0) — معماری×۲، مکانیک×۳، نقشه‌برداری (۳۶۰ سؤال).

چک‌ها:
  A) آرشیو: ۸۰ آزمون، ۱۶ ورودی 1402-esfand-* (۱۰ موج ۱ + ۶ موج ۲) با متادیتای درست
  B) فایل‌های سؤالات: schemaVersion 2، شماره‌گذاری ۱..۶۰، ۴ گزینهٔ پر، method/qPage/sourceFile
  C) کلید رسمی ۳۶۰ سؤال ⇔ استخراج مستقل از فایل خام (روش split — مسیر کد متفاوت از پارسر)
  D) اسپات‌چک‌های انتساب مقدمه/شکل + اصلاحات مستند منبع (q40/q26/q25/q37/q57 و ...)
  E) اسکن نشت هدر (تذکرات/برگزارکننده/کلید سوالات نباید در متن سؤالات باشد)
"""
import json
import pathlib
import re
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


FA = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')


def extract_keys_independent(src):
    """کلیدها مستقیم از فایل خام با split — مسیر کد متفاوت از KEY_LINE_RE پارسر.
    «۳ و ۴» به‌عنوان حذف چندپاسخ ثبت می‌شود."""
    txt = (ROOT / 'upload' / src).read_text(encoding='utf-8').replace('\r\n', '\n')
    kpos = txt.index('کلید سوالات')
    keys, cancelled = {}, []
    for ln in txt[kpos:].split('\n')[1:]:
        s = ln.strip()
        if '|' not in s:
            continue
        a, b = s.split('|')
        a, b = a.strip(), b.strip()
        if a and all(c in '۰۱۲۳۴۵۶۷۸۹0123456789' for c in a):
            n = int(a.translate(FA))
            if b and all(c in '۰۱۲۳۴۵۶۷۸۹0123456789' for c in b):
                keys[n] = int(b.translate(FA))
            elif re.fullmatch(r'[۱-۴1-4]\s*و\s*[۱-۴1-4]', b):
                cancelled.append(n)
    return keys, cancelled


META_EXPECT = {
    '1402-esfand-arch-execution': dict(src='معماری-اجرا.txt', n=60, date='1402/12/17', dur=150, series='A',
        disc='معماری', dc='ARCH', qual='اجرا', qc='EXECUTION', title='معماری (اجرا)'),
    '1402-esfand-arch-supervision': dict(src='معماری-نظارت.txt', n=60, date='1402/12/17', dur=150, series='A',
        disc='معماری', dc='ARCH', qual='نظارت', qc='SUPERVISION', title='معماری (نظارت)'),
    '1402-esfand-mech-execution': dict(src='مکانیک-اجرا.txt', n=60, date='1402/12/17', dur=150, series='A',
        disc='تاسیسات مکانیکی', dc='MECH', qual='اجرا', qc='EXECUTION', title='تاسیسات مکانیکی (اجرا)'),
    '1402-esfand-mech-design': dict(src='مکانیک-طراحی.txt', n=60, date='1402/12/18', dur=225, series='A',
        disc='تاسیسات مکانیکی', dc='MECH', qual='طراحی', qc='DESIGN', title='تاسیسات مکانیکی (طراحی)'),
    '1402-esfand-mech-supervision': dict(src='مکانیک-نظارت.txt', n=60, date='1402/12/17', dur=150, series='A',
        disc='تاسیسات مکانیکی', dc='MECH', qual='نظارت', qc='SUPERVISION', title='تاسیسات مکانیکی (نظارت)'),
    '1402-esfand-surveying': dict(src='نقشه-برداری.txt', n=60, date='1402/12/17', dur=195, series='A',
        disc='نقشه\u200cبرداری', dc='SURV', qual=None, qc=None, title='نقشه\u200cبرداری'),
}

KEYS = {}
CANCELLED = {}
for eid, me in META_EXPECT.items():
    KEYS[eid], CANCELLED[eid] = extract_keys_independent(me['src'])

# ── A) آرشیو ───────────────────────────────────────────────────────────────────
arch = json.loads(ARCH.read_text(encoding='utf-8'))
exams = {e['id']: e for e in arch['exams']}
check(len(arch['exams']) == 80, f"A1 تعداد کل آرشیو {len(arch['exams'])} ≠ 80")
esf_ids = sorted(i for i in exams if i.startswith('1402-esfand-'))
check(len(esf_ids) == 16, f"A2 تعداد اسفند {len(esf_ids)} ≠ 16")
for eid, me in META_EXPECT.items():
    e = exams.get(eid)
    if e is None:
        check(False, f"A3 {eid} در آرشیو نیست")
        continue
    check(e.get('sourceFile') == me['src'], f"A3 {eid} sourceFile")
    check(e.get('year') == 1402 and e.get('period') == 'اسفند' and e.get('periodOrder') == 0,
          f"A3 {eid} دوره")
    check(e.get('examDate') == me['date'], f"A3 {eid} تاریخ {e.get('examDate')}")
    check(e.get('durationMin') == me['dur'], f"A3 {eid} مدت {e.get('durationMin')}")
    check(e.get('series') == me['series'], f"A3 {eid} سری")
    check(e.get('discipline') == me['disc'] and e.get('disciplineCode') == me['dc'], f"A3 {eid} رشته")
    check(e.get('qualification') == me['qual'] and e.get('qualificationCode') == me['qc'], f"A3 {eid} گرایش")
    check(e.get('officialTitle') == me['title'], f"A3 {eid} عنوان")
    check(e.get('questionCount') == 60, f"A3 {eid} questionCount")
    check(e.get('paperPages') == [], f"A3 {eid} paperPages خالی (هنوز PDF نیست)")
    ans, canc = e.get('answers', {}), e.get('cancelled', [])
    check(len(ans) + len(canc) == 60, f"A3 {eid} پوشش کلید {len(ans)}+{len(canc)} ≠ 60")
    exp_canc = CANCELLED[eid]
    check(canc == exp_canc, f"A3 {eid} حذف رسمی {canc} ≠ {exp_canc}")
    for c in canc:
        check(str(c) not in ans, f"A3 {eid} سؤال حذف‌شده {c} نباید پاسخ داشته باشد")

# ── B+C) فایل‌های سؤالات + کلید مستقل ─────────────────────────────────────────
qs_all = {}
for eid, me in META_EXPECT.items():
    p = DBQ / f'{eid}.json'
    check(p.exists(), f"B1 {eid} فایل سؤالات نیست")
    if not p.exists():
        continue
    d = json.loads(p.read_text(encoding='utf-8'))
    qs = d.get('questions', [])
    qs_all[eid] = {q['n']: q for q in qs}
    check(d.get('schemaVersion') == 2, f"B2 {eid} schemaVersion")
    check(d.get('method') == 'user-typed-text', f"B3 {eid} method")
    check(d.get('qPage') == {}, f"B4 {eid} qPage خالی")
    check(d.get('sourceFile') == me['src'], f"B5 {eid} sourceFile")
    check(d.get('examId') == eid, f"B6 {eid} examId")
    check([q['n'] for q in qs] == list(range(1, 61)), f"B7 {eid} شماره‌گذاری ۱..۶۰")
    bad_opts = [q['n'] for q in qs if sum(1 for o in q['opts'] if (o or '').strip()) != 4]
    check(not bad_opts, f"B8 {eid} گزینه‌های ناقص: {bad_opts[:5]}")
    empty_stem = [q['n'] for q in qs if not (q['stem'] or '').strip()]
    check(not empty_stem, f"B9 {eid} صورت خالی: {empty_stem[:5]}")
    figs_real = sum(1 for q in qs if q.get('fig'))
    check(d.get('figures') == figs_real, f"B10 {eid} figures {d.get('figures')} ≠ {figs_real}")
    # کلید مستقل ⇔ آرشیو
    e = exams[eid]
    for n, k in KEYS[eid].items():
        check(e['answers'].get(str(n)) == k, f"C {eid} q{n} کلید {e['answers'].get(str(n))} ≠ {k}")
    check(len(e['answers']) == len(KEYS[eid]), f"C {eid} شمار کلید {len(e['answers'])} ≠ {len(KEYS[eid])}")

# ── D) اسپات‌چک‌ها ─────────────────────────────────────────────────────────────
AE = qs_all.get('1402-esfand-arch-execution', {})
AS = qs_all.get('1402-esfand-arch-supervision', {})
ME = qs_all.get('1402-esfand-mech-execution', {})
MD = qs_all.get('1402-esfand-mech-design', {})
MS = qs_all.get('1402-esfand-mech-supervision', {})
SV = qs_all.get('1402-esfand-surveying', {})


def spot(d, n, cond, tag):
    check(bool(d) and n in d and cond, f"D {tag}")


# معماری-اجرا
spot(AE, 1, AE[1]['opts'] == ['B', 'A', 'D', 'C'] and AE[1]['fig'] is True, 'AE q1 گزینه‌ها+شکل پس از گزینه')
spot(AE, 2, 'گره 6' in AE[2]['stem'] and AE[2]['fig'] is True, 'AE q2 شکل نمودار')
spot(AE, 15, AE[15]['opts'][2] == '40 – خیر', 'AE q15 گزینه ۳')
spot(AE, 30, 'اسکان کارگران' in AE[30]['stem'] and 'اجاق گاز خانگی' in AE[30]['stem'], 'AE q30 stem چندخطی')
spot(AE, 32, 'لایه شش' in AE[32]['stem'], 'AE q32 لایه‌ها در stem')
spot(AE, 34, AE[34]['opts'][3].endswith('در وسط'), 'AE q34 گزینه ۴ شکسته کامل شد')
spot(AE, 41, AE[41]['fig'] is True and '[شکل' in AE[41]['stem'], 'AE q41 شکل قبل از گزینه‌ها')
spot(AE, 46, AE[46]['opts'][0] == 'C و A' and AE[46]['fig'] is True, 'AE q46 شکل دیوار حایل')
spot(AE, 47, 'مسئله – در شکل مقطع' in AE[47]['stem'] and '[شکل' in AE[47]['stem'], 'AE q47 مقدمه+شکل')
spot(AE, 48, 'مسئله – در شکل مقطع' in AE[48]['stem'] and '[شکل' in AE[48]['stem'], 'AE q48 تکرار مقدمه')
spot(AE, 49, 'مسئله – در شکل مقطع' in AE[49]['stem'] and '[شکل' in AE[49]['stem'], 'AE q49 تکرار مقدمه')
spot(AE, 50, AE[50]['fig'] is True, 'AE q50 شکل پس از گزینه‌ها')
spot(AE, 52, 'آرماتوربندی' in AE[52]['stem'] and AE[52]['fig'] is True, 'AE q52 شکل مقطع بتنی')
# معماری-نظارت
spot(AS, 1, AS[1]['opts'] == ['D', 'A', 'B', 'C'] and AS[1]['fig'] is True, 'AS q1 گزینه‌ها+شکل')
spot(AS, 10, AS[10]['fig'] is True and 'پارکینگ' in AS[10]['stem'], 'AS q10 شکل توقفگاه')
spot(AS, 14, AS[14]['opts'][0] == 'الف – ج', 'AS q14 الف/ب/ج/د')
spot(AS, 21, AS[21]['opts'][2].endswith('اکسیژن استفاده شود.'), 'AS q21 سطر دوم گزینه ۳ چسبید')
spot(AS, 31, '| تراز فشار صدا (dB)' in AS[31]['stem'], 'AS q31 جدول در stem')
spot(AS, 32, 'الف) ۴۳ دسی\u200cبل' in AS[32]['stem'], 'AS q32 الف/ب/پ/ت در stem')
spot(AS, 44, AS[44]['fig'] is True and '[شکل: دیوار حایل D]' in AS[44]['stem'], 'AS q44 چهار شکل')
for n in (47, 48, 49):
    spot(AS, n, 'درز انقطاع' in AS[n]['stem'] and '[شکل' in AS[n]['stem'], f'AS q{n} مقدمه بام/درز')
for n in (53, 54, 55, 56, 57):
    spot(AS, n, 'هتل ده طبقه' in AS[n]['stem'] and '[شکل: پلان طبقه تیپ' in AS[n]['stem'], f'AS q{n} مقدمه هتل')
spot(AS, 60, AS[60]['opts'][0] == 'F و B' and AS[60]['fig'] is True, 'AS q60 شکل کرومبندی')
# مکانیک-اجرا
spot(ME, 3, ME[3]['fig'] is True and ME[3]['opts'][0] == '1900', 'ME q3 شکل لوله H')
spot(ME, 30, 'Pressure Relief' in ME[30]['stem'], 'ME q30 شیر اطمینان')
spot(ME, 48, '(فاصله لبه بالایی بازشوی قائم از سطح زمین 0.5 متر است)' in ME[48]['stem'] and ME[48]['fig'] is True, 'ME q48 پرانتز دوم stem+شکل')
spot(ME, 59, ME[59]['opts'][3].endswith('به طور کامل'), 'ME q59 گزینه بلند سالم')
# مکانیک-طراحی
spot(MD, 24, '| 38 | 33.1 |' in MD[24]['stem'], 'MD q24 جدول R134a')
spot(MD, 25, MD[25]['opts'] == ['۵۲', '۶۲', '۳۲', '۷۲'], 'MD q25 ترتیب خام مستند')
spot(MD, 26, MD[26]['opts'][1] == '2 و 2' and MD[26]['opts'][2] == '3 و 3'
     and not MD[26]['opts'][0].endswith('آب سردکن')
     and not MD[26]['stem'].rstrip().endswith('هواکش') and MD[26]['fig'] is True, 'MD q26 نویز کپشن حذف+شکل')
spot(MD, 37, MD[37]['opts'] == ['۸۰', '۱۰۰', '۴۰', '۵۰'], 'MD q37 ترتیب خام مستند')
spot(MD, 40, MD[40]['opts'] == ['۴۹۰', '۳۰۰', '۴۲۰', '۲۱۰'], 'MD q40 بازسازی مستند (۳=۴۲۰)')
spot(MD, 46, 'میلی\u200cبار' in MD[46]['stem'], 'MD q46 stem دوم)')
spot(MD, 53, MD[53]['fig'] is True and '[شکل: لوله فولادی با ابعاد 2H' in MD[53]['stem'], 'MD q53 شکل 2H')
spot(MD, 59, MD[59]['fig'] is True and MD[59]['opts'] == ['۴', '۲', '۳', '۱'], 'MD q59 شکل علامت چاه')
# مکانیک-نظارت
spot(MS, 2, MS[2]['fig'] is True and '[شکل' in MS[2]['stem'], 'MS q2 شکل زانو')
spot(MS, 5, MS[5]['opts'][0] == '۶۳۰×۴۳۰', 'MS q5 گزینه فارسی×')
spot(MS, 21, MS[21]['opts'][3].endswith('با مشعل مجاز است.'), 'MS q21 گزینه ۴ کامل')
spot(MS, 45, 'مواد نسوز' in MS[45]['stem'], 'MS q45 مواد نسوز')
spot(MS, 57, MS[57]['fig'] is True, 'MS q57 شکل لوله')
# نقشه-برداری
spot(SV, 7, 'فصعه رمین' in SV[7]['stem'] and SV[7]['fig'] is True, 'SV q7 متن خام مستند (بدون دست‌کاری)')
spot(SV, 15, '| Y (m) |' in SV[15]['stem'], 'SV q15 جدول مختصات')
spot(SV, 19, 'امتداد AB BC CD DE EA' in SV[19]['stem'] and '?' in SV[19]['stem'], 'SV q19 جدول پیمایش')
spot(SV, 34, SV[34]['opts'][0].startswith('10080'), 'SV q34 گزینه لاتین')
spot(SV, 35, '| وزن |' in SV[35]['stem'], 'SV q35 جدول وزن‌ها')
spot(SV, 39, SV[39]['fig'] is True, 'SV q39 شکل پس از گزینه‌ها')
spot(SV, 54, SV[54]['opts'] == ['525', '300', '350', '450'], 'SV q54 قوس قائم')
spot(SV, 55, KEYS['1402-esfand-surveying'].get(55) == 4, 'SV q55 کلید ۴')

# ── E) اسکن نشت هدر ───────────────────────────────────────────────────────────
LEAK = ('تذکرات', 'شرکت خدمات آموزشی', 'حد نصاب قبولی', 'کلید سوالات', 'شماره داوطلب',
        'نمره منفی', 'دفترچه آزمون ورود به حرفه', 'مشخصات آزمون')
for eid, qs in qs_all.items():
    for q in qs.values():
        blob = q['stem'] + ' ' + ' '.join(q['opts'])
        hit = [w for w in LEAK if w in blob]
        if hit:
            check(False, f"E {eid} q{q['n']} نشت هدر: {hit}")

# ── جمع‌بندی ──────────────────────────────────────────────────────────────────
print(f'QA V3.21.0 wave-2: {oks} PASS / {len(fails)} FAIL')
for f in fails:
    print('  ✗', f)
sys.exit(1 if fails else 0)
