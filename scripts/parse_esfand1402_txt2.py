#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""پارسر متن تایپی دفترچه‌های اسفند ۱۴۰۲ — موج ۲ (پارت دوم: معماری×۲، مکانیک×۳، نقشه‌برداری)
→ db/exam-questions/1402-esfand-{arch-*,mech-*,surveying}.json + ثبت در آرشیو.

منبع: upload/<name>.txt — ۶ دفترچهٔ تایپ‌شدهٔ اسفند ۱۴۰۲ با کلید رسمی در انتها.
ارث: scripts/parse_esfand1402_txt.py (موج ۱) — همان قواعد پایه + ۴ تغییر مستند این موج:

  ۱) MESLE_RE گسترش‌یافته: مقدمه‌های این موج به‌صورت «مسئله – …» شروع می‌شوند (نه «- مسئله:»)
  ۲) GROUP_RE بدون الزام «پاسخ» بلافاصله پس از عدد دوم — معماری-اجرا q47-49:
     «به سوالات ۴۷ تا ۴۹ مربوط به این شکل پاسخ دهید»
  ۳) ادامهٔ گزینهٔ شکسته پیش از تکمیل ۴ گزینه: خط شروع‌شده با «-»/«–» به آخرین گزینهٔ
     پُرشده چسبانده می‌شود (معماری-نظارت q21 سطر دوم گزینهٔ ۳)
  ۴) چسباندن ادامهٔ گزینهٔ ۴ پس از تکمیل گزینه‌ها دیگر محدود به ۶۰ کاراکتر نیست
     (معماری-اجرا q34 گزینهٔ ۴ ~۱۱۰ کاراکتر شکسته)

رفع ایرادهای منبع این موج (هرکدام مستند):
  • مکانیک-طراحی q40: برچسب‌های گزینه در منبع «۳|۱|۲|۳» است (یک «۴» به «۳» بدخوانده شده).
    بازسازی بر پایهٔ دو شاهد مستقل: (الف) سؤال هم‌ارز خرداد ۱۴۰۴ q12 (۱۰۰ گاز + ۱۰۰ برق
    → ۴۳۳ ⇒ ضریب انرژی اولیهٔ برق مبحث ۱۹ = ۳٫۳)؛ (ب) کلید چاپی q40 = ۳.
    ۹۰×۳٫۳ + ۱۲۰×۱ = ۴۱۷ ≈ ۴۲۰ ⇒ گزینهٔ ۳ باید «۴۲۰» باشد → ترتیب واقعی دفترچه:
    ۱)۴۹۰ ۲)۳۰۰ ۳)۴۲۰ ۴)۲۱۰ — تأیید نهایی هنگام وریفای PDF این دوره.
  • مکانیک-طراحی q25 و q37 (برچسب‌های «۱|۱|۲|۳»): قاعدهٔ ارثی «ایندکس تکراری → اولین
    جای خالی» ترتیب فهرست‌شده را حفظ می‌کند؛ طبق سیاست پروژه متن خام مرجع است و
    ترتیب/کلید این دو سؤال هنگام وریفای PDF دوباره چک می‌شود.
  • مکانیک-طراحی q26: نویز کپشن شکل («سطح بام لوله هواکش» چسبیده به صورت، «آب سردکن»
    چسبیده به سه گزینهٔ اول) حذف می‌شود.
  • معماری-نظارت q57: کلید چاپی «۳ و ۴» (هر دو گزینه در تصحیح رسمی پذیرفته — سؤال
    اطاله). مانند الگوی رسمی حذف نقشه‌برداری ۱۴۰۳، سؤال به cancelled می‌رود و از تصحیح
    خارج می‌شود؛ پاسخ único ثبت نمی‌شود تا هیچ گزینه‌ای ناجوانمردانه غلط حساب نشود.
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
KEY_LINE_RE = re.compile(r'^\s*([۰-۹0-9]+)\s*\|\s*(.+?)\s*$')
KEY_MULTI_RE = re.compile(r'^([۱-۴1-4])\s*و\s*([۱-۴1-4])$')
SHAPE_RE = re.compile(r'^\s*\[شکل')
MESLE_RE = re.compile(r'^\s*(?:[-–]\s*)?مسئله\s*[-–:：]')            # تغییر ۱
CODE_RE = re.compile(r'^\s*([۰-۹0-9]{3})([A-Z])\s*$')
GROUP_RE = re.compile(r'به\s*سوالات\s*([۰-۹0-9]+)\s*(?:تا|و)\s*([۰-۹0-9]+)')  # تغییر ۲
NOISE_RE = re.compile(r'^\d+(\.\d+)?\s*m$')
FIG_WORDS = ('شکل', 'نمودار', 'جدول', 'دیاگرام', 'تصویر', 'پلان', 'نقشه')


