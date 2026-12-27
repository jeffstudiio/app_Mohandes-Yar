#!/usr/bin/env python3
"""پارس کلیدهای رسمی آبان ۱۴۰۳ از متن OCR پیوست کاربر.

منبع: جدول‌های دوستونی «کلید سوالات» (جلد: راست = سؤال ۱..۳۰، چپ = ۳۱..۶۰).
سطرهای عادی: «شماره_r پاسخ_r شماره_l پاسخ_l» (ترتیب RTL).
سطرهای دارای «حذف»: استخراج‌گر ترتیب را وارسته چاپ می‌کند؛ وارونهٔ سطر همان
الگوی RTL را می‌دهد — هر دو تفسیر (LTR ستونی و وارونهٔ RTL) نتیجهٔ یکسان می‌دهند
(اعتبارسنجی: شماره_r ∈ 1..30، شماره_l ∈ 31..60، پاسخ ∈ {1,2,3,4,حذف}).
خروجی: scripts/aban1403_keys_report.json + چاپ خلاصهٔ اعتبارسنجی.
"""
import json
import pathlib

RAW = {
    '1403-aban-elec-execution': (
        '1 4 31 1|2 4 32 1|3 1 33 4|4 1 34 3|5 2 35 3|6 3 36 3|7 1 37 2|8 4 38 2|'
        '9 4 39 2|10 4 40 2|11 4 41 1|12 3 42 4|13 2 43 4|14 1 44 2|15 1 45 4|'
        '16 2 46 1|17 1 47 2|18 3 48 2|19 4 49 3|20 4 50 3|21 2 51 1|22 4 52 3|'
        '23 4 53 4|24 1 54 2|25 3 55 2|26 2 56 2|27 3 57 2|28 3 58 1|29 1 59 1|30 4 60 1'
    ),
    '1403-aban-elec-design': (
        '1 3 31 4|2 2 32 1|3 3 33 3|4 3 34 4|5 2 35 1|6 1 36 1|7 3 37 3|8 1 38 4|'
        '9 3 39 3|10 1 40 1|11 4 41 4|12 2 42 2|13 1 43 4|14 2 44 2|15 4 45 4|'
        '16 1 46 1|17 4 47 3|18 2 48 4|19 2 49 3|2 50 حذف 20|1 51 حذف 21|'
        '22 3 52 3|23 2 53 4|24 3 54 1|25 4 55 3|26 1 56 2|27 4 57 1|28 1 58 2|'
        '29 4 59 1|30 4 60 2'
    ),
    '1403-aban-elec-supervision': (
        '1 3 31 4|2 4 32 2|3 1 33 2|4 3 34 4|5 2 35 1|6 1 36 1|7 3 37 2|8 3 38 2|'
        '9 2 39 1|10 2 40 2|11 4 41 3|12 3 42 1|13 1 43 1|14 4 44 4|15 3 45 4|'
        '16 2 46 3|17 2 47 4|18 3 48 1|19 4 49 2|20 3 50 1|21 4 51 3|22 1 52 1|'
        '23 2 53 1|24 2 54 1|25 4 55 4|26 1 56 3|27 1 57 4|28 3 58 1|حذف 59 4 29|30 3 60 1'
    ),
    '1403-aban-traffic': (
        '1 2 31 1|2 4 32 2|3 4 33 1|4 2 34 3|5 3 35 3|6 1 36 2|حذف 37 4 7|4 38 حذف 8|'
        '9 4 39 2|10 3 40 3|11 1 41 1|12 2 42 3|13 3 43 1|14 1 44 4|15 4 45 2|'
        '16 2 46 4|17 3 47 1|18 2 48 2|19 3 49 3|20 4 50 4|21 1 51 1|22 3 52 2|'
        '23 1 53 3|24 2 54 4|1 55 حذف 25|26 3 56 2|27 2 57 4|28 1 58 1|29 3 59 2|30 4 60 3'
    ),
    '1403-aban-urban': (
        '1 2 31 2|2 4 32 3|3 2 33 1|4 1 34 3|5 3 35 4|6 4 36 1|7 2 37 4|8 1 38 2|'
        'حذف 39 3 9|10 4 40 4|11 1 41 3|12 1 42 3|13 3 43 2|14 2 44 4|15 4 45 1|'
        '16 2 46 4|17 3 47 1|18 1 48 2|19 4 49 4|20 4 50 3|21 1 51 1|22 3 52 1|'
        '23 1 53 1|24 2 54 3|25 4 55 2|26 1 56 4|حذف 57 2 27|28 2 58 3|29 4 59 3|30 3 60 2'
    ),
    '1403-aban-civil-execution': (
        '1 1 31 1|2 4 32 3|3 2 33 4|4 1 34 2|5 3 35 1|6 2 36 3|7 2 37 2|8 3 38 1|'
        '9 3 39 4|10 4 40 3|11 1 41 3|12 3 42 2|13 4 43 1|14 1 44 4|حذف 45 4 15|'
        '16 1 46 2|17 2 47 3|18 4 48 2|19 3 49 3|20 1 50 4|21 2 51 1|22 4 52 3|'
        '23 3 53 2|24 2 54 4|25 1 55 4|26 4 56 1|27 1 57 2|28 3 58 2|29 2 59 3|30 4 60 1'
    ),
    '1403-aban-civil-rehab': (
        '1 2|2 4|3 2|4 3|5 1|6 3|7 4|8 4|9 3|10 2|11 1|12 3|13 2|14 1|15 4|'
        '16 3|17 1|18 3|19 4|20 1|21 3|22 2|23 4|24 2|25 1|26 2|27 1|28 3|29 4|30 1'
    ),
    '1403-aban-civil-excavation': (
        '1 3|2 4|3 2|4 3|5 2|6 4|7 1|8 1|9 3|10 2|11 4|12 1|13 3|14 2|15 4|'
        '16 1|17 3|18 3|19 2|20 4|21 2|22 1|23 3|24 2|25 3|26 1|27 2|28 4|29 1|30 4'
    ),
    '1403-aban-civil-design': (
        '1 3 31 2|2 4 32 1|3 2 33 3|4 1 34 4|5 4 35 3|6 3 36 4|7 2 37 1|8 1 38 3|'
        '9 2 39 4|10 4 40 3|11 3 41 2|حذف 42 2 12|13 4 43 2|14 3 44 1|15 2 45 3|'
        '16 3 46 2|17 1 47 4|18 2 48 2|19 4 49 4|20 3 50 1|21 2 51 3|22 3 52 1|'
        '23 1 53 4|24 1 54 3|25 2 55 1|26 4 56 2|27 1 57 4|28 3 58 1|29 2 59 4|30 4 60 1'
    ),
    '1403-aban-civil-supervision': (
        '1 3 31 3|2 4 32 4|3 3 33 2|4 1 34 1|5 2 35 3|6 3 36 4|7 1 37 3|8 2 38 2|'
        '9 4 39 1|10 1 40 4|11 3 41 2|12 3 42 4|3 43 حذف 13|14 2 44 2|15 1 45 1|'
        '16 2 46 2|17 3 47 4|18 1 48 1|19 4 49 3|20 2 50 2|حذف 51 4 21|'
        '22 2 52 4|23 3 53 2|24 1 54 1|25 4 55 3|26 1 56 4|27 4 57 4|28 2 58 1|'
        '29 3 59 3|2 60 حذف 30'
    ),
}

