# -*- coding: utf-8 -*-
"""Extract full paragraph text of مبحث ۲ docx (upload/folder/b1da4928) →
data/mabhas-batch1/mabhas-02-fulltext.txt for the structured-book authoring pass."""
import zipfile, re, html as htmllib

SRC = "/home/z/my-project/upload/folder/b1da4928/02-نظامات-اداری.docx"
OUT = "/home/z/my-project/data/mabhas-batch1/mabhas-02-fulltext.txt"

CHAR_MAP = str.maketrans({
    "ي": "ی", "ك": "ک", "ة": "ه", "ۀ": "ه", "أ": "ا", "إ": "ا", "ٱ": "ا",
    "\u00AD": "", "\u200F": "", "\u200E": "", "\uFEFF": "", "¬": "",
})

xml = zipfile.ZipFile(SRC).read("word/document.xml").decode("utf-8", "ignore")
paras = []
for p in re.split(r"</w:p>", xml):
    runs = re.findall(r"<w:t[^>]*>(.*?)</w:t>", p, re.S)
    if not runs:
        continue
    text = htmllib.unescape("".join(runs)).translate(CHAR_MAP)
    text = re.sub(r"\s+", " ", text).strip()
    if text:
        paras.append(text)

with open(OUT, "w", encoding="utf-8") as f:
    for i, t in enumerate(paras):
        f.write(f"[{i:04d}] {t}\n")

print(f"paragraphs: {len(paras)} → {OUT}")
# quick TOC probe: lines containing ماده / فصل headings
for i, t in enumerate(paras):
    if re.match(r"^(فصل|ماده)\s", t) and len(t) < 120:
        print(f"[{i:04d}] {t}")
