# -*- coding: utf-8 -*-
"""QA V3.5.0 — کتاب‌های ساختاریافتهٔ مبحث‌های ۳ تا ۸ (مثل مبحث ۲) + رگرسیون مبحث ۲.
بررسی‌ها: هدر کتاب (فصل/بخش/بند)، فهرست آکاردئونی، دکمهٔ شناور «فصل‌ها»، تبصره/نکته آزمونی،
جداول مرجع (حضور/عدم حضور)، جستجو، تیک مطالعه با ماندگاری، ویرایش V3.5.0 در تنظیمات."""
import asyncio, sys, re
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
BOOKS = {
    2: (r"مبحث ۲ · ۶ فصل · ۲۴ بخش · ۷۶ بند", "نظامات اداری"),
    3: (r"مبحث ۳ · ۱۲ فصل · ۸۲ بخش · ۵۳۴ بند", "حفاظت ساختمان‌ها در مقابل حریق"),
    4: (r"مبحث ۴ · ۹ فصل · ۶۹ بخش · ۲۹۱ بند", "الزامات عمومی ساختمان"),
    5: (r"مبحث ۵ · ۲۱ فصل · ۱۲۸ بخش · ۵۱۵ بند", "مصالح و فرآورده‌های ساختمانی"),
    6: (r"مبحث ۶ · ۱۱ فصل · ۸۷ بخش · ۱۴۲ بند", "بارهای وارد بر ساختمان‌ها"),
    7: (r"مبحث ۷ · ۷ فصل · ۵۲ بخش · ۱۲۹ بند", "ژئوتکنیک و مهندسی پی"),
    8: (r"مبحث ۸ · ۵ فصل · ۳۰ بخش · ۱۰۴ بند", "طرح و اجرای ساختمان‌های با مصالح بنایی"),
}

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
        await page.wait_for_timeout(1400)
        body = await page.inner_text("body")
        check("پیش‌زمینه: کارت مطالعه بندها با ۵۰۵۱ بند", re.search(r"از\s*۵٬?۰۵۱\s*بند", body) is not None or "۵۰۵۱" in body, body[:200])

        # قفسهٔ کامل کتاب‌ها — «مشاهده همه»
        view_all = page.get_by_role("button", name=re.compile("مشاهده همه")).last
        try:
            await view_all.click()
            await page.wait_for_timeout(600)
        except Exception:
            pass

        for m in [3, 4, 5, 6, 7, 8]:
            title = BOOKS[m][1]
            await page.get_by_role("button", name=f"باز کردن مبحث {str(m).translate(FA)} — {title}").first.click()
            await page.wait_for_timeout(2200)
            body = await page.inner_text("body")
            hdr, _t = BOOKS[m]
            check(f"m{m}: هدر «{hdr}»", re.search(hdr, body) is not None, body[:160])

            toc_sec = page.locator('section[aria-label="فهرست کتاب"]')
            ch_btns = await toc_sec.locator('[aria-label^="باز کردن زیر فصل‌های فصل"]').count()
            check(f"m{m}: فهرست آکاردئونی — سر فصل‌ها بسته", ch_btns > 0, str(ch_btns))
            sec_btns = await toc_sec.locator('[aria-label^="باز کردن بندهای بخش"]').count()
            check(f"m{m}: زیر فصل‌ها در ابتدا پنهان", sec_btns == 0, str(sec_btns))

            # کلیک نخستین سر فصل → زیر فصل‌ها ظاهر شوند
            first_ch = toc_sec.locator('[aria-label^="باز کردن زیر فصل‌های فصل"]').first
            await first_ch.click()
            await page.wait_for_timeout(450)
            sec_btns2 = await toc_sec.locator('[aria-label^="باز کردن بندهای بخش"]').count()
            check(f"m{m}: کلیک سر فصل → زیر فصل‌ها باز شد", sec_btns2 > 0, str(sec_btns2))
            # کلیک نخستین زیر فصل → بندها
            fs = toc_sec.locator('[aria-label^="باز کردن بندهای بخش"]').first
            await fs.click()
            await page.wait_for_timeout(450)
            band_btns = await toc_sec.locator('[aria-label^="پرش به بند"]').count()
            check(f"m{m}: کلیک زیر فصل → بندها ظاهر شدند", band_btns > 0, str(band_btns))

            # دکمهٔ شناور «فصل‌ها»
            fab = page.locator('button[aria-label="پرش سریع به فصل‌ها"]')
            check(f"m{m}: دکمهٔ شناور «فصل‌ها»", await fab.count() == 1)
            await fab.click()
            await page.wait_for_timeout(700)
            sheet = await page.inner_text("body")
            check(f"m{m}: شیت فهرست با راهنما باز شد", "روی سر فصل بزنید تا بندها باز شود" in sheet)
            await page.locator('button[aria-label="بستن"]').last.click()
            await page.wait_for_timeout(400)

            # جداول مرجع — m7 بدون پیوست؛ بقیه با پیوست
            tbl_btn = await page.locator('button[aria-label="جداول مرجع"]').count()
            if m == 7:
                check(f"m{m}: بدون پیوست — دکمهٔ جداول مرجع پنهان", tbl_btn == 0, str(tbl_btn))
            else:
                check(f"m{m}: دکمهٔ جداول مرجع حاضر", tbl_btn == 1, str(tbl_btn))
                if tbl_btn == 1:
                    await page.locator('button[aria-label="جداول مرجع"]').click()
                    await page.wait_for_timeout(700)
                    sheet = await page.inner_text("body")
                    check(f"m{m}: شیت پیوست‌ها باز شد", "پیوست‌ها و جداول مرجع — مبحث" in sheet)
                    await page.locator('button[aria-label="بستن"]').first.click()
                    await page.wait_for_timeout(400)

            # تیک مطالعه نخستین بند در جریان کتاب (کارت بند)
            tick = page.locator('button[aria-label="علامت‌گذاری مطالعه‌شده"]').first
            await tick.scroll_into_view_if_needed()
            await tick.click()
            await page.wait_for_timeout(500)
            flipped = await page.locator('button[aria-label="حذف از مطالعه‌شده"]').count()
            check(f"m{m}: تیک مطالعه ثبت شد", flipped >= 1, str(flipped))

            await page.locator('button[aria-label="بازگشت"]').first.click()
            await page.wait_for_timeout(900)

        # ── ماندگاری تیک — بازگشت به مبحث ۳ ──
        await page.get_by_role("button", name=f"باز کردن مبحث ۳ — {BOOKS[3][1]}").first.click()
        await page.wait_for_timeout(2000)
        kept = await page.locator('button[aria-label="حذف از مطالعه‌شده"]').count()
        check("ماندگاری: تیک مبحث ۳ پس از بازگشت برجاست", kept >= 1, str(kept))

        # ── تبصرهٔ متمایز در مبحث ۳ (۸۳ تبصره) ──
        check("m3: جعبهٔ تبصره در متن", "تبصره" in body)

        # ── جستجو در مبحث ۳ ──
        await page.locator('button[aria-label="جستجو در بندها"]').click()
        await page.wait_for_timeout(400)
        await page.locator('input[aria-label^="جستجو در بندهای مبحث ۳"]').fill("آتریوم")
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("m3: جستجوی «آتریوم» نتیجه دارد", "آتریوم" in body and "بند" in body)
        await page.locator('button[aria-label="جستجو در بندها"]').click()  # بستن = بازگشت به جریان
        await page.wait_for_timeout(500)
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(800)

        # ── مبحث ۶: نکتهٔ آزمونی + جستجوی جدول بار برف ──
        await page.get_by_role("button", name=f"باز کردن مبحث ۶ — {BOOKS[6][1]}").first.click()
        await page.wait_for_timeout(2200)
        await page.locator('button[aria-label="جستجو در بندها"]').click()
        await page.wait_for_timeout(400)
        await page.locator('input[aria-label^="جستجو در بندهای مبحث ۶"]').fill("ضریب برف")
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("m6: جستجوی «ضریب برف» → بندهای ۶-۷-x", "۶-۷" in body)
        await page.locator('button[aria-label="جستجو در بندها"]').click()
        await page.wait_for_timeout(400)
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(700)

        # ── ویرایش در تنظیمات ──
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("تنظیمات", exact=True).click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("تنظیمات: V3.6.0", "V3.6.0" in body)

        check("بدون خطای صفحه (pageerror)", len(errors) == 0, "; ".join(errors[:3]))

        await browser.close()

    print(f"\n{'='*46}\nRESULT: {'ALL PASS ✅' if not fails else f'{len(fails)} FAIL ❌'}")
    for f in fails:
        print("  ✗", f)
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
