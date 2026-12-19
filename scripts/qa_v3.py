"""QA V3 — onboarding fast, shop removed, reading removed, Jalali exam date, settings."""
import asyncio, sys, re
from playwright.async_api import async_playwright

BASE = "http://localhost:3000"
OUT = "/home/z/my-project/tool-results"

async def main():
    fails = []
    def check(name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))
        if not ok: fails.append(name)

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))

        await page.goto(BASE, wait_until="domcontentloaded")
        await page.wait_for_timeout(2500)

        # ── 1. onboarding: bubbles visible fast ──
        bubbles = page.locator("button[aria-pressed]")
        n = await bubbles.count()
        check("onboarding bubbles render", n >= 10, f"{n} bubbles")
        await page.screenshot(path=f"{OUT}/qa_v3_01_onboarding.png")

        # select عمران
        await page.get_by_role("button", name="عمران", exact=True).first.click()
        await page.wait_for_timeout(400)
        comps = await page.locator("text=صلاحیت آزمون").count()
        check("competency section opens on group select", comps >= 1)
        # multi-select: نظارت + اجرا
        await page.get_by_role("button", name="نظارت", exact=True).first.click()
        await page.get_by_role("button", name="اجرا", exact=True).first.click()
        await page.fill("#onb-name-input", "مهندس تست V3")
        await page.wait_for_timeout(300)
        await page.screenshot(path=f"{OUT}/qa_v3_02_selected.png")

        # submit
        await page.get_by_role("button", name=re.compile("شروع و ورود به داشبورد")).click()
        await page.wait_for_timeout(1500)

        # ── 2. dashboard: reading section + shop gone ──
        body = await page.inner_text("body")
        check("«در حال خواندن» removed", "در حال خواندن" not in body)
        check("«فروشگاه» removed", "فروشگاه" not in body)
        # 5 tabs exactly
        nav_btns = await page.locator("nav[aria-label='ناوبری اصلی'] button").count()
        check("5 tabs in bottom nav", nav_btns == 5, f"{nav_btns}")
        # countdown card shows jalali label
        cd = await page.inner_text("button[aria-label*='مدت زمان مانده تا آزمون']")
        jalali_re = re.compile(r"آبان|آذر|فروردین|خرداد")
        # پیش‌فرض ۱۴۰۵ گذشته است → پیام صادقانهٔ «برگزار شده»؛ وگرنه برچسب شمسی
        check("countdown honest (jalali or passed)", bool(jalali_re.search(cd)) or "برگزار شده" in cd, cd.strip().replace("\n", " | "))
        days_before = re.search(r"([۰-۹]+)\s*روز", cd)
        await page.screenshot(path=f"{OUT}/qa_v3_03_dashboard.png")

        # ── 3. open exam date sheet from countdown card ──
        await page.locator("button[aria-label*='مدت زمان مانده تا آزمون']").click()
        await page.wait_for_timeout(600)
        sheet = await page.inner_text("div[role='dialog']")
        check("date sheet opens", "تاریخ آزمون هدف" in sheet)
        check("sheet default shows Jalali date", "آبان" in sheet)
        await page.screenshot(path=f"{OUT}/qa_v3_04_date_sheet.png")

        # choose custom date: month خرداد, day 10, year 1406
        await page.get_by_role("button", name="تاریخ سفارشی (تقویم شمسی)").click()
        await page.wait_for_timeout(300)
        await page.locator("select[aria-label='ماه شمسی']").select_option(label="خرداد")
        await page.wait_for_timeout(200)
        await page.locator("select[aria-label='روز شمسی']").select_option(value="10")
        await page.locator("select[aria-label='سال شمسی']").select_option(value="1406")
        await page.wait_for_timeout(300)
        await page.fill("#exam-title-input", "آزمون تست سفارشی")
        preview = await page.inner_text("div[role='dialog']")
        check("preview shows chosen Jalali date", "۱۰ خرداد ۱۴۰۶" in preview, [l for l in preview.split("\n") if "خرداد" in l][:1])
        await page.screenshot(path=f"{OUT}/qa_v3_05_custom_date.png")
        await page.get_by_role("button", name=re.compile("ذخیره تاریخ آزمون")).click()
        await page.wait_for_timeout(1200)

        # dashboard reflects custom target
        cd2 = await page.inner_text("button[aria-label*='مدت زمان مانده تا آزمون']")
        check("countdown card now custom", "سفارشی" in cd2 and "خرداد" in cd2, cd2.strip().replace("\n", " | "))
        await page.screenshot(path=f"{OUT}/qa_v3_06_custom_countdown.png")

        # ── 4. settings: jalali editor ──
        await page.get_by_role("button", name="تنظیمات", exact=True).click()
        await page.wait_for_timeout(900)
        sbody = await page.inner_text("body")
        check("settings shows V3", "V3.0.0" in sbody)
        check("settings exam row shows Jalali", bool(jalali_re.search(sbody)))
        await page.get_by_role("button", name="آزمون تست سفارشی").click()
        await page.wait_for_timeout(600)
        sdialog = await page.inner_text("div[role='dialog']")
        check("settings editor has default option", "آزمون رسمی نظام مهندسی ۱۴۰۵" in sdialog)
        check("settings editor has Jalali picker", await page.locator("select[aria-label='ماه شمسی']").count() == 1)
        # reset to default
        await page.get_by_role("button", name="آزمون رسمی نظام مهندسی ۱۴۰۵").first.click()
        await page.wait_for_timeout(200)
        await page.get_by_role("button", name="ذخیره", exact=True).click()
        await page.wait_for_timeout(800)
        cd3 = await page.inner_text("button[aria-label*='مدت زمان مانده تا آزمون']") if "مدت زمان" in await page.inner_text("body") else ""
        await page.get_by_role("button", name="داشبورد", exact=True).click()
        await page.wait_for_timeout(700)
        cd3 = await page.inner_text("button[aria-label*='مدت زمان مانده تا آزمون']")
        check("reset to default works", "سفارشی" not in cd3, cd3.strip().replace("\n", " | "))

        # ── 5. all tabs load ──
        for tab in ["مطالعه", "تمرین", "آزمون"]:
            await page.get_by_role("button", name=tab, exact=True).click()
            await page.wait_for_timeout(1200)
            b = await page.inner_text("body")
            check(f"tab {tab} renders", len(b.strip()) > 50)

        await page.screenshot(path=f"{OUT}/qa_v3_07_final.png")

        real_errors = [e for e in errors if "favicon" not in e.lower() and "404" not in e or "fonts" in e.lower()]
        check("no console errors", len(errors) == 0, f"{errors[:3]}")

        await browser.close()

    print("\n=== RESULT:", "ALL PASS" if not fails else f"{len(fails)} FAILURES: {fails}")
    sys.exit(0 if not fails else 1)

asyncio.run(main())
