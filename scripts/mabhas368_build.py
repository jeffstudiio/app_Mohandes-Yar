# -*- coding: utf-8 -*-
"""مهندس‌یار V3.4.0 — ساخت کتابِ ساختاریافتهٔ مبحث‌های ۳ تا ۸ (مثل مبحث ۲).

منبع: data/mabhas-batch1/mabhas-0N-fulltext.txt (استخراج عین متن docxهای آپلودی کاربر).
خروجی هر کتاب:
  db/mabhasN-structure.json  (فصل←بخش←بند←تبصره + پیوست‌ها — دقیقاً فهرست رسمی کتاب)
  public/data/mabhasN-structure.json (نسخهٔ سروِ استاتیک)
و با --reg: جایگزینی flat bands regulations.json[N] + stats.regulationBandTexts.

قواعد سخت:
  • هیچ فصل/بخش/پیوستی حذف یا تغییر شماره نمی‌شود — اسکلت از فهرست رسمی کتاب.
  • متن بندها عین کتاب است (پاکسازی فقط سربرگ/پاورقی/نویز OCR).
  • کد بندها فقط با قواعد ترتیب‌محور پذیرفته می‌شود؛ در غیر این صورت متن داخل بندِ قبلی
    می‌ماند — هیچ متنی از دست نمی‌رود و هیچ شمارهٔ ساختگی چاپ نمی‌شود.
"""
import json, re, sys, os, shutil
from difflib import SequenceMatcher

ROOT = "/home/z/my-project"
FULL = f"{ROOT}/data/mabhas-batch1"
DB = f"{ROOT}/db"
PUB = f"{ROOT}/public/data"

FA_D = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
DASHES = "‐‑‒–—―−"

def norm(s: str) -> str:
    s = s.translate(FA_D)
    for d in DASHES:
        s = s.replace(d, "-")
    s = s.replace("\u200c", " ").replace("\u200f", "").replace("\u200e", "")
    return re.sub(r"\s+", " ", s).strip()

def canon_seg(seg, conf: set) -> str:
    seg = str(seg)
    return "?" if (seg and any(ch in conf for ch in seg)) else seg

def canon_code(parts, conf):
    return tuple(canon_seg(p, conf) for p in parts)

