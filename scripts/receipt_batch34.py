#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""رسید سری سوم (۱۶-۲۲) و سری چهارم (۲۳ + E1/E2/E3) — فقط صحت‌سنجی، بدون پردازش"""
import os, re, json, zipfile

UPLOAD = "/home/z/my-project/upload/folder"
OUT = "/home/z/my-project/scripts/receipt_inventory.json"

# ۱۴ فایل سری‌های ۱ و ۲ که قبلاً رسید شده‌اند
KNOWN = {
    "b1da4928", "6acf6712", "3744659e", "80deae10", "4821299a", "0620162c",
    "9189057a", "4b0d675d", "a77e682f", "e915344d", "ccd71e43", "fa0dabdc",
    "4986271c", "051af23a",
}

BATCH3 = ["bf20bfbc", "dc2f338d", "0519f3b7", "3302b802", "c6a94e40", "112ddc8f", "65d791f0"]
BATCH4 = ["eccd9663", "33e1f94b", "c19e0eb1", "31c8f7f7"]

FA = r"\u0600-\u06FF\u0750-\u077F"
FA_RE = re.compile("[" + FA + "]")

def fa_num(s):
    t = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
    return int(s.translate(t)) if s else None

def analyze(path):
    z = zipfile.ZipFile(path)
    crc_bad = z.testzip()  # None = سالم
    xml = z.read("word/document.xml").decode("utf-8", "ignore")
    text = re.sub(r"<[^>]+>", " ", xml)
    text = text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")

    # سرصفحه‌ی پایپ‌لاین آپلود: «تعداد صفحات: ۱۰۴ | متن OCR شده از اسکن»
    m = re.search(r"تعداد صفحات:\s*([۰-۹0-9]+)", text)
    pages_claimed = fa_num(m.group(1)) if m else None
    ocr_flag = "OCR" in text[:600]

    # عنوان در سرصفحه (خط اول)
    head = text.strip().splitlines()[0] if text.strip() else ""

    # توکن‌ها
    tokens = re.findall("[" + FA + "]+|[A-Za-z]+|[0-9]+", text)
    total = len(tokens)
    fa_words = [t for t in tokens if FA_RE.match(t) and len(t) >= 2]
    latin = [t for t in tokens if re.match(r"[A-Za-z]", t)]
    junk = len(latin) + sum(1 for t in tokens if FA_RE.match(t) and len(t) == 1)
    noise = junk / total * 100 if total else 0

    # برگ‌ها و صفحات تکراری خراب
    pages = re.split(r"—\s*برگ[^—]*?—", text)
    pages = [re.sub(r"\s+", "", p) for p in pages if len(p.strip()) > 150]
    seen, dup_pages = set(), 0
    for p in pages:
        if p in seen:
            dup_pages += 1
        else:
            seen.add(p)
    n_pages = len(pages)

    # شناسایی سند
    ident, edition = "?", "?"
    low = text[:8000]
    if "الزامات ترافیکی" in low:
        ident = "مبحث ۲۳ — الزامات ترافیکی ساختمان"
    elif "راهنمای محاسبات و طراحی سازه" in low:
        ident = "E1 — راهنمای محاسبات و طراحی سازه‌ای (پیش‌نویس)"
    elif "دیوارهای بنایی محوطه" in low:
        ident = "E2 — دستورالعمل طراحی و اجرای دیوارهای بنایی محوطه"
    elif "میراگر" in low and "جداگر" in low:
        ident = "E3 — راهنمای طراحی میراگرها و جداگرهای لرزه‌ای (پیش‌نویس)"
    else:
        m2 = re.search("مبحث\s*([۰-۹]{1,2})", low)
        if m2:
            n = fa_num(m2.group(1))
            ident = f"مبحث {n}"
    me = re.search("ویرایش\s*(اول|دوم|سوم|چهارم)[^\u0600-\u06FF]{0,12}\(?(۱۳[۰-۹]{2}|۱۴[۰-۹]{2})\)?", text[:20000])
    if me:
        edition = f"ویرایش {me.group(1)} ({me.group(2)})"
    mpub = re.search("(نوبت چاپ[^\\n]{0,60})", text[:30000])
    if mpub and edition == "?":
        edition = re.sub(r"\s+", " ", mpub.group(1))[:50]

    return {
        "file": os.path.basename(path),
        "hash": os.path.basename(os.path.dirname(path)),
        "crc_ok": crc_bad is None,
        "title": ident,
        "edition": edition,
        "pages_claimed": pages_claimed,
        "pages_in_doc": n_pages,
        "dup_junk_pages": dup_pages,
        "words": len(fa_words),
        "latin_tokens": len(latin),
        "noise_pct": round(noise, 1),
        "quality": ("تمیز" if noise < 12 else "نویز متوسط" if noise < 30 else "نویز زیاد"),
    }

def run(batch_hashes, label):
    rows = []
    for h in batch_hashes:
        d = os.path.join(UPLOAD, h)
        for f in sorted(os.listdir(d)):
            if f.endswith(".docx"):
                rows.append(analyze(os.path.join(d, f)))
    print(f"\n=== {label} ===")
    for r in rows:
        dup = f" | برگ تکراری خراب: {r['dup_junk_pages']}" if r["dup_junk_pages"] else ""
        print(f"- {r['file'][:70]}")
        print(f"    {r['title']} | {r['edition']} | صفحه‌ی اعلامی: {r['pages_claimed']} | "
              f"برگ در فایل: {r['pages_in_doc']} | کلمه: {r['words']:,} | "
              f"CRC: {'سالم' if r['crc_ok'] else 'خراب!'} | کیفیت: {r['quality']} (نویز {r['noise_pct']}٪){dup}")
    return rows

allrows = []
if os.path.isdir(UPLOAD):
    folders = {d for d in os.listdir(UPLOAD)
               if os.path.isdir(os.path.join(UPLOAD, d)) and d not in KNOWN}
    b3 = [h for h in BATCH3 if h in folders]
    b4 = [h for h in BATCH4 if h in folders]
    extra = folders - set(BATCH3) - set(BATCH4)
    allrows += run(b3, "سری سوم — مباحث ۱۶ تا ۲۲")
    allrows += run(b4, "سری چهارم — مبحث ۲۳ + راهنماهای فنی")
    for h in sorted(extra):
        allrows += run([h], f"پوشه اضافی {h}")
    with open(OUT, "w", encoding="utf-8") as fp:
        json.dump(allrows, fp, ensure_ascii=False, indent=1)
    print(f"\n→ رسید در {OUT} ذخیره شد ({len(allrows)} فایل)")
