# -*- coding: utf-8 -*-
"""مهندس‌یار V3.6.0 — مرحله ۱: استخراج متن کامل مبحث‌های ۱۸ تا ۲۳ + سه راهنما (E1-E3) از docxهای آپلودی کاربر.
خروجی: data/mabhas-batch3/mabhas-NN-fulltext.txt (مبحث‌ها) و guide-eN-fulltext.txt (راهنماها)
منبع رسمی: upload/folder/*/NN-*.docx — عین متن کتاب، بدون هیچ تغییر محتوایی.
"""
import re, os, zipfile, glob
from xml.etree import ElementTree as ET

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/data/mabhas-batch3"
UPLOAD = f"{ROOT}/upload/folder"

DIRS = {
    18: "0519f3b7", 19: "3302b802", 20: "c6a94e40",
    21: "112ddc8f", 22: "65d791f0", 23: "eccd9663",
}
GUIDES = {"e1": "33e1f94b", "e2": "c19e0eb1", "e3": "31c8f7f7"}

FILES = {}
for m, d in DIRS.items():
    hits = glob.glob(f"{UPLOAD}/{d}/*.docx")
    assert len(hits) == 1, (m, hits)
    FILES[m] = hits[0]
for g, d in GUIDES.items():
    hits = glob.glob(f"{UPLOAD}/{d}/*.docx")
    assert len(hits) == 1, (g, hits)
    FILES[g] = hits[0]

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
    name = f"mabhas-{m:02d}-fulltext.txt" if isinstance(m, int) else f"guide-{m}-fulltext.txt"
    outp = f"{OUT}/{name}"
    with open(outp, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"{m}: {len(paras)} paras → {len(lines)} lines, {len(text)} chars → {name}")