def has_fig_word(s):
    return any(w in s for w in FIG_WORDS)


# ── متادیتای ثابت هر آزمون — هم‌قرارداد مرداد/آبان/موج ۱ ─────────────────────────
META = [
    ('معماری-اجرا.txt', '1402-esfand-arch-execution', dict(
        discipline='معماری', disciplineCode='ARCH', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='معماری (اجرا)')),
    ('معماری-نظارت.txt', '1402-esfand-arch-supervision', dict(
        discipline='معماری', disciplineCode='ARCH', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='معماری (نظارت)')),
    ('مکانیک-اجرا.txt', '1402-esfand-mech-execution', dict(
        discipline='تاسیسات مکانیکی', disciplineCode='MECH', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='تاسیسات مکانیکی (اجرا)')),
    ('مکانیک-طراحی.txt', '1402-esfand-mech-design', dict(
        discipline='تاسیسات مکانیکی', disciplineCode='MECH', qualification='طراحی', qualificationCode='DESIGN',
        officialTitle='تاسیسات مکانیکی (طراحی)')),
    ('مکانیک-نظارت.txt', '1402-esfand-mech-supervision', dict(
        discipline='تاسیسات مکانیکی', disciplineCode='MECH', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='تاسیسات مکانیکی (نظارت)')),
    ('نقشه-برداری.txt', '1402-esfand-surveying', dict(
        discipline='نقشه\u200cبرداری', disciplineCode='SURV', qualification=None, qualificationCode=None,
        officialTitle='نقشه\u200cبرداری')),
]

# ── اصلاح مستند منبع: بازسازی ترتیب گزینه‌های q40 مکانیک-طراحی (شاهد دوگانه: سؤال هم‌ارز
#    خرداد ۱۴۰۴ + کلید چاپی ۳ = ۴۲۰). «۳) ۲۱۰» در منبع در واقع «۴) ۲۱۰» بدخوانده شده.
OPT_OVERRIDE = {
    ('مکانیک-طراحی.txt', 40): ['۴۹۰', '۳۰۰', '۴۲۰', '۲۱۰'],
}

# ── نویز کپشن شکل چسبیده به متن (مکانیک-طراحی q26) ──────────────────────────────
NOISE_TAIL = {
    ('مکانیک-طراحی.txt', 26): {'stem': [' سطح بام لوله هواکش'], 'opts': [' آب سردکن']},
}

# کلید چندپاسخ رسمی → cancelled (معماری-نظارت q57 «۳ و ۴»)
CANCEL_MULTI = True


def group_limit(intro_lines):
    m = GROUP_RE.search('\n'.join(intro_lines))
    if m:
        return int(fa2en(m.group(2)))
    return None


def parse_txt(fname):
    path = UP / fname
    lines = path.read_text(encoding='utf-8').replace('\r\n', '\n').split('\n')
    questions = []
    answers = {}
    multi_keys = []      # کلیدهای «X و Y» → cancelled
    header = {'date': None, 'dur': None, 'n': None, 'series': None}
    in_key = False
    pending_intro = []
    pending_shapes = []
    cur = None
    seen_first_q = False

    def flush():
        nonlocal cur
        if cur is not None:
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
            m = KEY_LINE_RE.match(s)
            if m:
                n = int(fa2en(m.group(1)))
                v = m.group(2).strip()
                if re.fullmatch(r'[۱-۴1-4]', v):
                    answers[n] = int(fa2en(v))
                elif KEY_MULTI_RE.match(v):
                    multi_keys.append(n)   # «۳ و ۴» — هر دو پذیرفته رسمی → حذف
                else:
                    print(f'!! {fname}: مقدار کلید ناشناخته q{n}: «{v}»')
                    sys.exit(1)
            continue
        if 'کلید سوالات' in s:
            flush()
            in_key = True
            continue

        # ── هدر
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
                # ایندکس تکراری (بدخوانی منبع) → اولین جای خالی بعدی
                nxt = next((j for j, o in enumerate(cur['opts']) if o is None), oi)
                cur['opts'][nxt] = m.group(2).strip()
            continue

        # ── متن داخل بلوک سؤال جاری
        if cur is not None:
            opts_done = all(o is not None for o in cur['opts'])

            if opts_done:
                # پس از ۴ گزینه: مقدمهٔ مسئلهٔ بعدی یا شکلِ معلق
                if pending_intro or MESLE_RE.match(s):
                    pending_intro.append(s)
                    continue
                if SHAPE_RE.match(s):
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
                if NOISE_RE.match(s) or s == 'مقطع تیر':
                    continue
                if (not s.startswith(('-', '•', '|', '[')) and cur['opts'][3]
                        and cur['opts'][3][-1] not in '؟.؛!:]:”"'):
                    # ادامهٔ گزینهٔ ۴ شکسته در منبع — بدون محدودیت طول (تغییر ۴)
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
            if any(o is not None for o in cur['opts']) and s.startswith(('-', '–')):
                # ادامهٔ گزینهٔ آخرِ پُرشده پیش از تکمیل ۴ گزینه (تغییر ۳ — نظارت q21)
                last = max(idx for idx, o in enumerate(cur['opts']) if o is not None)
                cur['opts'][last] += ' ' + s
                continue
            cur['stem_parts'].append(s)
            continue
        else:
            # پیش از اولین سؤال: فقط مقدمهٔ مسئله/شکل نگه داشته می‌شود
            if seen_first_q:
                continue
            if pending_intro or MESLE_RE.match(s) or SHAPE_RE.match(s):
                pending_intro.append(s)
            continue

    flush()
    return questions, answers, multi_keys, header, pending_intro


