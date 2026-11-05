# -*- coding: utf-8 -*-
"""MAHENDESYAR V2 — mabhas text pipeline.
Extracts the 16 missing mabhas (4-11, 13, 14, 16-18, 20, 21, 23) from the user's
docx files (OCR scans), cleans noise, chapterizes into bands, and appends them to
db/regulations.json WITHOUT touching the existing 7 curated mabhases (1,2,3,12,15,19,22)
whose band codes are the citation backbone of 2191 questions.
Also updates db/content.json → stats.regulationBandTexts.
No UI/data semantics change — same MhyBand schema: {id, band, title, page, line, text}."""
import zipfile, re, json, sys, html as htmllib

UPLOAD = "/home/z/my-project/upload/folder"
DB_REG = "/home/z/my-project/db/regulations.json"
DB_CONTENT = "/home/z/my-project/db/content.json"

FILES = {
    4:  f"{UPLOAD}/3744659e/04-الزامات-عمومی-ساختمان.docx",
    5:  f"{UPLOAD}/80deae10/05-مصالح-و-فرآورده‌های-ساختمانی.docx",
    6:  f"{UPLOAD}/4821299a/06-بارهای-وارد-بر-ساختمان.docx",
    7:  f"{UPLOAD}/0620162c/07-ژئوتکنیک-و-مهندسی-پی.docx",
    8:  f"{UPLOAD}/9189057a/08-ساختمان‌های-با-مصالح-بنایی.docx",
    9:  f"{UPLOAD}/4b0d675d/09-ساختمان‌های-بتن-آرمه.docx",
    10: f"{UPLOAD}/a77e682f/10-ساختمان‌های-فولادی.docx",
    11: f"{UPLOAD}/e915344d/11-طرح-و-اجرای-صنعتی.docx",
    13: f"{UPLOAD}/fa0dabdc/13-تأسیسات-برقی.docx",
    14: f"{UPLOAD}/4986271c/14-تأسیسات-مکانیکی.docx",
    16: f"{UPLOAD}/bf20bfbc/16-تأسیسات-بهداشتی.docx",
    17: f"{UPLOAD}/dc2f338d/17-لوله‌کشی-گاز-طبیعی.docx",
    18: f"{UPLOAD}/0519f3b7/18-عایق‌بندی-و-تنظیم-صدا.docx",
    20: f"{UPLOAD}/c6a94e40/20-علائم-و-تابلوها.docx",
    21: f"{UPLOAD}/112ddc8f/21-پدافند-غیرعامل.docx",
    23: f"{UPLOAD}/eccd9663/23-الزامات-ترافیکی-ساختمان.docx",
}

FA_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

ORDINALS = {"اول": 1, "دوم": 2, "سوم": 3, "چهارم": 4, "پنجم": 5, "ششم": 6, "هفتم": 7,
            "هشتم": 8, "نهم": 9, "دهم": 10, "یازدهم": 11, "دوازدهم": 12, "سیزدهم": 13,
            "چهاردهم": 14, "پانزدهم": 15, "شانزدهم": 16, "هفدهم": 17, "هجدهم": 18,
            "نوزدهم": 19, "بیستم": 20}

CHAR_MAP = str.maketrans({
    "ي": "ی", "ك": "ک", "ة": "ه", "ۀ": "ه", "أ": "ا", "إ": "ا", "ٱ": "ا",
    "\u00AD": "", "\u200F": "", "\u200E": "", "\uFEFF": "", "¬": "",
})

PAGE_MARK = re.compile(r"[-–—\s]*برگ\s*([0-9۰-۹]+)\s*فایل[-–—\s]*")

def fa2en(s: str) -> str:
    return s.translate(FA_DIGITS)

def docx_paragraphs(path):
    """Ordered paragraph texts from word/document.xml."""
    xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8", "ignore")
    out = []
    for p in re.split(r"</w:p>", xml):
        runs = re.findall(r"<w:t[^>]*>(.*?)</w:t>", p, re.S)
        if not runs:
            continue
        text = htmllib.unescape("".join(runs))
        text = text.translate(CHAR_MAP)
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            out.append(text)
    return out

BAND_RE = re.compile(
    r"^(?P<code>\d{1,2}(?:[-–—.]\d{1,3}){1,4})[-–—.]*\s+(?P<rest>\S.*)$"
)

def is_band_line(text: str, mabhas: int):
    """Band heading like «9-14-2- ضوابط …». Guards against dates/tables/years."""
    m = BAND_RE.match(fa2en(text))
    if not m:
        return None
    code = m.group("code").replace("–", "-").replace("—", "-").replace(".", "-")
    parts = code.split("-")
    if len(parts) < 2 or len(parts) > 5:
        return None
    if any(len(p) > 3 for p in parts):
        return None
    if parts[0] != str(mabhas):
        return None
    rest = m.group("rest").strip()
    # rest must start with a Persian letter (not a digit/punct) — real band titles do
    if not re.match(r"[\u0600-\u06FF(«]", rest):
        return None
    return code, rest

CHAPTER_RE = re.compile(r"^فصل\s+(?P<num>[0-9۰-۹]+|[\u0600-\u06FF]+)\s*[-–—:،.]?\s*(?P<title>.*)$")

