"""Verify LIVE site (GitHub Pages) — V3.1 features end-to-end."""
import random
import asyncio, re, sys
from playwright.async_api import async_playwright

BASE = "https://jeffstudiio.github.io/app_Mohandes-Yar/"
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
        await page.goto(f"{BASE}?cb={random.randint(1, 10**9)}", wait_until="domcontentloaded") # cache-bust CDN edge
        await page.evaluate("localStorage.clear()")
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(3500)

        html = await page.content()
        check("live onboarding transparency (0.56)", "rgba(255,255,255,0.56)" in html)
        body0 = await page.inner_text("body")
        check("live: badge ویژه آزمون", "ویژه آزمون نظام مهندسی" in body0)
        check("live: title مشخصات خود را وارد کنید", "مشخصات خود را وارد کنید" in body0)

        await page.get_by_role("button", name="عمران", exact=True).first.click()
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name="نظارت", exact=True).first.click()
        await page.wait_for_timeout(400)
        await page.fill("#onb-name-input", "مصطفی جعفری")
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(3000)

        body = await page.inner_text("body")
        check("live: مهندس مصطفی جعفری", "مهندس مصطفی جعفری" in body)
        check("live: subtitle عمران · نظارت", re.search(r"عمران\s*·\s*نظارت", body) is not None)
        check("live: سال تحصیلی removed", "سال تحصیلی" not in body)
        check("live: hh:mm:ss removed", re.search(r"\d:\d\d:\d\d", body) is None)
        check("live: countdown hint", "برای تنظیم تاریخ بزنید" in body)
        check("live: library line removed", "کتابخانه:" not in body)
        check("live: weekly گزارش کامل", "گزارش کامل" in body)
        check("live: news real items", ("تعرفه" in body) or ("نظام مهندسی" in body and "اخبار حوزهٔ" in body or "منبع: inbr.ir" in body))
        v_in_js = await page.evaluate("""async () => {
            const srcs = [...document.querySelectorAll('script[src]')].map(x => x.src);
            for (const u of srcs) {
                try { const t = await fetch(u).then(r => r.text()); if (t.includes('V3.1.1')) return true; } catch {}
            }
            return false;
        }""")
        check("live: V3.1.1 in js bundle", v_in_js)

        # weekly sheet live
        await page.get_by_label(re.compile("فعالیت هفته — مشاهدهٔ")).click()
        await page.wait_for_timeout(1300)
        sh = await page.inner_text("body")
        check("live: activity sheet + wave svg", await page.locator('svg[aria-label*="نمودار موجی"]').count() == 1)
        await page.get_by_role("tab", name="ماه").click()
        await page.wait_for_timeout(800)
        check("live: month trend", "روند ۳۰ روز اخیر" in (await page.inner_text("body")))
        await page.screenshot(path=f"{OUT}/live_v31_activity.png")

        await browser.close()

    print(f"\n=== LIVE {'ALL PASS' if not fails else f'{len(fails)} FAIL: ' + ', '.join(fails)} ===")
    sys.exit(0 if not fails else 1)

asyncio.run(main())
