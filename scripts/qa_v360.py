# -*- coding: utf-8 -*-
"""QA V3.6.0 — کتاب‌های ساختاریافتهٔ مبحث‌های ۱۸ تا ۲۳ + سه راهنما (E1-E3) + رگرسیون.
بررسی‌ها: هدر هر ۶ مبحث جدید (فصل/بخش/بند)، فهرست آکاردئونی، دکمهٔ شناور «فصل‌ها»،
جداول مرجع (m22 بدون پیوست)، تیک مطالعه با ماندگاری، جستجو، سه راهنما با ریدر مباحث،
شمار کل بندها (۵٬۰۵۱)، ویرایش V3.6.0، بدون خطای صفحه."""
import asyncio, sys, re
from pathlib import Path
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
BOOKS = {
    18: (r"مبحث ۱۸ · ۲ فصل · ۱۳ بخش · ۴۷ بند", "عایق‌بندی و تنظیم صدا"),
    19: (r"مبحث ۱۹ · ۸ فصل · ۳۲ بخش · ۲۲۷ بند", "مدیریت انرژی در ساختمان‌ها"),
    20: (r"مبحث ۲۰ · ۷ فصل · ۴۰ بخش · ۱۵۸ بند", "علائم و تابلوها"),
    21: (r"مبحث ۲۱ · ۷ فصل · ۴۴ بخش · ۱۶۲ بند", "پدافند غیرعامل"),
    22: (r"مبحث ۲۲ · ۱۰ فصل · ۸۱ بخش · ۱۹۹ بند", "مراقبت و نگهداری از ساختمان‌ها"),
    23: (r"مبحث ۲۳ · ۴ فصل · ۱۸ بخش · ۱۱۵ بند", "مقررات ترافیکی ساختمان‌ها"),
}
NO_APPENDIX = {22}     # m22 بدون پیوست
TICK_KEEP = 18         # مبحثی که تیکش در پایان بررسی ماندگاری می‌شود
SEARCH = (19, "دوقلوی دیجیتال", "۱۹-۱-۵۹")  # (مبحث، عبارت، نشانهٔ کد بند)
# (نشانهٔ دکمهٔ کتاب، نشانهٔ هدر، پیوست دارد؟)
GUIDES = [
    ("باز کردن پیش‌نویس راهنمای محاسبات", "راهنمای محاسبات", True),
    ("باز کردن دستورالعمل طراحی و اجرای دیوارهای", "دیوارهای بنایی محوطه", False),
    ("باز کردن پیش‌نویس راهنمای طراحی میراگرها", "میراگرها و جداگرهای لرزه‌ای", False),
]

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
        check("پیش‌زمینه: شمار کل بندها ۵٬۰۵۱", ("۵٬۰۵۱" in body) or re.search(r"از\s*۵٬?۰۵۱\s*بند", body) is not None, body[:200])

        # قفسهٔ کتاب‌ها — ریل ریشه هر ۲۴ مبحث را با aria-label کامل دارد (بدون نیاز به «مشاهده همه»)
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
                    check(f"m{m}: شیت پیوست‌ها باز شد", "پیوست‌ها و جداول مرجع" in sheet)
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

        # ── نکتهٔ آزمونی ──
        body = await page.inner_text("body")
        check("m18: برچسب «نکته آزمونی» حاضر", "نکته آزمونی" in body)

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

        # ── سه راهنما با ریدر مباحث (V3.6.0) ──
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("کتابخانه", exact=True).click()
        await page.wait_for_timeout(1200)
        sp_all = page.get_by_role("button", name=re.compile("مشاهده همه")).last
        try:
            await sp_all.click()
            await page.wait_for_timeout(600)
        except Exception:
            pass
        for gclick, ghead, has_appx in GUIDES:
            await page.get_by_role("button", name=gclick).first.click()
            await page.wait_for_timeout(2400)
            body = await page.inner_text("body")
            check(f"guide: هدر «{ghead}»", ghead in body, body[:160])
            check(f"guide: بنر «کتاب تخصصی کتابخانه»", "کتاب تخصصی کتابخانه" in body)
            toc_sec = page.locator('section[aria-label="فهرست کتاب"]')
            ch_btns = await toc_sec.locator('[aria-label^="باز کردن زیر فصل‌های فصل"]').count()
            check(f"guide: فهرست آکاردئونی فصل‌ها", ch_btns > 0, str(ch_btns))
            tbl_btn = await page.locator('button[aria-label="جداول مرجع"]').count()
            if has_appx:
                check("guide: دکمهٔ جداول مرجع حاضر", tbl_btn == 1, str(tbl_btn))
            else:
                check("guide: بدون پیوست — دکمهٔ جداول پنهان", tbl_btn == 0, str(tbl_btn))
            fab = page.locator('button[aria-label="پرش سریع به فصل‌ها"]')
            check("guide: دکمهٔ شناور «فصل‌ها»", await fab.count() == 1)
            await page.locator('button[aria-label="بازگشت"]').first.click()
            await page.wait_for_timeout(900)

        # ── ویرایش در تنظیمات ──
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("تنظیمات", exact=True).click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        _src = Path(__file__).resolve().parent.parent.joinpath("src/components/mhy/settings.tsx").read_text(encoding="utf-8")
        APP_VERSION = re.search(r'APP_VERSION = "([^"]+)"', _src).group(1).split("·")[0].strip()
        check(f"تنظیمات: {APP_VERSION}", APP_VERSION in body)

        check("بدون خطای صفحه (pageerror)", len(errors) == 0, "; ".join(errors[:3]))

        await browser.close()

    print(f"\n{'='*46}\nRESULT: {'ALL PASS ✅' if not fails else f'{len(fails)} FAIL ❌'}")
    for f in fails:
        print("  ✗", f)
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
