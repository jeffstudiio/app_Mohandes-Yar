"""QA V3 static export (Pages simulation) — two-phase bootstrap, fonts, onboarding, dashboard."""
import asyncio, re, sys
from playwright.async_api import async_playwright

BASE = "http://localhost:8901/app_Mohandes-Yar/"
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
        errors, failed404 = [], []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: failed404.append(r.url) if r.status == 404 else None)
        page.on("pageerror", lambda e: errors.append(str(e)))

        await page.goto(BASE, wait_until="domcontentloaded")
        await page.wait_for_timeout(2500)

        bubbles = page.locator("button[aria-pressed]")
        n = await bubbles.count()
        check("static: onboarding bubbles (fast phase)", n >= 10, f"{n} bubbles")
        body = await page.inner_text("body")
        # V3.1.1: متن پایانی آمار («۲۱۹۱ سؤال واقعی · …») طبق دستور کاربر حذف شد
        check("static: onboarding footer stats removed", "سؤال واقعی ·" not in body)
        check("static: badge ویژه آزمون", "ویژه آزمون نظام مهندسی" in body)
        check("static: title مشخصات خود را وارد کنید", "مشخصات خود را وارد کنید" in body)
        await page.screenshot(path=f"{OUT}/qa_v3s_01_onboarding.png")

        # fonts: no 404 at all
        font404 = [u for u in failed404 if "font" in u.lower() or ".ttf" in u.lower()]
        check("static: no font 404", len(font404) == 0, f"{font404[:2]}")
        fonts_ok = await page.evaluate("document.fonts.check('12px Vazirmatn') || document.fonts.check('12px \\'__Vazirmatn\\'') || [...document.fonts].some(f => f.family.toLowerCase().includes('vazir') && f.status === 'loaded')")
        check("static: Vazirmatn font loaded", fonts_ok)

        # full bootstrap upgrade happened in background? (mabhasIndex present → library line)
        await page.get_by_role("button", name="عمران", exact=True).first.click()
        await page.get_by_role("button", name="نظارت", exact=True).first.click()
        await page.get_by_role("button", name="ورود").click()
        await page.wait_for_timeout(1500)
        body2 = await page.inner_text("body")
        check("static: dashboard renders", "مدت زمان مانده تا آزمون" in body2)
        check("static: فروشگاه removed", "فروشگاه" not in body2)
        check("static: در حال خواندن removed", "در حال خواندن" not in body2)
        nav_btns = await page.locator("nav[aria-label='ناوبری اصلی'] button").count()
        check("static: 5 tabs", nav_btns == 5, str(nav_btns))

        # exam date sheet flow (custom future date)
        await page.locator("button[aria-label*='مدت زمان مانده تا آزمون']").click()
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name="تاریخ سفارشی (تقویم شمسی)").click()
        await page.wait_for_timeout(300)
        await page.locator("select[aria-label='ماه شمسی']").select_option(label="مهر")
        await page.locator("select[aria-label='روز شمسی']").select_option(value="5")
        await page.locator("select[aria-label='سال شمسی']").select_option(value="1406")
        await page.wait_for_timeout(300)
        prev = await page.inner_text("div[role='dialog']")
        check("static: preview ۵ مهر ۱۴۰۶", "۵ مهر ۱۴۰۶" in prev, [l for l in prev.split("\\n") if "مهر" in l][:1])
        await page.get_by_role("button", name=re.compile("ذخیره تاریخ آزمون")).click()
        await page.wait_for_timeout(1200)
        cd = await page.inner_text("button[aria-label*='مدت زمان مانده تا آزمون']")
        check("static: custom countdown live", "مهر" in cd and "سفارشی" in cd, cd.strip().replace("\\n", " | "))
        # countdown > 0 for future date
        m = re.search(r"([۰-۹]+)\s*\n?روز", cd)
        check("static: days > 0", m and m.group(1) != "۰", m.group(1) if m else "?")
        await page.screenshot(path=f"{OUT}/qa_v3s_02_dashboard.png")

        all404 = [u for u in failed404 if not u.endswith("favicon")]
        check("static: no 404 resources", len(all404) == 0, f"{all404[:3]}")
        real_errors = [e for e in errors if "404" not in e]
        check("static: no console errors", len(real_errors) == 0, f"{real_errors[:3]}")

        await browser.close()
    print("\n=== RESULT:", "ALL PASS" if not fails else f"{len(fails)} FAILURES: {fails}")
    sys.exit(0 if not fails else 1)

asyncio.run(main())
