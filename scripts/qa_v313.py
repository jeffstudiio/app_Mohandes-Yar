"""QA V3.1.3 — ویرایش متن «آزمون نظام مهندسی ۱۴۰۵» (پیش‌فرض) در شیت تاریخ آزمون.
ورودی عنوان حالا همیشه دیده می‌شود؛ با تاریخ پیش‌فرض هم قابل ذخیره است؛ خالی = بازگشت به پیش‌فرض."""
import asyncio, sys, re
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
OUT = "/home/z/my-project/tool-results"
DEFAULT_TITLE = "آزمون نظام مهندسی ۱۴۰۵"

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

        # ── ۱. باز کردن شیت از کارت شمارش ──
        cd = page.get_by_label(re.compile("مدت زمان مانده تا آزمون"))
        await cd.click()
        await page.wait_for_timeout(900)
        check("sheet opens", "تاریخ آزمون هدف" in (await page.inner_text("body")))
        await page.screenshot(path=f"{OUT}/qa_v313_01_sheet_default.png")

        # ── ۲. ورودی عنوان با حالت پیش‌فرض هم دیده می‌شود و متن پیش‌فرض دارد ──
        title_input = page.locator("#exam-title-input")
        check("title input visible with default mode", (await title_input.count()) == 1 and await title_input.is_visible())
        val = await title_input.input_value()
        check("input prefilled with default title", val == DEFAULT_TITLE, repr(val))
        # کارت پیش‌فرض هم عنوان زنده دارد
        sheet_body = await page.inner_text("body")
        check("default card shows live title", DEFAULT_TITLE in sheet_body)
        check("default card subtitle تاریخ پیش‌فرض اپ", "تاریخ پیش‌فرض اپ" in sheet_body)

        # ── ۳. تغییر متن با تاریخ پیش‌فرض ──
        NEW = "آزمون نظارت آبان ۱۴۰۶"
        await title_input.fill(NEW)
        await page.wait_for_timeout(400)
        sheet_body = await page.inner_text("body")
        check("default card title updates live", NEW in sheet_body)
        await page.screenshot(path=f"{OUT}/qa_v313_02_sheet_edited.png")
        await page.get_by_role("button", name=re.compile("ذخیره تاریخ آزمون")).click()
        await page.wait_for_timeout(900)

        # ── ۴. کارت شمارش داشبورد متن جدید + بدون برچسب سفارشی (تاریخ همان پیش‌فرض) ──
        cd_txt = await cd.inner_text()
        check("countdown shows new title", NEW in cd_txt, repr(cd_txt.strip()[:80]))
        check("no سفارشی tag (default date kept)", "سفارشی" not in cd_txt)
        check("default target date still shown", "۱۴۰۵" in cd_txt)

        # ── ۵. بازگشایی شیت: متن ذخیره‌شده در ورودی ──
        await cd.click()
        await page.wait_for_timeout(900)
        val2 = await page.locator("#exam-title-input").input_value()
        check("sheet reopens with saved custom title", val2 == NEW, repr(val2))
        # پاک کردن → بازگشت به پیش‌فرض
        await page.locator("#exam-title-input").fill("")
        await page.get_by_role("button", name=re.compile("ذخیره تاریخ آزمون")).click()
        await page.wait_for_timeout(900)
        cd_txt2 = await cd.inner_text()
        check("empty title resets to default", DEFAULT_TITLE in cd_txt2 and NEW not in cd_txt2, repr(cd_txt2.strip()[:80]))

        # ── ۶. رگرسیون حالت سفارشی: عنوان + تاریخ سفارشی + برچسب سفارشی ──
        await cd.click()
        await page.wait_for_timeout(900)
        await page.get_by_role("button", name=re.compile("تاریخ سفارشی")).click()
        await page.wait_for_timeout(500)
        check("calendar visible in custom mode", await page.locator("#exam-sheet-day").is_visible())
        await page.locator("#exam-title-input").fill("آزمون شخصی من")
        await page.get_by_role("button", name=re.compile("ذخیره تاریخ آزمون")).click()
        await page.wait_for_timeout(900)
        cd_txt3 = await cd.inner_text()
        check("custom mode saves title", "آزمون شخصی من" in cd_txt3, repr(cd_txt3.strip()[:80]))
        check("custom mode shows سفارشی tag", "سفارشی" in cd_txt3)
        await page.screenshot(path=f"{OUT}/qa_v313_03_dashboard_custom.png")

        # ── ۷. جریان کامل QA نسخهٔ قبل هنوز پاس است؟ (چک کلیدی) ──
        body = await page.inner_text("body")
        import jdatetime
        from datetime import datetime, timezone, timedelta
        tehran = datetime.now(timezone(timedelta(hours=3, minutes=30)))
        j = jdatetime.date.fromgregorian(date=tehran.date())
        wd = ["شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه"][j.weekday()]
        fa = lambda n: "".join("۰۱۲۳۴۵۶۷۸۹"[int(c)] for c in str(n))
        months = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
        expected_date = f"{wd} {fa(j.day)} {months[j.month - 1]} {fa(j.year)}"
        date_card = await page.get_by_label("تاریخ امروز", exact=True).inner_text()
        check("date card correct (dynamic)", expected_date in date_card, f"expected {expected_date} got {date_card.strip()!r}")
        check("name card label مهندس", "مهندس" in body)

        check("no page errors", not errors, "; ".join(errors[:3]))

        print("\n" + ("ALL PASS" if not fails else f"FAILED: {len(fails)} → {fails}"))
        await browser.close()
        sys.exit(0 if not fails else 1)

asyncio.run(main())
