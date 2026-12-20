"""پروب ناوبری: دیوار → خوانندهٔ مبحث ۲۴ → بازگشت — کجا هستیم؟"""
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
        await page.wait_for_timeout(2000)
        await page.get_by_role("button", name="عمران", exact=True).first.click()
        await page.wait_for_timeout(400)
        await page.get_by_role("button", name="نظارت", exact=True).first.click()
        await page.wait_for_timeout(300)
        await page.fill("#onb-name-input", "مصطفی جعفری")
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(2500)
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("کتابخانه", exact=True).click()
        await page.wait_for_timeout(1400)

        await page.get_by_role("button", name="مشاهده همهٔ ۲۴ مبحث").first.click()
        await page.wait_for_timeout(1000)
        b = await page.inner_text("body")
        print("WALL:", "کتابخانه مقررات" in b)

        await page.locator('[aria-label="مبحث ۲۴ — انطباق شهری ساختمان"]').first.click()
        await page.wait_for_timeout(1800)
        b = await page.inner_text("body")
        print("READER24:", "متن کامل این مبحث هنوز موجود نیست" in b)

        backs = await page.get_by_role("button", name="بازگشت").count()
        print("back buttons:", backs)
        await page.get_by_role("button", name="بازگشت").first.click()
        await page.wait_for_timeout(900)
        b = await page.inner_text("body")
        print("AFTER 1st BACK: root?", "کتاب‌های تخصصی" in b, "| wall?", "کتابخانه مقررات" in b, "| ۲۸۰۰?", "۲۸۰۰" in b)
        backs2 = await page.get_by_role("button", name="بازگشت").count()
        print("back buttons now:", backs2)
        if backs2:
            names = []
            for i in range(min(backs2, 5)):
                btn = page.get_by_role("button", name="بازگشت").nth(i)
                names.append(await btn.get_attribute("aria-label"))
            print("back names:", names)
            await page.get_by_role("button", name="بازگشت").first.click()
            await page.wait_for_timeout(900)
            b = await page.inner_text("body")
            print("AFTER 2nd BACK: root?", "کتاب‌های تخصصی" in b, "| wall?", "کتابخانه مقررات" in b, "| ۲۸۰۰?", "۲۸۰۰" in b)
        await browser.close()

asyncio.run(main())
