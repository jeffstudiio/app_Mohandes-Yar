#!/usr/bin/env python3
"""Diagnose onboarding load: console errors, bubbles count, bg image, step flow."""
from playwright.sync_api import sync_playwright
import json, os

OUT = "/tmp/render"
URL = "http://localhost:3000"

errors, msgs = [], []

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.on("console", lambda m: msgs.append(f"[{m.type}] {m.text[:200]}") if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: errors.append(str(e)[:300]))

    pg.goto(URL, wait_until="networkidle")
    pg.wait_for_timeout(2500)
    pg.screenshot(path=f"{OUT}/diag-onb-0.png", full_page=False)

    state = pg.evaluate("(() => { try { return JSON.parse(localStorage.getItem('mhy-v2-state'))?.state?.profile ?? null } catch(e) { return 'parse-error' } })()")
    print("profile:", json.dumps(state, ensure_ascii=False)[:300] if state else "null/empty")

    bubbles = pg.locator("button[aria-pressed]").all_text_contents()
    print("bubbles:", bubbles[:12])

    bg = pg.evaluate("(() => { const i = document.querySelector('.onb-bg-in'); return i ? {src: i.src, ok: i.naturalWidth > 0, w: i.naturalWidth} : null })()")
    print("bg-img:", bg)

    name_visible = pg.locator("#onb-name-input").count()
    print("name-input count:", name_visible)

    submit = pg.get_by_role("button", name="شروع و ورود به داشبورد ←").count()
    print("submit-btn count:", submit)

    # click عمران-like first bubble if exists, check comps appear
    if bubbles:
        try:
            pg.get_by_role("button", name=bubbles[0], exact=True).first.click(timeout=3000)
            pg.wait_for_timeout(600)
            comp_btns = pg.locator("button[aria-pressed]").all_text_contents()
            print("after-click bubbles:", comp_btns[:14])
            pg.screenshot(path=f"{OUT}/diag-onb-1.png")
        except Exception as e:
            print("click-fail:", str(e)[:200])

    pg.screenshot(path=f"{OUT}/diag-onb-full.png", full_page=True)
    ctx.close()
    browser.close()

print("PAGE-ERRORS:", errors if errors else "none")
print("CONSOLE-ERRS:", [m for m in msgs if m.startswith("[error]")] if any(m.startswith("[error]") for m in msgs) else "none")
for f in ["diag-onb-0", "diag-onb-1", "diag-onb-full"]:
    fp = f"{OUT}/{f}.png"
    print(f, os.path.getsize(fp) // 1024, "KB" if os.path.exists(fp) else "MISSING")