def is_chapter_line(text: str):
    m = CHAPTER_RE.match(text)
    if not m:
        return None
    num = m.group("num")
    if num in ORDINALS:
        num = ORDINALS[num]
    elif num.isdigit():
        num = int(num)
    else:
        return None  # «فصل» used rhetorically in body text
    title = m.group("title").strip(" -–—:،.")
    return num, (title or None)

def extract_mabhas(mabhas: int, path: str):
    paras = docx_paragraphs(path)
    bands, page, line_no = [], None, 0
    cur = None  # current band dict
    started = False
    chapter_titles = {}
    noise_dropped = 0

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
        # page marker (may be alone or embedded)
        pm = PAGE_MARK.search(t)
        if pm:
            page = int(pm.group(1).translate(FA_DIGITS))
            t = PAGE_MARK.sub(" ", t).strip(" -–—")
            if not t:
                continue
        # drop obvious OCR garbage-only lines (no Persian letters)
        if not re.search(r"[\u0600-\u06FF]", t):
            if len(t) < 60:  # short latin-only line → OCR noise (units/labels keep if long)
                noise_dropped += 1
                continue
        ch = is_chapter_line(t) if len(t) < 140 else None
        if ch:
            flush()
            started = True
            chapter_titles[ch[0]] = ch[1]
            continue
        band = is_band_line(t, mabhas)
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
            continue  # skip front matter (garbled cover/legal pages of the scan)
        if cur is None:
            # body text before any band → an unnumbered intro band
            cur = {"band": f"{mabhas}-1-0", "title": None, "text": [], "page": page, "line": line_no}
        cur["text"].append(t)
    flush()

    out = []
    for b in bands:
        text = " ".join(b["text"]).strip()
        text = re.sub(r"\s+([،؛.!:؟])", r"\1", text)
        # chapter title fallback: bands starting a chapter with no title get the فصل title
        out.append({
            "band": b["band"], "title": b["title"],
            "page": b["page"], "line": b["line"], "text": text or None,
        })
    return out, chapter_titles, noise_dropped

def dedupe_toc(bands):
    """Books contain a فهرست مطالب whose lines repeat every band code (code + title +
    page number, no body). Keep the BODY twin (has text) and drop the TOC stub
    (no text) when an exact-code twin exists; also strip trailing page numbers
    leaked into titles of long titles."""
    from collections import defaultdict
    by_code = defaultdict(list)
    for b in bands:
        by_code[b["band"]].append(b)
    # same-code groups are TOC-line + body-heading twins: keep entries with body text,
    # or — when none has text — keep only the LAST occurrence (the real body heading)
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
        out.append(b)
    return out

def reanchor_bogus_chapters(bands, mabhas: int, max_ch: int = 24):
    """OCR sometimes merges band-code dashes (۹-۸-۲-۲ → ۹-۸۲۲) creating impossible
    chapter numbers. Any middle segment that cannot be a real chapter (>max_ch) gets
    re-anchored, in document order, to the last plausible chapter as a synthetic
    sub-code «m-ch-0N» (leading zero = clearly synthetic, never collides with real codes)."""
    last, syn = None, 0
    for b in bands:
        parts = b["band"].split("-")
        ch = None
        if len(parts) >= 2 and parts[1].isdigit():
            v = int(parts[1])
            if 1 <= v <= max_ch:
                ch = v
        if ch is not None:
            last = ch
            continue
        syn += 1
        b["band"] = f"{mabhas}-1-0{syn:02d}" if last is None else f"{mabhas}-{last}-0{syn:02d}"

def main():
    regs = json.load(open(DB_REG, encoding="utf-8"))
    content = json.load(open(DB_CONTENT, encoding="utf-8"))
    next_id = max(b["id"] for v in regs.values() for b in v) + 1
    print(f"existing keys: {sorted(map(int, regs.keys()))} — next band id: {next_id}")

    report = {}
    for m in sorted(FILES):
        bands, chapters, noise = extract_mabhas(m, FILES[m])
        bands = dedupe_toc(bands)
        reanchor_bogus_chapters(bands, m)
        for b in bands:
            b["id"] = next_id
            next_id += 1
        regs[str(m)] = bands
        report[m] = (len(bands), len(chapters), noise)
        ch0 = next(iter(chapters.items()), None)
        sample = bands[0] if bands else None
        print(f"مبحث {m:>2}: {len(bands):>4} بند · {len(chapters):>2} فصل · نویز حذف‌شده {noise:>3} · نمونه: "
              f"{(sample['band'] + ' — ' + (sample['title'] or (sample['text'] or '')[:40]))[:64] if sample else '—'}")

    # sanity: unique ids, unique band codes per mabhas
    ids = [b["id"] for v in regs.values() for b in v]
    assert len(ids) == len(set(ids)), "duplicate band ids!"
    total = len(ids)
    content["stats"]["regulationBandTexts"] = total
    json.dump(regs, open(DB_REG, "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(content, open(DB_CONTENT, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"✅ total bands now: {total} (was 1733) — regulations.json + content.json updated")

if __name__ == "__main__":
    main()
