# -*- coding: utf-8 -*-
"""Full visual QA — onboarding flow + all 6 tabs + dark mode."""
import pathlib
from playwright.sync_api import sync_playwright

OUT = pathlib.Path("/tmp/render/qa")
OUT.mkdir(parents=True, exist_ok=True)
errors = []

def shot(pg, name):
    pg.wait_for_timeout(700)
    pg.screenshot(path=str(OUT / f"{name}.png"))
    print("shot:", name)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-color-profile=srgb"])
    pg = b.new_page(viewport={"width": 430, "height": 900}, device_scale_factor=2)
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto("http://localhost:3000/", wait_until="networkidle", timeout=45000)
    pg.add_style_tag(content="nextjs-portal{display:none!important}")
    pg.wait_for_timeout(1800)

    # ── onboarding step 0 (cinematic welcome)
    shot(pg, "01-onb-welcome")
    pg.get_by_role("button", name="شروع کنیم").click()
    pg.wait_for_timeout(600)

    # step 1 offline
    shot(pg, "02-onb-offline")
    pg.get_by_role("button", name="ادامه", exact=True).click()
    pg.wait_for_timeout(700)

    # step 2 discipline — pick first group card
    shot(pg, "03-onb-discipline")
    cards = pg.locator("button[aria-pressed]")
    if cards.count() > 0:
        cards.first.click()
        pg.wait_for_timeout(400)
    shot(pg, "03b-onb-discipline-selected")
    pg.get_by_role("button", name="ادامه", exact=True).click()
    pg.wait_for_timeout(700)

    # step 3 competencies — pick first two
    shot(pg, "04-onb-competencies")
    cards = pg.locator("button[aria-pressed]")
    n = min(cards.count(), 2)
    for i in range(n):
        cards.nth(i).click()
        pg.wait_for_timeout(200)
    shot(pg, "04b-onb-competencies-selected")
    pg.get_by_role("button", name="ادامه", exact=True).click()
    pg.wait_for_timeout(700)

    # step 4 activation — skip
    shot(pg, "05-onb-activation")
    pg.get_by_role("button", name="بعداً").click()
    pg.wait_for_timeout(1200)

    # ── main tabs (light)
    shot(pg, "10-dashboard")
    for tab, name in [("مطالعه", "11-study"), ("تمرین", "12-practice"),
                      ("آزمون", "13-exam"), ("فروشگاه", "14-shop"), ("تنظیمات", "15-settings")]:
        pg.get_by_role("button", name=tab, exact=True).click()
        pg.wait_for_timeout(900)
        shot(pg, name)

    # ── dark mode
    pg.get_by_role("button", name="تنظیمات", exact=True).click()
    pg.wait_for_timeout(500)
    pg.get_by_role("radio", name="تیره").click()
    pg.wait_for_timeout(800)
    shot(pg, "20-settings-dark")
    for tab, name in [("داشبورد", "21-dashboard-dark"), ("مطالعه", "22-study-dark"),
                      ("تمرین", "23-practice-dark"), ("آزمون", "24-exam-dark"),
                      ("فروشگاه", "25-shop-dark")]:
        pg.get_by_role("button", name=tab, exact=True).click()
        pg.wait_for_timeout(800)
        shot(pg, name)

    b.close()

print("JS errors:", errors[:10] if errors else "none")
print("DONE")