def title_sim(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    a, b = norm(a), norm(b)
    if a == b:
        return 1.0
    return SequenceMatcher(None, a, b).ratio()

CODE_RE = re.compile(r"^\s*(\d+(?:\s*-\s*\d+){1,6})-?(?=\s|$|[.:،؛,)\]])")

def line_code(line: str):
    m = CODE_RE.match(norm(line))
    if not m:
        return None
    parts = [int(x) for x in re.findall(r"(\d+)", m.group(1))]
    return None if len(parts) > 7 else tuple(parts)

def code_tail(line: str) -> str:
    n = norm(line)
    m = re.match(r"^\s*(\d+(?:\s*-\s*\d+){1,6})-?[\s.\-]*", n)
    return n[m.end():].strip(" .:؛،-") if m else ""

PAGE_MARK = re.compile(r"^[-–—]\s*صفحه\s*(\d+)\s*کتاب")
FOLIO_MARK = re.compile(r"^[-–—]\s*برگ\s*\d+\s*فایل\s*[-–—]?$")

def build_pages(lines):
    pages, cur = [], None
    for l in lines:
        m = PAGE_MARK.match(norm(l))
        if m:
            v = int(m.group(1))
            if cur is None or v > cur:
                cur = v
            else:
                cur += 1
            if cur == 0:
                cur = 1
        pages.append(cur)
    return pages

def filter_lines(lines, cfg):
    """(idx, line) خطوط نگه‌داشته‌شده — حذف نشانهٔ صفحه/پاورقی/نویز OCR؛ سربرگ فصل و بخش می‌ماند."""
    hdr_re = [re.compile(p) for p in cfg.get("noise", [])]
    out = []
    for idx, l in enumerate(lines):
        n = norm(l)
        if not n or FOLIO_MARK.match(n) or PAGE_MARK.match(n.strip()):
            continue
        if any(r.search(n) for r in hdr_re):
            continue
        if len(n) <= 30 and len(set(n.replace(" ", ""))) <= 3:
            continue
        out.append((idx, l))
    return out

def header_set(cfg):
    hs = set()
    for ch in cfg["chapters"]:
        hs.add(norm(f"{ch['code']} {ch['title']}"))
        for s in ch.get("sections", []):
            hs.add(norm(f"{s['code']} {s['title']}"))
    return hs

def locate_body(lines, anchor: str, page_start: bool = True):
    ai = None
    for i, l in enumerate(lines):
        if anchor in norm(l):
            ai = i
            break
    if ai is None:
        raise SystemExit(f"anchor not found: {anchor}")
    if not page_start:
        return ai
    # برگشت تا ابتدای همان صفحهٔ کتاب (نشانهٔ «— صفحه X کتاب ...»)
    for k in range(ai, -1, -1):
        if PAGE_MARK.match(norm(lines[k]).strip()) or lines[k].strip().startswith("—"):
            return k
    return ai

def flat_sections(cfg):
    flat = []
    for ch in cfg["chapters"]:
        if ch.get("sections"):
            for s in ch["sections"]:
                flat.append((ch, s))
        else:
            flat.append((ch, {"code": ch["code"], "title": ch["title"], "synthetic": True}))
    return flat

def assign_sections(lines, start, cfg):
    """تخصیص ترتیبی خط شروع هر بخش: کد (canon) + شباهت عنوان؛ پیشروی ترتیبی در اسکلت."""
    conf = set(cfg.get("confusion", ""))
    gate = bool(cfg.get("gateTitles"))
    alts = {tuple(a) for a in cfg.get("altCodes", {}).get("__x__", [])}
    flat = flat_sections(cfg)
    starts = {}
    pos = start
    for ch, s in flat:
        if s.get("synthetic"):
            continue
        scode = tuple(int(x) for x in s["code"].split("-"))
        cexp = canon_code(scode, conf)
        manual = cfg.get("secAnchors", {}).get(s["code"])
        manual = norm(manual) if manual else None
        alts = {tuple(a) if isinstance(a, tuple) else tuple(int(y) for y in a.split("-")) for a in cfg.get("altCodes", {}).get(s["code"], [])}
        found = None
        k = pos
        while k < len(lines):
            l = lines[k]
            if manual and manual in norm(l):
                found = k
                break
            c = line_code(l)
            if c:
                ts = title_sim(code_tail(l), s["title"])
                if tuple(c) in alts:
                    if ts >= 0.55:
                        found = k
                        break
                elif len(c) == len(scode):
                    if canon_code(c, conf) == cexp:
                        if (not gate) or ts >= 0.55:
                            found = k
                            break
                    elif ts >= 0.75:
                        found = k
                        break
            k += 1
        starts[s["code"]] = found
        if found is not None:
            pos = found + 1
    ordered = [(s["code"], starts[s["code"]]) for ch, s in flat if not s.get("synthetic")]
    last_real_start = max((st for _, st in ordered if st is not None), default=start)
    end = book_end_from_appendices(cfg, lines, last_real_start)
    ranges = {}
    for i, (code, st) in enumerate(ordered):
        if st is None:
            ranges[code] = None
            continue
        nxt = next((st2 for c2, st2 in ordered[i + 1:] if st2 is not None), None)
        hi = nxt if nxt is not None else end
        ranges[code] = (st, min(hi, end) if nxt is None else hi)
    return flat, starts, ranges

CONNECTORS = ("یا ", "و ", "،", "تا ", "که ", "را ", "به ", "از ", "با ", "مطابق ", "بر ", "در ", "طبق ", "برای ", "هر ", "این ", "نیز ", "همچنین ", "آن ", "موارد ", "است ", "شود ", "کنترل ", "اثر ", "باید ")

def split_clauses(lines, lo, hi, sch, cfg, used_codes):
    """تفکیک بندهای یک بخش — قواعد سخت ترتیب/ساختار."""
    conf = set(cfg.get("confusion", ""))
    headers = cfg.get("_headers", set())
    sparts = tuple(int(x) for x in sch["code"].split("-"))
    d = len(sparts)
    clauses, preamble = [], []
    prev = None
    cur = None
    for i in range(lo, hi):
        l = lines[i]
        if norm(l) in headers:
            continue  # تکرار سربرگ فصل/بخش در صفحات بعدی
        c = line_code(l)
        if c is None or len(c) <= d:
            (cur["text"].append(l) if cur else preamble.append(l))
            continue
        tail = code_tail(l)
        trail = tuple(c[d:])
        cand = sparts + trail
        ok = all(str(t).isdigit() for t in trail)
        if ok and any(tail.startswith(w) for w in CONNECTORS):
            ok = False
        if ok:
            if prev is None:
                ok = True  # نخستین بند بخش — با هر عدد شروع رسمی
            elif len(cand) > len(prev) and cand[:len(prev)] == prev:
                ok = trail[-1] == 1
                if not ok and len(trail) == 1 and str(trail[0]) in conf:
                    trail = (1,)
                    cand = sparts + trail
                    ok = True
            elif len(cand) == len(prev) and cand[:-1] == prev[:-1]:
                exp = prev[-1] + 1
                last = trail[-1]
                ls = str(last)
                if last == exp:
                    ok = True
                elif len(ls) == 1 and ls in conf and exp <= 9:
                    trail = trail[:-1] + (exp,)
                    cand = sparts + trail
                    ok = True
                else:
                    ok = False
            elif len(cand) < len(prev) and cand[:-1] == prev[:len(cand) - 1]:
                exp = prev[len(cand) - 1] + 1
                last = trail[-1]
                ls = str(last)
                if last == exp:
                    ok = True
                elif len(ls) == 1 and ls in conf and exp <= 9:
                    trail = trail[:-1] + (exp,)
                    cand = sparts + trail
                    ok = True
                else:
                    ok = False
            else:
                ok = False
        if ok and cand in used_codes:
            ok = False
        if not ok:
            (cur["text"].append(l) if cur else preamble.append(l))
            continue
        used_codes.add(cand)
        prev = cand
        if len(tail) > 45:
            # خط کد حاوی جملهٔ اول بند است (بند بدون عنوان مستقل)
            cur = {"code": "-".join(str(x) for x in cand), "title": tail[:42].rstrip(" ،؛:—-") + "…",
                   "text": [tail], "page": None}
        else:
            cur = {"code": "-".join(str(x) for x in cand), "title": tail or "—", "text": [], "page": None}
        clauses.append(cur)
    for c in clauses:
        if c["title"] == "—":
            first = next((norm(x) for x in c["text"] if norm(x)), "")
            c["title"] = (first[:60] + ("…" if len(first) > 60 else "")) or "—"
    # ادغام بندهای خیلی کوتاه (تقسیم اشتباهِ ارجاع درون‌متنی) در بند قبلی
    merged = []
    for c in clauses:
        tlen = len(norm(" ".join(c["text"])))
        if merged and tlen < 25 and not c.get("notes"):
            merged[-1]["text"].extend(c["text"])
            continue
        merged.append(c)
    return preamble, merged

TABSARE_RE = re.compile(r"^\s*تبصره\s*[-–\-]?\s*(\d+)?\s*[-–:\-.ـ]?\s*(.+)$", re.S)
TABSARE_RE2 = re.compile(r"^\s*تبصره\s*[-–:\-.ـ]\s*(.+)$", re.S)

def extract_notes(clause):
    notes, keep = [], []
    inline_re = re.compile(r"(?:\.|؛)\s*(تبصره\s*[-–:\-.ـ]?\s*(?:\d+)?\s*[-–:\-.ـ]?\s*.+)$")
    for para in str(clause["text"]).split("\n"):
        m = TABSARE_RE.match(para)
        if not m:
            m2 = TABSARE_RE2.match(para)
            if m2:
                notes.append({"type": "تبصره", "code": "تبصره", "text": m2.group(1).strip()})
                continue
            m3 = inline_re.search(para)
            if m3 and m3.start() > 40:
                keep.append(para[:m3.start() + 1].strip())
                num = re.search(r"تبصره\s*[-–:\-.ـ]?\s*(\d+)?", m3.group(1))
                notes.append({"type": "تبصره", "code": f"تبصره {num.group(1)}" if num and num.group(1) else "تبصره",
                              "text": re.sub(r"^تبصره\s*[-–:\-.ـ]?\s*(?:\d+)?\s*[-–:\-.ـ]?\s*", "", m3.group(1)).strip()})
                continue
            keep.append(para)
            continue
        num = m.group(1)
        notes.append({"type": "تبصره", "code": f"تبصره {num}" if num else "تبصره", "text": m.group(2).strip()})
    clause["text"] = "\n".join(x.strip() for x in keep if norm(x)).strip()
    clause["notes"] = notes

def band_refs(text, book_num, self_code):
    refs = set()
    t = norm(text)
    for m in re.finditer(r"(?:بند|جدول|فصل)\s*(\d+(?:-\d+){1,4})\b", t):
        r = m.group(1)
        if r.startswith(str(book_num) + "-") and r != self_code and len(r.split("-")) <= 5:
            refs.add(r)
    return sorted(refs)[:6]

def build_book(cfg, flat, starts, ranges, lines, pages):
    used = set()
    book_chapters = []
    tot = 0
    for ch, s in flat:
        if s.get("synthetic"):
            rng = synthetic_range(cfg, ch, pages)
        else:
            rng = ranges.get(s["code"])
        if rng:
            lo, hi = rng
            preamble, clauses = split_clauses(lines, lo, hi, s, cfg, used)
        else:
            preamble, clauses = [], []
        if not clauses:
            if rng:
                lo, hi = rng
                body_txt = "\n".join(x.strip() for x in lines[lo:hi] if norm(x))
            else:
                body_txt = ""
            clauses = [{"code": s["code"], "title": s["title"], "text": body_txt, "page": pages[lo] if rng else None}]
        elif preamble:
            # حذف خط تکراری «کد+عنوان بخش» از پیش‌متن (خودِ خواننده عنوان بخش را نشان می‌دهد)
            pre = [x for x in preamble if not (norm(x).startswith(s["code"]) and len(norm(x)) < len(s["code"]) + len(norm(s["title"])) + 6)]
            clauses[0]["text"] = pre + clauses[0]["text"]
        sec_tip = cfg.get("examTips", {}).get(s["code"])
        for ci, c in enumerate(clauses):
            if isinstance(c["text"], list):
                c["text"] = "\n".join(x.strip() for x in c["text"] if norm(x)).strip()
            if not c["text"]:
                c["text"] = "«متن این بخش در اسکن اصلی کتاب ناخوانا است؛ محتوای آن در متن بخش‌های مجاور حفظ شده است.»"
            extract_notes(c)
            tip = cfg.get("examTips", {}).get(c["code"]) or (sec_tip if ci == 0 else None)
            if tip:
                c["examTip"] = tip
                c["isHighYield"] = True
            refs = band_refs(c["text"] + " " + " ".join(n["text"] for n in c.get("notes", [])), cfg["num"], c["code"])
            if refs:
                c["bandRefs"] = refs
            if re.search(r"تعاریف|تعریف", s["title"]) and len(c["code"].split("-")) > len(s["code"].split("-")) and c["code"] != s["code"]:
                c["kind"] = "definition"
            if not c.get("page"):
                c.pop("page", None)
            c["id"] = None
            tot += 1
        sec_out = {"id": f"m{cfg['num']}-sec-{s['code']}", "code": s["code"], "title": s["title"], "clauses": clauses}
        target = next((x for x in book_chapters if x["code"] == ch["code"]), None)
        if target is None:
            target = {"id": f"m{cfg['num']}-ch-{ch['code']}", "code": ch["code"], "title": ch["title"], "sections": []}
            book_chapters.append(target)
        target["sections"].append(sec_out)
    seq = 0
    for ch in book_chapters:
        for s in ch["sections"]:
            for c in s["clauses"]:
                seq += 1
                c["id"] = cfg["idBase"] + seq
    return book_chapters, tot

def synthetic_range(cfg, ch, pages):
    """بازهٔ متن برای بخش‌های هم‌کد با فصل — با صفحهٔ رسمی فصل در اسکلت."""
    chp = ch.get("page")
    if chp is None:
        return None
    chs = [c for c in cfg["chapters"]]
    idx = chs.index(ch)
    nxt = chs[idx + 1].get("page") if idx + 1 < len(chs) else None
    while nxt is None and idx + 2 < len(chs):
        idx += 1
        nxt = chs[idx + 1].get("page")
    nxt = nxt or 10 ** 6
    lo = next((i for i, p in enumerate(pages) if p is not None and p >= chp), None)
    hi = next((i for i, p in enumerate(pages) if p is not None and p >= nxt), None)
    if lo is None:
        return None
    return (lo, hi if hi else len(pages))

def book_end_from_appendices(cfg, lines, last_start):
    """انتهای متن اصلی = نخستین پیوستِ واقعاً بعد از آخرین بخش."""
    body_start = cfg["_body_start"]
    ends = []
    for a in cfg.get("appendices", []):
        anchor = a.get("anchor") or cfg.get("appAnchors", {}).get(a["code"])
        if not anchor:
            continue
        for k in range(body_start, len(lines)):
            if anchor in norm(lines[k]):
                if k > last_start:
                    ends.append(k)
                break
    return min(ends) if ends else len(lines)

def build_appendices(cfg, lines, sec_starts):
    out = []
    specs = cfg.get("appendices", [])
    body_start = cfg["_body_start"]
    for i, a in enumerate(specs):
        if a.get("type") == "table":
            out.append({"id": f"m{cfg['num']}-appx-{len(out)+1}", "code": a["code"], "title": a["title"], "type": "table",
                        "columns": a["columns"], "rows": a["rows"], **({"footnote": a["footnote"]} if a.get("footnote") else {})})
            continue
        anchor = a.get("anchor") or cfg.get("appAnchors", {}).get(a["code"])
        anchor = norm(anchor) if anchor else None
        st = None
        if anchor:
            for k in range(body_start, len(lines)):
                if anchor in norm(lines[k]):
                    st = k
                    break
        if st is None:
            for k in range(body_start, len(lines)):
                n = norm(lines[k])
                if n.startswith("پیوست") and title_sim(n[:44], f"{a['code']} {a['title']}") >= 0.45:
                    st = k
                    break
        if st is None:
            print(f"  ⚠ پیوست یافت نشد: {a['code']}")
            continue
        hi = len(lines)
        for a2 in specs[i + 1:]:
            anc2 = a2.get("anchor") or cfg.get("appAnchors", {}).get(a2["code"])
            anc2 = norm(anc2) if anc2 else None
            if anc2:
                for k in range(st + 1, len(lines)):
                    if anc2 in norm(lines[k]):
                        hi = k
                        break
            if hi < len(lines):
                break
        if hi >= len(lines):
            # پیوست میانی (مثل جدول ۴-۶-۱ مبحث ۴) تا شروعِ نخستین بخش بعدی محدود شود
            nxt_sec = next((k for k in sorted(sec_starts) if k > st + 1), None)
            if nxt_sec:
                hi = min(hi, nxt_sec)
        code_sq = norm(a["code"]).replace(" ", "")
        title_sq = norm(a["title"]).replace(" ", "")[:24]
        items = []
        for p in lines[st + 1:hi]:
            n = norm(p)
            nsq = n.replace(" ", "")
            if not n or FOLIO_MARK.match(n) or re.match(r"^[-–—]\s*صفحه\s*\d+\s*کتاب", n):
                continue
            if nsq == code_sq or (nsq.startswith(code_sq) and len(n) < 40):
                continue
            if nsq.startswith(title_sq) and len(n) < 70:
                continue
            items.append({"label": (n[:187] + "…") if len(n) > 190 else n, "note": None})
        out.append({"id": f"m{cfg['num']}-appx-{len(out)+1}", "code": a["code"], "title": a["title"], "type": "forms",
                    "groups": [{"title": "متن پیوست — عین کتاب", "items": items}]})
    return out

def run_book(cfg):
    raw = open(f"{FULL}/mabhas-{cfg['num']:02d}-fulltext.txt", encoding="utf-8").read().split("\n")
    kept = filter_lines(raw, cfg)
    lines = [l for _, l in kept]
    pages = [build_pages(raw)[i] for i, _ in kept]
    raw_start = locate_body(raw, cfg["anchor"])
    start = next((k for k, (ri, _) in enumerate(kept) if ri >= raw_start), len(lines))
    cfg["_body_start"] = start
    cfg["_headers"] = header_set(cfg)
    flat, starts, ranges = assign_sections(lines, start, cfg)
    chapters, tot = build_book(cfg, flat, starts, ranges, lines, pages)
    appendices = build_appendices(cfg, lines, [v for v in starts.values() if v is not None])
    book = {"num": cfg["num"], "code": cfg["code"], "title": cfg["title"], "edition": cfg["edition"],
            "source": cfg["source"], "chapters": chapters, "appendices": appendices}
    # ── گزارش ──
    miss = [s["code"] for ch, s in flat if not s.get("synthetic") and starts.get(s["code"]) is None]
    print(f"\n════ مبحث {cfg['num']} — {cfg['title']} ════")
    print(f"  body line {start} · {sum(len(c['sections']) for c in chapters)} بخش · {tot} بند · {len(appendices)} پیوست · {len(json.dumps(book, ensure_ascii=False))//1024}KB")
    if miss:
        print(f"  ⚠ بخش‌های بدون متن ({len(miss)}): {', '.join(miss)}")
    for ch in chapters:
        ncl = sum(len(s["clauses"]) for s in ch["sections"])
        empt = [s["code"] for s in ch["sections"] if sum(len(c["text"]) for c in s["clauses"]) < 60]
        print(f"  فصل {ch['code']:>6} | {ch['title'][:38]:<40} | {len(ch['sections'])}بخش {ncl}بند" + (f"  ⚠کم‌متن:{','.join(empt)}" if empt else ""))
    return book

def main():
    which = []
    reg = False
    for a in sys.argv[1:]:
        if a == "--reg":
            reg = True
        else:
            which.append(int(a))
    if not which:
        which = [3, 4, 5, 6, 7, 8]
    sys.path.insert(0, ROOT + "/scripts")
    from mabhas368_toc import CONFIGS
    try:
        from mabhas368_toc2 import CONFIGS2
        CONFIGS.update(CONFIGS2)
    except ImportError:
        pass
    books = {}
    for n in which:
        book = run_book(CONFIGS[n])
        books[n] = book
        out = f"{DB}/mabhas{n}-structure.json"
        json.dump(book, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.makedirs(PUB, exist_ok=True)
        shutil.copy(out, f"{PUB}/mabhas{n}-structure.json")
        print(f"  ✓ {out} + public/data copy")
    if reg:
        regs = json.load(open(f"{DB}/regulations.json", encoding="utf-8"))
        for n in which:
            flat = []
            for ch in books[n]["chapters"]:
                for s in ch["sections"]:
                    for c in s["clauses"]:
                        text = c["text"]
                        for x in c.get("notes", []):
                            text += f"\n{x['code']}: {x['text']}" if x.get("code") else f"\n{x['text']}"
                        flat.append({"id": c["id"], "band": c["code"], "title": c["title"],
                                     "page": c.get("page"), "line": None, "text": text})
            old = len(regs[str(n)])
            regs[str(n)] = flat
            print(f"  ✓ regulations.json['{n}']: {old} بند قدیمی → {len(flat)} بند ساختاریافته")
        ids = [b["id"] for v in regs.values() for b in v]
        assert len(ids) == len(set(ids)), "duplicate band ids!"
        json.dump(regs, open(f"{DB}/regulations.json", "w", encoding="utf-8"), ensure_ascii=False)
        content = json.load(open(f"{DB}/content.json", encoding="utf-8"))
        content["stats"]["regulationBandTexts"] = sum(len(v) for v in regs.values())
        json.dump(content, open(f"{DB}/content.json", "w", encoding="utf-8"), ensure_ascii=False)
        print(f"  ✓ stats.regulationBandTexts = {content['stats']['regulationBandTexts']}")

if __name__ == "__main__":
    main()
