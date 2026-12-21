# -*- coding: utf-8 -*-
"""اسکرین‌شات‌های بازبینی چشمی V3.3.1 — فهرست آکاردئونی و دکمهٔ شناور فصل‌ها."""
import asyncio, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        await page.goto(BASE)
        await page.evaluate("localStorage.clear()")
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(2200)
        await page.get_by_role("button", name="عمران", exact=True).first.click()
        await page.wait_for_timeout(400)
        await page.get_by_role("button", name="نظارت", exact=True).first.click()
        await page.wait_for_timeout(300)
        await page.fill("#onb-name-input", "مصطفی جعفری")
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(2600)
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("کتابخانه", exact=True).click()
        await page.wait_for_timeout(1200)
        await page.get_by_role("button", name="باز کردن مبحث ۲ — نظامات اداری").first.click()
        await page.wait_for_timeout(1800)

        toc = page.locator('section[aria-label="فهرست کتاب"]')
        # ۱) فهرست بسته + دکمهٔ شناور
        await toc.scroll_into_view_if_needed()
        await page.wait_for_timeout(600)
        await page.screenshot(path="scripts/shot_1_toc_collapsed.png")
        # ۲) فصل ۲-۲ باز → زیر فصل‌ها؛ بخش ۲-۲-۴ باز → بندها
        await toc.get_by_label("باز کردن زیر فصل‌های فصل ۲-۲").click()
        await page.wait_for_timeout(400)
        await toc.get_by_label("باز کردن بندهای بخش ۲-۲-۴").click()
        await page.wait_for_timeout(400)
        await toc.get_by_label("پرش به بند ۲-۲-۴-۲").scroll_into_view_if_needed()
        await page.wait_for_timeout(600)
        await page.screenshot(path="scripts/shot_2_toc_expanded.png")
        # ۳) دکمهٔ شناور + شیت با فصل جاری باز
        await page.evaluate("window.scrollTo(0,0)")
        await page.get_by_role("button", name="پرش سریع به فصل‌ها").click()
        await page.wait_for_timeout(800)
        await page.screenshot(path="scripts/shot_3_fab_sheet.png")
        await browser.close()

asyncio.run(main())
