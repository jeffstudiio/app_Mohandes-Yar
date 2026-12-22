# -*- coding: utf-8 -*-
"""کاندیدهای لنگر برای بخش‌های مکان‌یابی‌نشده — درون پنجرهٔ فصلِ درست (با chAnchors).
برای هر بخشِ گم‌شده: خطوط سربرگ‌نما (≤۱۰۰ نویسه) با شباهت عنوان ≥0.40 مرتب بر اساس شباهت و نزدیکی."""
import re, sys
sys.path.insert(0, "/home/z/my-project/scripts")
from difflib import SequenceMatcher
from mabhas917_build import norm, filter_lines, locate_body, line_code, code_tail, title_sim, flat_sections, FULL
import mabhas917_toc910 as T910

def load(num):
    for mod, attr in (("mabhas917_toc910", "CONFIGS910"), ("mabhas917_toc1114", "CONFIGS1114"), ("mabhas917_toc1517", "CONFIGS1517")):
        try:
            m = __import__(mod)
            d = getattr(m, attr)
            if num in d:
                return d[num]
        except ImportError:
            pass
    raise SystemExit(f"no config {num}")

def chapter_starts(cfg, kept, lines, start):
    raw = cfg["_raw_lines"]
    rn = cfg.get("_raw_norm") or [norm(l) for l in raw]
    cfg["_raw_norm"] = rn
    starts = {}
    cursor = start
    for ch in cfg["chapters"]:
        anc = cfg.get("chAnchors", {}).get(ch["code"])
        if anc:
            anc_n = norm(anc)
            k = next((i for i in range(cursor, len(raw)) if anc_n in rn[i]), None)
            starts[ch["code"]] = kept_index_of_raw(kept, k) if k is not None else None
            if k is not None:
                cursor = k + 1
    return starts

def kept_index_of_raw(kept, raw_idx):
    for k, (ri, _) in enumerate(kept):
        if ri >= raw_idx:
            return k
    return len(kept)

def main():
    num = int(sys.argv[1])
    cfg = load(num)
    raw = open(f"{FULL}/mabhas-{num:02d}-fulltext.txt", encoding="utf-8").read().split("\n")
    cfg["_raw_lines"] = raw
    kept = filter_lines(raw, cfg)
    cfg["_kept"] = kept
    lines = [l for _, l in kept]
    cfg["_norm"] = [norm(l) for l in lines]
    rs = locate_body(raw, cfg["anchor"])
    start = next((k for k, (ri, _) in enumerate(kept) if ri >= rs), len(lines))
    cfg["_body_start"] = start
    ch_starts = chapter_starts(cfg, kept, lines, start)
    chs = cfg["chapters"]
    # موقعیت بخش‌های پیداشته با مکان‌یاب اصلی (برای مرزبندی cursor)
    flat, sec_starts, _ = assign_with_chapters(cfg, lines, start, ch_starts)
    for i, ch in enumerate(chs):
        lo = ch_starts.get(ch["code"])
        if lo is None:
            continue
        hi = len(lines)
        for j in range(i + 1, len(chs)):
            if ch_starts.get(chs[j]["code"]) is not None:
                hi = ch_starts[chs[j]["code"]]
                break
        for s in ch.get("sections", []):
            if sec_starts.get(s["code"]) is not None:
                continue
            tnorm = norm(s["title"])[:50]
            cands = []
            cursor = max(lo, sec_bounds.get(s["code"], lo) if False else lo)
            for k in range(lo, hi):
                n = cfg["_norm"][k]
                if not n or len(n) > 100 or len(n) < 6:
                    continue
                tail = code_tail(n) if line_code(n) else re.sub(r"^[\d\s\-–—.:،؛()]+", "", n)
                ts = SequenceMatcher(None, tail[:50], tnorm).ratio()
                if ts >= 0.40:
                    cands.append((k, ts, n[:70]))
            cands.sort(key=lambda x: -x[1])
            print(f"── {s['code']} «{s['title']}» [ch {ch['code']} window {lo}-{hi}]")
            for k, ts, t in cands[:4]:
                print(f"   L{k} raw{kept[k][0]} ts={ts:.2f} {t}")

def assign_with_chapters(cfg, lines, start, ch_starts):
    """برآورد موقعیت بخش‌های پیداشته — همان منطق فاز ۲ build (برای مرزبندی)."""
    from mabhas917_build import _dig_subseq, canon_code
    conf = set(cfg.get("confusion", ""))
    gate = bool(cfg.get("gateTitles"))
    cache_c = [line_code(l) for l in lines]
    starts = {}
    for i, ch in enumerate(cfg["chapters"]):
        lo = ch_starts.get(ch["code"])
        if lo is None:
            lo = start
        hi = len(lines)
        for j in range(i + 1, len(cfg["chapters"])):
            st2 = ch_starts.get(cfg["chapters"][j]["code"])
            if st2 is not None:
                hi = st2
                break
        pos = lo
        for s in ch.get("sections", []):
            scode = tuple(int(x) for x in s["code"].split("-"))
            cexp = canon_code(scode, conf)
            expd = "".join(str(x) for x in scode)
            manual = norm(cfg.get("secAnchors", {}).get(s["code"])) if cfg.get("secAnchors", {}).get(s["code"]) else None
            found = None
            k = pos
            while k < hi:
                if manual and manual in cfg["_norm"][k]:
                    found = k; break
                c = cache_c[k]
                if c and len(c) == len(scode) and canon_code(c, conf) == cexp:
                    ts = title_sim(code_tail(lines[k])[:120], s["title"][:120])
                    if (not gate) or ts >= 0.55:
                        found = k; break
                if c and c[0] == scode[0] and _dig_subseq("".join(str(x) for x in c), expd, cfg.get("confusion", "")):
                    ts2 = title_sim(code_tail(lines[k])[:120], s["title"][:120])
                    if ts2 >= 0.72 and len(cfg["_norm"][k]) <= 95:
                        found = k; break
                k += 1
            starts[s["code"]] = found
            if found is not None:
                pos = found + 1
    return None, starts, None

if __name__ == "__main__":
    main()
