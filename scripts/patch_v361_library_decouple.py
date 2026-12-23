#!/usr/bin/env python3
"""V3.6.1 patch — decouple library (کتابخانه) from the question bank.

After clearing the exam question bank, mabhasIndex (question-derived) became empty,
which accidentally emptied the library book shelf and band-progress rows. Fix: add a
question-independent `regulationBooks` field to Bootstrap (derived from the regulations
corpus) and use it in study.tsx for libraryBooks + bandProgress.

Files touched:
- src/lib/mhy/content-core.ts   (Bootstrap type + getBootstrap)
- scripts/gen_disciplines_json.py (emit regulationBooks)
- scripts/gen_boot_static.py    (BootStatic pick includes regulationBooks)
- src/lib/mhy/api.ts            (MiniBoot pick includes regulationBooks)
- src/components/mhy/study.tsx  (regBooks source for shelf + progress)
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(path, old, new, count=1):
    p = os.path.join(ROOT, path)
    s = open(p, encoding="utf-8").read()
    n = s.count(old)
    if n != count:
        raise SystemExit(f"PATCH FAIL {path}: found {n} occurrences of {old[:60]!r}, expected {count}")
    open(p, "w", encoding="utf-8").write(s.replace(old, new))
    print(f"patched {path}: {old[:48]!r} -> {new[:48]!r}")


# 1) content-core.ts — Bootstrap type
patch(
    "src/lib/mhy/content-core.ts",
    "  mabhasIndex: { mabhas: number; questions: number; official: number; bands: number; topics: string[] }[];\n};",
    "  mabhasIndex: { mabhas: number; questions: number; official: number; bands: number; topics: string[] }[];\n"
    "  /** کتاب‌های مقررات — مشتق از پیکرهٔ مقررات، مستقل از بانک سؤالات (V3.6.1) */\n"
    "  regulationBooks: { mabhas: number; bands: number }[];\n};",
)

# 1b) content-core.ts — getBootstrap: build regulationBooks + include in return
patch(
    "src/lib/mhy/content-core.ts",
    "  return {\n    stats: s.stats,\n    disciplines: s.disciplines,\n    disciplineStats: discStats,\n    sessions: s.sessions,\n    mabhasWithRegulation: Object.keys(s.regulations)\n      .map(Number)\n      .sort((a, b) => a - b),",
    "  // کتاب‌های مقررات — مستقل از سؤالات: شمار واقعی بندهای هر مبحث از پیکرهٔ مقررات (V3.6.1)\n"
    "  const regulationBooks: { mabhas: number; bands: number }[] = Object.keys(s.regulations)\n"
    "    .map(Number)\n"
    "    .sort((a, b) => a - b)\n"
    "    .map((m) => ({ mabhas: m, bands: s.regulations[String(m)]?.length ?? 0 }));\n"
    "  return {\n    stats: s.stats,\n    disciplines: s.disciplines,\n    disciplineStats: discStats,\n    sessions: s.sessions,\n    mabhasWithRegulation: Object.keys(s.regulations)\n      .map(Number)\n      .sort((a, b) => a - b),\n    regulationBooks,",
)

# 2) gen_disciplines_json.py — emit regulationBooks
patch(
    "scripts/gen_disciplines_json.py",
    'sessions = [\n    {"session": s["session"], "count": s["count"], "majors": s["majors"]}\n    for s in content.get("sessions", [])\n]',
    'sessions = [\n    {"session": s["session"], "count": s["count"], "majors": s["majors"]}\n    for s in content.get("sessions", [])\n]\n\n'
    '# کتاب‌های مقررات — مستقل از بانک سؤالات (V3.6.1): شمار واقعی بندهای هر مبحث از پیکرهٔ مقررات\n'
    'regulation_books = [\n    {"mabhas": int(k), "bands": len(v)}\n    for k, v in sorted(regulations.items(), key=lambda x: int(x[0]))\n]',
)
patch(
    "scripts/gen_disciplines_json.py",
    '    "mabhasIndex": mabhas_index,\n    "mabhasWithRegulation": sorted(int(k) for k in regulations.keys()),\n}',
    '    "mabhasIndex": mabhas_index,\n    "mabhasWithRegulation": sorted(int(k) for k in regulations.keys()),\n    "regulationBooks": regulation_books,\n}',
)

# 3) gen_boot_static.py — BootStatic pick
patch(
    "scripts/gen_boot_static.py",
    '  "stats" | "disciplines" | "disciplineStats" | "sessions" | "mabhasIndex" | "mabhasWithRegulation"',
    '  "stats" | "disciplines" | "disciplineStats" | "sessions" | "mabhasIndex" | "mabhasWithRegulation" | "regulationBooks"',
)

# 4) api.ts — MiniBoot pick
patch(
    "src/lib/mhy/api.ts",
    'type MiniBoot = Pick<core.Bootstrap, "stats" | "disciplines" | "disciplineStats" | "sessions" | "mabhasIndex" | "mabhasWithRegulation">;',
    'type MiniBoot = Pick<core.Bootstrap, "stats" | "disciplines" | "disciplineStats" | "sessions" | "mabhasIndex" | "mabhasWithRegulation" | "regulationBooks">;',
)

# 5) study.tsx — regBooks source (exact bytes; «[m» swallow artifact handled via constructed literals)
patch(
    "src/components/mhy/study.tsx",
    "  const mabhasRegs = bootstrap?.mabhasWithRegulation ?? [];\n  const mabhasIndex = bootstrap?.mabhasIndex ?? [];\n",
    "  const mabhasRegs = bootstrap?.mabhasWithRegulation ?? [];\n"
    "  /** کتاب‌های مقررات — مستقل از بانک سؤالات (V3.6.1): قفسهٔ کتابخانه و پیشرفت بندها از این منبع می‌خوانند */\n"
    "  const regBooks = bootstrap?.regulationBooks ?? [];\n",
)
patch(
    "src/components/mhy/study.tsx",
    "    return mabhasIndex\n      .map(({ mabhas, bands }) => {",
    "    return regBooks\n      .map(({ mabhas, bands }) => {",
)
patch(
    "src/components/mhy/study.tsx",
    "  }, [studiedBandsByMabhas, studiedBands, mabhasIndex]);",
    "  }, [studiedBandsByMabhas, studiedBands, regBooks]);",
)
patch(
    "src/components/mhy/study.tsx",
    "    const items = mabhasIndex.map((mi) => ({ mabhas: mi.mabhas, bands: mi.bands, hasText: mabhasRegs.includes(mi.mabhas) }));",
    "    const items = regBooks.map((rb) => ({ mabhas: rb.mabhas, bands: rb.bands, hasText: rb.bands > 0 }));",
)
patch(
    "src/components/mhy/study.tsx",
    "  }, [mabhasIndex, mabhasRegs]);",
    "  }, [regBooks]);",
)

print("\nALL PATCHES OK")
