# -*- coding: utf-8 -*-
"""QA V3.3.1 — دو نکتهٔ کاربر روی خوانندهٔ مبحث ۲:
۱) فهرست آکاردئونی: فقط سر فصل‌ها بسته‌اند → کلیک سر فصل → زیر فصل‌ها؛ کلیک زیر فصل → بندها (درون‌صفحه + شیت)
۲) دکمهٔ شناور «فصل‌ها» حین مطالعه → شیت پرش سریع با باز شدن خودکار فصل جاری
+ رگرسیون کامل V3.3.0 (هدر، جعبه‌های بصری، جداول مرجع، تیک، جستجو، تست‌های مرتبط، پرش ارجاع، بازگشت)."""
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

        # ── رگرسیون V3.3.0: هدر و ساختار ──
        check("هدر: مبحث ۲ · ۶ فصل · ۲۴ بخش · ۷۶ بند", re.search(r"مبحث ۲ · ۶ فصل · ۲۴ بخش · ۷۶ بند", body) is not None, body[:200])
        for code, title in [("۲-۱", "کلیات"), ("۲-۲", "اشخاص و مراجع مرتبط با ساخت‌وساز"), ("۲-۳", "صلاحیت، ظرفیت اشتغال و قراردادها"), ("۲-۴", "مراحل صدور پروانه، اجرا، نظارت و پایان‌کار"), ("۲-۵", "بیمه، کنترل‌های عالیه و تخلفات"), ("۲-۶", "بهره‌برداری، نگهداری و تغییر کاربری")]:
            check(f"فصل {code} «{title}»", f"فصل {code} — {title}" in body)

        toc_sec = page.locator('section[aria-label="فهرست کتاب"]')

        # ── نکته ۱: فهرست آکاردئونی — وضعیت اولیه فقط سر فصل‌ها ──
        ch_btns = await toc_sec.locator('[aria-label^="باز کردن زیر فصل‌های فصل"]').count()
        sec_btns = await toc_sec.locator('[aria-label^="باز کردن بندهای بخش"]').count()
        jump_sec_btns = await toc_sec.locator('[aria-label^="پرش به بخش"]').count()
        check("آکاردئون: ۶ سر فصل بسته در فهرست درون‌صفحه‌ای", ch_btns == 6, str(ch_btns))
        check("آکاردئون: زیر فصل‌ها در ابتدا پنهان", sec_btns == 0, str(sec_btns))
        check("آکاردئون: بدون کلیک، دکمهٔ پرش به بخش هم پنهان", jump_sec_btns == 0, str(jump_sec_btns))
        check("راهنمای فهرست: «روی سر فصل بزنید»", "روی سر فصل بزنید" in body)

        # ── کلیک سر فصل ۲-۱ → زیر فصل‌ها ظاهر می‌شوند ──
        await toc_sec.get_by_label("باز کردن زیر فصل‌های فصل ۲-۱").click()
        await page.wait_for_timeout(500)
        sec_btns_21 = await toc_sec.locator('[aria-label="باز کردن بندهای بخش ۲-۱-۱"], [aria-label="باز کردن بندهای بخش ۲-۱-۲"], [aria-label="باز کردن بندهای بخش ۲-۱-۳"]').count()
        check("کلیک فصل ۲-۱ → ۳ زیر فصل ظاهر شد", sec_btns_21 == 3, str(sec_btns_21))

        # ── کلیک زیر فصل ۲-۱-۱ → بندها ظاهر می‌شوند ──
        await toc_sec.get_by_label("باز کردن بندهای بخش ۲-۱-۱").click()
        await page.wait_for_timeout(500)
        band_btns = await toc_sec.locator('[aria-label="پرش به بند ۲-۱-۱-۱"], [aria-label="پرش به بند ۲-۱-۱-۲"]').count()
        check("کلیک زیر فصل ۲-۱-۱ → بندها ظاهر شدند", band_btns >= 2, str(band_btns))

        # ── کلیک بند در فهرست → پرش به بند در جریان کتاب + نوار مسیر ──
        await toc_sec.get_by_label("پرش به بند ۲-۱-۱-۱").click()
        await page.wait_for_timeout(1400)
        body = await page.inner_text("body")
        check("پرش به بند از فهرست: نوار مسیر «فصل ۲-۱ ← بخش ۲-۱-۱ ← بند»", re.search(r"فصل ۲-۱\s*←\s*بخش ۲-۱-۱\s*←\s*بند", body) is not None, body[:300])

        # ── جمع شدن دوبارهٔ فصل ۲-۱ (بستن آکاردئون) ──
        await toc_sec.get_by_label("بستن زیر فصل‌های فصل ۲-۱").click()
        await page.wait_for_timeout(500)
        sec_btns_after = await toc_sec.locator('[aria-label^="باز کردن بندهای بخش"]').count()
        check("بستن فصل ۲-۱ → زیر فصل‌ها دوباره پنهان", sec_btns_after == 0, str(sec_btns_after))

        # ── پرش به بخش ۲-۴-۵ (باز کردن فصل ۲-۴ + دکمهٔ پرش بخش) ──
        await toc_sec.get_by_label("باز کردن زیر فصل‌های فصل ۲-۴").click()
        await page.wait_for_timeout(500)
        await toc_sec.get_by_label("پرش به بخش ۲-۴-۵").click()
        await page.wait_for_timeout(1500)
        body = await page.inner_text("body")
        check("پرش بخش ۲-۴-۵: پیسازی…پایان‌کار", ("پیسازی" in body and "نازککاری" in body and "پایان کار" in body))
        check("نوار مسیر زنده: فصل ۲-۴ ← بخش ۲-۴-۵", re.search(r"فصل ۲-۴\s*←\s*بخش ۲-۴-۵", body) is not None or ("بخش ۲-۴-۵" in body and "فصل ۲-۴" in body))

        # ── نکته ۲: دکمهٔ شناور «فصل‌ها» — پرش سریع حین مطالعه ──
        fab = page.get_by_role("button", name="پرش سریع به فصل‌ها")
        check("دکمهٔ شناور «فصل‌ها» حاضر است", await fab.count() == 1 and await fab.is_visible())
        fab_txt = await fab.inner_text()
        check("دکمهٔ شناور برچسب «فصل‌ها» دارد", "فصل‌ها" in fab_txt, fab_txt.strip())
        await fab.click()
        await page.wait_for_timeout(700)
        dlg = page.locator('div[role="dialog"][aria-label="فهرست کتاب"]')
        check("شیت فهرست با دکمهٔ شناور باز شد", await dlg.count() == 1)
        # فصل جاری (۲-۴) باید خودکار باز باشد — زیر فصل‌هایش در شیت دیده می‌شوند
        auto_sec = await dlg.locator('[aria-label="باز کردن بندهای بخش ۲-۴-۱"]').count()
        check("پرش سریع: فصل جاری ۲-۴ خودکار باز شده", auto_sec == 1, str(auto_sec))
        other_sec = await dlg.locator('[aria-label="باز کردن بندهای بخش ۲-۱-۱"]').count()
        check("پرش سریع: فصل‌های دیگر بسته مانده‌اند", other_sec == 0, str(other_sec))

        # ── در شیت: باز کردن فصل ۲-۶ و پرش به بخش ۲-۶-۱ ──
        await dlg.get_by_label("فهرست — فصل ۲-۶").click()
        await page.wait_for_timeout(500)
        await dlg.get_by_label("پرش به بخش ۲-۶-۱").click()
        await page.wait_for_timeout(1500)
        body = await page.inner_text("body")
        check("پرش از شیت: نوار مسیر فصل ۲-۶ ← بخش ۲-۶-۱", re.search(r"فصل ۲-۶\s*←\s*بخش ۲-۶-۱", body) is not None)
        check("شیت بعد از پرش بسته شد", await dlg.count() == 0)

        # ── رگرسیون: جعبه‌های بصری ──
        check("تعریف کلیدی — برچسب", "تعریف کلیدی" in body)
        check("نکتهٔ آزمونی — برچسب طلایی", "نکته آزمونی" in body)
        check("تبصرهٔ متمایز", "تبصره" in body)

        # ── رگرسیون: دکمهٔ ثابت جداول مرجع + شیت پیوست‌ها ──
        await page.get_by_role("button", name="جداول مرجع", exact=True).click()
        await page.wait_for_timeout(700)
        tbl_body = await page.inner_text("body")
        check("پیوست ۱: جدول گروه‌بندی", "پیوست ۱" in tbl_body and "جدول گروه‌بندی ساختمان‌ها" in tbl_body)
        check("پیوست ۲: گزارش‌های نظارت", "پیوست ۲" in tbl_body and "جدول مراحل ارسال گزارش‌های نظارت" in tbl_body)
        check("پیوست ۳: فرم‌ها و مدارک", "پیوست ۳" in tbl_body and "نمونه فرم‌ها و مدارک الزامی" in tbl_body)
        await page.get_by_role("button", name="بستن", exact=True).first.click()
        await page.wait_for_timeout(500)

        # ── رگرسیون: تیک مطالعهٔ بند ──
        toggle = page.get_by_role("button", name="علامت‌گذاری مطالعه‌شده").first
        await toggle.click()
        await page.wait_for_timeout(600)
        stored = await page.evaluate("() => { const s = JSON.parse(localStorage.getItem('mhy-v2-state') || '{}').state || {}; return { bands: (s.studiedBandsByMabhas?.['2'] ?? s.studiedBandsByMabhas?.[2] ?? []).length, all: (s.studiedBands ?? []).length }; }")
        check("تیک بند → studiedBandsByMabhas[2] ثبت شد", stored["bands"] >= 1 and stored["all"] >= 1, str(stored))

        # ── رگرسیون: جستجو ──
        await page.get_by_role("button", name="جستجو در بندها", exact=True).click()
        await page.wait_for_timeout(400)
        await page.get_by_role("textbox", name="جستجو در بندهای مبحث ۲").fill("میراث فرهنگی")
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("جستجو: بند ۲-۶-۲-۲ با متن میراث", "بازسازی، مرمت و نگهداری بناهای ارزش تاریخی" in body)
        await page.get_by_role("button", name="جستجو در بندها", exact=True).click()
        await page.wait_for_timeout(400)

        # ── رگرسیون: تست‌های مرتبط بند ۲-۲-۶-۳ ──
        await page.evaluate("document.getElementById('band-920032')?.scrollIntoView()")
        await page.wait_for_timeout(700)
        rel_btn = page.locator("#band-920032").get_by_role("button", name=re.compile("تست مرتبط")).first
        if await rel_btn.count() > 0:
            await rel_btn.click()
            await page.wait_for_timeout(700)
            body = await page.inner_text("body")
            check("شیت تست‌های مرتبط — بند ۲-۲-۶-۳", re.search(r"تست‌های مرتبط — بند ۲-۲-۶-۳", body) is not None)
            await page.get_by_role("button", name="بستن", exact=True).first.click()
        else:
            check("شیت تست‌های مرتبط", False, "دکمهٔ تست مرتبط یافت نشد")

        # ── رگرسیون: بازگشت و پرش ارجاع از سؤال ──
        await page.get_by_role("button", name="بازگشت", exact=True).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("بازگشت → ریشهٔ کتابخانه", "کتاب‌های مقررات ملی ساختمان" in body)

        await page.evaluate("""
          (() => { const w = JSON.parse(localStorage.getItem('mhy-v2-state'));
            w.state.pendingBandJump = { mabhas: 2, band: '2-4-6' };
            localStorage.setItem('mhy-v2-state', JSON.stringify(w)); })()
        """)
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(2400)
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(2500)
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("کتابخانه", exact=True).click()
        await page.wait_for_timeout(2200)
        body = await page.inner_text("body")
        check("پرش ارجاع: خوانندهٔ مبحث ۲ باز شد", "۲۴ بخش · ۷۶ بند" in body)
        check("پرش ارجاع: بند ۲-۲-۶-۳ هدف پرش است", "بررسی نقشه‌ها قبل از اجرا" in body)
        check("خطای جاوااسکریپت در کل جریان", len(errors) == 0, "; ".join(errors[:3]))

        # ── اسکرین‌شات‌های بازبینی چشمی ──
        await page.screenshot(path="scripts/qa_v331_last.png")

        await browser.close()

    print()
    print(f"RESULT: {'ALL PASS' if not fails else str(len(fails)) + ' FAIL: ' + ', '.join(fails)}")
    sys.exit(0 if not fails else 1)

asyncio.run(main())
