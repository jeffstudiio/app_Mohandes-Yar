# -*- coding: utf-8 -*-
"""مهندس‌یار V3.6.0 — ساخت کتابِ ساختاریافتهٔ مبحث‌های ۱۸ تا ۲۳ + سه راهنما (E1-E3).

برگرفته از موتور تست‌شدهٔ V3.5.0 (mabhas917_build.py) با تازه‌های این نسخه:
  • fullFile: مسیر فایل متن کامل (راهنماها guide-eN-fulltext.txt)
  • reverseCode: ترمیم کدهای بندِ معکوس‌شدهٔ OCR (مبحث ۱۹ — کد با «19» تمام می‌شود)
  • prefix/outFile: idها و نام خروجی مستقل برای راهنماها (guide-e1-structure.json …)
  • noRefs: غیرفعال‌سازی استخراج ارجاع بند برای راهنماها
"""
import json, re, sys, os, shutil
from difflib import SequenceMatcher

ROOT = "/home/z/my-project"
FULL = f"{ROOT}/data/mabhas-batch3"
DB = f"{ROOT}/db"
PUB = f"{ROOT}/public/data"

# ترمیم کد معکوس OCR — فقط وقتی cfg کتاب «reverseCode» دارد (مبحث ۱۹)
_REVERSE_BOOK = 0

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
    if _REVERSE_BOOK and parts and parts[-1] == _REVERSE_BOOK:
        parts = parts[::-1]  # «1-1-2-19» ← «19-2-1-1» معکوس‌شدهٔ OCR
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

def kept_index_of_raw(kept, raw_idx):
    """نزدیک‌ترین ایندکس در خطوط نگه‌داشته‌شده به یک ایندکس خام."""
    for k, (ri, _) in enumerate(kept):
        if ri >= raw_idx:
            return k
    return len(kept)

def flat_sections(cfg):
    flat = []
    for ch in cfg["chapters"]:
        if ch.get("sections"):
            for s in ch["sections"]:
                flat.append((ch, s))
        else:
            flat.append((ch, {"code": ch["code"], "title": ch["title"], "synthetic": True}))
    return flat

def _dig_subseq(seq: str, exp: str, conf: str = "") -> bool:
    """تطبیق توالی ارقامِ کدِ خوانده‌شده با کدِ موردانتظار:
    • seq بلندتر یا هم‌طول: exp باید زیردنبالهٔ کامل seq باشد (ارقام اضافیِ OCR مجاز).
    • seq کوتاه‌تر (رقمِ جاافتاده): seq باید زیردنبالهٔ کامل exp باشد با حداکثر یک رقم جاافتادگی.
    • رقم‌های داخل کلاس گیج‌شدگی (conf) مثل wildcard عمل می‌کنند.
    آستانهٔ شل، مثبت کاذب می‌سازد (مثل ۹-۱۷-۱۹ برای ۹-۱۱-۱) — برای همین دو شاخهٔ سخت است."""
    wild = set(conf)

    def subseq_with_wild(s: str, e: str) -> int:
        """s زیردنبالهٔ e — فقط رقم‌های نامعتبر بدنه (s) wildcard اند؛ رقم مرجع (e) معتبر است."""
        it = iter(e)
        hits = 0
        for ch in s:
            found = False
            for c in it:
                if c == ch or (ch in wild):
                    found = True
                    break
            if not found:
                break
            hits += 1
        return hits

    if len(seq) >= len(exp):
        return subseq_with_wild(exp, seq) == len(exp)
    return subseq_with_wild(seq, exp) == len(seq) and len(seq) >= len(exp) - 1


def _code_candidates(cache_c, lines, lo, hi, scode, conf):
    """خطوطی که کدشان با scode سازگار است — exact / dig-path."""
    exp_digits = "".join(str(x) for x in scode)
    out = []
    for k in range(lo, min(hi, len(lines))):
        c = cache_c[k]
        if not c:
            continue
        cstr = "".join(str(x) for x in c)
        exact = len(c) == len(scode) and canon_code(c, set(conf)) == canon_code(scode, set(conf))
        dig = c[0] == scode[0] and _dig_subseq(cstr, exp_digits, conf)
        if exact or dig:
            out.append((k, "exact" if exact else "dig"))
    return out


