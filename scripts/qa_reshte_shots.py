#!/usr/bin/env python3
"""QA screenshots for رشته photo integration (Mahandesyar V2)."""
from playwright.sync_api import sync_playwright
import json
import os

OUT = "/tmp/render"
os.makedirs(OUT, exist_ok=True)
URL = "http://localhost:3000"

STATE = {
    "state": {
        "theme": "light",
        "profile": {
            "onboarded": True,
            "name": "مهندس تست",
            "disciplineGroup": "CIVIL",
            "disciplineTitle": "عمران",
            "competencies": ["CIVIL-SUPERVISION", "CIVIL-EXECUTION"],
            "activeCompetency": "CIVIL-SUPERVISION",
        },
    },
    "version": 2,
}

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])

    # ── 1) onboarding رشته picker (fresh context) ──
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.goto(URL, wait_until="networkidle")
    pg.wait_for_timeout(1600)
    pg.screenshot(path=f"{OUT}/qa-onb-0.png")
    # step through: welcome → offline → رشته
    for _ in range(2):
        try:
            pg.get_by_role("button").filter(has_text="ادامه").first.click(timeout=2500)
            pg.wait_for_timeout(700)
        except Exception as e:
            print("step nav:", e)
            # fallback: click any primary-looking button
            btns = pg.get_by_role("button")
            btns.nth(btns.count() - 1).click(timeout=2500)
            pg.wait_for_timeout(700)
    pg.screenshot(path=f"{OUT}/qa-onb-reshte.png", full_page=False)
    ctx.close()

    # ── 2) onboarded context: dashboard / shop / settings ──
    ctx2 = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg2 = ctx2.new_page()
    pg2.goto(URL, wait_until="domcontentloaded")
    pg2.evaluate(f"localStorage.setItem('mhy-v2-state', {json.dumps(json.dumps(STATE))})")
    pg2.goto(URL, wait_until="networkidle")
    pg2.wait_for_timeout(2000)
    pg2.screenshot(path=f"{OUT}/qa-dashboard.png")

    # shop tab
    pg2.get_by_role("button", name="فروشگاه").click(timeout=4000)
    pg2.wait_for_timeout(1200)
    pg2.screenshot(path=f"{OUT}/qa-shop.png")

    # settings tab
    pg2.get_by_role("button", name="تنظیمات").click(timeout=4000)
    pg2.wait_for_timeout(1200)
    pg2.screenshot(path=f"{OUT}/qa-settings.png")
    ctx2.close()
    browser.close()

for f in ["qa-onb-reshte", "qa-dashboard", "qa-shop", "qa-settings"]:
    fp = f"{OUT}/{f}.png"
    print(f, os.path.getsize(fp) // 1024, "KB")
