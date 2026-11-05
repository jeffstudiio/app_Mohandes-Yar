# -*- coding: utf-8 -*-
"""Receipt check: scan ALL docx in upload/folder/*/ — integrity + word count. No processing."""
import zipfile, re, glob, os, sys

files = sorted(glob.glob("/home/z/my-project/upload/folder/*/*.docx"))
def wc(p):
    z = zipfile.ZipFile(p)
    bad = z.testzip()
    xml = z.read("word/document.xml").decode("utf-8", "ignore")
    text = re.sub(r"<[^>]+>", " ", xml)
    words = re.findall(r"[\u0600-\u06FF\u0750-\u077FA-Za-z0-9،؟!.؛]+", text)
    return bad, len(words)

print(f"{'file':<46}{'CRC':<8}{'words':>10}")
print("-" * 66)
total = 0
for p in files:
    mid = os.path.basename(p)[:2]
    try:
        bad, n = wc(p)
        st = "OK" if bad is None else f"BAD:{bad}"
        total += n
        print(f"{mid}-{os.path.basename(p)[3:][:40]:<42}{st:<8}{n:>10,}")
    except Exception as e:
        print(f"{os.path.basename(p)[:44]:<46}ERROR {type(e).__name__}")
print("-" * 66)
print(f"files: {len(files)} | total words: {total:,}")
