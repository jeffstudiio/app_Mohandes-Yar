# -*- coding: utf-8 -*-
"""Receipt check for mabhas batches 3+4 (16-23) + E-series special books.
docx CRC integrity + word count + OCR-noise heuristic + edition snippet. No processing."""
import zipfile, re

NEW_FILES = [
    ("16", "/home/z/my-project/upload/folder/bf20bfbc/16-تأسیسات-بهداشتی.docx"),
    ("17", "/home/z/my-project/upload/folder/dc2f338d/17-لوله‌کشی-گاز-طبیعی.docx"),
    ("18", "/home/z/my-project/upload/folder/0519f3b7/18-عایق‌بندی-و-تنظیم-صدا.docx"),
    ("19", "/home/z/my-project/upload/folder/3302b802/19-صرفه‌جویی-مصرف-انرژی.docx"),
    ("20", "/home/z/my-project/upload/folder/c6a94e40/20-علائم-و-تابلوها.docx"),
    ("21", "/home/z/my-project/upload/folder/112ddc8f/21-پدافند-غیرعامل.docx"),
    ("22", "/home/z/my-project/upload/folder/65d791f0/22-مراقبت-و-نگهداری.docx"),
    ("23", "/home/z/my-project/upload/folder/eccd9663/23-الزامات-ترافیکی-ساختمان.docx"),
    ("E1", "/home/z/my-project/upload/folder/33e1f94b/E1-پیش‌نویس-راهنمای-محاسبات-و-طراحی-سازه‌ای.docx"),
    ("E2", "/home/z/my-project/upload/folder/c19e0eb1/E2-راهنمای-طراحی-دیوارهای-بنایی-محوطه.docx"),
    ("E3", "/home/z/my-project/upload/folder/31c8f7f7/E3-پیش‌نویس-راهنمای-طراحی-میراگرها-و-جداگرها.docx"),
]

PERSIAN = r"\u0600-\u06FF\u0750-\u077F"

def analyze(docx_path):
    z = zipfile.ZipFile(docx_path)
    bad = z.testzip()  # CRC check of every member
    xml = z.read("word/document.xml").decode("utf-8", "ignore")
    text = re.sub(r"<[^>]+>", " ", xml)
    words = re.findall(rf"[{PERSIAN}A-Za-z0-9،؟!.؛]+", text)
    fa_words = re.findall(rf"[{PERSIAN}]+", text)
    # OCR-noise heuristic: suspicious symbols & stray latin runs inside persian text
    weird = len(re.findall(r"[^\w\s" + PERSIAN + r"،؟!.؛:،٪()\[\]{}«»\-–—\/+=*×÷^<>|]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    noise_ratio = weird / max(len(text), 1)
    # edition snippet: first 300 chars of readable text
    snippet = re.sub(r"\s+", " ", text[:600]).strip()[:220]
    return bad, len(words), len(fa_words), latin, noise_ratio, snippet

print(f"{'فایل':<5}{'CRC':<9}{'کلمات':>9}{'فارسی':>9}{'لاتین':>7}{'نویز':>8}  ویرایش/عنوان")
print("-" * 100)
for mid, p in NEW_FILES:
    try:
        bad, wc, faw, lat, nr, snip = analyze(p)
        status = "OK" if bad is None else f"BAD:{bad}"
        flag = " ⚠نویز" if nr > 0.02 else ""
        print(f"{mid:<5}{status:<9}{wc:>9,}{faw:>9,}{lat:>7,}{nr:>7.1%}{flag}  {snip[:60]}")
    except Exception as e:
        print(f"{mid:<5}ERROR     {type(e).__name__}: {e}")
