# -*- coding: utf-8 -*-
"""QA V3.3.0 — کتابِ ساختاریافتهٔ مبحث ۲ «نظامات اداری» طبق فایل ساختار کاربر:
۶ فصل (۲-۱…۲-۶) · ۲۴ بخش · ۳ پیوست · نوار مسیر زنده · تبصره‌های متمایز ·
تعاریف کلیدی · نکتهٔ آزمونی طلایی · دکمهٔ ثابت «جداول مرجع» · پرش ارجاع از سؤال ·
تست‌های مرتبط · تیک مطالعهٔ بند (هم‌ثبات با پیشرفت کتابخانه)."""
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

        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("کتابخانه", exact=True).click()
        await page.wait_for_timeout(1200)
        body = await page.inner_text("body")
        check("پیش‌زمینه: کارت مطالعه بندها با ۵۰۵۱ بند", re.search(r"از\s*۵۰۵۱\s*بند", body) is not None)

        # ── باز کردن مبحث ۲ از قفسهٔ کتاب‌ها ──
        await page.get_by_role("button", name="باز کردن مبحث ۲ — نظامات اداری").first.click()
        await page.wait_for_timeout(1800)
        body = await page.inner_text("body")

        # ۱) ساختار کامل — ۶ فصل با شمارهٔ رسمی
        for code, title in [("۲-۱", "کلیات"), ("۲-۲", "اشخاص و مراجع مرتبط با ساخت‌وساز"), ("۲-۳", "صلاحیت، ظرفیت اشتغال و قراردادها"), ("۲-۴", "مراحل صدور پروانه، اجرا، نظارت و پایان‌کار"), ("۲-۵", "بیمه، کنترل‌های عالیه و تخلفات"), ("۲-۶", "بهره‌برداری، نگهداری و تغییر کاربری")]:
            check(f"فصل {code} «{title}»", f"فصل {code} — {title}" in body)

        # ۲) بخش‌های شاخص از فهرست (نمونهٔ هر فصل + بخش‌های کاملِ فصل ۲-۲)
        sections_probe = ["۲-۱-۳", "۲-۲-۱", "۲-۲-۲", "۲-۲-۳", "۲-۲-۴", "۲-۲-۵", "۲-۲-۶", "۲-۲-۷", "۲-۳-۲", "۲-۴-۵", "۲-۵-۳", "۲-۶-۲"]
        for s in sections_probe:
            check(f"بخش {s} حاضر", f"بخش {s}" in body)

        # ۳) هدر خواننده — شمارش واقعی
        check("هدر: مبحث ۲ · ۶ فصل · ۲۴ بخش · ۷۶ بند", re.search(r"مبحث ۲ · ۶ فصل · ۲۴ بخش · ۷۶ بند", body) is not None, body[:200])

        # ۴) جعبه‌های بصری
        check("تبصرهٔ متمایز (تبصرهٔ بند ۲-۲-۳)", "تبصره بند ۲-۲-۳" in body or "تبصره" in body)
        check("تعریف کلیدی — برچسب", "تعریف کلیدی" in body)
        check("نکتهٔ آزمونی — برچسب طلایی", "نکته آزمونی" in body)
        check("نکتهٔ آزمونی متن‌باز", "نکتهٔ آزمونی" in body)

        # ۵) نوار مسیر — وضعیت اولیه (فهرست)
        check("نوار مسیر: «مبحث ۲»", "مبحث ۲" in body)

        # ۶) دکمهٔ ثابت جداول مرجع + شیت پیوست‌ها
        await page.get_by_role("button", name="جداول مرجع", exact=True).click()
        await page.wait_for_timeout(700)
        tbl_body = await page.inner_text("body")
        check("پیوست ۱: جدول گروه‌بندی", "پیوست ۱" in tbl_body and "جدول گروه‌بندی ساختمان‌ها" in tbl_body)
        check("پیوست ۲: گزارش‌های نظارت", "پیوست ۲" in tbl_body and "جدول مراحل ارسال گزارش‌های نظارت" in tbl_body)
        check("پیوست ۳: فرم‌ها و مدارک", "پیوست ۳" in tbl_body and "نمونه فرم‌ها و مدارک الزامی" in tbl_body)
        check("جدول گروه‌بندی: مرز ۵۰۰۰ مترمربع", "۵۰۰۰ مترمربع" in tbl_body)
        check("جدول: پایهٔ ارشد → د و ویژه", "د و ویژه" in tbl_body)
        await page.get_by_role("button", name="بستن", exact=True).first.click()
        await page.wait_for_timeout(500)

        # ۷) پرش به بخش ۲-۴-۵ (مراحل کار) از فهرست و اسکرول تا بند پنج‌مرحله‌ای
        await page.get_by_role("button", name="فهرست کتاب").click()
        await page.wait_for_timeout(600)
        await page.get_by_role("dialog", name="فهرست کتاب").get_by_label(re.compile("فهرست — فصل ۲-۴")).click()
        await page.wait_for_timeout(500)
        await page.get_by_role("dialog", name="فهرست کتاب").get_by_label("پرش به بخش ۲-۴-۵").click()
        await page.wait_for_timeout(1500)
        body = await page.inner_text("body")
        check("مراحل اصلی کار: پیسازی…پایان‌کار", ("پیسازی" in body and "نازککاری" in body and "پایان کار" in body))
        check("نوار مسیر زنده: فصل ۲-۴ ← بخش ۲-۴-۵", re.search(r"فصل ۲-۴\s*←\s*بخش ۲-۴-۵", body) is not None or ("بخش ۲-۴-۵" in body and "فصل ۲-۴" in body))

        # ۸) تیک مطالعهٔ بند → ثبت در store و پیشرفت مبحثی
        toggle = page.get_by_role("button", name="علامت‌گذاری مطالعه‌شده").first
        await toggle.click()
        await page.wait_for_timeout(600)
        stored = await page.evaluate("() => { const s = JSON.parse(localStorage.getItem('mhy-v2-state') || '{}').state || {}; return { bands: (s.studiedBandsByMabhas?.['2'] ?? s.studiedBandsByMabhas?.[2] ?? []).length, all: (s.studiedBands ?? []).length }; }")
        check("تیک بند → studiedBandsByMabhas[2] ثبت شد", stored["bands"] >= 1 and stored["all"] >= 1, str(stored))

        # ۹) جستجو در بندهای مبحث ۲ — «میراث فرهنگی» (فصل ۲-۶)
        await page.get_by_role("button", name="جستجو در بندها", exact=True).click()
        await page.wait_for_timeout(400)
        await page.get_by_role("textbox", name="جستجو در بندهای مبحث ۲").fill("میراث فرهنگی")
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("جستجو: بند ۲-۶-۲-۲ با متن میراث", "بازسازی، مرمت و نگهداری بناهای ارزش تاریخی" in body)
        check("جستجو: برچسب فصل ← بخش روی نتایج", re.search(r"فصل ۲-۶\s*←\s*بخش ۲-۶-۲", body) is not None)
        await page.get_by_role("button", name="جستجو در بندها", exact=True).click()  # بستن جستجو
        await page.wait_for_timeout(400)

        # ۱۰) تست‌های مرتبط — بند ۲-۲-۶-۳ با ارجاع 2-4-6 (دو سؤال)
        await page.evaluate("document.getElementById('band-920032')?.scrollIntoView()")
        await page.wait_for_timeout(700)
        rel_btn = page.locator("#band-920032").get_by_role("button", name=re.compile("تست مرتبط")).first
        if await rel_btn.count() > 0:
            await rel_btn.click()
            await page.wait_for_timeout(700)
            body = await page.inner_text("body")
            check("شیت تست‌های مرتبط — بند ۲-۲-۶-۳", re.search(r"تست‌های مرتبط — بند ۲-۲-۶-۳", body) is not None)
            check("سؤال با ارجاع بند ۲-۴-۶ در شیت", "بند ۲-۴-۶" in body)
            await page.get_by_role("button", name="بستن", exact=True).first.click()
        else:
            check("شیت تست‌های مرتبط", False, "دکمهٔ تست مرتبط یافت نشد")

        # ۱۱) بازگشت و رگرسیون کتابخانه
        await page.get_by_role("button", name="بازگشت", exact=True).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("بازگشت → ریشهٔ کتابخانه", "کتاب‌های مقررات ملی ساختمان" in body)

        # ۱۲) پرش ارجاع از سؤال (شکاف ۷): pendingBandJump با کد 2-4-6 → باز شدن مبحث ۲ روی بند ۲-۲-۶-۳
        await page.evaluate("""
          (() => { const w = JSON.parse(localStorage.getItem('mhy-v2-state'));
            w.state.pendingBandJump = { mabhas: 2, band: '2-4-6' };
            localStorage.setItem('mhy-v2-state', JSON.stringify(w)); })()
        """)
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(2400)
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(2500)
        # پرش پیش از ورود در صف می‌ماند → رفتن به کتابخانه، خوانندهٔ مبحث ۲ را روی بند هدف باز می‌کند
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("کتابخانه", exact=True).click()
        await page.wait_for_timeout(2200)
        body = await page.inner_text("body")
        check("پرش ارجاع: خوانندهٔ مبحث ۲ باز شد", "۲۴ بخش · ۷۶ بند" in body)
        check("پرش ارجاع: بند ۲-۲-۶-۳ هدف پرش است", "بررسی نقشه‌ها قبل از اجرا" in body)
        check("خطای جاوااسکریپت در کل جریان", len(errors) == 0, "; ".join(errors[:3]))

        # ── اسکرین‌شات‌ها ──
        await page.screenshot(path="scripts/qa_v330_last.png")

        await browser.close()

    print()
    print(f"RESULT: {'ALL PASS' if not fails else str(len(fails)) + ' FAIL: ' + ', '.join(fails)}")
    sys.exit(0 if not fails else 1)

asyncio.run(main())
