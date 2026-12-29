#!/usr/bin/env python3
"""ترمیم qPage مرداد: نگاشت سؤال→صفحه با تطبیق فازی متن، مستقل از خطای شمارهٔ چاپی OCR.

الگوریتم:
  گذر ۱ — لنگرها: تایپی n ↔ OCR با شمارهٔ چاپی یکتا و شباهت متن >= 0.4 → (n, صفحه)
  گذر ۲ — شکاف‌ها: پنجرهٔ صفحهٔ نزدیک‌ترین لنگرهای چپ/راست؛ بهترین تطبیق فازی
          بین مدخل‌های OCRِ «آزاد» (شمارهٔ تکراری/خارج از 1..N/بدون مالک بهتر)؛
          اگر هیچ تطبیقی نبود → صفحهٔ لنگر چپ (ترتیب یکنوا حفظ می‌شود).
خروجی: scripts/mordad_qpage_final.json  {examId: {n: page_idx0}}
"""
import json
import re
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "scripts" / "ocr-cache"

IDS = [
    "1403-mordad-elec-execution", "1403-mordad-elec-design", "1403-mordad-elec-supervision",
    "1403-mordad-traffic", "1403-mordad-urban",
    "1403-mordad-civil-execution", "1403-mordad-civil-rehab",
    "1403-mordad-civil-excavation", "1403-mordad-civil-design", "1403-mordad-civil-supervision",
]


def norm(t):
    t = re.sub(r"[۰-۹0-9]+", "N", t or "")
    t = re.sub(r"[\s‌\-–—:؛،.()«»؟?!\"'+/\\=\[\]{}]+", "", t)
    return t


def load_typed(eid):
    return json.loads((ROOT / "db" / "exam-questions" / f"{eid}.json").read_text(encoding="utf-8"))


def load_ocr(eid, n_pages):
    """همهٔ مدخل‌های OCR به ترتیب صفحه؛ با ذخیرهٔ stem بلندتر برای شمارهٔ تکراری."""
    entries = []  # (n, stem, page1based)
    for i in range(n_pages):
        ck = CACHE / eid / f"idx-{i:02d}.json"
        if not ck.exists():
            continue
        for q in json.loads(ck.read_text(encoding="utf-8")):
            entries.append((int(q["n"]), q.get("stem") or "", i + 1))
    return entries


def repair(eid):
    typed = load_typed(eid)
    N = typed["questionCount"]
    tq = {q["n"]: norm(q["stem"]) for q in typed["questions"]}
    entries = load_ocr(eid, len(typed.get("paperPages") or []) or 0)
    pages_meta = json.loads((ROOT / "db" / "official-exams.json").read_text(encoding="utf-8"))
    n_pages = len({e["id"]: e for e in pages_meta["exams"]}[eid]["paperPages"])
    entries = load_ocr(eid, n_pages)

    from collections import Counter
    cnt = Counter(n for n, _, _ in entries)
    owner = {}  # index in entries -> typed n owning it (best sim)
    qpage = {}

    # گذر ۱: لنگرها
    by_n = {}
    for idx, (n, stem, page) in enumerate(entries):
        by_n.setdefault(n, []).append(idx)
    for n in range(1, N + 1):
        cand = by_n.get(n) or []
        best, best_s = None, -1
        for idx in cand:
            s = SequenceMatcher(None, tq[n], norm(entries[idx][1])).ratio()
            if s > best_s:
                best, best_s = idx, s
        if best is not None and best_s >= 0.4 and cnt[n] == 1:
            owner[best] = n
            qpage[n] = entries[best][2]
    # لنگرهای شمارهٔ تکراری هم اگر شباهت بالا داشتند لنگر قبول شوند
    for n in range(1, N + 1):
        if n in qpage:
            continue
        cand = by_n.get(n) or []
        best, best_s = None, -1
        for idx in cand:
            if idx in owner:
                continue
            s = SequenceMatcher(None, tq[n], norm(entries[idx][1])).ratio()
            if s > best_s:
                best, best_s = idx, s
        if best is not None and best_s >= 0.62:
            owner[best] = n
            qpage[n] = entries[best][2]

    # گذر ۲: شکاف‌ها با پنجرهٔ همسایه‌ها
    anchored = sorted(qpage)
    fallback_used = []
    for n in range(1, N + 1):
        if n in qpage:
            continue
        left = max([a for a in anchored if a < n and a in qpage], default=None)
        right = min([a for a in anchored if a > n and a in qpage], default=None)
        pl = qpage.get(left, 1) if left else 1
        pr = qpage.get(right, n_pages) if right else n_pages
        best, best_s = None, -1
        for idx, (on, stem, page) in enumerate(entries):
            if idx in owner or not (pl <= page <= max(pr, pl)):
                continue
            s = SequenceMatcher(None, tq[n], norm(stem)).ratio()
            if s > best_s:
                best, best_s = idx, s
        if best is not None and best_s >= 0.35:
            owner[best] = n
            qpage[n] = entries[best][2]
        else:
            qpage[n] = pl
            fallback_used.append(n)
        anchored = sorted(qpage)

    # یکنوایی نهایی: صفحهٔ هر سؤال >= صفحهٔ سؤال قبلی
    prev = 1
    mono_fixed = []
    for n in range(1, N + 1):
        if qpage[n] < prev:
            qpage[n] = prev
            mono_fixed.append(n)
        prev = qpage[n]

    gaps = [n for n in range(1, N + 1) if n not in qpage]
    out = {str(n): qpage[n] - 1 for n in range(1, N + 1)}  # اندیس 0-based در paperPages
    print(f"== {eid}: qPage {len(out)}/{N} · fallback {fallback_used} · mono-fix {mono_fixed} · gaps {gaps}")
    return out


final = {}
for eid in IDS:
    final[eid] = repair(eid)
(ROOT / "scripts" / "mordad_qpage_final.json").write_text(
    json.dumps(final, ensure_ascii=False, indent=1), encoding="utf-8")
print("\n→ scripts/mordad_qpage_final.json")