def assign_sections(lines, start, cfg):
    """مکان‌یابی فصل‌آگاه (chapter-aware):
    فاز ۱ — سربرگ هر فصل (کد ۲قسمتی): تطبیق دقیق/canon؛ برای فصل‌های باقی‌مانده مسیر dig + شباهت عنوان بالا،
            درون پنجرهٔ بین فصل‌های قطعیِ قبل و بعد (جلوی آبشار خطا را می‌گیرد).
    فاز ۲ — بخش‌های هر فصل فقط درون پنجرهٔ فصل خودش: exact/canon → dig بازیابی → عنوان‌تنها (کدِ خراب با ارقامِ
            حداکثر دو جاافتاده در ابتدای خط + شباهت عنوان بالا + خط سربرگ‌نما + پیشروی یکنوا).
    هیچ بخشی از فصل دیگر نمی‌تواند مبنای تخصیص شود — ریشه‌کنی مثبت کاذب بین‌فصلی."""
    conf = set(cfg.get("confusion", ""))
    gate = bool(cfg.get("gateTitles"))
    cache_n = cfg.get("_norm") or [norm(l) for l in lines]
    cache_c = [line_code(l) for l in lines]
    chapters = cfg["chapters"]
    flat = flat_sections(cfg)

    # ── فاز ۰: لنگرهای دستی فصل (chAnchors) — عین سربرگ بدنه؛ ترتیبی و یکنوا ──
    ch_starts = {}
    cursor = start
    raw = cfg.get("_raw_lines") or []
    cache_raw_norm = cfg.get("_raw_norm") or [norm(l) for l in raw]
    cfg["_raw_norm"] = cache_raw_norm
    kept = cfg.get("_kept") or []
    ch_anchors = cfg.get("chAnchors", {})
    ch_ranges = cfg.get("chRanges", {})
    chs_num = [(ch, tuple(int(x) for x in ch["code"].split("-")) if ch["code"].replace("-", "").isdigit() else None) for ch in chapters]
    for ch, code in chs_num:
        if ch["code"] in ch_ranges:
            ch_starts[ch["code"]] = kept_index_of_raw(kept, ch_ranges[ch["code"]][0])
    if ch_anchors:
        raw_cursor = kept[start][0] if start < len(kept) else len(raw)
        for ch, code in chs_num:
            anc = ch_anchors.get(ch["code"])
            if anc:
                anc_n = norm(anc)
                k = next((i for i in range(raw_cursor, len(raw)) if anc_n in cache_raw_norm[i]), None)
                if k is None:
                    print(f"  ⚠ chAnchor یافت نشد: {ch['code']} «{anc}»")
                    ch_starts[ch["code"]] = None
                else:
                    ch_starts[ch["code"]] = kept_index_of_raw(kept, k)
                    raw_cursor = k + 1
            else:
                ch_starts[ch["code"]] = None
        cursor = start

    # ── فاز ۱: سربرگ فصل‌ها (فقط برای فصل‌های بدون chAnchor/chRange؛ لنگرهای دستی بازنویسی نمی‌شوند) ──
    for i, (ch, code) in enumerate(chs_num):
        if ch_starts.get(ch["code"]) is not None and (ch_anchors.get(ch["code"]) or ch["code"] in ch_ranges):
            cursor = max(cursor, ch_starts[ch["code"]] + 1)
            continue
        if code is None or ch.get("sections") is None and ch.get("syntheticRange"):
            ch_starts[ch["code"]] = None
            continue
        cexp = canon_code(code, conf)
        expd = "".join(str(x) for x in code)
        title = ch["title"]
        later_canons = [canon_code(code2, conf) for c2, code2 in chs_num[i + 1:] if code2]
        found = None
        k = cursor
        # سربرگ قطعی (canon) — کل بدنه جلوتر از cursor جست‌وجو می‌شود؛ گیت عنوانِ ملایم
        # جلوی گرفتنِ ارجاع‌های درون‌متنی با کد ۲قسمتیِ فصل را می‌گیرد (مثل «17-7 قطر لوله رابط…»)
        while k < len(lines):
            c = cache_c[k]
            if c and len(c) == len(code) and canon_code(c, conf) == cexp:
                ts = title_sim(code_tail(lines[k])[:120], title[:120])
                if (not gate) or ts >= 0.35:
                    found = k
                    break
            k += 1
        if found is None:
            # مسیر بازیابی: کد خراب + عنوان درست + خط سربرگ‌نما — با گاردِ «این خط سربرگ قطعیِ فصلِ بعدی نیست»
            k = cursor
            while k < len(lines):
                c = cache_c[k]
                if c and len(c) == len(code) and any(canon_code(c, conf) == lc for lc in later_canons):
                    k += 1
                    continue  # سربرگ قطعیِ فصل دیگری است — جا نمی‌زنیم
                if c and c[0] == code[0] and _dig_subseq("".join(str(x) for x in c), expd, cfg.get("confusion", "")):
                    ts = title_sim(code_tail(lines[k])[:120], title[:120])
                    if ts >= 0.72 and len(cache_n[k]) <= 100:
                        found = k
                        break
                k += 1
        if found is not None:
            ch_starts[ch["code"]] = found
            cursor = found + 1
    # فصل‌های هنوز بدون شروع: حدس از همسایه‌ها (بین سربرگ قبل و بعد)
    known = [(i, ch_starts[c["code"]]) for i, c in enumerate(chapters) if ch_starts.get(c["code"]) is not None]
    for i, c in enumerate(chapters):
        if ch_starts.get(c["code"]) is None:
            prev_st = max((st for j, st in known if j < i), default=start)
            ch_starts[c["code"]] = prev_st  # فصل بدون سربرگ قابل‌تشخیص — از انتهای فصل قبلی

    # ── فاز ۲: بخش‌ها درون پنجرهٔ فصل ──
    starts = {}
    for i, ch in enumerate(chapters):
        lo = ch_starts[ch["code"]]
        hi = len(lines)
        for j in range(i + 1, len(chapters)):
            st2 = ch_starts[chapters[j]["code"]]
            if st2 is not None:
                hi = st2
                break
        if lo is None:
            lo = start
        pos = lo
        for ch2, s in flat:
            if ch2["code"] != ch["code"] or s.get("synthetic"):
                continue
            scode = tuple(int(x) for x in s["code"].split("-"))
            cexp = canon_code(scode, conf)
            expd = "".join(str(x) for x in scode)
            manual = cfg.get("secAnchors", {}).get(s["code"])
            manual = norm(manual) if manual else None
            alts = {tuple(a) if isinstance(a, tuple) else tuple(int(y) for y in a.split("-")) for a in cfg.get("altCodes", {}).get(s["code"], [])}
            found = None
            k = pos
            _dbg = os.environ.get("MHY_SECDEBUG") == s["code"]
            if _dbg:
                print(f"    [dbg {s['code']}] window kept {pos}..{hi} (raw {kept[pos][0] if pos < len(kept) else '?'}..{kept[hi][0] if hi < len(kept) else '?'})")
            while k < hi:
                if manual and manual in cache_n[k]:
                    found = k
                    break
                c = cache_c[k]
                if _dbg and c and len(c) >= 2:
                    print(f"      k={k} raw{kept[k][0]} c={c} tail={code_tail(lines[k])[:40]!r}")
                if c and (len(c) == len(scode) or tuple(c) in alts):
                    ts = title_sim(code_tail(lines[k])[:120], s["title"][:120])
                    if tuple(c) in alts:
                        if ts >= 0.55:
                            found = k
                            break
                    elif canon_code(c, conf) == cexp:
                        if (not gate) or ts >= 0.55:
                            found = k
                            break
                # مسیر بازیابی کد خراب (درون پنجرهٔ فصل — امن)
                if found is None and c:
                    cstr = "".join(str(x) for x in c)
                    if c[0] == scode[0] and _dig_subseq(cstr, expd, cfg.get("confusion", "")):
                        ts2 = title_sim(code_tail(lines[k])[:120], s["title"][:120])
                        if ts2 >= 0.72 and len(cache_n[k]) <= 95:
                            found = k
                            break
                k += 1
            # مسیر عنوان‌تنها: کدِ نیمه‌سازگار در ابتدای خط + شباهت عنوان بالا (درون پنجرهٔ فصل)
            if found is None:
                k = pos
                while k < hi:
                    if manual and manual in cache_n[k]:
                        found = k
                        break
                    n = cache_n[k]
                    head = n[:20]
                    dseq = "".join(re.findall(r"\d", head))
                    ts3 = title_sim(code_tail(lines[k])[:120], s["title"][:120])
                    if ts3 >= 0.85 and len(n) <= 95 and dseq:
                        it = iter(dseq)
                        hits = sum(1 for x in expd if x in it)
                        if hits == len(expd) and dseq[0] == expd[0]:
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
    # بازهٔ هر فصل (برای فصل‌های بدون بخش شماره‌دار مثل ۱۳-۱ مبانی عمومی)
    ch_windows = {}
    ch_list = [c for c in chapters]
    for i, c in enumerate(ch_list):
        lo = ch_starts.get(c["code"])
        hi = len(lines)
        for j in range(i + 1, len(ch_list)):
            st2 = ch_starts.get(ch_list[j]["code"])
            if st2 is not None:
                hi = st2
                break
        if lo is None:
            lo = start
        ch_windows[c["code"]] = (lo, min(hi, end) if hi >= end else hi)
    return flat, starts, ranges, ch_windows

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
            if sch.get("splitTerms"):
                n0 = norm(l)
                if DEF_TERM_RE.match(n0) and len(n0) > 25 and n0 not in cfg.get("_headers", set()):
                    term, _, body = n0.partition(":")
                    term = re.sub(r"^[\d\-.\s]+", "", term).strip() or term.strip()
                    cur = {"code": "-".join(str(x) for x in sparts), "title": term[:70],
                           "text": [body.strip()] if body.strip() else [], "page": None}
                    clauses.append(cur)
                    continue
            (cur["text"].append(l) if cur else preamble.append(l))
            continue
        tail = code_tail(l)
        trail = tuple(c[d:])
        cand = sparts + trail
        ok = all(str(t).isdigit() for t in trail)
        if ok and any(tail.startswith(w) for w in CONNECTORS):
            # ارجاع درون‌متنی با کد آغازین رد می‌شود؛ اما ادامهٔ یکنوای ترتیب بند واقعی است
            seq_ok = prev is None or (
                (len(cand) == len(prev) and cand[:-1] == prev[:-1] and cand[-1] == prev[-1] + 1)
                or (len(cand) > len(prev) and cand[:len(prev)] == prev and trail[-1] == 1))
            ok = bool(seq_ok)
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
                if exp <= last <= exp + int(cfg.get("gapTol", 1)) - 1:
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

