# -*- coding: utf-8 -*-
"""بخش مباحث — به‌ترتیب‌سازی و فهرست‌گذاری دادهٔ مقررات (user spec: «به ترتیب . فهرست گذاری کن»)

Fixes db/regulations.json in place (after backing up):
  1. Dedupe rows that share (band + same text prefix) — OCR repeats; keep the richest row.
  2. Hierarchical band-number sort per مبحث: "4-1" < "4-1-1" < "4-1-2" < ... < "4-2" < ...
     numeric per component, parent before child — the printed book's real reading order.
  3. Clean title page-number artifacts: "کلیات 138" → "کلیات", "زهکشی 37" → "زهکشی".
  4. Re-key the JSON object numerically 1..23.
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path("/home/z/my-project")
DB = ROOT / "db" / "regulations.json"
BACKUP = ROOT / "db" / "regulations.pre-order-fix.json"

TRAILING_PAGE_NO = re.compile(r"[\s\u200c]+\d{1,4}$")


def band_tuple(band: str):
    """'4-2-6' → (4,2,6); parent '4-2' → (4,2) — tuple compare puts parent first."""
    return tuple(int(x) for x in str(band).split("-") if x != "")


def richer(a, b):
    """Pick the row that carries more real content (dedupe winner)."""
    ta = (a.get("text") or "") + (a.get("title") or "")
    tb = (b.get("text") or "") + (b.get("title") or "")
    if len(ta) != len(tb):
        return a if len(ta) > len(tb) else b
    return a if a["id"] <= b["id"] else b


def clean_title(t):
    if not t:
        return t
    return TRAILING_PAGE_NO.sub("", t).strip() or None


def main():
    if not BACKUP.exists():
        shutil.copy(DB, BACKUP)
        print(f"backup → {BACKUP.name}")
    data = json.loads(DB.read_text(encoding="utf-8"))

    stats = []
    out = {}
    for mk in sorted(data, key=int):
        bands = data[mk]

        # ── 1. dedupe by (band, text prefix) ──
        seen = {}
        dupes = 0
        for b in bands:
            sig = (str(b["band"]).strip(), (b.get("text") or "")[:80])
            if sig in seen:
                seen[sig] = richer(seen[sig], b)
                dupes += 1
            else:
                seen[sig] = b
        rows = list(seen.values())

        # ── 2. hierarchical sort (stable) ──
        rows.sort(key=lambda b: band_tuple(b["band"]))

        # ── 3. clean title artifacts ──
        cleaned = 0
        for b in rows:
            nt = clean_title(b.get("title"))
            if nt != b.get("title"):
                b["title"] = nt
                cleaned += 1

        out[mk] = rows
        stats.append((mk, len(bands), len(rows), dupes, cleaned))

    DB.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{'مبحث':>4} {'before':>7} {'after':>6} {'dupes':>6} {'titles-fixed':>13}")
    for mk, n0, n1, du, cl in stats:
        print(f"{mk:>4} {n0:>7} {n1:>6} {du:>6} {cl:>13}")
    print("OK — db/regulations.json rewritten (sorted, deduped, titles cleaned)")


if __name__ == "__main__":
    main()
