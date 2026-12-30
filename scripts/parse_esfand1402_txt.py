#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""پارسر متن تایپی دفترچه‌های اسفند ۱۴۰۲ (ارائهٔ کاربر — پارت ۱) → db/exam-questions/1402-esfand-*.json + ثبت در آرشیو.

منبع: upload/<name>.txt — ۱۰ دفترچهٔ تایپ‌شدهٔ اسفند ۱۴۰۲ با کلید رسمی در انتها.
قالب خروجی: schemaVersion 2 (n/stem/opts[4]/fig) — هم‌قالب ادغام تایپی مرداد (V3.15.0) و آبان.
قواعد (ارث از parse_mordad_txt.py + بهبودهای این نسخه):
  • سؤال: خط شروع با رقم فارسی/لاتین + «-»
  • گزینه: خط شروع با رقم ۱..۴ + «)» — ایندکس تکراری → اولین جای خالی بعدی (اشتباه تایپی q28 برق-طراحی)
  • «[شکل…]» داخل بلوک سؤال → fig=true و متن توصیف داخل stem
  • انتساب شکلِ بعد از تکمیل ۴ گزینه:
      ۱) اگر مقدمهٔ مسئله شروع شده → همان مقدمه (شکل مشترک گروه)
      ۲) override صریح (برق-طراحی q35) → مقدمهٔ سؤال بعدی
      ۳) اگر خط بعدی شروع سؤال جدید با واژهٔ ارجاع تصویری بود → مقدمهٔ سؤال بعدی
      ۴) در غیر این صورت → سؤال جاری (fig=true)
  • مقدمهٔ گروهی («به سوالات X تا/و Y پاسخ دهید») روی همهٔ سؤالات X..Y تکرار می‌شود — هر سؤال خودکفا
  • خطوط نویز کپشن شکل («5 m»، «مقطع تیر» چسبیده به گزینهٔ ۴) حذف می‌شوند
  • کلید: بعد از خط «کلید سوالات»، خطوط «شماره | پاسخ»