def band_refs(text, book_num, self_code, cfg=None):
    if cfg and cfg.get("noRefs"):
        return []
    refs = set()
    t = norm(text)
    for m in re.finditer(r"(?:بند|جدول|فصل)\s*(\d+(?:-\d+){1,4})\b", t):
        r = m.group(1)
        if r.startswith(str(book_num) + "-") and r != self_code and len(r.split("-")) <= 5:
            refs.add(r)
    return sorted(refs)[:6]

DEF_TERM_RE = re.compile(r"^[^:؛،.]{2,42}:\s+\S")

def build_synthetic(cfg, ch, lines, pages, lo=None, hi=None):
    """فصل بدون بخش شماره‌دار (تعاریف مبحث ۱۰، تعاریف مبحث ۱۷) — بازهٔ اعلامی یا پنجرهٔ فصل."""
    raw = cfg.get("_raw_lines")
    kept = cfg["_kept"]
    if ch.get("syntheticRange"):
        lo_raw, hi_raw = ch["syntheticRange"]
        lo = kept_index_of_raw(kept, lo_raw)
        hi = kept_index_of_raw(kept, hi_raw)
    if lo is None or hi is None or hi <= lo:
        return {"id": f"{cfg['_px']}-ch-{ch['code']}", "code": ch["code"], "title": ch["title"],
                "sections": [{"id": f"{cfg['_px']}-sec-{ch['code']}", "code": ch["code"], "title": ch["title"], "clauses": []}]}, 0
    clauses = []
    if ch.get("syntheticSplit"):
        cur = None
        for l in lines[lo:hi]:
            n = norm(l)
            if DEF_TERM_RE.match(n) and len(n) > 25:
                term, _, body = n.partition(":")
                cur = {"code": ch["code"], "title": term.strip(), "text": body.strip(), "page": None}
                clauses.append(cur)
            elif cur is not None and n:
                cur["text"] += "\n" + n
    if not clauses:
        body_txt = "\n".join(x.strip() for x in lines[lo:hi] if norm(x))
        clauses = [{"code": ch["code"], "title": ch["title"], "text": body_txt, "page": None}]
    for ci, c in enumerate(clauses):
        extract_notes(c)
        tip = cfg.get("examTips", {}).get(ch["code"]) if ci == 0 else None
        if tip:
            c["examTip"] = tip
            c["isHighYield"] = True
        c.pop("page", None)
        c["id"] = None
    sec_out = {"id": f"{cfg['_px']}-sec-{ch['code']}", "code": ch["code"], "title": ch["title"], "clauses": clauses}
    ch_out = {"id": f"{cfg['_px']}-ch-{ch['code']}", "code": ch["code"], "title": ch["title"], "sections": [sec_out]}
    return ch_out, len(clauses)

