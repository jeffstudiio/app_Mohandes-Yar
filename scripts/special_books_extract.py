# -*- coding: utf-8 -*-
"""MAHENDESYAR V2 — special books pipeline (E1/E2/E3 → db/special-books.json).
Same OCR-cleaning as the mabhas pipeline; band codes keep the book's own
«chapter-band» numbering (no mabhas prefix). Schema per book:
  { title, source, meta, bands: [{id, band, title, page, line, text}] }
bookId mapping: E2 → the existing «masonry-wall» shelf item (exact title match);
E1/E3 become two new shelf books (structural-calc-guide / damper-guide)."""
import re, json, sys
sys.path.insert(0, "/home/z/my-project/scripts")
from mabhas_extract import docx_paragraphs, is_chapter_line, PAGE_MARK, fa2en

BOOKS = {
    "structural-calc-guide": {
        "file": "/home/z/my-project/upload/folder/33e1f94b/E1-پیش‌نویس-راهنمای-محاسبات-و-طراحی-سازه‌ای.docx",
        "title": "پیش‌نویس راهنمای محاسبات و طراحی سازه‌ای",
        "source": "E1 · پیش‌نویس راهنمای بنیاد مسکن انقلاب اسلامی",
        "meta": "ویرایش ۱۴۰۴ · پیش‌نویس",
    },
    "masonry-wall": {
        "file": "/home/z/my-project/upload/folder/c19e0eb1/E2-راهنمای-طراحی-دیوارهای-بنایی-محوطه.docx",
        "title": "دستورالعمل طراحی و اجرای دیوارهای بنایی محوطه",
        "source": "E2 · دستورالعمل بنیاد مسکن انقلاب اسلامی",
        "meta": "ویرایش سوم · پاییز ۱۴۰۴",
    },
    "damper-guide": {
        "file": "/home/z/my-project/upload/folder/31c8f7f7/E3-پیش‌نویس-راهنمای-طراحی-میراگرها-و-جداگرها.docx",
        "title": "پیش‌نویس راهنمای طراحی میراگرها و جداگرهای لرزه‌ای",
        "source": "E3 · پیش‌نویس راهنمای بنیاد مسکن انقلاب اسلامی",
        "meta": "ویرایش ۱۴۰۴ · پیش‌نویس",
    },
}

BAND_RE = re.compile(r"^(?P<code>\d{1,2}(?:[-–—.]\d{1,3}){0,3})[-–—.]*\s+(?P<rest>\S.*)$")

def is_band_line(text: str):
    m = BAND_RE.match(fa2en(text))
    if not m:
        return None
    code = m.group("code").replace("–", "-").replace("—", "-").replace(".", "-")
    parts = code.split("-")
    if not (2 <= len(parts) <= 4):
        return None
    if any(len(p) > 2 or int(p) > 30 for p in parts):
        return None
    rest = m.group("rest").strip()
    if not re.match(r"[\u0600-\u06FF(«]", rest):
        return None
    return code, rest

def extract(path):
    paras = docx_paragraphs(path)
    bands, page, line_no = [], None, 0
    cur, started = None, False

    def flush():
        nonlocal cur
        if cur and (cur["title"] or cur["text"]):
            bands.append(cur)
        cur = None

    for raw in paras:
        line_no += 1
        t = raw.strip()
        if not t:
            continue
        pm = PAGE_MARK.search(t)
        if pm:
            page = int(pm.group(1))
            t = PAGE_MARK.sub(" ", t).strip(" -–—")
            if not t:
                continue
        if not re.search(r"[\u0600-\u06FF]", t) and len(t) < 60:
            continue
        ch = is_chapter_line(t) if len(t) < 140 else None
        if ch:
            flush()
            started = True
            continue
        band = is_band_line(t)
        if band:
            flush()
            started = True
            code, rest = band
            title, text = None, []
            if len(rest) <= 90 and not re.search(r"[.،؛]$", rest):
                title = rest
            else:
                text.append(rest)
            cur = {"band": code, "title": title, "text": text, "page": page, "line": line_no}
            continue
        if not started:
            continue
        if cur is None:
            cur = {"band": "1-00", "title": None, "text": [], "page": page, "line": line_no}
        cur["text"].append(t)
    flush()

    # dedupe TOC twins: keep entries with text; if none, keep the LAST occurrence
    from collections import defaultdict
    by_code = defaultdict(list)
    for b in bands:
        by_code[b["band"]].append(b)
    drop = set()
    for group in by_code.values():
        if len(group) < 2:
            continue
        with_text = [x for x in group if x["text"]]
        if with_text:
            for x in group:
                if not x["text"]:
                    drop.add(id(x))
        else:
            for x in group[:-1]:
                drop.add(id(x))
    out = []
    for b in bands:
        if id(b) in drop:
            continue
        if b["title"] and len(b["title"]) > 15:
            b["title"] = re.sub(r"\s+\d{1,3}$", "", b["title"]).strip() or b["title"]
        text = " ".join(b["text"]).strip()
        text = re.sub(r"\s+([،؛.!:؟])", r"\1", text)
        out.append({"band": b["band"], "title": b["title"], "page": b["page"], "line": b["line"], "text": text or None})
    return out

def main():
    nid = 90001
    result = {}
    for bid, meta in BOOKS.items():
        bands = extract(meta["file"])
        for b in bands:
            b["id"] = nid
            nid += 1
        result[bid] = {"title": meta["title"], "source": meta["source"], "meta": meta["meta"], "bands": bands}
        chs = sorted({b["band"].split("-")[0] for b in bands if b["band"].split("-")[0].isdigit()}, key=int)
        print(f"{bid}: {len(bands)} بند · فصل‌ها {chs[:12]}{'…' if len(chs) > 12 else ''}")
        if bands:
            b = bands[len(bands) // 2]
            print(f"   نمونه: بند {b['band']} ص{b['page']} — {(b['title'] or (b['text'] or '')[:60])[:70]}")
    json.dump(result, open("/home/z/my-project/db/special-books.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("✅ db/special-books.json نوشته شد")

if __name__ == "__main__":
    main()
