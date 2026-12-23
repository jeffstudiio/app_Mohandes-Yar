#!/usr/bin/env python3
"""Visual verification of the new official-exam archive on LIVE — 4 composite screenshots."""
import asyncio

from PIL import Image
from playwright.async_api import async_playwright

BASE = "https://jeffstudiio.github.io/app_Mohandes-Yar"
OUT = "/tmp/exam_keys/img"

SEED = {"state": {"theme": "light", "profile": {"onboarded": True, "name": "وریفای بصری", "disciplineGroup": "ELEC", "disciplineTitle": "تاسیسات برقی", "competencies": ["elec-design"], "competencyLabels": ["طراحی"], "activeCompetency": "elec-design", "targetExam": None, "targetExamDate": None}, "answers": {}, "bookmarks": [], "notes": {}, "mistakes": [], "attempts": [], "lastStudy": None, "studiedBands": [], "officialSessionsSeen": [], "reported": [], "license": {"token": None, "activatedAt": None}, "examDraft": None, "wrongCounts": {}, "pendingPracticeMabhas": None, "pendingBandJump": None, "recentStudies": [], "studyLog": [], "studiedBandsByMabhas": {}}, "version": 4}


async def shot(page, path):
    await page.screenshot(path=path)
    print("saved", path)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.evaluate("localStorage.clear()")
        await page.evaluate(f"localStorage.setItem('mhy-v2-state', JSON.stringify({json.dumps(SEED, ensure_ascii=False)}))" if False else f"localStorage.setItem('mhy-v2-state', JSON.stringify({SEED!r}*))")
        await b.close()


# the f-string trick above is clumsy; do it properly:
async def run():
    import json
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.evaluate("localStorage.clear()")
        await page.evaluate(f"localStorage.setItem('mhy-v2-state', JSON.stringify({json.dumps(SEED, ensure_ascii=False)}))")
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(2400)
        await page.get_by_role("button", name="برق", exact=True).first.click()
        await page.wait_for_timeout(600)
        design = page.get_by_role("button", name="طراحی", exact=True).first
        if await design.get_attribute("aria-pressed") != "true":
            await design.click()
            await page.wait_for_timeout(300)
        await page.fill("#onb-name-input", "وریفای بصری")
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(2600)

        # 1) exam root + archive years
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("آزمون", exact=True).click()
        await page.wait_for_timeout(1500)
        await shot(page, f"{OUT}/s1_root.jpg")
        await page.get_by_role("button", name="آزمون‌های رسمی").first.click()
        await page.wait_for_timeout(1600)
        await shot(page, f"{OUT}/s1_years.jpg")

        # 2) periods + disciplines
        await page.get_by_role("button", name="سال ۱۴۰۴").first.click()
        await page.wait_for_timeout(900)
        await shot(page, f"{OUT}/s2_period.jpg")
        await page.get_by_role("button", name=re.compile("دورهٔ خرداد")).first.click()
        await page.wait_for_timeout(900)
        await shot(page, f"{OUT}/s2_disc.jpg")

        # 3) exams list + detail
        await page.get_by_role("button", name=re.compile("تاسیسات برقی")).first.click()
        await page.wait_for_timeout(900)
        await shot(page, f"{OUT}/s3_exams.jpg")
        await page.get_by_role("button", name=re.compile("^اجرا")).first.click()
        await page.wait_for_timeout(1000)
        await shot(page, f"{OUT}/s3_detail.jpg")

        # 4) runner paper + sheet + result
        await page.get_by_role("button", name="شروع آزمون با دفترچهٔ اصلی").click()
        await page.wait_for_timeout(2500)
        await shot(page, f"{OUT}/s4_runner_paper.jpg")
        await page.get_by_role("button", name="پاسخ‌برگ").first.click()
        await page.wait_for_timeout(800)
        await shot(page, f"{OUT}/s4_runner_sheet.jpg")
        # answer 4 questions and submit for result shot
        for qnum, opt in (("۱", "3"), ("۲", "4"), ("۳", "3"), ("۴", "1")):
            await page.locator(f'button[aria-label^="سوال {qnum}"]').first.click()
            await page.wait_for_timeout(250)
            await page.locator(f'button[aria-label="گزینه {opt.translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))}"]').first.click()
            await page.wait_for_timeout(250)
        await page.locator('button[aria-label="تحویل و مشاهدهٔ کارنامه"]').first.click()
        await page.wait_for_timeout(800)
        await page.get_by_role("button", name="ادامه و ثبت و مشاهدهٔ کارنامه").click()
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name="ثبت نهایی و کارنامه").click()
        await page.wait_for_timeout(2000)
        await shot(page, f"{OUT}/s4_result.jpg")

        await b.close()


import re  # noqa: E402

asyncio.run(run())

# build 2 composites (pairs) to review
for name, files in {
    "cmp_archive.jpg": ["s1_root.jpg", "s1_years.jpg", "s2_period.jpg", "s2_disc.jpg"],
    "cmp_exam.jpg": ["s3_exams.jpg", "s3_detail.jpg", "s4_runner_paper.jpg", "s4_runner_sheet.jpg", "s4_result.jpg"],
}.items():
    imgs = [Image.open(f"{OUT}/{f}") for f in files]
    w = sum(i.width // 2 for i in imgs) + 10 * (len(imgs) - 1)
    h = max(i.height // 2 for i in imgs)
    sheet = Image.new("RGB", (w, h), 240)
    x = 0
    for i in imgs:
        small = i.resize((i.width // 2, i.height // 2))
        sheet.paste(small, (x, 0))
        x += small.width + 10
    sheet.save(f"{OUT}/{name}", quality=70)
    print("composite", name, sheet.size)
