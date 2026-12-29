#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""پارسر متن تایپی دفترچه‌های مرداد ۱۴۰۳ (ارائهٔ کاربر) → db/exam-questions/1403-mordad-*.json + ثبت در آرشیو.

منبع: upload/<name>.txt — ۱۰ دفترچهٔ تایپ‌شده با کلید رسمی در انتها.
قالب خروجی: schemaVersion 2 (n/stem/opts[4]/fig) — هم‌قالب خروجی OCR زنجیرهٔ آبان.
قواعد:
  • سؤال: خط شروع با رقم فارسی/لاتین + «-»
  • گزینه: خط شروع با رقم ۱..۴ + «)»  (ادامهٔ گزینه = چسباندن با فاصله)
  • «[شکل…» در بلوک سؤال → fig=true و متن توصیف داخل stem (تا رسیدن PDF دفترچه)
  • «- مسئله…» و هر متنِ بعد از تکمیل ۴ گزینه → مقدمهٔ سؤال بعدی (buffer)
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

# ── متادیتای ثابت هر آزمون (هم‌قرارداد با آرشیو آبان) ─────────────────────────
META = [
    ('برق-اجرا-مرداد-1403.txt', '1403-mordad-elec-execution', dict(
        discipline='تاسیسات برقی', disciplineCode='ELEC', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='تاسیسات برقی (اجرا)')),
    ('برق-طراحی-مرداد-1403.txt', '1403-mordad-elec-design', dict(
        discipline='تاسیسات برقی', disciplineCode='ELEC', qualification='طراحی', qualificationCode='DESIGN',
        officialTitle='تاسیسات برقی (طراحی)')),
    ('برق-نظارت-مرداد-1403.txt', '1403-mordad-elec-supervision', dict(
        discipline='تاسیسات برقی', disciplineCode='ELEC', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='تاسیسات برقی (نظارت)')),
    ('ترافیک-مرداد-1403.txt', '1403-mordad-traffic', dict(
        discipline='ترافیک', disciplineCode='TRAFFIC', qualification=None, qualificationCode=None,
        officialTitle='ترافیک')),
    ('شهرسازی-مرداد-1403.txt', '1403-mordad-urban', dict(
        discipline='شهرسازی', disciplineCode='URBAN', qualification=None, qualificationCode=None,
        officialTitle='شهرسازی')),
    ('عمران-اجرا-مرداد-1403.txt', '1403-mordad-civil-execution', dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='عمران (اجرا)')),
    ('عمران-بهسازی-مرداد-1403.txt', '1403-mordad-civil-rehab', dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='بهسازی و بازسازی', qualificationCode='REHAB',
        officialTitle='عمران — بهسازی (ارزیابی، طرح و اجرا)')),
    ('عمران-گودبرداری-مرداد-1403.txt', '1403-mordad-civil-excavation', dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='گودبرداری', qualificationCode='EXCAVATION',
        officialTitle='عمران (طرح و اجرای گود، پی و سازه نگهبان)')),
    ('عمران-محاسبات-مرداد-1403.txt', '1403-mordad-civil-design', dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='محاسبات', qualificationCode='CALC',
        officialTitle='عمران (محاسبات)')),
    ('عمران-نظارت-مرداد-1403.txt', '1403-mordad-civil-supervision', dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='عمران (نظارت)')),
]


def parse_txt(path):
    lines = path.read_text(encoding='utf-8').replace('\r\n', '\n').split('\n')
    questions = []          # [{n, stem_parts, opts, fig, done_opts}]
    answers = {}
    header = {'date': None, 'dur': None, 'n': None, 'series': None}
    in_key = False
    pending_intro = []      # مقدمهٔ مسئله برای سؤال بعدی
    cur = None

    def new_q(num, first_line):
        return {'n': num, 'stem_parts': ([l.strip() for l in pending_intro] if pending_intro else []),
                'opts': [None, None, None, None], 'fig': False}

    for raw in lines:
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
        if m and cur is None:
            num = int(fa2en(m.group(1)))
            cur = new_q(num, m.group(2))
            cur['stem_parts'].append(m.group(2).strip())
            continue

        # ── گزینه
        m = OPT_RE.match(s)
        if cur is not None and m:
            oi = int(fa2en(m.group(1))) - 1
            if cur['opts'][oi] is None:
                cur['opts'][oi] = m.group(2).strip()
            else:  # گزینهٔ تکراری شماره‌دار (نادر) → ادامه
                cur['opts'][oi] += ' ' + m.group(2).strip()
            continue

        # ── متن داخل بلوک سؤال جاری
        if cur is not None:
            opts_done = all(o is not None for o in cur['opts'])
            if opts_done and not SHAPE_RE.match(s):
                # بعد از تکمیل ۴ گزینه: مقدمهٔ سؤال/مسئلهٔ بعدی
                pending_intro.append(s)
                continue
            if SHAPE_RE.match(s):
                cur['fig'] = True
                cur['stem_parts'].append(s)
                continue
            if cur['opts'][3] is not None:
                # ادامهٔ گزینهٔ ۴
                cur['opts'][3] += ' ' + s
                continue
            cur['stem_parts'].append(s)
            continue
        else:
            # متن مقدمه پیش از هر سؤال (مسئلهٔ اول) یا خطوط شماره‌دار داخل هدر
            if MESLE_RE.match(s) or SHAPE_RE.match(s) or s.startswith('-'):
                pending_intro.append(s)
            continue

    if cur is not None:
        questions.append(cur)
    # توجه: سؤال آخر وقتی بلوکش تمام شد اضافه نشده بود — چون فقط با شروع سؤال بعدی append می‌شد
    # در حلقهٔ بالا append در شروع سؤالِ بعدی انجام شود → اینجا اصلاح:
    return questions, answers, header, pending_intro


