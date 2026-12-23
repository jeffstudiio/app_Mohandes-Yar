#!/usr/bin/env python3
"""Generate public/data/disciplines.json — tiny bootstrap metadata for fast onboarding.

Derived 1:1 from db/content.json (the REAL exported APK database) — same semantics as
src/lib/mhy/content-core.ts getBootstrap(): stats, disciplines, disciplineStats, sessions,
mabhasIndex. Nothing hard-coded; regenerated whenever content changes (CI runs this too).
The tiny file (~3KB) loads in seconds even on weak networks, so the onboarding discipline
bubbles render instantly; the heavy content.json keeps loading in the background.
"""
import json, collections, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
content = json.load(open(os.path.join(ROOT, "db/content.json")))
# regulations corpus — فقط شمارش بندها برای فیلد bands ایندکس مباحث
# (دقیقاً مثل getBootstrap(): regulations[String(mabhas)]?.length ?? 0)
regulations = json.load(open(os.path.join(ROOT, "db/regulations.json")))

qs = content["questions"]

disc_stats = {}
mabhas_index = {}
for q in qs:
    major = q["major"]
    ds = disc_stats.setdefault(major, {"total": 0, "official": 0, "authored": 0})
    ds["total"] += 1
    if q["sourceType"] == "OFFICIAL_EXAM":
        ds["official"] += 1
        ds["authored"] += 0
    else:
        ds["authored"] += 1
    m = q.get("mabhas")
    if m is None:
        continue
    e = mabhas_index.setdefault(m, {"mabhas": m, "questions": 0, "official": 0, "topics": set()})
    e["questions"] += 1
    if q["sourceType"] == "OFFICIAL_EXAM":
        e["official"] += 1
    if q.get("topic"):
        e["topics"].add(q["topic"])

mabhas_index = [
    {
        "mabhas": v["mabhas"],
        "questions": v["questions"],
        "official": v["official"],
        # شمارش واقعی بند مقررات این مبحث (0 → هنوز متن کامل ندارد)
        "bands": len(regulations.get(str(v["mabhas"]), [])),
        "topics": sorted(v["topics"])[:40],
    }
    for v in sorted(mabhas_index.values(), key=lambda x: x["mabhas"])
]

sessions = [
    {"session": s["session"], "count": s["count"], "majors": s["majors"]}
    for s in content.get("sessions", [])
]

# کتاب‌های مقررات — مستقل از بانک سؤالات (V3.6.1): شمار واقعی بندهای هر مبحث از پیکرهٔ مقررات
regulation_books = [
    {"mabhas": int(k), "bands": len(v)}
    for k, v in sorted(regulations.items(), key=lambda x: int(x[0]))
]

out = {
    "stats": content["stats"],
    "disciplines": content["disciplines"],
    "disciplineStats": disc_stats,
    "sessions": sessions,
    "mabhasIndex": mabhas_index,
    "mabhasWithRegulation": sorted(int(k) for k in regulations.keys()),
    "regulationBooks": regulation_books,
}

os.makedirs(os.path.join(ROOT, "public/data"), exist_ok=True)
path = os.path.join(ROOT, "public/data/disciplines.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
size = os.path.getsize(path)
print(f"wrote {path} ({size/1024:.1f} KB)")
print(f"stats: {out['stats']}")
print(f"disciplines: {len(out['disciplines'])}, sessions: {len(sessions)}, mabhasIndex: {len(mabhas_index)}")