def build_book(cfg, flat, starts, ranges, lines, pages, ch_windows=None):
    used = set()
    book_chapters = []
    tot = 0
    for ch, s in flat:
        if s.get("synthetic") or not s["code"].replace("-", "").isdigit():
            if ch.get("syntheticRange") or ch.get("syntheticSplit"):
                ch_out, n = build_synthetic(cfg, ch, lines, pages, *(ch_windows.get(ch["code"], (None, None))))
            elif ch_windows and ch["code"].replace("-", "").isdigit():
                # فصل بدون بخش شماره‌دار با کد عددی (مثل ۱۳-۱ مبانی عمومی) — کل متن فصل → تفکیک بند با کد فصل
                lo, hi = ch_windows.get(ch["code"], (None, None))
                if lo is not None and hi is not None and hi > lo:
                    preamble, clauses = split_clauses(lines, lo, hi, {"code": ch["code"], "title": ch["title"]}, cfg, used)
                    if not clauses:
                        body_txt = "\n".join(x.strip() for x in lines[lo:hi] if norm(x))
                        clauses = [{"code": ch["code"], "title": ch["title"], "text": body_txt, "page": None}]
                    for ci, c in enumerate(clauses):
                        if isinstance(c["text"], list):
                            c["text"] = "\n".join(x.strip() for x in c["text"] if norm(x)).strip()
                        extract_notes(c)
                        tip = cfg.get("examTips", {}).get(ch["code"]) if ci == 0 else None
                        if tip:
                            c["examTip"] = tip
                            c["isHighYield"] = True
                        refs = band_refs(c["text"] + " " + " ".join(nn["text"] for nn in c.get("notes", [])), cfg["num"], c["code"], cfg)
                        if refs:
                            c["bandRefs"] = refs
                        c.pop("page", None)
                        c["id"] = None
                        tot += 1
                    sec_out = {"id": f"{cfg['_px']}-sec-{ch['code']}", "code": ch["code"], "title": ch["title"], "clauses": clauses}
                    ch_out = {"id": f"{cfg['_px']}-ch-{ch['code']}", "code": ch["code"], "title": ch["title"], "sections": [sec_out]}
                    book_chapters.append(ch_out)
                    continue
                else:
                    ch_out, n = build_synthetic(cfg, ch, lines, pages)
            else:
                ch_out, n = build_synthetic(cfg, ch, lines, pages)
            book_chapters.append(ch_out)
            tot += n
            continue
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
            refs = band_refs(c["text"] + " " + " ".join(n["text"] for n in c.get("notes", [])), cfg["num"], c["code"], cfg)
            if refs:
                c["bandRefs"] = refs
            if re.search(r"تعاریف|تعریف", s["title"]) and len(c["code"].split("-")) > len(s["code"].split("-")) and c["code"] != s["code"]:
                c["kind"] = "definition"
            if not c.get("page"):
                c.pop("page", None)
            c["id"] = None
            tot += 1
        sec_out = {"id": f"{cfg['_px']}-sec-{s['code']}", "code": s["code"], "title": s["title"], "clauses": clauses}
        target = next((x for x in book_chapters if x["code"] == ch["code"]), None)
        if target is None:
            target = {"id": f"{cfg['_px']}-ch-{ch['code']}", "code": ch["code"], "title": ch["title"], "sections": []}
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
    """بازهٔ متن برای بخش‌های هم‌کد با فصل — با صفحهٔ رسمی فصل در اسکلت (از بدنه جست‌وجو می‌شود)."""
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
    lo = next((i for i, p in enumerate(pages) if i >= cfg.get("_body_start", 0) and p is not None and p >= chp), None)
    hi = next((i for i, p in enumerate(pages) if i >= cfg.get("_body_start", 0) and p is not None and p >= nxt), None)
    if lo is None:
        return None
    return (lo, hi if hi else len(pages))

