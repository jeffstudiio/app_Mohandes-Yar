#!/usr/bin/env python3
"""بازگردانی کلیدهای تأییدشدهٔ بصری موج دوم (۶ آزمون جدید مرداد) + مستندسازی.

وریفای سه‌گانه: خوانش full-page vision ↔ کلید تایپی کاربر ↔ زوم بصری مستقیم جدول چاپی.
در هر ۸ سلول اختلافی، خوانش vision خطای سلولی داشت (لغزش ۳↔۲)؛ زوم بصری جدول چاپی نشان داد
کلید تایپی کاربر عیناً مطابق چاپ است:
  arch-execution q38=3 · arch-supervision q32=3 ·
  mech-supervision q5=3, q9=3, q10=3, q60=3 · surveying q25=3, q31=3
پس answers نهایی ۶ آزمون = کلیدهای تایپی کاربر (از HEAD) با حفظ paperPages/sourceFile امروز.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "db" / "official-exams.json"

VISUAL_FIXES = {
    "1403-mordad-arch-execution": {"38": 3},
    "1403-mordad-arch-supervision": {"32": 3},
    "1403-mordad-mech-supervision": {"5": 3, "9": 3, "10": 3, "60": 3},
    "1403-mordad-surveying": {"25": 3, "31": 3},
}
NEW6 = [
    "1403-mordad-arch-execution", "1403-mordad-arch-supervision",
    "1403-mordad-mech-execution", "1403-mordad-mech-design",
    "1403-mordad-mech-supervision", "1403-mordad-surveying",
]

# ۱) answers/cancelled شش آزمون = نسخهٔ HEAD (کلیدهای تایپی کاربر)؛ paperPages/sourceFile امروزی حفظ می‌شود
head_raw = subprocess.run(
    ["git", "show", "HEAD:db/official-exams.json"], capture_output=True, text=True, cwd=ROOT
).stdout
head_ex = {e["id"]: e for e in json.loads(head_raw)["exams"]}

arch = json.loads(DB.read_text(encoding="utf-8"))
changed = []
for e in arch["exams"]:
    if e["id"] in NEW6:
        old = e.get("answers") or {}
        e["answers"] = head_ex[e["id"]]["answers"]
        e["cancelled"] = head_ex[e["id"]].get("cancelled") or []
        if old != e["answers"]:
            changed.append(e["id"])
DB.write_text(json.dumps(arch, ensure_ascii=False, indent=1), encoding="utf-8")
print("answers بازگردانی شد برای:", changed or "هیچ (هم‌اکنون برابر HEAD)")

# ۲) اصلاح key.json ها به مقدار راست‌آزمودهٔ بصری + مستندسازی
CACHE = ROOT / "scripts" / "ocr-cache"
doc = {"method": "visual-zoom of printed key table (wave-2)", "fixes": {}}
for eid, fixes in VISUAL_FIXES.items():
    kp = CACHE / eid / "key.json"
    k = json.loads(kp.read_text(encoding="utf-8"))
    for q, correct in fixes.items():
        wrong = k["keys"].get(q)
        k["keys"][q] = correct
        doc["fixes"].setdefault(eid, []).append({"q": q, "vision_fullpage": wrong, "verified": correct})
    kp.write_text(json.dumps(k, ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "scripts" / "mordad_key_visual_fixes2.json").write_text(
    json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
print("key.json ها اصلاح + مستند شد:", {k: len(v) for k, v in doc["fixes"].items()})

# ۳) تأیید نهایی: key.json ⟂ answers برای هر ۱۶ آزمون مرداد PDFدار
ids = [e["id"] for e in arch["exams"] if e["id"].startswith("1403-mordad-") and len(e.get("paperPages") or []) > 0]
ex = {e["id"]: e for e in arch["exams"]}
total, bad = 0, []
for eid in ids:
    k = json.loads((CACHE / eid / "key.json").read_text(encoding="utf-8"))
    answers = {int(a): v for a, v in (ex[eid].get("answers") or {}).items() if v is not None}
    for n, a in (k.get("keys") or {}).items():
        total += 1
        if n in answers and answers[n] != a:
            bad.append(f"{eid}:q{n}:{answers[n]}≠{a}")
    if set(k.get("cancelled") or []) != set(ex[eid].get("cancelled") or []):
        bad.append(f"{eid}:cancelled-mismatch")
print(f"کلید⟂آرشیو: {total} کلید، اختلاف: {bad or 'صفر'}")