def build_questions(qs):
    out = []
    figs = 0
    for q in qs:
        stem = '\n'.join([p for p in q['stem_parts'] if p]).strip()
        opts = [(o or '').strip() for o in q['opts']]
        opts = [re.sub(r'\s+مقطع تیر$', '', o) for o in opts]
        if stem.count('[') > stem.count(']'):
            for idx in (3, 2, 1, 0):
                if opts[idx].endswith(']'):
                    opts[idx] = opts[idx].rstrip(']').rstrip()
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
    # اجرای مجدد → فقط موج ۲ برداشته می‌شود (موج ۱ دست‌نخورده)
    wave2_ids = {eid for _, eid, _ in META}
    exams = [e for e in exams if e['id'] not in wave2_ids]

    summary = []
    new_entries = []
    for fname, eid, meta in META:
        qs_raw, answers, multi_keys, header, left_intro = parse_txt(fname)
        qs, figs = build_questions(qs_raw)

        # ── اصلاحات مستند منبع
        for (nf, qn), new_opts in OPT_OVERRIDE.items():
            if nf == fname:
                q = next((x for x in qs if x['n'] == qn), None)
                if q is None:
                    print(f'!! {fname}: override q{qn} یافت نشد'); sys.exit(1)
                q['opts'] = list(new_opts)
        for (nf, qn), rules in NOISE_TAIL.items():
            if nf == fname:
                q = next((x for x in qs if x['n'] == qn), None)
                if q is None:
                    print(f'!! {fname}: noise-tail q{qn} یافت نشد'); sys.exit(1)
                for tail in rules.get('stem', []):
                    if q['stem'].endswith(tail):
                        q['stem'] = q['stem'][:-len(tail)].rstrip()
                for tail in rules.get('opts', []):
                    q['opts'] = [re.sub(re.escape(tail) + r'\s*$', '', o) for o in q['opts']]

        cancelled = sorted(multi_keys) if CANCEL_MULTI else []
        n_expect = header['n'] or len(answers) + len(cancelled)
        errs = []
        if [q['n'] for q in qs] != list(range(1, len(qs) + 1)):
            errs.append(f'شماره‌گذاری: {[q["n"] for q in qs][:10]}...')
        if len(qs) != n_expect:
            errs.append(f'تعداد سؤال {len(qs)} ≠ {n_expect}')
        if len(answers) + len(cancelled) != n_expect:
            errs.append(f'پوشش کلید {len(answers)}+حذف{len(cancelled)} ≠ {n_expect}')
        for q in qs:
            if not q['stem']:
                errs.append(f'q{q["n"]} stem خالی')
            if sum(1 for o in q['opts'] if o) != 4:
                errs.append(f'q{q["n"]} گزینه‌ها: {[bool(o) for o in q["opts"]]}')
        bad_key = [k for k, v in answers.items() if not (1 <= v <= 4)]
        if bad_key:
            errs.append(f'کلید خارج از ۱..۴: {bad_key[:5]}')
        covered = set(answers) | set(cancelled)
        miss = [n for n in range(1, len(qs) + 1) if n not in covered]
        if miss:
            errs.append(f'بدون کلید/حذف: {miss[:5]}')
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
            'cancelled': cancelled,
            'paperPages': [],
            'sourceFile': fname,
        }
        new_entries.append(entry)
        extra = f'، حذف رسمی {cancelled}' if cancelled else ''
        summary.append(f'{eid}: {len(qs)} سؤال، {figs} شکل، سری {header["series"]}، '
                       f'تاریخ {header["date"]}، {header["dur"]}دقیقه{extra}')

    exams.extend(new_entries)
    arch['exams'] = exams
    arch['generatedAt'] = now
    arch_path.write_text(json.dumps(arch, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    print(f'آرشیو: {len(exams)} آزمون (+{len(new_entries)} اسفند ۱۴۰۲ موج ۲)')
    for s in summary:
        print(' •', s)


if __name__ == '__main__':
    main()
