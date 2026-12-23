#!/usr/bin/env python3
"""Clear the exam question bank from db/content.json (V3.6.1).

User directive: wipe ALL exam-section data so a fresh question bank can be imported.
- questions  -> []      (2191 rows removed)
- sessions   -> []      (15 official exam sessions removed)
- stats      -> reset question counters; keep structure counters
  (disciplines count, regulationBandTexts = regulations corpus, lessons = study section)

KEPT (not exam data):
- disciplines[]  — exam classification scaffold (major/discipline codes used by
  onboarding/dashboard/settings; new questions will be filed under them)
- lessons[]      — study-section درسنامه‌ها (belong to کتابخانه, not آزمون)
- db/regulations.json + all mabhasX-structure.json — untouched (کتابخانه/reader)
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "db", "content.json")

with open(PATH, encoding="utf-8") as f:
    d = json.load(f)

before = len(d["questions"])
d["questions"] = []
d["sessions"] = []
d["stats"] = {
    "questions": 0,
    "official": 0,
    "authored": 0,
    "reviewRequired": 0,
    "disciplines": len(d["disciplines"]),
    "sessions": 0,
    "regulationBandTexts": 5051,
    "lessons": len(d["lessons"]),
}

with open(PATH, "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, separators=(",", ": "))

print(f"questions: {before} -> 0")
print(f"sessions:  -> 0 (stats.sessions=0)")
print(f"stats now: {json.dumps(d['stats'], ensure_ascii=False)}")
print(f"disciplines kept: {len(d['disciplines'])} | lessons kept: {len(d['lessons'])}")