def book_end_from_appendices(cfg, lines, last_start):
    """انتهای متن اصلی = نخستین پیوستِ واقعی بعد از آخرین بخش (appRange مقدم بر anchor)."""
    body_start = cfg["_body_start"]
    kept = cfg.get("_kept") or []
    ends = []
    for a in cfg.get("appendices", []):
        pos = None
        if a.get("appRange"):
            pos = kept_index_of_raw(kept, a["appRange"][0])
        else:
            anchor = a.get("anchor") or cfg.get("appAnchors", {}).get(a["code"])
            if anchor:
                anc_n = norm(anchor)
                for k in range(body_start, len(lines)):
                    if anc_n in norm(lines[k]):
                        pos = k
                        break
        if pos is not None and pos > last_start:
            ends.append(pos)
    return min(ends) if ends else len(lines)

def build_appendices(cfg, lines, sec_starts):
    out = []
    specs = cfg.get("appendices", [])
    body_start = cfg["_body_start"]
    for i, a in enumerate(specs):
        if a.get("type") == "table":
            out.append({"id": f"{cfg['_px']}-appx-{len(out)+1}", "code": a["code"], "title": a["title"], "type": "table",
                        "columns": a["columns"], "rows": a["rows"], **({"footnote": a["footnote"]} if a.get("footnote") else {})})
            continue
        if a.get("appRange"):
            st = kept_index_of_raw(cfg["_kept"], a["appRange"][0])
            hi = kept_index_of_raw(cfg["_kept"], a["appRange"][1])
        else:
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
        if st is None or st >= len(lines):
            print(f"  ⚠ پیوست یافت نشد: {a['code']}")
            continue
        if not a.get("appRange"):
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
                # پیوست میانی تا شروعِ نخستین بخش بعدی محدود شود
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
        out.append({"id": f"{cfg['_px']}-appx-{len(out)+1}", "code": a["code"], "title": a["title"], "type": "forms",
                    "groups": [{"title": "متن پیوست — عین کتاب", "items": items}]})
    return out

