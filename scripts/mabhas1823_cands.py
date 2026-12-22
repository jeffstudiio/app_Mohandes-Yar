# -*- coding: utf-8 -*-
"""V3.6.0 — تولید کاندید سربرگ فصل/بخش از بدنهٔ هر کتاب — برای ساخت فهرست رسمی دقیق."""
import re, sys
FA_D = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
DASHES = "‐‑‒–—―−"

def norm(s):
    s = s.translate(FA_D)
    for d in DASHES:
        s = s.replace(d, "-")
    s = s.replace("\u200c", " ").replace("\u200f", "").replace("\u200e", "")
    return re.sub(r"\s+", " ", s).strip()

CODE_RE = re.compile(r"^(\d+(?:\s*-\s*\d+){1,6})-?(?=\s|$|[.:،؛,)\]])")

def main(path, maxparts=6):
    lines = open(path, encoding="utf-8").read().split("\n")
    for i, l in enumerate(lines):
        n = norm(l)
        m = CODE_RE.match(n)
        if not m:
            continue
        segs = [x for x in re.findall(r"(\d+)", m.group(1))]
        if len(segs) > maxparts:
            continue
        # فقط سربرگ‌نماها: خط کوتاه‌تر یا کد + عنوان
        tail = norm(l)[m.end():].strip()
        if len(tail) > 90:
            continue
        print(f"{i:>5} | {'-'.join(segs):<12} | {tail[:70]}")

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6)
