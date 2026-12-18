#!/usr/bin/env python3
"""QA: bootstrap fail → retry button → auto/manual recovery on onboarding."""
from playwright.sync_api import sync_playwright
import json, os

OUT = "/tmp/render"
URL = "http://localhost:3000"

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)[:200]))

    # ── ۱) first load: abort bootstrap → must show error + تلاش دوباره (not eternal spinner) ──
    blocked = {"on": True}
    def route_boot(route):
        if blocked["on"]:
            route.abort()
        else:
            route.continue_()
    pg.route("**/api/mhy/bootstrap", route_boot)
    pg.goto(URL, wait_until="domcontentloaded")
    pg.wait_for_timeout(4500)
    retry_btn = pg.get_by_role("button", name="تلاش دوباره").count()
    print("after-fail: retry-btn =", retry_btn, "| spinner:", pg.locator("div[role=status]").count())
    pg.screenshot(path=f"{OUT}/onb-fail.png")

    # ── ۲) unblock + manual retry → bubbles must appear WITHOUT page reload ──
    blocked["on"] = False
    pg.get_by_role("button", name="تلاش دوباره").click(timeout=4000)
    pg.wait_for_timeout(3000)
    bubbles = pg.locator("button[aria-pressed]").all_text_contents()
    print("after-retry: bubbles =", len(bubbles), bubbles[:9])
    pg.screenshot(path=f"{OUT}/onb-recovered.png")

    # ── ۳) full flow still works: select two comps + submit ──
    pg.get_by_role("button", name="اجرا", exact=True).click(timeout=4000)
    pg.wait_for_timeout(200)
    pg.get_by_role("button", name="محاسبات", exact=True).click(timeout=4000)
    pg.wait_for_timeout(300)
    pg.fill("#onb-name-input", "علی رضایی")
    pg.get_by_role("button", name="شروع و ورود به داشبورد ←").click(timeout=4000)
    pg.wait_for_timeout(1800)
    saved = pg.evaluate("JSON.parse(localStorage.getItem('mhy-v2-state'))?.state?.profile ?? null")
    print("profile:", json.dumps({k: saved.get(k) for k in ["onboarded", "name", "disciplineGroup", "competencies"]}, ensure_ascii=False) if saved else None)

    ctx.close()
    browser.close()

for f in ["onb-fail", "onb-recovered"]:
    fp = f"{OUT}/{f}.png"
    print(f, os.path.getsize(fp) // 1024, "KB" if os.path.exists(fp) else "MISSING")
print("PAGE-ERRORS:", errors if errors else "none")
