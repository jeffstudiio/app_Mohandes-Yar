# -*- coding: utf-8 -*-
"""QA — بخش مباحث: فهرست‌گذاری مرتب (user spec).
Walks: مطالعه → مبحث ۴ / ۱۷ / ۱ → screenshots of فهرست + band flow; captures JS errors."""
import json
import pathlib
from playwright.sync_api import sync_playwright

OUT = pathlib.Path("/tmp/render")
OUT.mkdir(parents=True, exist_ok=True)

STATE = {
    "state": {
        "profile": {
            "onboarded": True,
            "disciplineGroup": "CIVIL",
            "disciplineTitle": "عمران",
            "competencies": [],
            "activeCompetency": None,
            "targetExam": None,
            "targetExamDate": None,
            "name": "کاربر آزمایشی",
        }
    },
    "version": 2,
}

# direct view jump is not exposed — navigate by clicking through the real UI.
with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-color-profile=srgb"])
    pg = b.new_page(viewport={"width": 430, "height": 900}, device_scale_factor=2)
    errors = []
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))

    pg.goto("http://localhost:3000/", wait_until="networkidle", timeout=60000)
    pg.evaluate("s => localStorage.setItem('mhy-v2-state', JSON.stringify(s))", STATE)
    pg.reload(wait_until="networkidle")
    pg.wait_for_timeout(2500)

    # open مطالعه tab (exact match — bottom nav)
    pg.get_by_role("button", name="مطالعه", exact=True).click()
    pg.wait_for_timeout(1200)
    pg.screenshot(path=str(OUT / "study-root.png"))

    def open_mabhas(m: int, tag: str):
        # chip aria-label uses Persian digits: «مبحث ۴ — <title>»
        fa = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
        chip = pg.locator(f'[aria-label^="مبحث {str(m).translate(fa)} "]').first
        # the chip may live inside a collapsed accordion row (clipped) — JS click bypasses clipping
        chip.evaluate("el => el.click()")
        pg.wait_for_timeout(2200)
        pg.screenshot(path=str(OUT / f"reader-{tag}.png"))
        # فهرست sheet
        pg.get_by_role("button", name="فهرست کتاب").click()
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(OUT / f"toc-{tag}.png"))
        body = pg.inner_text("body")
        pg.keyboard.press("Escape")
        pg.locator('[aria-label="بستن"]').first.click()
        pg.wait_for_timeout(400)
        # back to root
        pg.get_by_role("button", name="بازگشت").first.click()
        pg.wait_for_timeout(700)
        return body

    for m, tag in [(4, "m4"), (17, "m17"), (1, "m1")]:
        body = open_mabhas(m, tag)
        print(f"--- مبحث {m} reader text (فصل rows) ---")
        for line in body.split("\n"):
            if line.strip().startswith("فصل"):
                print("   ", line.strip()[:70])

    print("JS errors:", errors[:6] if errors else "none")
    b.close()
print("OK")