"""
import json
import pathlib
import re
import sys
from datetime import datetime, timezone

ROOT = pathlib.Path('/home/z/my-project')
UP = ROOT / 'upload'
DBQ = ROOT / 'db' / 'exam-questions'

FA = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')


def fa2en(s):
    return s.translate(FA)


Q_RE = re.compile(r'^\s*([۰-۹0-9]{1,2})\s*[-–]\s*(.*)$')
OPT_RE = re.compile(r'^\s*([۱-۴1-4])\)\s*(.*)$')
KEY_RE = re.compile(r'^\s*([۰-۹0-9]+)\s*\|\s*([۰-۹0-9]+)\s*$')
SHAPE_RE = re.compile(r'^\s*\[شکل')
MESLE_RE = re.compile(r'^\s*[-–]\s*مسئله[:：]')
CODE_RE = re.compile(r'^\s*([۰-۹0-9]{3})([A-Z])\s*$')
GROUP_RE = re.compile(r'به\s*سوالات\s*([۰-۹0-9]+)\s*(?:تا|و)\s*([۰-۹0-9]+)\s*پاسخ')
NOISE_RE = re.compile(r'^\d+(\.\d+)?\s*m$')
FIG_WORDS = ('شکل', 'نمودار', 'جدول', 'دیاگرام', 'تصویر', 'پلان', 'نقشه')


def has_fig_word(s):
    return any(w in s for w in FIG_WORDS)


# ── متادیتای ثابت هر آزمون (هم‌قرارداد آرشیو؛ IDها هم‌الگو با مرداد/آبان) ──────
META = [
    ('برق-اجرا.txt', '1402-esfand-elec-execution', dict(
        discipline='تاسیسات برقی', disciplineCode='ELEC', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='تاسیسات برقی (اجرا)')),
    ('برق-طراحی.txt', '1402-esfand-elec-design', dict(
        discipline='تاسیسات برقی', disciplineCode='ELEC', qualification='طراحی', qualificationCode='DESIGN',
        officialTitle='تاسیسات برقی (طراحی)')),
    ('برق-نظارت.txt', '1402-esfand-elec-supervision', dict(
        discipline='تاسیسات برقی', disciplineCode='ELEC', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='تاسیسات برقی (نظارت)')),
    ('ترافیک.txt', '1402-esfand-traffic', dict(
        discipline='ترافیک', disciplineCode='TRAFFIC', qualification=None, qualificationCode=None,
        officialTitle='ترافیک')),
    ('شهرسازی.txt', '1402-esfand-urban', dict(
        discipline='شهرسازی', disciplineCode='URBAN', qualification=None, qualificationCode=None,
        officialTitle='شهرسازی')),
    ('عمران-اجرا.txt', '1402-esfand-civil-execution', dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='عمران (اجرا)')),
    ('omran-behsazi.txt', '1402-esfand-civil-rehab', dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='بهسازی و بازسازی', qualificationCode='REHAB',
        officialTitle='عمران — بهسازی (ارزیابی، طرح و اجرا)')),
    ('عمران-گودبرداری.txt', '1402-esfand-civil-excavation', dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='گودبرداری', qualificationCode='EXCAVATION',
        officialTitle='عمران (طرح و اجرای گود، پی و سازه نگهبان)')),
    ('عمران-محاسبات.txt', '1402-esfand-civil-design', dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='محاسبات', qualificationCode='CALC',
        officialTitle='عمران (محاسبات)')),
    ('عمران-نظارت.txt', '1402-esfand-civil-supervision', dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='عمران (نظارت)')),
]

# شکلِ بعد از گزینه‌های این سؤال → مقدمهٔ سؤال بعدی (context q36-37 موتورخانه؛ خط مسئله در متن نیست)
FORCE_INTRO = {('برق-طراحی.txt', 35)}


def group_limit(intro_lines):
    """اگر مقدمه به گروه سؤالات X..Y تعلق دارد → Y؛ وگرنه None."""
    m = GROUP_RE.search('\n'.join(intro_lines))
    if m:
        return int(fa2en(m.group(2)))
    return None


def parse_txt(fname):
    path = UP / fname
    lines = path.read_text(encoding='utf-8').replace('\r\n', '\n').split('\n')
    questions = []
    answers = {}
    header = {'date': None, 'dur': None, 'n': None, 'series': None}
    in_key = False
    pending_intro = []      # مقدمهٔ مسئله — برای گروه‌ها تکرارشو
    pending_shapes = []     # شکل‌های بعد از گزینه‌ها هنوز تعیین‌تکلیف‌نشده (متعلق به سؤال جاری)
    cur = None
    seen_first_q = False

    def flush():
        nonlocal cur
        if cur is not None:
            # شکل‌های معلق در پایان فایل/بخش کلید → سؤال جاری
            for sh in pending_shapes:
                cur['stem_parts'].append(sh)
                cur['fig'] = True
            pending_shapes.clear()
            questions.append(cur)
        cur = None

    for i, raw in enumerate(lines):
        line = raw.rstrip()
        s = line.strip()
        if not s:
            continue

        # ── بخش کلید
        if in_key:
            m = KEY_RE.match(s)
            if m:
                answers[int(fa2en(m.group(1)))] = int(fa2en(m.group(2)))
            continue
        if 'کلید سوالات' in s:
            flush()
            in_key = True
            continue

        # ── هدر: تاریخ/مدت/تعداد/کد دفترچه
        m = re.match(r'^تاریخ آزمون[:：]\s*([۰-۹0-9/]+)', s)
        if m:
            header['date'] = fa2en(m.group(1)).strip()
            continue
        m = re.match(r'^زمان پاسخگویی[:：]\s*([۰-۹0-9]+)', s)
        if m:
            header['dur'] = int(fa2en(m.group(1)))
            continue
        m = re.match(r'^تعداد سوال[‌]?ها[:：]\s*([۰-۹0-9]+)', s)
        if m:
            header['n'] = int(fa2en(m.group(1)))
            continue
        m = CODE_RE.match(s)
        if m and cur is None:
            header['series'] = m.group(2)
            continue

        # ── شروع سؤال جدید
        m = Q_RE.match(s)
        if m:
            flush()
            seen_first_q = True
            num = int(fa2en(m.group(1)))
            cur = {'n': num,
                   'stem_parts': [x for x in pending_intro if not NOISE_RE.match(x) and x != 'مقطع تیر'],
                   'opts': [None, None, None, None], 'fig': False}
            # مقدمهٔ گروهی: تا رسیدن به Y نگه داشته می‌شود (تکرار روی همهٔ اعضای گروه)
            gl = group_limit(pending_intro)
            if gl is None or num >= gl:
                pending_intro = []
            cur['stem_parts'].append(m.group(2).strip())
            continue

        # ── گزینه
        m = OPT_RE.match(s)
        if cur is not None and m:
            oi = int(fa2en(m.group(1))) - 1
            if cur['opts'][oi] is None:
                cur['opts'][oi] = m.group(2).strip()
            else:
                # ایندکس تکراری (اشتباه تایپی منبع) → اولین جای خالی بعدی؛ نبود → ادامهٔ همان گزینه
                nxt = next((j for j, o in enumerate(cur['opts']) if o is None), oi)
                cur['opts'][nxt] = m.group(2).strip()
            continue

        # ── متن داخل بلوک سؤال جاری
        if cur is not None:
            opts_done = all(o is not None for o in cur['opts'])
            if opts_done:
                # بعد از ۴ گزینه: مقدمهٔ گروه/مسئلهٔ بعدی یا شکلِ معلق
                if pending_intro or MESLE_RE.match(s):
                    pending_intro.append(s)
                    continue
                if SHAPE_RE.match(s):
                    if (fname, cur['n']) in FORCE_INTRO:
                        pending_intro.append(s)
                        continue
                    # ۱) سؤال جاری ارجاع تصویری دارد → شکل خودش
                    if has_fig_word('\n'.join(cur['stem_parts'])):
                        pending_shapes.append(s)
                        continue
                    # ۲) خط بعدی شروع سؤال با ارجاع تصویری → مقدمهٔ سؤال بعدی
                    peek = next((lines[j].strip() for j in range(i + 1, len(lines)) if lines[j].strip()), '')
                    pm = Q_RE.match(peek)
                    if pm and has_fig_word(pm.group(2)):
                        pending_intro.append(s)
                        continue
                    pending_shapes.append(s)
                    continue
                # متن پایانی پس از ۴ گزینه = مقدمهٔ سؤال بعدی یا ادامهٔ گزینهٔ آخر (شکسته) — نویز حذف
                if NOISE_RE.match(s) or s == 'مقطع تیر':
                    continue
                if (not s.startswith(('-', '•', '|', '[')) and len(s) < 60
                        and cur['opts'][3] and cur['opts'][3][-1] not in '؟.؛!:]:”"'):
                    # گزینهٔ آخر در متن منبع شکسته (مثال: بهسازی q1 «0.9 ضرب شوند.»)
                    cur['opts'][3] += ' ' + s
                    continue
                pending_intro.append(s)
                continue
            if SHAPE_RE.match(s):
                cur['fig'] = True
                cur['stem_parts'].append(s)
                continue
            if cur['opts'][3] is not None:
                cur['opts'][3] += ' ' + s
                continue
            cur['stem_parts'].append(s)
            continue
        else:
            # پیش از اولین سؤال: مقدمه فقط با «مسئله» یا شکل شروع می‌شود (تذکرات/هدر دور ریخته می‌شوند)
            if seen_first_q:
                continue
            if pending_intro or MESLE_RE.match(s) or SHAPE_RE.match(s):
                pending_intro.append(s)
            continue

    flush()
    return questions, answers, header, pending_intro


def build_questions(qs):
    out = []
    figs = 0
    for q in qs:
        stem = '\n'.join([p for p in q['stem_parts'] if p]).strip()
        opts = [(o or '').strip() for o in q['opts']]
        # کپشن چسبیده به گزینهٔ آخر («…675 kN.m مقطع تیر») حذف
        opts = [re.sub(r'\s+مقطع تیر$', '', o) for o in opts]
        # اگر توصیف [شکل… در stem باز مانده و براکت بسته به گزینهٔ آخر چسبیده → جابه‌جایی
        if stem.count('[') > stem.count(']'):
            for i in (3, 2, 1, 0):
                if opts[i].endswith(']'):
                    opts[i] = opts[i].rstrip(']').rstrip()
                    if not stem.endswith(']'):
                        stem += ']'
                    break
        fig = bool(q['fig']) or ('[شکل' in stem)
        figs += 1 if fig else 0
        out.append({'n': q['n'], 'stem': stem, 'opts': opts, 'fig': fig})
    return out, figs


def main():
    now = datetime.now(timezone.utc).isoformat(timespec='seconds')
    arch_path = ROOT / 'db' / 'official-exams.json'
    arch = json.loads(arch_path.read_text(encoding='utf-8'))
    exams = arch['exams']
    # اجرای مجدد → قبلی‌ها برداشته شوند
    exams = [e for e in exams if not e['id'].startswith('1402-esfand-')]

    summary = []
    new_entries = []
    for fname, eid, meta in META:
        qs_raw, answers, header, left_intro = parse_txt(fname)
        qs, figs = build_questions(qs_raw)
        n_expect = header['n'] or len(answers)
        errs = []
        if [q['n'] for q in qs] != list(range(1, len(qs) + 1)):
            errs.append(f'شماره‌گذاری: {[q["n"] for q in qs][:10]}...')
        if len(qs) != n_expect:
            errs.append(f'تعداد سؤال {len(qs)} ≠ {n_expect}')
        if len(answers) != n_expect:
            errs.append(f'کلید {len(answers)} ≠ {n_expect}')
        for q in qs:
            if not q['stem']:
                errs.append(f'q{q["n"]} stem خالی')
            if sum(1 for o in q['opts'] if o) != 4:
                errs.append(f'q{q["n"]} گزینه‌ها: {[bool(o) for o in q["opts"]]}')
        bad_key = [k for k, v in answers.items() if not (1 <= v <= 4)]
        if bad_key:
            errs.append(f'کلید خارج از ۱..۴: {bad_key[:5]}')
        if header['series'] is None:
            errs.append('سری دفترچه پیدا نشد')
        if left_intro:
            errs.append(f'مقدمهٔ ناتمام: {left_intro[:2]}')
        if errs:
            print(f'!! {fname}: ' + '؛ '.join(errs))
            sys.exit(1)

        qjson = {
            'schemaVersion': 2,
            'examId': eid,
            'generatedAt': now,
            'method': 'user-typed-text',
            'questionCount': len(qs),
            'figures': figs,
            'questions': qs,
            'qPage': {},
            'sourceFile': fname,
        }
        DBQ.mkdir(parents=True, exist_ok=True)
        (DBQ / f'{eid}.json').write_text(
            json.dumps(qjson, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

        entry = {
            'id': eid,
            'year': 1402,
            'period': 'اسفند',
            'periodOrder': 0,
            'series': header['series'],
            'discipline': meta['discipline'],
            'disciplineCode': meta['disciplineCode'],
            'qualification': meta['qualification'],
            'qualificationCode': meta['qualificationCode'],
            'officialTitle': meta['officialTitle'],
            'examDate': header['date'],
            'durationMin': header['dur'],
            'questionCount': len(qs),
            'organizer': 'شرکت خدمات آموزشی سنجش آموزش کشور',
            'negativeMark': '1/3',
            'answers': {str(k): v for k, v in sorted(answers.items())},
            'cancelled': [],
            'paperPages': [],
            'sourceFile': fname,
        }
        new_entries.append(entry)
        summary.append(f'{eid}: {len(qs)} سؤال، {figs} شکل، سری {header["series"]}، تاریخ {header["date"]}، {header["dur"]}دقیقه')

    # جای‌گذاری در آرشیو: قدیمی‌ترین دوره → انتهای آرایه (ترتیب آرایه = سال نزولی، دوره صعودی)
    exams.extend(new_entries)
    arch['exams'] = exams
    arch['generatedAt'] = now
    arch_path.write_text(json.dumps(arch, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    print(f'آرشیو: {len(exams)} آزمون (+{len(new_entries)} اسفند ۱۴۰۲)')
    for s in summary:
        print(' •', s)


if __name__ == '__main__':
    main()
