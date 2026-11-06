# -*- coding: utf-8 -*-
"""Receipt check for mabhas batch 2 (11-15): docx integrity + text volume. No processing."""
import zipfile, re, sys

BATCH2 = [
    ("11", "/home/z/my-project/upload/folder/e915344d/11-طرح-و-اجرای-صنعتی.docx"),
    ("12", "/home/z/my-project/upload/folder/ccd71e43/12-ایمنی-و-حفاظت-کار-در-حین-اجرا.docx"),
    ("13", "/home/z/my-project/upload/folder/fa0dabdc/13-تأسیسات-برقی.docx"),
    ("14", "/home/z/my-project/upload/folder/4986271c/14-تأسیسات-مکانیکی.docx"),
    ("15", "/home/z/my-project/upload/folder/051af23a/15-آسانسورها-و-پلکان-برقی.docx"),
]
# Batch 1 (already receipted earlier) — integrity-only re-check
BATCH1 = [
    ("02", "/home/z/my-project/upload/folder/b1da4928/02-نظامات-اداری.docx"),
    ("03", "/home/z/my-project/upload/folder/6acf6712/03-حفاظت-ساختمان-در-مقابل-حریق.docx"),
    ("04", "/home/z/my-project/upload/folder/3744659e/04-الزامات-عمومی-ساختمان.docx"),
    ("05", "/home/z/my-project/upload/folder/80deae10/05-مصالح-و-فرآورده‌های-ساختمانی.docx"),
    ("06", "/home/z/my-project/upload/folder/4821299a/06-بارهای-وارد-بر-ساختمان.docx"),
    ("07", "/home/z/my-project/upload/folder/0620162c/07-ژئوتکنیک-و-مهندسی-پی.docx"),
    ("08", "/home/z/my-project/upload/folder/9189057a/08-ساختمان‌های-با-مصالح-بنایی.docx"),
    ("09", "/home/z/my-project/upload/folder/4b0d675d/09-ساختمان‌های-بتن-آرمه.docx"),
    ("10", "/home/z/my-project/upload/folder/a77e682f/10-ساختمان‌های-فولادی.docx"),
]

def word_count(docx_path):
    z = zipfile.ZipFile(docx_path)
    bad = z.testzip()  # CRC check of every member
    xml = z.read("word/document.xml").decode("utf-8", "ignore")
    text = re.sub(r"<[^>]+>", " ", xml)
    words = re.findall(r"[\u0600-\u06FF\u0750-\u077FA-Za-z0-9،؟!.؛]+", text)
    return bad, len(words)

print(f"{'مبحث':<6}{'zip CRC':<10}{'کلمات':>10}")
print("-" * 28)
for mid, p in BATCH2:
    try:
        bad, wc = word_count(p)
        status = "OK" if bad is None else f"BAD:{bad}"
        print(f"{mid:<6}{status:<10}{wc:>10,}")
    except Exception as e:
        print(f"{mid:<6}ERROR     {type(e).__name__}: {e}")
print("-" * 28)
print("batch1 integrity re-check:")
for mid, p in BATCH1:
    try:
        bad, wc = word_count(p)
        status = "OK" if bad is None else f"BAD:{bad}"
        print(f"{mid:<6}{status:<10}{wc:>10,}")
    except Exception as e:
        print(f"{mid:<6}ERROR     {type(e).__name__}: {e}")
