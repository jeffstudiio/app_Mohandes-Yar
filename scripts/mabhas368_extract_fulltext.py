# -*- coding: utf-8 -*-
"""مهندس‌یار V3.4.0 — مرحله ۱: استخراج متن کامل مبحث‌های ۳ تا ۸ از docxهای آپلودی کاربر.
خروجی: data/mabhas-batch1/mabhas-0N-fulltext.txt (یک پاراگراف در هر خط، بدون برگ‌بندی و شماره صفحه)
منبع رسمی: upload/folder/*/0N-*.docx — عین متن کتاب، بدون هیچ تغییر محتوایی.
"""
import re, os, zipfile
from xml.etree import ElementTree as ET

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/data/mabhas-batch1"
UPLOAD = f"{ROOT}/upload/folder"

FILES = {
    3: f"{UPLOAD}/6acf6712/03-حفاظت-ساختمان-در-مقابل-حریق.docx",
    4: f"{UPLOAD}/3744659e/04-الزامات-عمومی-ساختمان.docx",
    5: f"{UPLOAD}/80deae10/05-مصالح-و-فرآورده‌های-ساختمانی.docx",
    6: f"{UPLOAD}/4821299a/06-بارهای-وارد-بر-ساختمان.docx",
    7: f"{UPLOAD}/0620162c/07-ژئوتکنیک-و-مهندسی-پی.docx",
    8: f"{UPLOAD}/9189057a/08-ساختمان‌های-با-مصالح-بنایی.docx",
}

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

def docx_paragraphs(path):
    """پاراگراف‌های docx به ترتیب — فقط متن، بدون formatting."""
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml")
    root = ET.fromstring(xml)
    body = root.find("w:body", NS)
    out = []
    if body is None:
        return out
    for p in body.iter(f"{{{NS['w']}}}p"):
        texts = []
        for t in p.iter(f"{{{NS['w']}}}t"):
            texts.append(t.text or "")
        txt = "".join(texts)
        # <w:br/> و tab را قبلاً از دست داده‌ایم؛ متن خطی کافی است
        txt = txt.replace("\u00ad", "").strip()
        txt = re.sub(r"\s+", " ", txt)
        if txt:
            out.append(txt)
    return out

def is_noise(line):
    """سطرهای تکراری سربرگ/پاورقی اسکن — «3-1 کلیات»، «مبحث سوم»، حروف شماره‌گذاری انتهای صفحات."""
    s = line.strip()
    if re.fullmatch(r"[آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی]", s):  # حرف تنهای پایین صفحه
        return True
    if re.fullmatch(r"[\d۰-۹]+", s):  # شماره صفحه تنها
        return True
    return False

for m, path in FILES.items():
    paras = docx_paragraphs(path)
    lines = []
    for p in paras:
        if is_noise(p):
            continue
        lines.append(p)
    text = "\n".join(lines)
    outp = f"{OUT}/mabhas-{m:02d}-fulltext.txt"
    with open(outp, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"m{m}: {len(paras)} paras → {len(lines)} lines, {len(text)} chars → {os.path.basename(outp)}")