def parse_txt_fixed(path):
    """نسخهٔ اصلاح‌شده: append سؤال هنگام شروع سؤال بعدی (تا متن‌های پایانی بلوک ثبت شوند)."""
    lines = path.read_text(encoding='utf-8').replace('\r\n', '\n').split('\n')
    questions = []
    answers = {}
    header = {'date': None, 'dur': None, 'n': None, 'series': None}
    in_key = False
    pending_intro = []
    cur = None
    seen_first_q = False

    def flush():
        nonlocal cur, pending_intro
        if cur is not None:
            questions.append(cur)
        cur = None

    for raw in lines:
        line = raw.rstrip()
        s = line.strip()
        if not s:
            continue

        if in_key:
            m = KEY_RE.match(s)
            if m:
                answers[int(fa2en(m.group(1)))] = int(fa2en(m.group(2)))
            continue
        if 'کلید سوالات' in s:
            flush()
            in_key = True
            continue

        m = re.match(r'^تاریخ آزمون[:：]\s*([۰-۹0-9/]+)', s)
        if m:
            header['date'] = fa2en(m.group(1)).strip()
            continue
        m = re.match(r'^زمان پاسخگویی[:：]\s*([۰-۹0-9]+)', s)
        if m:
            header['dur'] = int(fa2en(m.group(1)))
            continue
        m = re.match(r'^تعداد سوال[‌]?ها[:：]\s*([۰-۹0-۹0-9]+)', s)
        if m:
            header['n'] = int(fa2en(m.group(1)))
            continue
        m = CODE_RE.match(s)
        if m and cur is None:
            header['series'] = m.group(2)
            continue

        m = Q_RE.match(s)
        if m:
            flush()
            seen_first_q = True
            num = int(fa2en(m.group(1)))
            cur = {'n': num, 'stem_parts': [x for x in pending_intro], 'opts': [None, None, None, None], 'fig': False}
            pending_intro = []
            cur['stem_parts'].append(m.group(2).strip())
            continue

        m = OPT_RE.match(s)
        if cur is not None and m:
            oi = int(fa2en(m.group(1))) - 1
            if cur['opts'][oi] is None:
                cur['opts'][oi] = m.group(2).strip()
            else:
                cur['opts'][oi] += ' ' + m.group(2).strip()
            continue

        if cur is not None:
            opts_done = all(o is not None for o in cur['opts'])
            if opts_done:
                if pending_intro or MESLE_RE.match(s):
                    # مقدمهٔ مسئلهٔ سؤال بعدی — شکلِ بعد از مسئله هم به مقدمه می‌رود
                    pending_intro.append(s)
                    continue
                if SHAPE_RE.match(s):
                    cur['fig'] = True
                    cur['stem_parts'].append(s)
                    continue
                # متن پایانی پس از ۴ گزینه = مقدمهٔ سؤال بعدی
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
            # پیش از اولین سؤال: فقط از خط مسئله به بعد جمع می‌شود (سربرگ/تذکرات دور ریخته می‌شوند)
            if seen_first_q:
                continue
            if pending_intro or MESLE_RE.match(s):
                pending_intro.append(s)
            continue

    flush()
    return questions, answers, header, pending_intro


def build_questions(qs):
    out = []
    figs = 0
    for q in qs:
        stem = '\n'.join([p for p in q['stem_parts'] if p]).strip()
        opts = [o.strip() if o else '' for o in q['opts']]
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
    # اگر اجرای مجدد است، موراد قبلی را بردار
    exams = [e for e in exams if not e['id'].startswith('1403-mordad-')]

    summary = []
    new_entries = []
    for fname, eid, meta in META:
        p = UP / fname
        if not p.exists():
            print(f'!! فایل نیست: {fname}')
            sys.exit(1)
        qs_raw, answers, header, left_intro = parse_txt_fixed(p)
        qs, figs = build_questions(qs_raw)
        n_expect = header['n'] or len(answers)
        errs = []
        if [q['n'] for q in qs] != list(range(1, len(qs) + 1)):
            errs.append(f'شماره‌گذاری: {[q["n"] for q in qs][:8]}...')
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
            'year': 1403,
            'period': 'مرداد',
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
        summary.append(f'{eid}: {len(qs)} سؤال، {figs} شکل، سری {header["series"]}, تاریخ {header["date"]}, {header["dur"]}دقیقه')

    # جای‌گذاری در آرشیو: قبل از اولین آزمون آبان (ترتیب زمانی)
    idx = next((i for i, e in enumerate(exams) if e['id'].startswith('1403-aban-')), len(exams))
    exams[idx:idx] = new_entries
    arch['exams'] = exams
    arch['generatedAt'] = now
    arch_path.write_text(json.dumps(arch, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    print(f'آرشیو: {len(exams)} آزمون (مرداد در اندیس {idx})')
    for s in summary:
        print(' •', s)


if __name__ == '__main__':
    main()
