# -*- coding: utf-8 -*-
"""QA — V2 cinematic glass applied to the real app: capture both themes + key screens."""
import json, time, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path("/home/z/my-project/download/v2-applied")
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://localhost:3000"

PROFILE = {
    "onboarded": True,
    "disciplineGroup": "CIVIL",
    "disciplineTitle": "عمران",
    "competencies": ["CIVIL-SUPERVISION"],
    "activeCompetency": "CIVIL-SUPERVISION",
    "targetExam": "آزمون صلاحیت حرفه‌ای نظام مهندسی",
    "targetExamDate": 1798000000000,  # ~ آذر ۱۴۰۵
    "name": "مهندس",
}

def inject_state(ctx, theme):
    pg = ctx.new_page()
    pg.goto(BASE, wait_until="domcontentloaded")
    pg.evaluate(
        """([profile, theme]) => {
        localStorage.setItem('mhy-v2-state', JSON.stringify({ state: { profile, theme }, version: 2 }));
    }""",
        [PROFILE, theme],
    )
    pg.close()

def shoot(page, name, full=False):
    page.wait_for_timeout(1600)
    page.screenshot(path=str(OUT / name), full_page=full)
    print("saved", name)

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])

    # ── 1) onboarding — cinematic entry (fresh, light) ──
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="fa-IR")
    pg = ctx.new_page()
    pg.goto(BASE, wait_until="networkidle")
    shoot(pg, "01-onboarding-moon.png")

    # ── 2) dashboard — night ──
    inject_state(ctx, "dark")
    pg = ctx.new_page()
    pg.goto(BASE, wait_until="networkidle")
    shoot(pg, "02-dashboard-night.png", full=True)

    # ── 3) study → grouped library — night ──
    pg.get_by_role("button", name="مطالعه", exact=True).click()
    pg.wait_for_timeout(900)
    pg.get_by_role("button", name="همه", exact=True).first.click()
    pg.wait_for_timeout(1100)
    shoot(pg, "03-study-groups-night.png", full=True)

    # open the second group too (accordion interaction proof)
    try:
        pg.get_by_role("button", name="عمومی و نظامات").click()
        pg.wait_for_timeout(800)
        shoot(pg, "03b-study-groups-open-night.png", full=True)
    except Exception as e:
        print("group toggle skipped:", e)

    # ── 4) exam runner with live timer — night ──
    pg.get_by_role("button", name="آزمون", exact=True).click()
    pg.wait_for_timeout(900)
    pg.get_by_role("button", name="۱۰").first.click()
    try:
        pg.wait_for_selector("text=شمارش زنده", timeout=15000)
    except Exception as e:
        print("timer not visible:", e)
    shoot(pg, "04-exam-timer-night.png", full=True)
    ctx.close()

    # ── 5) dashboard + library — moon (light) ──
    ctx2 = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="fa-IR")
    inject_state(ctx2, "light")
    pg = ctx2.new_page()
    pg.goto(BASE, wait_until="networkidle")
    shoot(pg, "05-dashboard-moon.png", full=True)
    pg.get_by_role("button", name="مطالعه", exact=True).click()
    pg.wait_for_timeout(900)
    pg.get_by_role("button", name="همه", exact=True).first.click()
    pg.wait_for_timeout(1100)
    shoot(pg, "06-study-groups-moon.png", full=True)
    ctx2.close()

    # ── 6) desktop frame — night ──
    ctx3 = browser.new_context(viewport={"width": 1480, "height": 900}, device_scale_factor=1.5, locale="fa-IR")
    inject_state(ctx3, "dark")
    pg = ctx3.new_page()
    pg.goto(BASE, wait_until="networkidle")
    shoot(pg, "07-desktop-night.png")
    ctx3.close()

    browser.close()
print("OK")
