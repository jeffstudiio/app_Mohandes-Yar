# -*- coding: utf-8 -*-
"""Focused QA: exam runner (live timer + letter options) in both themes."""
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

with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
    ctx = b.new_context(viewport={"width": 430, "height": 900}, device_scale_factor=2, locale="fa-IR")

    for theme, tag in (("dark", "night"), ("light", "moon")):
        inject_state(ctx, theme)
        pg = ctx.new_page()
        pg.goto(BASE, wait_until="networkidle", timeout=45000)
        pg.wait_for_timeout(1500)
        pg.get_by_role("button", name="آزمون", exact=True).click()
        pg.wait_for_timeout(900)
        # quick exam card «۱۰»
        try:
            pg.get_by_role("button", name="۱۰").first.click()
        except Exception:
            pg.get_by_text("۱۰ سؤال").first.click()
        pg.wait_for_timeout(1600)
        pg.screenshot(path=str(OUT / f"10-exam-runner-{tag}.png"), full_page=False)
        print(f"saved 10-exam-runner-{tag}")
        # select an option to see the glow state
        try:
            pg.get_by_role("button", name="ب").first.click()
            pg.wait_for_timeout(600)
            pg.screenshot(path=str(OUT / f"11-exam-selected-{tag}.png"), full_page=False)
            print(f"saved 11-exam-selected-{tag}")
        except Exception as e:
            print("option click skipped:", e)
        pg.close()
    ctx.close()
    b.close()
print("OK")
