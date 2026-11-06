# -*- coding: utf-8 -*-
"""Audit the live app as the user sees it: capture all key screens + console errors."""
import pathlib
from playwright.sync_api import sync_playwright

OUT = pathlib.Path("/tmp/render/audit")
OUT.mkdir(parents=True, exist_ok=True)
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

errors = []

with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
    ctx = b.new_context(viewport={"width": 430, "height": 900}, device_scale_factor=2, locale="fa-IR")

    # 1) onboarding (fresh)
    pg = ctx.new_page()
    pg.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append("page: " + str(e)))
    pg.goto(BASE, wait_until="networkidle", timeout=45000)
    pg.wait_for_timeout(2200)
    pg.screenshot(path=str(OUT / "01-onboarding.png"), full_page=False)
    print("saved 01-onboarding")

    # 2) dashboard dark
    inject_state(ctx, "dark")
    pg2 = ctx.new_page()
    pg2.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
    pg2.on("pageerror", lambda e: errors.append("page: " + str(e)))
    pg2.goto(BASE, wait_until="networkidle", timeout=45000)
    pg2.wait_for_timeout(2000)
    pg2.screenshot(path=str(OUT / "02-dashboard-dark.png"), full_page=True)
    print("saved 02-dashboard-dark")

    # 3) dashboard light
    inject_state(ctx, "light")
    pg3 = ctx.new_page()
    pg3.goto(BASE, wait_until="networkidle", timeout=45000)
    pg3.wait_for_timeout(2000)
    pg3.screenshot(path=str(OUT / "03-dashboard-light.png"), full_page=True)
    print("saved 03-dashboard-light")

    # 4) study groups (dark)
    pg2.bring_to_front()
    try:
        pg2.get_by_role("button", name="مطالعه", exact=True).click()
        pg2.wait_for_timeout(1200)
        pg2.screenshot(path=str(OUT / "04-study.png"), full_page=True)
        print("saved 04-study")
    except Exception as e:
        print("study skipped:", e)

    # 5) exam runner (dark) — open quick exam with live timer
    try:
        pg2.get_by_role("button", name="آزمون", exact=True).click()
        pg2.wait_for_timeout(900)
        pg2.screenshot(path=str(OUT / "05-exam-hub.png"), full_page=True)
        print("saved 05-exam-hub")
    except Exception as e:
        print("exam hub skipped:", e)

    try:
        pg2.get_by_role("button", name="شروع آزمون").first.click()
        pg2.wait_for_timeout(2500)
        pg2.screenshot(path=str(OUT / "06-exam-runner.png"), full_page=False)
        print("saved 06-exam-runner")
    except Exception as e:
        print("runner skipped:", e)

    # 6) practice tab
    try:
        pg2.get_by_role("button", name="تمرین", exact=True).click()
        pg2.wait_for_timeout(1200)
        pg2.screenshot(path=str(OUT / "07-practice.png"), full_page=True)
        print("saved 07-practice")
    except Exception as e:
        print("practice skipped:", e)

    # 7) settings
    try:
        pg2.get_by_role("button", name="تنظیمات", exact=True).click()
        pg2.wait_for_timeout(1200)
        pg2.screenshot(path=str(OUT / "08-settings.png"), full_page=True)
        print("saved 08-settings")
    except Exception as e:
        print("settings skipped:", e)

    ctx.close()
    b.close()

print("JS errors:", errors[:12] if errors else "none")
print("OK")
