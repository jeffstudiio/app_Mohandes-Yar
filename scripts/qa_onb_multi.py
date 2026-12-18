#!/usr/bin/env python3
"""QA: multi-select competencies on عمران (multi group) + submit → dashboard."""
from playwright.sync_api import sync_playwright
import json, os

OUT = "/tmp/render"
URL = "http://localhost:3000"

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.goto(URL, wait_until="networkidle")
    pg.wait_for_timeout(2000)

    # عمران is default → multi grid. Select TWO competencies: اجرا + محاسبات
    pg.get_by_role("button", name="اجرا", exact=True).click(timeout=4000)
    pg.wait_for_timeout(250)
    pg.get_by_role("button", name="محاسبات", exact=True).click(timeout=4000)
    pg.wait_for_timeout(350)
    pg.screenshot(path=f"{OUT}/multi-two-active.png")

    # submit with name filled
    pg.fill("#onb-name-input", "علی رضایی")
    pg.get_by_role("button", name="شروع و ورود به داشبورد ←").click(timeout=4000)
    pg.wait_for_timeout(2000)
    pg.screenshot(path=f"{OUT}/multi-after-submit.png")

    # verify persisted profile
    saved = pg.evaluate("JSON.parse(localStorage.getItem('mhy-v2-state')).state.profile")
    print("profile:", json.dumps({k: saved.get(k) for k in ["onboarded", "name", "disciplineGroup", "disciplineTitle", "competencies", "activeCompetency"]}, ensure_ascii=False))
    ctx.close()
    browser.close()

for f in ["multi-two-active", "multi-after-submit"]:
    print(f, os.path.getsize(f"{OUT}/{f}.png") // 1024, "KB")
