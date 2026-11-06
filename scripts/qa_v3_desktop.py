# -*- coding: utf-8 -*-
"""Desktop stage check — glass bezel + side panel + ambience (approved V2 stage)."""
import pathlib
from playwright.sync_api import sync_playwright

OUT = pathlib.Path("/tmp/render/audit")
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://localhost:3000"
PROFILE = {
    "onboarded": True, "disciplineGroup": "CIVIL", "disciplineTitle": "عمران",
    "competencies": ["CIVIL-SUPERVISION"], "activeCompetency": "CIVIL-SUPERVISION",
    "targetExam": "آزمون صلاحیت حرفه‌ای نظام مهندسی", "targetExamDate": 1798000000000, "name": "مهندس",
}

with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
    ctx = b.new_context(viewport={"width": 1480, "height": 900}, device_scale_factor=1.5, locale="fa-IR")
    pg = ctx.new_page()
    pg.goto(BASE, wait_until="domcontentloaded")
    pg.evaluate("""([profile]) => localStorage.setItem('mhy-v2-state', JSON.stringify({ state: { profile, theme: 'dark' }, version: 2 }))""", [PROFILE])
    pg.goto(BASE, wait_until="networkidle", timeout=45000)
    pg.wait_for_timeout(2000)
    pg.screenshot(path=str(OUT / "20-desktop-night.png"))
    print("saved 20-desktop-night")
    ctx.close()
    b.close()
print("OK")
