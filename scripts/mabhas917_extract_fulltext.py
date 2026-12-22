# -*- coding: utf-8 -*-
"""مهندس‌یار V3.5.0 — مرحله ۱: استخراج متن کامل مبحث‌های ۹ تا ۱۷ از docxهای آپلودی کاربر.
خروجی: data/mabhas-batch2/mabhas-NN-fulltext.txt (یک پاراگراف در هر خط، بدون برگ‌بندی و شماره صفحه)
منبع رسمی: upload/folder/*/NN-*.docx — عین متن کتاب، بدون هیچ تغییر محتوایی.
"""
import re, os, zipfile, glob
from xml.etree import ElementTree as ET

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/data/mabhas-batch2"
UPLOAD = f"{ROOT}/upload/folder"

DIRS = {
    9: "4b0d675d", 10: "a77e682f", 11: "e915344d", 12: "ccd71e43", 13: "fa0dabdc",
    14: "4986271c", 15: "051af23a", 16: "bf20bfbc", 17: "dc2f338d",
}

FILES = {}
for m, d in DIRS.items():
    hits = glob.glob(f"{UPLOAD}/{d}/*.docx")
    assert len(hits) == 1, (m, hits)
    FILES[m] = hits[0]

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

def docx_paragraphs(path):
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
        txt = txt.replace("\u00ad", "").strip()
        txt = re.sub(r"\s+", " ", txt)
        if txt:
            out.append(txt)
    return out

def is_noise(line):
    s = line.strip()
    if re.fullmatch(r"[آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی]", s):
        return True
    if re.fullmatch(r"[\d۰-۹]+", s):
        return True
    return False

os.makedirs(OUT, exist_ok=True)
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
