#!/usr/bin/env python3
"""QA: new single-page onboarding vs user's reference HTML file."""
from playwright.sync_api import sync_playwright
import json, os

OUT = "/tmp/render"
os.makedirs(OUT, exist_ok=True)
URL = "http://localhost:3000"
REF = "file:///home/z/my-project/upload/نسخه کامل و مستقل اپلیکیشن.html"

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])

    # ── reference file render (dark, as shipped) ──
    try:
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto(REF, wait_until="networkidle", timeout=25000)
        pg.wait_for_timeout(1800)
        pg.screenshot(path=f"{OUT}/ref-onb.png")
        ctx.close()
        print("ref rendered")
    except Exception as e:
        print("ref failed:", str(e)[:120])

    # ── our onboarding: LIGHT theme (default fresh) ──
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.goto(URL, wait_until="networkidle")
    pg.wait_for_timeout(2000)
    pg.screenshot(path=f"{OUT}/new-onb-light.png")

    # background switching: click مکانیک bubble
    pg.get_by_role("button", name="مکانیک", exact=True).first.click(timeout=4000)
    pg.wait_for_timeout(700)
    pg.screenshot(path=f"{OUT}/new-onb-mech.png")

    # multi-select competencies: click two pills (عمران group default? we clicked مکانیک → its comps)
    # click the first two comp pills inside the صلاحیت card
    pills = pg.locator("button", has_text="طراحی")
    if pills.count():
        pills.first.click()
        pg.wait_for_timeout(250)
    pills2 = pg.locator("button", has_text="اجرا")
    if pills2.count():
        pills2.first.click()
        pg.wait_for_timeout(250)
    pg.screenshot(path=f"{OUT}/new-onb-multiselect.png")

    # submit → dashboard
    pg.get_by_role("button", name="شروع و ورود به داشبورد ←").click(timeout=4000)
    pg.wait_for_timeout(1800)
    pg.screenshot(path=f"{OUT}/new-after-submit.png")
    ctx.close()

    # ── our onboarding: DARK theme ──
    ctx2 = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg2 = ctx2.new_page()
    pg2.goto(URL, wait_until="domcontentloaded")
    state = {"state": {"theme": "dark", "profile": {"onboarded": False}}, "version": 2}
    pg2.evaluate(f"localStorage.setItem('mhy-v2-state', {json.dumps(json.dumps(state))})")
    pg2.goto(URL, wait_until="networkidle")
    pg2.wait_for_timeout(2000)
    pg2.screenshot(path=f"{OUT}/new-onb-dark.png")
    ctx2.close()

    browser.close()

for f in ["ref-onb", "new-onb-light", "new-onb-mech", "new-onb-multiselect", "new-after-submit", "new-onb-dark"]:
    fp = f"{OUT}/{f}.png"
    print(f, os.path.getsize(fp) // 1024, "KB" if os.path.exists(fp) else "MISSING")
