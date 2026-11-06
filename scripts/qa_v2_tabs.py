# -*- coding: utf-8 -*-
"""QA 2 — remaining tabs in night theme: exam root, practice, shop, settings."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path("/home/z/my-project/download/v2-applied")
BASE = "http://localhost:3000"
PROFILE = {
    "onboarded": True,
    "disciplineGroup": "CIVIL",
    "disciplineTitle": "عمران",
    "competencies": ["CIVIL-SUPERVISION"],
    "activeCompetency": "CIVIL-SUPERVISION",
    "targetExam": "آزمون صلاحیت حرفه‌ای نظام مهندسی",
    "targetExamDate": 1798000000000,
    "name": "مهندس",
}

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="fa-IR")
    pg = ctx.new_page()
    pg.goto(BASE, wait_until="domcontentloaded")
    pg.evaluate(
        "([profile]) => localStorage.setItem('mhy-v2-state', JSON.stringify({ state: { profile, theme: 'dark' }, version: 2 }))",
        [PROFILE],
    )
    pg.goto(BASE, wait_until="networkidle")
    pg.wait_for_timeout(1800)

    for tab, name in [("آزمون", "08-exam-root-night.png"), ("تمرین", "09-practice-night.png"), ("فروشگاه", "10-shop-night.png"), ("تنظیمات", "11-settings-night.png")]:
        pg.evaluate(
            """(label) => {
                const btns = [...document.querySelectorAll('nav button')];
                const b = btns.find(x => (x.getAttribute('aria-label') || x.textContent || '').trim() === label);
                if (b) b.click();
            }""",
            tab,
        )
        pg.wait_for_timeout(1400)
        pg.screenshot(path=str(OUT / name), full_page=True)
        print("saved", name)

    # console errors check
    ctx.close()
    browser.close()
print("OK")
