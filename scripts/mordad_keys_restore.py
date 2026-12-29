#!/usr/bin/env python3
"""بازگردانی کلیدهای تأییدشدهٔ بصری برای ۴ سلول اختلافی + مستندسازی.

وریفای سه‌گانه: خوانش full-page vision ↔ کلید تایپی کاربر ↔ زوم بصری مستقیم جدول چاپی.
در ۴ سلول، خوانش vision خطای سلولی داشت؛ زوم بصری (خواندن مستقیم شمارهٔ چاپی کنار پاسخ)
نشان داد کلید تایپی کاربر عیناً مطابق جدول چاپی است:
  elec-supervision q59=3 · urban q43=1, q44=3, q48=2 · civil-supervision q31=3
پس answers نهایی = کلیدهای تایپی کاربر (از HEAD) برای هر ۱۰ آزمون.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "db" / "official-exams.json"

VISUAL_FIXES = {
    "1403-mordad-elec-supervision": {"59": 3},
    "1403-mordad-urban": {"43": 1, "44": 3, "48": 2},
    "1403-mordad-civil-supervision": {"31": 3},
}

# ۱) answers ده آزمون مرداد PDFدار = نسخهٔ HEAD (کلیدهای تایپی کاربر)
head_raw = subprocess.run(
    ["git", "show", "HEAD:db/official-exams.json"], capture_output=True, text=True, cwd=ROOT
).stdout
head = json.loads(head_raw)
head_ex = {e["id"]: e for e in head["exams"]}

arch = json.loads(DB.read_text(encoding="utf-8"))
changed = []
for e in arch["exams"]:
    if e["id"].startswith("1403-mordad-") and len(e.get("paperPages") or []) > 0:
        old = e.get("answers") or {}
        e["answers"] = head_ex[e["id"]]["answers"]
        e["cancelled"] = head_ex[e["id"]].get("cancelled") or []
        if old != e["answers"]:
            changed.append(e["id"])
DB.write_text(json.dumps(arch, ensure_ascii=False, indent=1), encoding="utf-8")
print("answers بازگردانی شد برای:", changed or "هیچ (هم‌اکنون برابر HEAD)")

# ۲) اصلاح key.json ها به مقدار راست‌آزمودهٔ بصری + مستندسازی
CACHE = ROOT / "scripts" / "ocr-cache"
doc = {"method": "visual-zoom of printed key table", "fixes": {}}
for eid, fixes in VISUAL_FIXES.items():
    kp = CACHE / eid / "key.json"
    k = json.loads(kp.read_text(encoding="utf-8"))
    for q, correct in fixes.items():
        wrong = k["keys"].get(q)
        k["keys"][q] = correct
        doc["fixes"].setdefault(eid, []).append({"q": q, "vision_fullpage": wrong, "verified": correct})
    kp.write_text(json.dumps(k, ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "scripts" / "mordad_key_visual_fixes.json").write_text(
    json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

# ۳) تأیید نهایی: key.json ⟂ answers برای هر ۱۰ آزمون
ids = [e["id"] for e in arch["exams"] if e["id"].startswith("1403-mordad-") and len(e.get("paperPages") or []) > 0]
ex = {e["id"]: e for e in arch["exams"]}
total, bad = 0, []
for eid in ids:
    k = json.loads((CACHE / eid / "key.json").read_text(encoding="utf-8"))
    cur = {int(a): int(v) for a, v in ex[eid]["answers"].items() if v is not None}
    for n, a in k["keys"].items():
        total += 1
        if cur.get(int(n)) != int(a):
            bad.append((eid, n, cur.get(int(n)), a))
print(f"TOTAL keys={total}, mismatches={len(bad)}", bad[:6])
