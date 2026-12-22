# -*- coding: utf-8 -*-
"""ابزار تولید secAnchors (نسخهٔ سخت‌گیرانه) برای بخش‌های مکان‌یابی‌نشدهٔ مبحث‌های ۹ تا ۱۷.
قواعد:
  • کد بخش باید در ۱۴ نویسهٔ اول خط بیاید: توالی ارقامِ کد زیردنبالهٔ ارقامِ آن ناحیه،
    با حداکثر یک رقم جاافتاده و بدون رقم مزاحم پیش از رقم نخستِ کد.
  • شباهت عنوان tail با عنوان بخش ≥ 0.30 (یا خطِ کوتاهِ شبیه سربرگ).
  • انتساب حریصانه و یکنوا: هر لنگر باید بعد از لنگر بخش قبلی بیاید.
خروجی: dict secAnchors آمادهٔ درج در کانفیگ + گزارش کاندیدها برای بازبینی."""
import re, sys, json
sys.path.insert(0, "/home/z/my-project/scripts")
from difflib import SequenceMatcher
from mabhas917_build import (norm, filter_lines, locate_body, flat_sections,
                             assign_sections, FULL)

def dig_subseq(seq: str, exp: str) -> bool:
    """exp زیردنبالهٔ seq با حداکثر یک رقم جاافتاده؛ ارقام اضافی فقط داخل/انتها مجاز."""
    it = iter(seq)
    hits = 0
    for ch in exp:
        found = False
        for c in it:
            if c == ch:
                found = True
                break
        if not found:
            break
        hits += 1
    return hits >= len(exp) - 1

def candidates(cfg, lines, lo, hi, exp, title):
    out = []
    tnorm = norm(title)[:44]
    for k in range(lo, min(hi, len(lines))):
        n = cfg["_norm"][k]
        if len(n) < 5:
            continue
        head = n[:14]
        dseq = "".join(re.findall(r"\d", head))
        if not dig_subseq(dseq, exp):
            continue
        tail = re.sub(r"^[\d\s\-–—.:،؛()]+", "", n)
        ts = SequenceMatcher(None, tail[:44], tnorm).ratio()
        header_like = len(n) <= 95
        if ts >= 0.30 or (header_like and ts >= 0.20):
            out.append((k, ts, tail[:48], len(n)))
    return out

def gen_anchors(num: int, verbose: bool = False):
    cfg = None
    for key, mod in (("910", "mabhas917_toc910"), ("1114", "mabhas917_toc1114"), ("1517", "mabhas917_toc1517")):
        try:
            m = __import__(mod)
            d = getattr(m, f"CONFIGS{key}")
            if num in d:
                cfg = d[num]
                break
        except ImportError:
            pass
    if cfg is None:
        raise SystemExit(f"no config for {num}")
    raw = open(f"{FULL}/mabhas-{num:02d}-fulltext.txt", encoding="utf-8").read().split("\n")
    cfg["_raw_lines"] = raw
    kept = filter_lines(raw, cfg)
    cfg["_kept"] = kept
    lines = [l for _, l in kept]
    cfg["_norm"] = [norm(l) for l in lines]
    rs = locate_body(raw, cfg["anchor"])
    start = next((k for k, (ri, _) in enumerate(kept) if ri >= rs), len(lines))
    cfg["_body_start"] = start
    cfg["_headers"] = set()
    flat, starts, ranges = assign_sections(lines, start, cfg)
    ordered = [(s["code"], starts.get(s["code"]), s["title"]) for ch, s in flat if not s.get("synthetic")]
    missing = [o for o in ordered if o[1] is None]
    if not missing:
        print(f"m{num}: همهٔ بخش‌ها مکان‌یابی شدند ✓")
        return
    anchors = {}
    cursor = start
    for idx, (code, _, title) in enumerate(ordered):
        if code not in [c for c, _, _ in missing]:
            if starts.get(code) is not None:
                cursor = max(cursor, starts[code])
            continue
        exp = code.replace("-", "")
        # پنجره: از cursor تا شروعِ نخستین بخش پیداشتهٔ بعدی
        nxt = None
        for c2, st2, _ in ordered:
            if st2 is not None and st2 > cursor:
                nxt = st2
                break
        hi = nxt if nxt is not None else len(lines)
        cands = candidates(cfg, lines, cursor, hi, exp, title)
        if verbose:
            print(f"── {code} «{title}» window {cursor}-{hi}")
            for k, ts, tail, ln in cands[:4]:
                print(f"   L{k} ts={ts:.2f} len={ln} {tail[:50]!r}")
        if cands:
            k, ts, tail, _ = cands[0]
            anchor = tail[:34].strip(" .:؛،-") if len(tail) > 34 else tail.strip(" .:؛،-")
            if anchor:
                anchors[code] = anchor
                cursor = k + 1
    print(f"\n# ── secAnchors مبحث {num} ({len(anchors)}/{len(missing)}) ──")
    print("    \"secAnchors\": {")
    for c, a in anchors.items():
        print(f'        "{c}": "{a}",')
    print("    },")
    json.dump(anchors, open(f"/tmp/anchors_m{num}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    gen_anchors(int(sys.argv[1]), verbose="-v" in sys.argv)
