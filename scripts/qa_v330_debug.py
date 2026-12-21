# -*- coding: utf-8 -*-
"""Debug V3.3.0 — تیک بند و تست مرتبط در خوانندهٔ مبحث ۲"""
import asyncio, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        page.on("console", lambda m: print("CONSOLE:", m.type, m.text[:200]) if m.type in ("error", "warning") else None)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))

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
        await page.wait_for_timeout(2000)

        # تعداد دکمه‌های تیک
        n_toggle = await page.get_by_role("button", name="علامت‌گذاری مطالعه‌شده").count()
        print("toggle buttons visible:", n_toggle)
        # کلیک روی اولین
        await page.get_by_role("button", name="علامت‌گذاری مطالعه‌شده").first.click()
        await page.wait_for_timeout(800)
        state = await page.evaluate("() => { const s = JSON.parse(localStorage.getItem('mhy-v2-state')); return { studied: (s.studiedBands??[]).slice(0,5), byM: s.studiedBandsByMabhas }; }")
        print("after click state:", state)
        print("pressed buttons:", await page.locator('[aria-pressed="true"]').count())
        # api questions fetch check — related chip count
        chips = await page.locator('button:has-text("تست مرتبط")').count()
        print("related chips on page:", chips)
        qapi = await page.evaluate("fetch('/api/mhy/questions?mabhas=2&limit=100').then(r=>r.json()).then(j=>j.items.filter(q=>q.citation&&q.citation.band).map(q=>q.citation.band).slice(0,12))")
        print("citation bands from api:", qapi)
        print("pageerrors:", errors[:4])
        await page.screenshot(path="scripts/qa_v330_debug.png")
        await browser.close()

asyncio.run(main())
