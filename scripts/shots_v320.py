"""اسکرین‌شات نهایی لایو: پنل جزئیات مطالعه بندها + دیوار مشاهده همه."""
import asyncio, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "https://jeffstudiio.github.io/app_Mohandes-Yar"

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
        await page.wait_for_timeout(1400)

        # تیک ۳ بند در مبحث ۳ و ۱ بند در مبحث ۹ برای ردیف‌های واقعی پنل
        await page.locator('[aria-label^="باز کردن مبحث ۳ —"]').first.click()
        await page.wait_for_timeout(2400)
        ticks = page.get_by_role("button", name="علامت‌گذاری مطالعه‌شده")
        for i in range(3):
            await ticks.nth(i).click()
            await page.wait_for_timeout(200)
        await page.get_by_role("button", name="بازگشت", exact=True).first.click()
        await page.wait_for_timeout(900)
        await page.locator('[aria-label^="باز کردن مبحث ۹ —"]').first.click()
        await page.wait_for_timeout(2400)
        ticks = page.get_by_role("button", name="علامت‌گذاری مطالعه‌شده")
        await ticks.nth(0).click()
        await page.wait_for_timeout(250)
        await page.get_by_role("button", name="بازگشت", exact=True).first.click()
        await page.wait_for_timeout(900)

        await page.get_by_role("button", name="مطالعه بندها — نمایش جزئیات پیشرفت").click()
        await page.wait_for_timeout(600)
        await page.screenshot(path="/home/z/my-project/tool-results/v320_live_panel.png")
        await page.get_by_role("button", name="بستن جزئیات پیشرفت مطالعه بندها").click()
        await page.wait_for_timeout(400)

        await page.get_by_role("button", name="مشاهده همهٔ ۲۴ مبحث").first.click()
        await page.wait_for_timeout(1100)
        await page.screenshot(path="/home/z/my-project/tool-results/v320_live_wall.png")
        await browser.close()

asyncio.run(main())