def run_book(cfg):
    globals()["_REVERSE_BOOK"] = int(cfg.get("reverseCode", 0) or 0)
    cfg["_px"] = cfg.get("prefix") or f"m{cfg['num']}"
    src = cfg.get("fullFile") or f"{FULL}/mabhas-{cfg['num']:02d}-fulltext.txt"
    raw = open(src, encoding="utf-8").read().split("\n")
    cfg["_raw_lines"] = raw
    kept = filter_lines(raw, cfg)
    cfg["_kept"] = kept
    lines = [l for _, l in kept]
    cfg["_norm"] = [norm(l) for l in lines]
    pages_all = build_pages(raw)
    pages = [pages_all[i] for i, _ in kept]
    raw_start = locate_body(raw, cfg["anchor"])
    start = next((k for k, (ri, _) in enumerate(kept) if ri >= raw_start), len(lines))
    cfg["_body_start"] = start
    cfg["_headers"] = header_set(cfg)
    flat, starts, ranges, ch_windows = assign_sections(lines, start, cfg)
    # گزارش پنجرهٔ فصل‌ها (raw index + متن سربرگ) برای عیب‌یابی لنگرها
    if os.environ.get("MHY_CHDEBUG"):
        chs_dbg = cfg["chapters"]
        rn = cfg.get("_raw_norm") or [norm(l) for l in raw]
        cursor = start
        for ch in chs_dbg:
            anc = cfg.get("chAnchors", {}).get(ch["code"])
            if anc:
                anc_n = norm(anc)
                k = next((i for i in range(cursor, len(raw)) if anc_n in rn[i]), None)
                print(f"    ch {ch['code']:>6} raw{k if k is not None else '?':>6} «{rn[k][:50] if k is not None else ''}»")
                if k is not None:
                    cursor = k + 1
    chapters, tot = build_book(cfg, flat, starts, ranges, lines, pages, ch_windows)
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
        print(f"  فصل {ch['code']:>8} | {ch['title'][:36]:<38} | {len(ch['sections'])}بخش {ncl}بند" + (f"  ⚠کم‌متن:{','.join(empt)}" if empt else ""))
    return book

