"""QA V3.2.0 — بازطراحی کتابخانه (بخش مطالعه) طبق ۶ بند درخواست کاربر:
۱) نام بخش → «کتابخانه» ۲) عنوان → «مباحث مقررات ملی ساختمان» ۳) جست‌وجو باقی
۴) کارت «مطالعه بندها» + پنل جزئیات درجا با دادهٔ واقعی + حفظ پیشرفت کتابخانه
۵) حذف دسته‌بندی موضوعی → قفسهٔ ۶ کتابی اسکرولی + مشاهده همه (۲۴ مبحث، جلد HTML مرجع)
۶) کتاب‌های تخصصی به‌صورت لیست ردیفی + مشاهده همه (۹)."""
import asyncio, sys, re
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"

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

        # ── بند ۱: نام تب → کتابخانه ──
        nav_bar = page.locator('nav[aria-label="ناوبری اصلی"]')
        check("بند۱: تب «کتابخانه»", await nav_bar.get_by_text("کتابخانه", exact=True).count() == 1)
        check("بند۱: تب «مطالعه» حذف شد", await nav_bar.get_by_text("مطالعه", exact=True).count() == 0)
        await nav_bar.get_by_text("کتابخانه", exact=True).click()
        await page.wait_for_timeout(1500)

        body = await page.inner_text("body")
        # ── بند ۲: عنوان جدید ──
        check("بند۲: عنوان «مباحث مقررات ملی ساختمان»", "مباحث مقررات ملی ساختمان" in body)
        check("بند۲: «کتاب مباحث» حذف شد", "کتاب مباحث" not in body)
        check("بند۲: «مسیر شما در کتاب مباحث» حذف شد", "مسیر شما" not in body)
        check("بند۲: سربرگ «کتابخانه»", "کتابخانه" in body)
        check("بند۲: ۲۴ مبحث در سربرگ", re.search(r"۲۴ مبحث", body) is not None)
        # ── بند ۳: جست‌وجو ──
        check("بند۳: جست‌وجو باقی است", "جست‌وجو در" in body)
        check("بند۵: دسته‌بندی موضوعی حذف شد", "دسته‌بندی موضوعی" not in body)

        # ── بند ۴: کارت مطالعه بندها + پنل درجا (حالت خالی) ──
        card = page.get_by_role("button", name="مطالعه بندها — نمایش جزئیات پیشرفت")
        check("بند۴: کارت «مطالعه بندها»", await card.count() == 1)
        card_text = await card.inner_text()
        check("بند۴: شمارش واقعی از کل بندها", re.search(r"از\s*۵۰۵۱\s*بند", card_text) is not None, card_text[:80])
        await card.click()
        await page.wait_for_timeout(500)
        b2 = await page.inner_text("body")
        check("بند۴: پنل جزئیات درجا باز شد", "جزئیات پیشرفت مطالعه بندها" in b2)
        check("بند۴: دکمهٔ بستن", "بستن" in b2)
        check("بند۴: متن شمارش واقعی", ("بند را مطالعه کرده‌اید" in b2) and ("باقی‌مانده" in b2))
        check("بند۴: حالت خالی صادقانه", "هنوز بندی مطالعه نشده" in b2)
        await page.get_by_role("button", name="بستن جزئیات پیشرفت مطالعه بندها").click()
        await page.wait_for_timeout(400)

        # ── بند ۵: قفسهٔ ۶ کتابی — ۲۴ جلد مینی + نوار طلایی + مشاهده همه ──
        shelf = page.get_by_role("group", name="کتاب‌های مقررات — اسکرول افقی")
        check("بند۵: قفسهٔ اسکرولی", await shelf.count() == 1)
        minis = await page.locator('[aria-label^="باز کردن مبحث"]').count()
        check("بند۵: ۲۴ جلد مینی (مبحث ۲۴ هم)", minis == 24, str(minis))
        check("بند۵: جلد مبحث ۲۴ — انطباق شهری", await page.locator('[aria-label*="انطباق شهری ساختمان"]').count() >= 1)
        bands = await page.get_by_text("مقررات ملّی ساختمان", exact=True).count()
        check("بند۵: نوار طلایی روی جلدها", bands >= 24, str(bands))
        w = await page.locator('[aria-label^="باز کردن مبحث"]').first.bounding_box()
        check("بند۵: جلد مینی ~۵۶px (۶ کتاب در یک نما)", bool(w) and 50 <= w["width"] <= 62, str(w))

        # ── بند ۴ (داده واقعی): تیک ۲ بند در مبحث ۳ → پنل ──
        await page.locator('[aria-label="باز کردن مبحث ۳ — حفاظت ساختمان‌ها در مقابل حریق"]').first.click()
        await page.wait_for_timeout(2400)
        ticks = page.get_by_role("button", name="علامت‌گذاری مطالعه‌شده")
        n = await ticks.count()
        check("خوانندهٔ مبحث ۳ با بندها", n >= 2, f"{n} بند")
        await ticks.nth(0).click()
        await page.wait_for_timeout(250)
        await ticks.nth(1).click()
        await page.wait_for_timeout(450)
        await page.get_by_role("button", name="بازگشت", exact=True).first.click()
        await page.wait_for_timeout(1000)
        card_text2 = await page.get_by_role("button", name="مطالعه بندها — نمایش جزئیات پیشرفت").inner_text()
        check("بند۴: شمارش کارت → ۲", re.search(r"^\s*۲\s*$", card_text2.split("از")[0].strip().splitlines()[-1] if "از" in card_text2 else "") is not None or "۲\n" in card_text2, card_text2[:60])
        await page.get_by_role("button", name="مطالعه بندها — نمایش جزئیات پیشرفت").click()
        await page.wait_for_timeout(500)
        b4 = await page.inner_text("body")
        check("بند۴: ردیف «مبحث ۳» با عنوان واقعی", "مبحث ۳ — حفاظت ساختمان‌ها در مقابل حریق" in b4)
        check("بند۴: درصد اعشاری (نه ٪۰ خام)", "٪۰٫" in b4)
        check("بند۴: پنل جمع واقعی ۲ بند", "۲ بند را مطالعه کرده‌اید" in b4 or "شما تاکنون ۲ بند" in b4)
        await page.get_by_role("button", name="بستن جزئیات پیشرفت مطالعه بندها").click()
        await page.wait_for_timeout(300)

        # ── بند ۵ (ادامه): مشاهده همه → دیوار کامل ──
        await page.get_by_role("button", name="مشاهده همهٔ ۲۴ مبحث").first.click()
        await page.wait_for_timeout(1000)
        b5 = await page.inner_text("body")
        check("بند۵: دیوار — سربرگ کتابخانه مقررات", "کتابخانه مقررات" in b5)
        check("بند۵: دیوار — مبحث ۲۴ «در انتظار متن کامل»", "در انتظار متن کامل" in b5)
        wall24 = await page.locator('[aria-label="مبحث ۲۴ — انطباق شهری ساختمان"]').count()
        check("بند۵: جلد rail مبحث ۲۴ در دیوار", wall24 >= 1)
        await page.locator('[aria-label="مبحث ۲۴ — انطباق شهری ساختمان"]').first.click()
        await page.wait_for_timeout(1800)
        b6 = await page.inner_text("body")
        check("بند۵: مبحث ۲۴ → «متن موجود نیست» بدون محتوای جعلی", "متن کامل این مبحث هنوز موجود نیست" in b6)
        # onBack خواننده مستقیم به ریشه می‌رود (exact تا با aria-label «بازگشت به …» ریل اخیر اشتباه نشود)
        await page.get_by_role("button", name="بازگشت", exact=True).first.click()
        await page.wait_for_timeout(900)

        # ── بند ۶: کتاب‌های تخصصی — لیست ردیفی + مشاهده همه (۹) ──
        b7 = await page.inner_text("body")
        check("بند۶: پیل کد «۲۸۰۰»", "۲۸۰۰" in b7)
        rows0 = await page.locator('[aria-label^="باز کردن "]:not([aria-label^="باز کردن مبحث"])').count()
        check("بند۶: ۴ ردیف در حالت خلاصه", rows0 == 4, str(rows0))
        await page.get_by_role("button", name=re.compile(r"مشاهده همه \(۹\)")).click()
        await page.wait_for_timeout(450)
        rows1 = await page.locator('[aria-label^="باز کردن "]:not([aria-label^="باز کردن مبحث"])').count()
        check("بند۶: ۹ ردیف پس از «مشاهده همه»", rows1 == 9, str(rows1))
        await page.get_by_role("button", name="نمایش خلاصه").click()
        await page.wait_for_timeout(400)
        await page.locator('[aria-label^="باز کردن آیین‌نامه طراحی"]').first.click()
        await page.wait_for_timeout(2000)
        b8 = await page.inner_text("body")
        check("بند۶: خوانندهٔ کتاب تخصصی باز شد", ("فهرست کتاب" in b8) or ("محتوای مطالعه این کتاب" in b8))
        await page.get_by_role("button", name="بازگشت", exact=True).first.click()
        await page.wait_for_timeout(800)

        # ── بند ۴ (حفظ): پیشرفت کتابخانه ──
        b9 = await page.inner_text("body")
        check("بند۴: بخش پیشرفت کتابخانه حفظ شد", "پیشرفت کتابخانه" in b9)
        check("بند۴: شمارش کل بندها", ("بند از" in b9) and ("بند موجود" in b9))

        # ── رگرسیون سبک: داشبورد دست‌نخورده ──
        await nav_bar.get_by_text("داشبورد").click()
        await page.wait_for_timeout(1100)
        b10 = await page.inner_text("body")
        check("رگرسیون: داشبورد — نام کاربر", "مصطفی جعفری" in b10)
        check("رگرسیون: داشبورد — کارت شمارش", "مدت زمان مانده تا آزمون" in b10)

        # اسکرین‌شات کتابخانه
        await nav_bar.get_by_text("کتابخانه", exact=True).click()
        await page.wait_for_timeout(1200)
        await page.screenshot(path="/home/z/my-project/tool-results/v320_library_root.png")

        check("بدون خطای صفحه", not errors, "; ".join(errors[:3]))
        await browser.close()

    print(("ALL PASS" if not fails else f"FAILED: {len(fails)} -> {fails}"))
    sys.exit(1 if fails else 0)

asyncio.run(main())
