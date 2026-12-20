"""QA V3.1.2 — چهار بند جدید داشبورد:
۱) لیبل «مهندس» + خط دوم فقط نام (بدون پیشوند) ۲) تاریخ کامل «شنبه ۲۸ آذر ۱۴۰۵»
۳) حذف متن «آزمون برگزار شده …» ۴) کارت اخبار → شیت اخبار با لیست اسکرولی کامل"""
import asyncio, sys, re
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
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
        page.on("pageerror", lambda e: errors.append(str(e)))

        await page.goto(BASE)
        await page.evaluate("localStorage.clear()")
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(2200)

        # ── ورود ──
        await page.get_by_role("button", name="عمران", exact=True).first.click()
        await page.wait_for_timeout(400)
        await page.get_by_role("button", name="نظارت", exact=True).first.click()
        await page.wait_for_timeout(300)
        await page.fill("#onb-name-input", "مصطفی جعفری")
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(2600)

        # ── بند ۱: لیبل مهندس + خط دوم فقط نام ──
        name_card = await page.get_by_label("نام کاربر", exact=True).inner_text()
        check("label exactly مهندس", name_card.split("\n")[0].strip() == "مهندس", repr(name_card.split("\n")[0]))
        check("name line = فقط مصطفی جعفری", "مصطفی جعفری" in name_card)
        check("no مهندس prefix on name line", "مهندس مصطفی جعفری" not in name_card)
        await page.screenshot(path=f"{OUT}/qa_v312_01_dashboard.png")

        # ── بند ۲: تاریخ کامل درست (داینامیک — با jdatetime محاسبه می‌شود) ──
        date_card = await page.get_by_label("تاریخ امروز", exact=True).inner_text()
        dm = re.search(r"(یکشنبه|دوشنبه|سه‌شنبه|چهارشنبه|پنجشنبه|جمعه|شنبه)\s+([۰-۹]+)\s+([آ-ی‌]+)\s+([۰-۹]+)", date_card)
        check("date card full jalali format", dm is not None, repr(date_card.strip()))
        import jdatetime
        from datetime import datetime, timezone, timedelta
        tehran = datetime.now(timezone(timedelta(hours=3, minutes=30)))
        j = jdatetime.date.fromgregorian(date=tehran.date())
        wd = ["شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه"][j.weekday()]
        fa = lambda n: "".join("۰۱۲۳۴۵۶۷۸۹"[int(c)] for c in str(n))
        months = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
        expected_date = f"{wd} {fa(j.day)} {months[j.month - 1]} {fa(j.year)}"
        check("date card matches today (dynamic)", expected_date in date_card, f"expected {expected_date!r} got {date_card.strip()!r}")
        check("date wrong-order removed", "آذر ۲۸, شنبه" not in date_card and re.search(r"[۰-۹]+ [آ-ی]+ [۰-۹]+, ", date_card) is None)

        # ── بند ۳: حذف متن آزمون برگزار شده ──
        body = await page.inner_text("body")
        check("«آزمون برگزار شده» removed", "آزمون برگزار شده" not in body)
        check("«برای دور بعد» removed", "برای دور بعد" not in body)
        # کارت شمارش همچنان عنوان + تاریخ هدف دارد
        cd = await page.get_by_label(re.compile("مدت زمان مانده تا آزمون")).inner_text()
        check("countdown still shows title · date", ("·" in cd and "روز" in cd), repr(cd.strip()[:60]))

        # ── بند ۴: کارت اخبار → شیت اخبار ──
        news_card = page.get_by_label("آخرین اخبار نظام مهندسی — مشاهدهٔ صفحهٔ اخبار", exact=True)
        check("news card clickable exists", (await news_card.count()) == 1)
        check("news footer همهٔ اخبار chip", "همهٔ اخبار" in (await news_card.inner_text()))
        await news_card.click()
        await page.wait_for_timeout(1000)
        sh = await page.inner_text("body")
        check("news sheet opens", "به‌روزرسانی خودکار هر ۲۴ ساعت" in sh)
        n_links = await page.locator('[role="dialog"] a[target=_blank]').count()
        check("news sheet full list ≥ 3 items", n_links >= 3, f"{n_links} links")
        # اسکرول‌پذیر بودن لیست
        sc = await page.evaluate("""() => {
            const el = document.querySelector('[role="dialog"] .phone-scroll');
            return el ? {sh: el.scrollHeight, ch: el.clientHeight} : null;
        }""")
        check("news list scrollable", sc is not None and sc["sh"] > sc["ch"], str(sc))
        check("news sheet count pill", re.search(r"[۰-۹]+ خبر", sh) is not None)
        check("news age label (امروز/دیروز/تاریخ)", ("امروز" in sh) or ("دیروز" in sh) or re.search(r"(شنبه|جمعه|پنجشنبه) [۰-۹]+ ", sh) is not None)
        await page.screenshot(path=f"{OUT}/qa_v312_02_news_sheet.png")
        # اسکرول واقعی لیست
        await page.evaluate("() => { const el = document.querySelector('[role=\"dialog\"] .phone-scroll'); if (el) el.scrollTop = el.scrollHeight; }")
        await page.wait_for_timeout(500)
        await page.keyboard.press("Escape")
        await page.wait_for_timeout(700)
        body2 = await page.inner_text("body")
        check("news sheet closes", "به‌روزرسانی خودکار هر ۲۴ ساعت" not in body2)

        # ── رگرسیون: شیت‌های دیگر سالم ──
        await page.get_by_label(re.compile("مدت زمان مانده تا آزمون")).click()
        await page.wait_for_timeout(900)
        check("exam date sheet still works", "تاریخ آزمون هدف" in (await page.inner_text("body")))
        await page.keyboard.press("Escape")
        await page.wait_for_timeout(600)
        await page.get_by_label(re.compile("فعالیت هفته — مشاهدهٔ")).click()
        await page.wait_for_timeout(1100)
        check("activity sheet still works", "فعالیت مطالعه و تمرین" in (await page.inner_text("body")))
        await page.keyboard.press("Escape")
        await page.wait_for_timeout(600)

        check("no page errors", not errors, "; ".join(errors[:3]))

        print("\n" + ("ALL PASS" if not fails else f"FAILED: {len(fails)} → {fails}"))
        await browser.close()
        sys.exit(0 if not fails else 1)

asyncio.run(main())
