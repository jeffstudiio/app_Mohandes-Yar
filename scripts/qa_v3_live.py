"""Final QA on the LIVE GitHub Pages deployment (V3)."""
import asyncio, re, sys
from playwright.async_api import async_playwright

URL = "https://jeffstudiio.github.io/app_Mohandes-Yar/"

async def main():
    fails = []
    def check(name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))
        if not ok: fails.append(name)

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(4000)

        n = await page.locator("button[aria-pressed]").count()
        check("live: onboarding bubbles", n >= 10, f"{n}")
        body = await page.inner_text("body")
        check("live: V3 stats line", "۲۱۹۱ سؤال واقعی" in body)
        # fonts no longer 404 — check loaded
        fonts_ok = await page.evaluate("[...document.fonts].some(f => f.family.toLowerCase().includes('vazir') && f.status === 'loaded')")
        check("live: Vazirmatn loaded", fonts_ok)
        await page.screenshot(path="/home/z/my-project/tool-results/qa_v3_live_01.png")

        await page.get_by_role("button", name="عمران", exact=True).first.click()
        await page.get_by_role("button", name="بهسازی", exact=True).first.click()
        await page.get_by_role("button", name=re.compile("شروع و ورود به داشبورد")).click()
        await page.wait_for_timeout(2500)
        body2 = await page.inner_text("body")
        check("live: dashboard", "مدت زمان مانده تا آزمون" in body2)
        check("live: no shop tab", "فروشگاه" not in body2)
        check("live: no reading section", "در حال خواندن" not in body2)
        nav_btns = await page.locator("nav[aria-label='ناوبری اصلی'] button").count()
        check("live: 5 tabs", nav_btns == 5, str(nav_btns))
        await page.screenshot(path="/home/z/my-project/tool-results/qa_v3_live_02.png")

        # jalali sheet
        await page.locator("button[aria-label*='مدت زمان مانده تا آزمون']").click()
        await page.wait_for_timeout(800)
        await page.get_by_role("button", name="تاریخ سفارشی (تقویم شمسی)").click()
        await page.wait_for_timeout(400)
        await page.locator("select[aria-label='ماه شمسی']").select_option(label="مهر")
        await page.locator("select[aria-label='روز شمسی']").select_option(value="1")
        await page.locator("select[aria-label='سال شمسی']").select_option(value="1406")
        await page.wait_for_timeout(400)
        prev = await page.inner_text("div[role='dialog']")
        check("live: jalali preview ۱ مهر ۱۴۰۶", "۱ مهر ۱۴۰۶" in prev)
        await page.screenshot(path="/home/z/my-project/tool-results/qa_v3_live_03.png")

        check("live: no console errors", len(errors) == 0, f"{errors[:2]}")
        await browser.close()
    print("\n=== RESULT:", "ALL PASS" if not fails else f"FAILURES: {fails}")
    sys.exit(0 if not fails else 1)

asyncio.run(main())