# تعداد سؤال هر آزمون (از کلید: ۳۰ یا ۶۰ سطر)
COUNT = {k: (30 if k in ('1403-aban-civil-rehab', '1403-aban-civil-excavation') else 60) for k in RAW}

out = {}
errors = []
for eid, blob in RAW.items():
    n = COUNT[eid]
    answers, cancelled = {}, []
    rows = blob.split('|')
    parsed_rows = []
    for ri, row in enumerate(rows, 1):
        toks = row.split()
        if 'حذف' in toks:
            toks = list(reversed(toks))  # وارستهٔ سطر حذف‌دار → الگوی RTL
        if len(toks) == 2:  # آزمون ۳۰ سؤالی — تک‌ستونی
            qn, ans = int(toks[0]), toks[1]
            if not (1 <= qn <= n):
                errors.append(f'{eid} row{ri}: bad q {qn}')
                continue
            if ans == 'حذف':
                cancelled.append(qn)
            else:
                answers[str(qn)] = int(ans)
            parsed_rows.append({'row': ri, 'n_r': qn, 'a_r': ans})
            continue
        if len(toks) != 4:
            errors.append(f'{eid} row{ri}: {len(toks)} tokens')
            continue
        n_r, a_r, n_l, a_l = int(toks[0]), toks[1], int(toks[2]), toks[3]
        # اعتبارسنجی ساختاری
        if not (1 <= n_r <= 30):
            errors.append(f'{eid} row{ri}: n_r={n_r} out of 1..30')
        if not (31 <= n_l <= 60):
            errors.append(f'{eid} row{ri}: n_l={n_l} out of 31..60')
        for qn, ans in ((n_r, a_r), (n_l, a_l)):
            if ans == 'حذف':
                cancelled.append(qn)
            elif ans in ('1', '2', '3', '4'):
                answers[str(qn)] = int(ans)
            else:
                errors.append(f'{eid} row{ri}: bad answer {ans}')
        parsed_rows.append({'row': ri, 'n_r': n_r, 'a_r': a_r, 'n_l': n_l, 'a_l': a_l})
    # پوشش کامل ۱..N بدون تکرار
    seen_q = sorted([int(k) for k in answers] + cancelled)
    expect = list(range(1, n + 1))
    if seen_q != expect:
        missing = sorted(set(expect) - set(seen_q))
        dup = sorted({q for q in seen_q if seen_q.count(q) > 1})
        errors.append(f'{eid}: coverage mismatch missing={missing} dup={dup}')
    if len(answers) + len(cancelled) != n:
        errors.append(f'{eid}: count answers={len(answers)} cancelled={len(cancelled)} != {n}')
    cancelled.sort()
    out[eid] = {
        'questionCount': n,
        'answers': answers,
        'cancelled': cancelled,
        'nAnswered': len(answers),
        'rows': parsed_rows,
    }

report = pathlib.Path('/home/z/my-project/scripts/aban1403_keys_report.json')
report.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')

print('=== VALIDATION ===')
if errors:
    for e in errors:
        print('ERROR:', e)
else:
    print('ALL STRUCTURAL CHECKS PASS')
for eid, v in out.items():
    dist = {a: sum(1 for x in v['answers'].values() if x == a) for a in (1, 2, 3, 4)}
    print(f"{eid}: N={v['questionCount']} answered={v['nAnswered']} cancelled={v['cancelled']} dist={dist}")
print('report ->', report)
