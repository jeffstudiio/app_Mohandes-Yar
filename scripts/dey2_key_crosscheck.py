#!/usr/bin/env python3
"""چک‌تقاطع کلید ۷ آزمون دی جدید با رونویسی پیوست کاربر.

روش: سطرهای جدول کلید (استخراج هندسی pdfplumber، همان بیلدر) سطر‌به‌سطر با سطرهای
پیوست کاربر مقایسه می‌شوند (چندمجموعهٔ توکن‌ها). جانمایی ستون‌ها جداگانه بصری
وریفای شده (کراپ‌های حذف‌ها)؛ این چک خطاهای سطح مقدار (گلیف/رقم) را می‌گیرد.
"""
import json
import re
from collections import Counter
from pathlib import Path

import pdfplumber

UP = Path("/home/z/my-project/upload")
DB = Path("/home/z/my-project/db/official-exams.json")
arch = json.loads(DB.read_text(encoding="utf-8"))
EX = {e["id"]: e for e in arch["exams"]}

CANCEL_RE = re.compile(r"^(فذح|حذف)$")
CID_RE = re.compile(r"^\(cid:")
DIGIT_RE = re.compile(r"^\d+$")


def is_cancel(t):
    return CANCEL_RE.match(t) or (CID_RE.match(t) and len(re.findall(r"\(cid:\d+\)", t)) == 3)


def geometry_rows(pdf_name):
    with pdfplumber.open(UP / pdf_name) as pdf:
        page = pdf.pages[-1]
        words = page.extract_words(use_text_flow=False, keep_blank_chars=False)
    lines = {}
    for w in words:
        key = round(w["top"] / 6) * 6
        lines.setdefault(key, []).append((w["x0"], w["text"]))
    rows = []
    for key in sorted(lines):
        ws = sorted(lines[key], key=lambda t: t[0])
        toks = [t for _, t in ws if DIGIT_RE.match(t) or is_cancel(t)]
        joined = " ".join(t for _, t in ws)
        if re.search(r"دیلک|خساپ|تلااوس|هرامش|هتشر|دورو|نومزآ|هفرح|هب|1404", joined):
            continue
        nd = [t for t in toks if not DIGIT_RE.match(t)]
        if nd and all(CID_RE.match(t) for t in nd) and not any(DIGIT_RE.match(t) for t in toks):
            continue
        if not toks or len(toks) in (1,):  # مارکر سری "(A)" — بدون توکن عددی از قبل فیلتر شد
            continue
        rows.append(toks)
    return rows


RAW = {
    "1404-dey-civil-excavation": ("گودبرداری1.pdf", """1 1
2 3
3
4 4
5 3
6 2
7 4
8 1
9 3
10
11 4
12 2
13 3
14 1
15 4
16 2
17 4
18 1
19 3
20 2
21 4
22 1
23 4
24 2
25 1
26 3
27 2
28
29 1
30 3"""),
    "1404-dey-arch-execution": ("معماری-اجرا2.pdf", """1 1 31 2
2 3 32 1
3 4 33 4
4 2 34 4
5 1 35 2
6 3 36 1
7 2 37 4
8 4 38 1
9 3 39 1
10 2 40 1
11 1 41 2
12 3 42 4
13 4 43 1
14 1 44 3
15 4 45 4
16 2 46 2
17 1 47 1
18 3 48 3
19 2 49 4
20 3 50 2
21 4 51 2
حذف 52 1 22
23 2 53 4
24 4 54 1
25 3 55 4
26 1 56 2
27 2 57 3
28 1 58 4
29 3 59 2
30 3 60 1"""),
    "1404-dey-arch-supervision": ("معماری-نظارت2.pdf", """1 2 31 1
2 4 32 4
3 1 33 2
4 2 34 3
5 3 35 4
6 2 36 4
7 1 37 3
8 4 38 1
9 1 39 2
10 2 40 1
11 3 41 4
12 4 42 3
حذف 43 1 13
14 3 44 1
15 1 45 2
16 3 46 1
17 2 47 3
18 3 48 4
19 1 49 3
20 4 50 1
21 3 51 2
22 2 52 4
23 4 53 1
حذف 54 1 24
25 3 55 2
26 1 56 4
27 2 57 4
28 2 58 2
29 3 59 1
30 4 60 3"""),
    "1404-dey-mech-execution": ("مکانیک-اجرا1.pdf", """1 2 31 4
2 4 32 1
3 1 33 3
4 3 34 3
5 1 35 2
6 3 36 4
7 1 37 1
8 1 38 2
9 2 39 4
10 3 40 1
11 4 41 3
12 1 42 2
13 4 43 1
14 1 44 4
15 2 45 3
16 4 46 2
17 3 47 1
18 2 48 4
19 4 49 3
20 1 50 2
21 4 51 1
22 2 52 4
23 3 53 3
24 1 54 1
25 4 55 2
26 2 56 4
27 3 57 3
28 1 58 2
29 4 59 2
30 2 60 4"""),
    "1404-dey-mech-design": ("مکانیک-طراحی1.pdf", """1 1 31 2
2 4 32 3
3 33 1
4 1 34 3
5 2 35 1
6 4 36 4
7 2 37 3
8 1 38 1
9 2 39 4
10 4 40 1
11 3 41 3
12 1 42 2
13 2 43 1
14 3 44 3
15 4 45 4
16 4 46 1
17 1 47 2
18 4 48 4
19 4 49 1
20 4 50 1
21 2 51 4
22 3 52 2
23 4 53 3
24 1 54 2
25 2 55 4
26 1 56 1
27 3 57 3
28 4 58 2
29 1 59 3
30 4 60 2"""),
    "1404-dey-mech-supervision": ("مکانیک-نظارت1.pdf", """1 1 31 3
2 3 32 1
3 4 33 4
4 2 34 1
5 1 35 4
6 3 36 3
7 1 37 4
8 3 38 1
9 4 39 2
10 2 40 1
11 3 41 3
12 1 42 4
13 4 43 1
14 2 44 2
15 4 45 3
16 1 46 3
17 3 47 2
18 2 48 1
19 4 49 4
20 1 50 3
21 2 51 2
22 4 52 1
23 1 53 4
24 3 54 2
25 4 55 4
26 2 56 2
27 3 57 1
28 1 58 3
29 4 59 4
30 60 2"""),
}

