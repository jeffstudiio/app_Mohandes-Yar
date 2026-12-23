# -*- coding: utf-8 -*-
"""Debug: seed v3 state, reload, inspect hydration result."""
import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"

SEED = {
    "state": {
        "profile": {
            "onboarded": True,
            "name": "تست مهاجرت",
            "disciplineGroup": "civil",
            "disciplineTitle": "عمران",
            "competencies": ["civil-supervision"],
            "activeCompetency": "civil-supervision",
        },
        "answers": {"1": {"choice": 0, "correct": True, "at": 1}},
        "bookmarks": [1, 2, 3],
        "mistakes": [1],
        "attempts": [{"id": "a1", "kind": "QUICK", "title": "x", "startedAt": 1, "finishedAt": 2,
                      "durationSec": 3, "items": [{"qid": 1, "choice": 0, "correct": True, "flagged": False}],
                      "mabhasOf": {"1": 9}}],
        "examDraft": None,
        "wrongCounts": {"1": 2},
        "reported": [1],
        "officialSessionsSeen": ["مهر ۹۶"],
        "studiedBands": [101, 102],
        "studiedBandsByMabhas": {"2": [101]},
        "studyLog": [1700000000000],
        "lastStudy": None,
        "recentStudies": [],
    },
    "version": 3,
}


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={"width": 390, "height": 844})
        page = await ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(f"[console-{m.type}] {m.text}") if m.type == "error" else None)

        await page.goto(BASE)
        await page.evaluate("localStorage.clear()")
        await page.evaluate(f"localStorage.setItem('mhy-v2-state', JSON.stringify({json.dumps(SEED, ensure_ascii=False)}))")
        stored = await page.evaluate("localStorage.getItem('mhy-v2-state')")
        print("stored ver:", json.loads(stored).get("version"), "| stored onboarded:", json.loads(stored)["state"]["profile"]["onboarded"])

        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(3000)

        after = await page.evaluate("() => { try { return JSON.parse(localStorage.getItem('mhy-v2-state')) } catch { return null } }")
        if after:
            st = after.get("state", after)
            print("after version:", after.get("version"))
            print("after onboarded:", st.get("profile", {}).get("onboarded"))
            print("after name:", st.get("profile", {}).get("name"))
            print("after bookmarks:", st.get("bookmarks"))
            print("after attempts:", len(st.get("attempts") or []))
            print("after studiedBands:", st.get("studiedBands"))
        else:
            print("no storage after reload!")

        body = await page.inner_text("body")
        print("body head:", body[:200].replace("\n", " | "))
        print("errors:", errors[:5])
        await browser.close()

asyncio.run(main())