def main():
    which, reg = [], False
    for a in sys.argv[1:]:
        if a == "--reg":
            reg = True
        else:
            which.append(a)
    if not which:
        which = [18, 19, 20, 21, 22, 23, "e1", "e2", "e3"]
    sys.path.insert(0, ROOT + "/scripts")
    CONFIGS = {}
    from mabhas1823_toc import CONFIGS1823
    CONFIGS.update(CONFIGS1823)
    try:
        from guides_toc import CONFIGS_GUIDES
        CONFIGS.update(CONFIGS_GUIDES)
    except ImportError:
        pass
    books = {}
    for n in which:
        key = int(n) if str(n).isdigit() else n
        if key not in CONFIGS:
            print(f"! کانفیگ «{n}» هنوز نوشته نشده — رد شد")
            continue
        cfg = CONFIGS[key]
        book = run_book(cfg)
        books[key] = book
        out = cfg.get("outFile") or f"{DB}/mabhas{n}-structure.json"
        json.dump(book, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.makedirs(PUB, exist_ok=True)
        shutil.copy(out, f"{PUB}/{os.path.basename(out)}")
        print(f"  ✓ {out} + public/data copy")
    if reg:
        regs = json.load(open(f"{DB}/regulations.json", encoding="utf-8"))
        for n in which:
            key = int(n) if str(n).isdigit() else n
            if key not in books:
                continue
            flat = []
            for ch in books[key]["chapters"]:
                for s in ch["sections"]:
                    for c in s["clauses"]:
                        text = c["text"]
                        for x in c.get("notes", []):
                            text += f"\n{x['code']}: {x['text']}" if x.get("code") else f"\n{x['text']}"
                        flat.append({"id": c["id"], "band": c["code"], "title": c["title"],
                                     "page": c.get("page"), "line": None, "text": text})
            old = len(regs[str(key)])
            regs[str(key)] = flat
            print(f"  ✓ regulations.json['{key}']: {old} بند قدیمی → {len(flat)} بند ساختاریافته")
        ids = [b["id"] for v in regs.values() for b in v]
        assert len(ids) == len(set(ids)), "duplicate band ids!"
        json.dump(regs, open(f"{DB}/regulations.json", "w", encoding="utf-8"), ensure_ascii=False)
        content = json.load(open(f"{DB}/content.json", encoding="utf-8"))
        content["stats"]["regulationBandTexts"] = sum(len(v) for v in regs.values())
        json.dump(content, open(f"{DB}/content.json", "w", encoding="utf-8"), ensure_ascii=False)
        print(f"  ✓ stats.regulationBandTexts = {content['stats']['regulationBandTexts']}")

if __name__ == "__main__":
    main()
