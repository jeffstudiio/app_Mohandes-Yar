#!/usr/bin/env python3
"""پارس کلید رسمی ۶ آزمون جدید آبان ۱۴۰۳ (معماری×۲، مکانیک×۳، نقشه‌برداری) از لایهٔ متنی PDF.

منبع: scripts/aban1403_v2_keytext.json (متن استخراج‌شدهٔ صفحهٔ آخر هر دفترچه — صفحهٔ کلید).
هر سطر کلید ۴ توکن است. استخراج‌گر PDF ترتیب ستون‌ها را بسته به سطر جابه‌جا چاپ می‌کند
(سطر عادی: [پاسخ_چپ، شماره_چپ، پاسخ_راست، شماره_راست] و سطر حذف‌دار: [شماره_راست، پاسخ_راست، شماره_چپ، پاسخ_چپ]).
پارسر هر دو تفسیر آینه‌ای را امتحان می‌کند؛ فقط دقیقاً یکی ساختار را پاس می‌کند
(شمارهٔ راست ∈ 1..30، شمارهٔ چپ ∈ 31..60، پاسخ ∈ {1..4, حذف}) → تفسیر یکتا.
کراس‌چک مستقل: مقادیر EXPECTED از متن پیوست کاربر (منبع دوم) — باید ۱۰۰٪ هم‌خوان باشد.
خروجی: merge با aban1403_keys_report.json (۱۰ آزمون قبلی) → گزارش ۱۶ آزمونی.
"""
import json
import pathlib

ROOT = pathlib.Path('/home/z/my-project')
keytext = json.loads((ROOT / 'scripts' / 'aban1403_v2_keytext.json').read_text(encoding='utf-8'))

# کراس‌چک مستقل — پارس دستی متن پیوست کاربر (منبع دوم کاملاً مستقل از لایهٔ متنی PDF)
EXPECTED = {
    '1403-aban-arch-execution': dict(cancelled=[27], answers={
        1: 1, 2: 3, 3: 3, 4: 1, 5: 3, 6: 2, 7: 4, 8: 1, 9: 3, 10: 2, 11: 4, 12: 4, 13: 1, 14: 1, 15: 2,
        16: 4, 17: 2, 18: 3, 19: 3, 20: 1, 21: 4, 22: 1, 23: 3, 24: 1, 25: 2, 26: 2, 28: 2, 29: 4, 30: 3,
        31: 3, 32: 1, 33: 4, 34: 3, 35: 2, 36: 3, 37: 1, 38: 2, 39: 4, 40: 1, 41: 4, 42: 2, 43: 3, 44: 1,
        45: 2, 46: 4, 47: 2, 48: 1, 49: 4, 50: 4, 51: 3, 52: 2, 53: 4, 54: 3, 55: 2, 56: 3, 57: 4, 58: 2, 59: 4, 60: 1}),
    '1403-aban-arch-supervision': dict(cancelled=[], answers={
        1: 1, 2: 4, 3: 2, 4: 4, 5: 2, 6: 1, 7: 3, 8: 3, 9: 1, 10: 4, 11: 2, 12: 4, 13: 1, 14: 3, 15: 2,
        16: 4, 17: 1, 18: 3, 19: 2, 20: 2, 21: 1, 22: 4, 23: 3, 24: 1, 25: 4, 26: 2, 27: 1, 28: 2, 29: 4, 30: 3,
        31: 4, 32: 3, 33: 1, 34: 2, 35: 3, 36: 1, 37: 4, 38: 2, 39: 1, 40: 3, 41: 2, 42: 4, 43: 1, 44: 2,
        45: 4, 46: 3, 47: 1, 48: 2, 49: 4, 50: 2, 51: 3, 52: 1, 53: 4, 54: 3, 55: 1, 56: 3, 57: 4, 58: 4, 59: 2, 60: 3}),
    '1403-aban-mech-execution': dict(cancelled=[33], answers={
        1: 2, 2: 3, 3: 4, 4: 1, 5: 2, 6: 3, 7: 2, 8: 4, 9: 3, 10: 3, 11: 1, 12: 1, 13: 2, 14: 3, 15: 1,
        16: 4, 17: 3, 18: 1, 19: 3, 20: 2, 21: 1, 22: 3, 23: 1, 24: 2, 25: 3, 26: 2, 27: 4, 28: 3, 29: 4, 30: 1,
        31: 2, 32: 1, 34: 2, 35: 3, 36: 2, 37: 1, 38: 4, 39: 1, 40: 3, 41: 2, 42: 4, 43: 1, 44: 4, 45: 4,
        46: 4, 47: 3, 48: 2, 49: 1, 50: 4, 51: 3, 52: 4, 53: 1, 54: 2, 55: 1, 56: 2, 57: 4, 58: 1, 59: 3, 60: 2}),
    '1403-aban-mech-design': dict(cancelled=[36], answers={
        1: 1, 2: 4, 3: 3, 4: 2, 5: 4, 6: 2, 7: 3, 8: 2, 9: 1, 10: 4, 11: 2, 12: 3, 13: 1, 14: 2, 15: 3,
        16: 2, 17: 3, 18: 1, 19: 2, 20: 2, 21: 3, 22: 1, 23: 4, 24: 1, 25: 3, 26: 2, 27: 4, 28: 3, 29: 1, 30: 2,
        31: 4, 32: 2, 33: 3, 34: 1, 35: 4, 37: 3, 38: 4, 39: 1, 40: 3, 41: 2, 42: 1, 43: 4, 44: 1, 45: 4,
        46: 4, 47: 1, 48: 3, 49: 3, 50: 2, 51: 4, 52: 1, 53: 1, 54: 3, 55: 3, 56: 4, 57: 2, 58: 4, 59: 4, 60: 3}),
    '1403-aban-mech-supervision': dict(cancelled=[48, 55, 59], answers={
        1: 4, 2: 1, 3: 3, 4: 1, 5: 2, 6: 4, 7: 3, 8: 2, 9: 3, 10: 1, 11: 2, 12: 4, 13: 2, 14: 4, 15: 3,
        16: 4, 17: 2, 18: 1, 19: 3, 20: 2, 21: 1, 22: 3, 23: 2, 24: 2, 25: 4, 26: 2, 27: 3, 28: 2, 29: 4, 30: 1,
        31: 4, 32: 4, 33: 1, 34: 3, 35: 2, 36: 3, 37: 4, 38: 1, 39: 1, 40: 4, 41: 2, 42: 3, 43: 1, 44: 4,
        45: 2, 46: 4, 47: 1, 49: 2, 50: 4, 51: 1, 52: 3, 53: 1, 54: 3, 56: 1, 57: 2, 58: 3, 60: 4}),
    '1403-aban-surveying': dict(cancelled=[], answers={
        1: 3, 2: 2, 3: 4, 4: 4, 5: 3, 6: 2, 7: 3, 8: 4, 9: 1, 10: 2, 11: 2, 12: 4, 13: 3, 14: 3, 15: 1,
        16: 4, 17: 1, 18: 3, 19: 2, 20: 1, 21: 2, 22: 4, 23: 3, 24: 2, 25: 1, 26: 4, 27: 4, 28: 1, 29: 2, 30: 3,
        31: 4, 32: 2, 33: 3, 34: 1, 35: 2, 36: 3, 37: 1, 38: 3, 39: 4, 40: 1, 41: 2, 42: 4, 43: 3, 44: 4,
        45: 1, 46: 2, 47: 1, 48: 3, 49: 4, 50: 3, 51: 1, 52: 4, 53: 2, 54: 4, 55: 1, 56: 1, 57: 2, 58: 2, 59: 3, 60: 1}),
}