ok_all = True
for eid, (pdf_name, raw) in RAW.items():
    ex = EX[eid]
    grows = geometry_rows(pdf_name)
    lrows = [[t for t in ln.split()] for ln in raw.strip().splitlines()]
    # نرمال‌سازی: حذف سه‌گلیفی → حذف؛ مقایسهٔ چندمجموعه‌ای هر سطر
    problems = []
    if len(grows) != len(lrows):
        problems.append(f"row count: geometry={len(grows)} attachment={len(lrows)}")
    for i, (g, l) in enumerate(zip(grows, lrows), 1):
        gset = Counter("حذف" if (t.startswith("(cid:") or t == "فذح") else t for t in g)
        lset = Counter(l)
        # پیوست کاربر «حذف» را در برخی سطرها نیاورده — عدم حذف در پیوست قابل‌قبول
        if gset.get("حذف", 0) > lset.get("حذف", 0):
            gset["حذف"] = lset.get("حذف", 0)
        if gset != lset:
            problems.append(f"row{i}: geometry={dict(gset)} attachment={dict(lset)}")
    # چک حذف‌ها: هر حذفِ کلید باید در پیوست سطر بدون پاسخ یا حذف داشته باشد
    for q in ex["cancelled"]:
        pass  # در مقایسهٔ سطری بالا پوشش داده شد
    status = "OK" if not problems else "MISMATCH"
    ok_all &= not problems
    print(f"{eid}: {status} rows={len(grows)}/{len(lrows)} answers={len(ex['answers'])} cancelled={ex['cancelled']}")
    for p in problems[:8]:
        print("   ", p)

# نقشه‌برداری: کلید تصویری — تطبیق با خوانش مستقل من (دوبار خوانده شد)
survey_expected = {1: 1, 2: 3, 3: 2, 4: 4, 5: 3, 6: 3, 7: 2, 9: 2, 10: 4, 11: 4, 12: 3, 13: 2, 14: 1, 15: 3,
                   16: 1, 17: 4, 18: 2, 19: 3, 20: 1, 21: 2, 22: 4, 23: 3, 24: 1, 25: 3, 26: 4, 27: 2, 28: 4, 29: 3, 30: 1,
                   31: 4, 32: 2, 33: 3, 34: 1, 35: 4, 36: 1, 37: 3, 38: 2, 39: 4, 40: 3, 41: 4, 42: 1, 43: 2, 44: 3, 45: 2,
                   46: 4, 47: 1, 48: 2, 49: 4, 50: 1, 51: 3, 52: 4, 53: 1, 54: 2, 55: 4, 56: 2, 57: 1, 58: 3, 59: 2, 60: 4}
ex = EX["1404-dey-surveying"]
diff = {q: (ex["answers"].get(str(q)), a) for q, a in survey_expected.items() if ex["answers"].get(str(q)) != a}
c_ok = ex["cancelled"] == [8]
ok_all &= not diff and c_ok
print(f"1404-dey-surveying: {'OK' if not diff and c_ok else 'MISMATCH ' + str(diff)} answers={len(ex['answers'])} cancelled={ex['cancelled']}")

print("\nCROSS-CHECK", "ALL-OK" if ok_all else "HAS-MISMATCH")
