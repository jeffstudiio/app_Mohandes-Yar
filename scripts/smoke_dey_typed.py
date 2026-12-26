# -*- coding: utf-8 -*-
"""دود-تست سریع حالت تایپی دی (عمران-اجرا) — فقط وایرینگ UI، بدون سناریوی کامل."""
import asyncio, sys, json, re
from pathlib import Path
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
FAN = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
ROOT = Path(__file__).resolve().parent.parent
EXAM_ID = "1404-dey-civil-execution"
TYPED = json.loads((ROOT / "db" / "exam-questions" / f"{EXAM_ID}.json").read_text(encoding="utf-8"))
STEM1 = TYPED["questions"][0]["stem"][:24]
OPTS1 = TYPED["questions"][0]["opts"]

SEED_V4 = {
    "state": {
        "theme": "light",
        "profile": {
            "onboarded": True, "name": "تست", "disciplineGroup": "CIVIL",
            "disciplineTitle": "عمران", "competencies": ["civil-execution"],
            "competencyLabels": ["اجرا"], "activeCompetency": "civil-execution",
            "targetExam": None, "targetExamDate": None,
        },
        "answers": {}, "bookmarks": [], "notes": {}, "mistakes": [], "attempts": [],
        "lastStudy": None, "studiedBands": [], "officialSessionsSeen": [], "reported": [],
        "license": {"token": None, "activatedAt": None}, "examDraft": None, "wrongCounts": {},
        "pendingPracticeMabhas": None, "pendingBandJump": None, "recentStudies": [],
        "studyLog": [], "studiedBandsByMabhas": {},
    },
    "version": 4,
}

async def main():
    fails = []
    def check(name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))
        if not ok: fails.append(name)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await (await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(BASE)
        await page.evaluate("localStorage.clear()")
        await page.evaluate(f"localStorage.setItem('mhy-v2-state', JSON.stringify({json.dumps(SEED_V4, ensure_ascii=False)}))")
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(2400)
        await page.get_by_role("button", name="عمران", exact=True).first.click()
        await page.wait_for_timeout(600)
        exec_b = page.get_by_role("button", name="اجرا", exact=True).first
        if await exec_b.get_attribute("aria-pressed") != "true":
            await exec_b.click()
            await page.wait_for_timeout(300)
        await page.fill("#onb-name-input", "تست")
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(2400)
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("آزمون", exact=True).click()
        await page.wait_for_timeout(1200)
        await page.get_by_role("button", name="آزمون‌های رسمی").first.click()
        await page.wait_for_timeout(1200)
        await page.get_by_role("button", name="سال ۱۴۰۴").first.click()
        await page.wait_for_timeout(700)
        await page.get_by_role("button", name=re.compile("دورهٔ دی")).first.click()
        await page.wait_for_timeout(800)
        await page.get_by_role("button", name=re.compile("^عمران")).first.click()
        await page.wait_for_timeout(700)
        await page.get_by_role("button", name=re.compile("^اجرا")).first.click()
        await page.wait_for_timeout(900)
        await page.get_by_role("button", name="شروع آزمون", exact=True).first.click()
        await page.wait_for_timeout(1800)
        body = await page.inner_text("body")
        check("سوییچ تایپی + دفترچهٔ اصلی", "سؤالات تایپی" in body and "دفترچهٔ اصلی" in body, body[:150])
        check("صورت سؤال ۱ تایپی", STEM1 in body, STEM1)
        vis = sum(1 for o in OPTS1 if o[:18] in body)
        check("۴ گزینه زیر سؤال", vis == 4, f"{vis}/4")
        check("کش آفلاین", await page.evaluate(f"localStorage.getItem('mhy-examq-v1:{EXAM_ID}') !== null"))
        check("بدون pageerror", len(errors) == 0, "; ".join(errors[:2]))
        await browser.close()
    print("RESULT:", "ALL PASS" if not fails else f"{len(fails)} FAIL")
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
