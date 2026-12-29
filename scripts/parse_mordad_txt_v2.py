#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""پارسر متن تایپی دفترچه‌های مرداد ۱۴۰۳ — نوبت دوم (ارائهٔ کاربر) → db/exam-questions/1403-mordad-*.json + ثبت در آرشیو.

۶ دفترچهٔ جدید: معماری اجرا/نظارت، مکانیک اجرا/طراحی/نظارت، نقشه‌برداری.
بر پایهٔ scripts/parse_mordad_txt.py (تأییدشده در Task 59) با افزودنی‌ها:
  • کلید «حذف» → cancelled=[n] و answers[n]=None (هم‌قرارداد آرشیو خرداد/دی)
  • جدول‌های Markdown («| … |») در بلوک سؤال → خطوط متنی «ستون=مقدار»
  • حذف خط‌های آرتیفکت صفحه («نقشهبرداری» تکرار سربرگ)
  • فقط مدخل‌های همین ۶ آزمون جایگزین می‌شوند؛ ۱۰ آزمون مرداد قبلی دست‌نخورده می‌ماند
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
KEY_RE = re.compile(r'^\s*([۰-۹0-9]+)\s*\|\s*(.+?)\s*$')
SHAPE_RE = re.compile(r'^\s*\[شکل')
MESLE_RE = re.compile(r'^\s*[-–]?\s*مسئله[:：]')
CODE_RE = re.compile(r'^\s*([۰-۹0-9]{3})([A-Z])\s*$')
ARTIFACT_RE = re.compile(r'^\s*نقشه[‌]?برداری\s*$')

# ── متادیتای ثابت هر آزمون (کدها عیناً مطابق آرشیو آبان همین رشته‌ها) ────────────
META = [
    ('معماری-اجرا-مرداد-1403.txt', '1403-mordad-arch-execution', dict(
        discipline='معماری', disciplineCode='ARCH', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='معماری (اجرا)')),
    ('معماری-نظارت-مرداد-1403.txt', '1403-mordad-arch-supervision', dict(
        discipline='معماری', disciplineCode='ARCH', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='معماری (نظارت)')),
    ('مکانیک-اجرا-مرداد-1403.txt', '1403-mordad-mech-execution', dict(
        discipline='تاسیسات مکانیکی', disciplineCode='MECH', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='تاسیسات مکانیکی (اجرا)')),
    ('مکانیک-طراحی-مرداد-1403.txt', '1403-mordad-mech-design', dict(
        discipline='تاسیسات مکانیکی', disciplineCode='MECH', qualification='طراحی', qualificationCode='DESIGN',
        officialTitle='تاسیسات مکانیکی (طراحی)')),
    ('مکانیک-نظارت-مرداد-1403.txt', '1403-mordad-mech-supervision', dict(
        discipline='تاسیسات مکانیکی', disciplineCode='MECH', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='تاسیسات مکانیکی (نظارت)')),
    ('نقشه-برداری-مرداد-1403.txt', '1403-mordad-surveying', dict(
        discipline='نقشه‌برداری', disciplineCode='SURV', qualification=None, qualificationCode=None,
        officialTitle='نقشه‌برداری')),
]


def convert_table(rows):
    """جدول Markdown → خطوط متنی «نام: ستون=مقدار، ستون=مقدار» (وفادار به دادهٔ خام)."""
    parsed = []
    for r in rows:
        cells = [c.strip() for c in r.strip().strip('|').split('|')]
        if cells and all(re.fullmatch(r'[-–:\s]*', c) for c in cells):
            continue  # خط جداکنندهٔ |---|
        parsed.append(cells)
    if not parsed:
        return []
    header = parsed[0]
    out = []
    for row in parsed[1:]:
        if len(row) < len(header):
            row = row + [''] * (len(header) - len(row))
        pairs = [f'{header[i]}={row[i]}' for i in range(1, len(header)) if row[i]]
        name = row[0] if row[0] else '—'
        out.append(f'{name}: ' + '، '.join(pairs) if pairs else name)
    return out


def parse_txt_fixed(path):
    lines = path.read_text(encoding='utf-8').replace('\r\n', '\n').split('\n')
    questions = []
    answers = {}          # n → int یا None (حذف)
    header = {'date': None, 'dur': None, 'n': None, 'series': None}
    in_key = False
    pending_intro = []
    cur = None
    seen_first_q = False
    table_buf = []

    def flush():
        nonlocal cur, pending_intro, table_buf
        if table_buf:
            conv = convert_table(table_buf)
            if cur is not None:
                cur['stem_parts'].extend(conv)
            else:
                pending_intro.extend(conv)
            table_buf = []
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
                num = int(fa2en(m.group(1)))
                val = m.group(2).strip()
                if val in ('حذف', 'حذف شده', '—'):
                    answers[num] = None
                else:
                    answers[num] = int(fa2en(val))
            continue
        if 'کلید سوالات' in s:
            flush()
            in_key = True
            continue

        # ── جدول Markdown: جمع تا پایان جدول
        if s.startswith('|'):
            table_buf.append(s)
            continue
        if table_buf:
            conv = convert_table(table_buf)
            table_buf = []
            if cur is not None:
                cur['stem_parts'].extend(conv)
            else:
                pending_intro.extend(conv)

        # ── آرتیفکت سربرگ تکرارشده وسط دفترچه
        if ARTIFACT_RE.match(s):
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
                    pending_intro.append(s)
                    continue
                if SHAPE_RE.match(s):
                    cur['fig'] = True
                    cur['stem_parts'].append(s)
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
    my_ids = {eid for _, eid, _ in META}
    # اجرای مجدد: فقط مدخل‌های همین ۶ آزمون برداشته می‌شود (۱۰ مرداد قبلی دست‌نخورده)
    exams = [e for e in exams if e['id'] not in my_ids]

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
        cancelled = sorted(k for k, v in answers.items() if v is None)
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
            if '|' in q['stem'] or any('|' in o for o in q['opts']):
                errs.append(f'q{q["n"]} جدول تبدیل نشده')
        bad_key = [k for k, v in answers.items() if v is not None and not (1 <= v <= 4)]
        if bad_key:
            errs.append(f'کلید خارج از ۱..۴: {bad_key[:5]}')
        if header['series'] is None:
            errs.append('سری دفترچه پیدا نشد')
        if left_intro:
            errs.append(f'مقدمهٔ مصرف‌نشده: {left_intro[:3]}')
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
            'cancelled': cancelled,
            'paperPages': [],
            'sourceFile': fname,
        }
        new_entries.append(entry)
        summary.append(f'{eid}: {len(qs)} سؤال، {figs} شکل، سری {header["series"]}, '
                       f'تاریخ {header["date"]}, {header["dur"]}دقیقه, حذفی: {cancelled or "—"}')

    # جای‌گذاری: قبل از اولین آزمون آبان (بعد از ۱۰ مرداد موجود)
    idx = next((i for i, e in enumerate(exams) if e['id'].startswith('1403-aban-')), len(exams))
    exams[idx:idx] = new_entries
    arch['exams'] = exams
    arch['generatedAt'] = now
    arch_path.write_text(json.dumps(arch, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    print(f'آرشیو: {len(exams)} آزمون (۶ آزمون جدید در اندیس {idx})')
    for s in summary:
        print(' •', s)


if __name__ == '__main__':
    main()
