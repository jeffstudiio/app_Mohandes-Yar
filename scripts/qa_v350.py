# -*- coding: utf-8 -*-
"""QA V3.5.0 — کتاب‌های ساختاریافتهٔ مبحث‌های ۹ تا ۱۷ (مثل مبحث‌های قبلی) + رگرسیون.
بررسی‌ها: هدر هر ۹ کتاب (فصل/بخش/بند)، فهرست آکاردئونی دومرحله‌ای، دکمهٔ شناور «فصل‌ها»،
جداول مرجع (m11/m12 بدون پیوست)، نکتهٔ آزمونی، جستجو، تیک مطالعه با ماندگاری، شمار کل بندها (۵٬۳۰۵)، ویرایش V3.5.0."""
import asyncio, sys, re
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
BOOKS = {
    9: (r"مبحث ۹ · ۲۳ فصل · ۱۷۰ بخش · ۴۱۲ بند", "طرح و اجرای ساختمان‌های بتن آرمه"),
    10: (r"مبحث ۱۰ · ۵ فصل · ۳۷ بخش · ۳۴۳ بند", "طرح و اجرای ساختمان‌های فولادی"),
    11: (r"مبحث ۱۱ · ۶ فصل · ۵۲ بخش · ۲۴۷ بند", "طرح و اجرای صنعتی ساختمان‌ها"),
    12: (r"مبحث ۱۲ · ۱۱ فصل · ۶۷ بخش · ۱۶۴ بند", "ایمنی، بهداشت کار و محیط زیست در حین اجرا"),
    13: (r"مبحث ۱۳ · ۱۱ فصل · ۴۴ بخش · ۱۷۴ بند", "تاسیسات برقی ساختمان‌ها"),
    14: (r"مبحث ۱۴ · ۱۵ فصل · ۱۰۷ بخش · ۲۷۴ بند", "تاسیسات مکانیکی ساختمان‌ها"),
    15: (r"مبحث ۱۵ · ۳ فصل · ۱۷ بخش · ۵۰ بند", "آسانسورها و پلکان برقی"),
    16: (r"مبحث ۱۶ · ۷ فصل · ۴۵ بخش · ۱۳۳ بند", "تأسیسات بهداشتی"),
    17: (r"مبحث ۱۷ · ۱۶ فصل · ۹۶ بخش · ۲۵۳ بند", "سامانه گاز طبیعی در ساختمان"),
}
NO_APPENDIX = {11, 12}  # m11/m12 بدون پیوست
TICK_KEEP = 9           # مبحثی که تیکش در پایان بررسی ماندگاری می‌شود
SEARCH = (13, "اتصال زمین", "۱۳-۵")  # (مبحث، عبارت، نشانهٔ کد بند در نتایج)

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
        check("پیش‌زمینه: کارت مطالعه بندها با ۵٬۳۰۵ بند", re.search(r"از\s*۵٬?۳۰۵\s*بند", body) is not None or "۵٬۳۰۵" in body, body[:200])

        # قفسهٔ کامل کتاب‌ها — «مشاهده همه»
        view_all = page.get_by_role("button", name=re.compile("مشاهده همه")).last
        try:
            await view_all.click()
            await page.wait_for_timeout(600)
        except Exception:
            pass

        for m, (hdr, title) in BOOKS.items():
            await page.get_by_role("button", name=f"باز کردن مبحث {str(m).translate(FA)} — {title}").first.click()
            await page.wait_for_timeout(2400)
            body = await page.inner_text("body")
            check(f"m{m}: هدر «{hdr}»", re.search(hdr, body) is not None, body[:160])

            toc_sec = page.locator('section[aria-label="فهرست کتاب"]')
            ch_btns = await toc_sec.locator('[aria-label^="باز کردن زیر فصل‌های فصل"]').count()
            check(f"m{m}: فهرست آکاردئونی — سر فصل‌ها بسته", ch_btns > 0, str(ch_btns))
            sec_btns = await toc_sec.locator('[aria-label^="باز کردن بندهای بخش"]').count()
            check(f"m{m}: زیر فصل‌ها در ابتدا پنهان", sec_btns == 0, str(sec_btns))

            first_ch = toc_sec.locator('[aria-label^="باز کردن زیر فصل‌های فصل"]').first
            await first_ch.click()
            await page.wait_for_timeout(450)
            sec_btns2 = await toc_sec.locator('[aria-label^="باز کردن بندهای بخش"]').count()
            check(f"m{m}: کلیک سر فصل → زیر فصل‌ها باز شد", sec_btns2 > 0, str(sec_btns2))
            fs = toc_sec.locator('[aria-label^="باز کردن بندهای بخش"]').first
            await fs.click()
            await page.wait_for_timeout(450)
            band_btns = await toc_sec.locator('[aria-label^="پرش به بند"]').count()
            check(f"m{m}: کلیک زیر فصل → بندها ظاهر شدند", band_btns > 0, str(band_btns))

            fab = page.locator('button[aria-label="پرش سریع به فصل‌ها"]')
            check(f"m{m}: دکمهٔ شناور «فصل‌ها»", await fab.count() == 1)
            await fab.click()
            await page.wait_for_timeout(700)
            sheet = await page.inner_text("body")
            check(f"m{m}: شیت فهرست با راهنما باز شد", "روی سر فصل بزنید تا بندها باز شود" in sheet)
            await page.locator('button[aria-label="بستن"]').last.click()
            await page.wait_for_timeout(400)

            tbl_btn = await page.locator('button[aria-label="جداول مرجع"]').count()
            if m in NO_APPENDIX:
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

            tick = page.locator('button[aria-label="علامت‌گذاری مطالعه‌شده"]').first
            await tick.scroll_into_view_if_needed()
            await tick.click()
            await page.wait_for_timeout(500)
            flipped = await page.locator('button[aria-label="حذف از مطالعه‌شده"]').count()
            check(f"m{m}: تیک مطالعه ثبت شد", flipped >= 1, str(flipped))

            await page.locator('button[aria-label="بازگشت"]').first.click()
            await page.wait_for_timeout(900)

        # ── ماندگاری تیک ──
        tk_hdr, tk_title = BOOKS[TICK_KEEP]
        await page.get_by_role("button", name=f"باز کردن مبحث {str(TICK_KEEP).translate(FA)} — {tk_title}").first.click()
        await page.wait_for_timeout(2200)
        kept = await page.locator('button[aria-label="حذف از مطالعه‌شده"]').count()
        check(f"ماندگاری: تیک مبحث {TICK_KEEP} پس از بازگشت برجاست", kept >= 1, str(kept))

        # ── نکتهٔ آزمونی در مبحث ۹ (۷ نکته) ──
        body = await page.inner_text("body")
        check("m9: برچسب «نکته آزمونی» حاضر", "نکته آزمونی" in body)

        # ── جستجو ──
        sm, squery, smark = SEARCH
        sm_title = BOOKS[sm][1]
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(800)
        await page.get_by_role("button", name=f"باز کردن مبحث {str(sm).translate(FA)} — {sm_title}").first.click()
        await page.wait_for_timeout(2200)
        await page.locator('button[aria-label="جستجو در بندها"]').click()
        await page.wait_for_timeout(400)
        await page.locator(f'input[aria-label^="جستجو در بندهای مبحث {str(sm).translate(FA)}"]').fill(squery)
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check(f"m{sm}: جستجوی «{squery}» نتیجه دارد", squery in body and smark in body)
        await page.locator('button[aria-label="جستجو در بندها"]').click()
        await page.wait_for_timeout(400)
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(700)

        # ── ویرایش در تنظیمات ──
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("تنظیمات", exact=True).click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("تنظیمات: V3.5.0", "V3.5.0" in body)

        check("بدون خطای صفحه (pageerror)", len(errors) == 0, "; ".join(errors[:3]))

        await browser.close()

    print(f"\n{'='*46}\nRESULT: {'ALL PASS ✅' if not fails else f'{len(fails)} FAIL ❌'}")
    for f in fails:
        print("  ✗", f)
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