ANSWERS = {'1', '2', '3', '4', 'حذف'}


def parse_row(toks):
    """دو تفسیر آینه‌ای؛ فقط یکی باید ساختار را پاس کند → تفسیر یکتا."""
    cands = []
    for c in (toks, list(reversed(toks))):
        try:
            n_r, a_r, n_l, a_l = int(c[0]), c[1], int(c[2]), c[3]
        except ValueError:
            continue
        if 1 <= n_r <= 30 and 31 <= n_l <= 60 and a_r in ANSWERS and a_l in ANSWERS:
            cands.append((n_r, a_r, n_l, a_l))
    if len(cands) == 1:
        return cands[0]
    return None  # صفر (بدون تفسیر معتبر) یا بیشتر از یک (ابهام) → خطا


out = {}
errors = []
for eid, v in keytext.items():
    answers, cancelled, parsed_rows = {}, [], []
    lines = [ln.strip() for ln in v['keyText'].splitlines()]
    for ln in lines:
        toks = ln.split()
        if len(toks) == 4 and all(t in ANSWERS or t.isdigit() for t in toks):
            row = parse_row(toks)
            if row is None:
                errors.append(f'{eid}: ambiguous/invalid row: {ln!r}')
                continue
            n_r, a_r, n_l, a_l = row
            for qn, ans in ((n_r, a_r), (n_l, a_l)):
                if ans == 'حذف':
                    cancelled.append(qn)
                else:
                    answers[qn] = int(ans)
            parsed_rows.append([n_r, a_r, n_l, a_l])
    # اعتبارسنجی ساختاری: پوشش کامل ۱..۶۰ بدون تکرار
    seen = sorted(list(answers) + cancelled)
    if seen != list(range(1, 61)):
        missing = sorted(set(range(1, 61)) - set(seen))
        dup = sorted({q for q in seen if seen.count(q) > 1})
        errors.append(f'{eid}: coverage missing={missing} dup={dup}')
    # کراس‌چک با منبع مستقل (متن پیوست کاربر)
    exp = EXPECTED[eid]
    exp_answers = {int(k): val for k, val in exp['answers'].items()}
    if sorted(answers.items()) != sorted(exp_answers.items()):
        diff = {q: (answers.get(q), exp_answers.get(q)) for q in set(answers) | set(exp_answers)
                if answers.get(q) != exp_answers.get(q)}
        errors.append(f'{eid}: answers mismatch vs user-attachment: {diff}')
    if sorted(cancelled) != sorted(exp['cancelled']):
        errors.append(f'{eid}: cancelled mismatch parsed={sorted(cancelled)} expected={sorted(exp["cancelled"])}')
    cancelled.sort()
    out[eid] = {
        'questionCount': 60,
        'answers': {str(q): a for q, a in sorted(answers.items())},
        'cancelled': cancelled,
        'nAnswered': len(answers),
        'rows': parsed_rows,
    }

report_path = ROOT / 'scripts' / 'aban1403_keys_report.json'
old = json.loads(report_path.read_text(encoding='utf-8'))
merged = {**old, **out}
report_path.write_text(json.dumps(merged, ensure_ascii=False, indent=1), encoding='utf-8')

print('=== VALIDATION (لایهٔ متنی PDF ↔ پیوست کاربر) ===')
if errors:
    for e in errors:
        print('ERROR:', e)
else:
    print('ALL CHECKS PASS — 6 exams parsed, 100% match with user attachment')
for eid, v in out.items():
    dist = {a: sum(1 for x in v['answers'].values() if x == a) for a in (1, 2, 3, 4)}
    print(f"{eid}: N={v['questionCount']} answered={v['nAnswered']} cancelled={v['cancelled']} dist={dist}")
print(f'report merged -> {report_path} ({len(merged)} exams)')
