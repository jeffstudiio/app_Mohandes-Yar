#!/usr/bin/env python3
"""QA: new dashboard layout per user sketch — header/quote/cards/weekly/3-buttons/progress."""
from playwright.sync_api import sync_playwright
import json, os

OUT = "/tmp/render"
URL = "http://localhost:3000"

STATE = {
    "state": {
        "theme": "light",
        "profile": {
            "onboarded": True,
            "name": "علی رضایی",
            "disciplineGroup": "CIVIL",
            "disciplineTitle": "عمران",
            "competencies": ["CIVIL-SUPERVISION", "CIVIL-EXECUTION"],
            "activeCompetency": "CIVIL-SUPERVISION",
        },
    },
    "version": 2,
}

errors = []
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errors.append(str(e)[:200]))
    pg.goto(URL, wait_until="domcontentloaded")
    pg.evaluate(f"localStorage.setItem('mhy-v2-state', {json.dumps(json.dumps(STATE))})")
    pg.reload(wait_until="networkidle")
    pg.wait_for_timeout(2200)
    pg.screenshot(path=f"{OUT}/dash-1.png")

    # all sketch blocks present?
    for probe in ["نام و نام خانوادگی", "تاریخ روز", "مدت زمان مانده تا آزمون", "آخرین اخبار نظام مهندسی",
                  "فعالیت هفته", "ادامه مطالعه", "ادامه تمرین", "ادامه آزمون", "پیشرفت صلاحیت‌ها"]:
        n = pg.get_by_text(probe, exact=False).count()
        print(f"  [{ 'OK' if n else 'MISS' }] {probe}: {n}")

    # quote shuffle works
    q0 = pg.get_by_label("جملات انگیزشی و مهندسی").inner_text()
    pg.get_by_role("button", name="جمله بعدی").click()
    pg.wait_for_timeout(300)
    q1 = pg.get_by_label("جملات انگیزشی و مهندسی").inner_text()
    print("quote-changed:", q0[:24] != q1[:24])

    # countdown ticking
    c1 = pg.get_by_label("مدت زمان مانده تا آزمون").inner_text()
    pg.wait_for_timeout(1600)
    c2 = pg.get_by_label("مدت زمان مانده تا آزمون").inner_text()
    print("countdown-ticks:", c1 != c2)

    # weekly bars rendered
    bars = pg.locator("section[aria-label='فعالیت هفته'] div[aria-hidden]").count()
    print("weekly-bars:", bars)

    pg.evaluate("window.scrollTo(0, 640)")
    pg.wait_for_timeout(400)
    pg.screenshot(path=f"{OUT}/dash-2.png")

    # continue practice → practice tab
    pg.get_by_role("button", name="ادامه تمرین").click()
    pg.wait_for_timeout(1500)
    on_practice = pg.locator("nav[aria-label='ناوبری اصلی'] [aria-current='page']").inner_text()
    print("practice-nav:", on_practice.strip())

    ctx.close()
    browser.close()

for f in ["dash-1", "dash-2"]:
    fp = f"{OUT}/{f}.png"
    print(f, os.path.getsize(fp) // 1024, "KB" if os.path.exists(fp) else "MISSING")
print("PAGE-ERRORS:", errors if errors else "none")
