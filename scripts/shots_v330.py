# -*- coding: utf-8 -*-
"""V3.3.0 — اسکرین‌شات‌های چشمی خوانندهٔ مبحث ۲"""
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
        await page.screenshot(path="scripts/shot_v330_library.png")
        await page.get_by_role("button", name="باز کردن مبحث ۲ — نظامات اداری").first.click()
        await page.wait_for_timeout(2000)
        await page.screenshot(path="scripts/shot_v330_reader_top.png")
        # بند با تبصره (2-2-3) و نکتهٔ آزمونی
        await page.evaluate("document.getElementById('band-920011')?.scrollIntoView()")
        await page.wait_for_timeout(900)
        await page.screenshot(path="scripts/shot_v330_clause.png")
        # جداول مرجع
        await page.get_by_role("button", name="جداول مرجع", exact=True).click()
        await page.wait_for_timeout(800)
        await page.screenshot(path="scripts/shot_v330_tables.png")
        await page.get_by_role("button", name="بستن", exact=True).first.click()
        await page.wait_for_timeout(400)
        await page.get_by_role("button", name="فهرست کتاب").click()
        await page.wait_for_timeout(700)
        await page.screenshot(path="scripts/shot_v330_toc.png")
        await browser.close()
        print("shots done")

asyncio.run(main())
