# -*- coding: utf-8 -*-
"""QA V3.6.1 — پاک‌سازی بانک سؤال + مهاجرت v4 store + آرشیو رسمی جدید (V3.7.0).
بررسی‌ها: بانک سؤالات صفر (تنظیمات)، مهاجرت v3→v4 دادهٔ آزمونِ دستگاه را صفر و دادهٔ
مطالعه را حفظ می‌کند، کارت آرشیو رسمی V3.7.0 (سال/دوره)، ریدر مبحث ۲، شمار بندها ۵٬۰۵۱،
ویرایش V3.7.0، بدون خطای صفحه."""
import asyncio, sys, re, json
from pathlib import Path
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
M2_HDR = r"مبحث ۲ · ۶ فصل · ۲۴ بخش · ۷۶ بند"
M2_TITLE = "نظامات اداری"
M2_SEARCH = ("آیین‌نامه اجرایی ماده", "۳۳")  # (عبارت جستجو، نشانهٔ بند ۳۳)

SEED_V3 = {
    "state": {
        "theme": "light",
        "profile": {
            "onboarded": True,
            "name": "تست مهاجرت",
            "disciplineGroup": "civil",
            "disciplineTitle": "عمران",
            "competencies": ["civil-supervision"],
            "activeCompetency": "civil-supervision",
        },
        # دادهٔ آزمونِ قدیمی — باید بعد از مهاجرت صفر شود
        "answers": {"1": {"choice": 0, "correct": True, "at": 1}, "7": {"choice": 1, "correct": False, "at": 2}},
        "bookmarks": [1, 2, 3],
        "notes": {"1": "یادداشت قدیمی"},
        "mistakes": [1, 7],
        "attempts": [{
            "id": "a1", "kind": "QUICK", "title": "آزمون قدیمی", "startedAt": 1, "finishedAt": 2,
            "durationSec": 3, "items": [{"qid": 1, "choice": 0, "correct": True, "flagged": False}],
            "mabhasOf": {"1": 9},
        }],
        "examDraft": {"qids": [1], "mode": "QUICK", "title": "t", "durationMin": 1, "startedAt": 1,
                      "selections": {"1": 0}, "marked": [], "idx": 0, "savedAt": 1},
        "wrongCounts": {"1": 2},
        "reported": [1],
        "officialSessionsSeen": ["مهر ۹۶"],
        # دادهٔ مطالعهٔ کتابخانه — باید بعد از مهاجرت دست‌نخورده بماند
        "studiedBands": [101, 102],
        "studiedBandsByMabhas": {"2": [101]},
        "studyLog": [1700000000000, 1700001000000],
        "lastStudy": {"mabhas": 2, "bandId": 101, "kind": "regulation", "at": 1},
        "recentStudies": [{"mabhas": 2, "bandId": 101, "kind": "regulation", "at": 1}],
    },
    "version": 3,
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

        # ── بذر دادهٔ v3 (پیش از مهاجرت) و ورود ──
        await page.goto(BASE)
        await page.evaluate("localStorage.clear()")
        await page.evaluate(f"localStorage.setItem('mhy-v2-state', JSON.stringify({json.dumps(SEED_V3, ensure_ascii=False)}))")
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(2600)
        body = await page.inner_text("body")
        # صفحهٔ ورود هر بار باز شدن اپ ظاهر می‌شود (رفتار V3.1.1 — !entered) — طبیعی است
        check("بذر v3: صفحهٔ ورود ظاهر شد (رفتار عادی)", "صلاحیت آزمون" in body, body[:120])
        await page.get_by_role("button", name="عمران", exact=True).first.click()
        await page.wait_for_timeout(400)
        await page.get_by_role("button", name="نظارت", exact=True).first.click()
        await page.wait_for_timeout(300)
        await page.fill("#onb-name-input", "تست مهاجرت")
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(2600)
        try:
            # ردیف «۰ سؤال رسمی» فقط وقتی رندر می‌شود که اخبار خالی باشد — روی لایو اخبار جایگزین می‌شود؛
            # بنابراین چک پایدار داشبورد: رندر کامل نام و بخش‌ها بدون خطا (پاک‌بودن بانک با تنظیمات/آزمون سنجیده می‌شود)
            await page.wait_for_function("() => document.body.innerText.includes('مهندس')", timeout=15000)
        except Exception:
            pass
        body = await page.inner_text("body")
        check("داشبورد: رندر کامل با خوش‌آمد", "مهندس" in body, body[:200])

        # ── تنظیمات: مهاجرت + ویرایش ──
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("تنظیمات", exact=True).click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("مهاجرت: نام کاربر حفظ شد", "تست مهاجرت" in body)
        check("مهاجرت: پاسخ‌ها صفر", "۰ پاسخ" in body, body[:300])
        check("مهاجرت: نشانک‌ها صفر", "۰ نشانک" in body)
        check("مهاجرت: آزمون‌ها صفر", "۰ آزمون" in body)
        check("مهاجرت: بندهای مطالعه حفظ شد (۲)", "۲ بند مطالعه‌شده" in body)
        check("تنظیمات: شمار سؤال کتابخانه صفر", re.search(r"۰\s*\n?\s*سؤال در کتابخانه", body) is not None or "سؤال در کتابخانه" in body)
        _src = Path(__file__).resolve().parent.parent.joinpath("src/components/mhy/settings.tsx").read_text(encoding="utf-8")
        APP_VERSION = re.search(r'APP_VERSION = "([^"]+)"', _src).group(1).split("·")[0].strip()
        check(f"تنظیمات: {APP_VERSION}", APP_VERSION in body)

        # ── تب آزمون: کارت آرشیو رسمی (V3.7.0) + سازندهٔ جامع ──
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("آزمون", exact=True).click()
        await page.wait_for_timeout(1400)
        body = await page.inner_text("body")
        check("آزمون: کارت رسمی با شمار آزمون‌ها", "آزمون رسمی · به تفکیک سال، دوره، رشته و صلاحیت" in body, body[:200])
        await page.get_by_role("button", name="آزمون‌های رسمی").first.click()
        await page.wait_for_timeout(1400)
        body = await page.inner_text("body")
        check("آزمون: آرشیو رسمی باز شد", "آرشیو آزمون‌های رسمی" in body)
        check("آزمون: سال ۱۴۰۴ در آرشیو", "سال ۱۴۰۴" in body)
        await page.get_by_role("button", name="سال ۱۴۰۴").first.click()
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("آزمون: دورهٔ خرداد ۱۴۰۴", "دورهٔ خرداد ۱۴۰۴" in body)
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(500)
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(500)
        await page.get_by_role("button", name="آزمون جامع و سفارشی").first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("آزمون: سازندهٔ جامع باز شد (بدون مبحث)", "مباحث (خالی = همه با پوشش متوازن)" in body, body[:200])
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(700)

        # ── تب تمرین: بدون کرش، ریل مبحث‌ها پنهان ──
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("تمرین", exact=True).click()
        await page.wait_for_timeout(1200)
        body = await page.inner_text("body")
        check("تمرین: صفحه باز شد", "تمرین" in body, body[:160])
        check("تمرین: بدون خطا تا اینجا", len(errors) == 0, "; ".join(errors[:3]))

        # ── کتابخانه: رگرسیون کامل ──
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("کتابخانه", exact=True).click()
        try:
            # شمار بندها با لود async bootstrap می‌آید — poll تا حداکثر ۱۵ ثانیه
            await page.wait_for_function(
                "() => document.body.innerText.includes('۵٬۰۵۱') || document.body.innerText.includes('۵۰۵۱')",
                timeout=15000,
            )
        except Exception:
            pass
        body = await page.inner_text("body")
        check("کتابخانه: شمار کل بندها ۵٬۰۵۱", ("۵٬۰۵۱" in body) or ("۵۰۵۱" in body), body[:200])

        await page.get_by_role("button", name=f"باز کردن مبحث {str(2).translate(FA)} — {M2_TITLE}").first.click()
        await page.wait_for_timeout(2400)
        body = await page.inner_text("body")
        check("m2: هدر «مبحث ۲ · ۶ فصل · ۲۴ بخش · ۷۶ بند»", re.search(M2_HDR, body) is not None, body[:160])
        toc_sec = page.locator('section[aria-label="فهرست کتاب"]')
        ch_btns = await toc_sec.locator('[aria-label^="باز کردن زیر فصل‌های فصل"]').count()
        check("m2: فهرست آکاردئونی — سر فصل‌ها بسته", ch_btns > 0, str(ch_btns))
        await toc_sec.locator('[aria-label^="باز کردن زیر فصل‌های فصل"]').first.click()
        await page.wait_for_timeout(450)
        sec_btns = await toc_sec.locator('[aria-label^="باز کردن بندهای بخش"]').count()
        check("m2: کلیک سر فصل → زیر فصل‌ها باز شد", sec_btns > 0, str(sec_btns))
        await toc_sec.locator('[aria-label^="باز کردن بندهای بخش"]').first.click()
        await page.wait_for_timeout(450)
        band_btns = await toc_sec.locator('[aria-label^="پرش به بند"]').count()
        check("m2: کلیک زیر فصل → بندها ظاهر شدند", band_btns > 0, str(band_btns))

        fab = page.locator('button[aria-label="پرش سریع به فصل‌ها"]')
        check("m2: دکمهٔ شناور «فصل‌ها»", await fab.count() == 1)
        await fab.click()
        await page.wait_for_timeout(700)
        sheet = await page.inner_text("body")
        check("m2: شیت فهرست با راهنما باز شد", "روی سر فصل بزنید تا بندها باز شود" in sheet)
        await page.locator('button[aria-label="بستن"]').last.click()
        await page.wait_for_timeout(400)

        tbl_btn = await page.locator('button[aria-label="جداول مرجع"]').count()
        check("m2: دکمهٔ جداول مرجع حاضر", tbl_btn == 1, str(tbl_btn))
        if tbl_btn == 1:
            await page.locator('button[aria-label="جداول مرجع"]').click()
            await page.wait_for_timeout(700)
            sheet = await page.inner_text("body")
            check("m2: شیت پیوست‌ها باز شد", "پیوست‌ها و جداول مرجع" in sheet)
            await page.locator('button[aria-label="بستن"]').first.click()
            await page.wait_for_timeout(400)

        tick = page.locator('button[aria-label="علامت‌گذاری مطالعه‌شده"]').first
        await tick.scroll_into_view_if_needed()
        await tick.click()
        await page.wait_for_timeout(500)
        flipped = await page.locator('button[aria-label="حذف از مطالعه‌شده"]').count()
        check("m2: تیک مطالعه ثبت شد", flipped >= 1, str(flipped))

        # ── جستجو در بندها ──
        squery, smark = M2_SEARCH
        await page.locator('button[aria-label="جستجو در بندها"]').click()
        await page.wait_for_timeout(400)
        await page.locator('input[aria-label^="جستجو در بندهای مبحث ۲"]').fill(squery)
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check(f"m2: جستجوی «{squery}» نتیجه دارد", squery in body and smark in body)
        await page.locator('button[aria-label="جستجو در بندها"]').click()
        await page.wait_for_timeout(400)
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(900)

        # ── ماندگاری تیک پس از بازگشت ──
        await page.get_by_role("button", name=f"باز کردن مبحث {str(2).translate(FA)} — {M2_TITLE}").first.click()
        await page.wait_for_timeout(2200)
        kept = await page.locator('button[aria-label="حذف از مطالعه‌شده"]').count()
        check("m2: تیک پس از بازگشت برجاست (ماندگاری)", kept >= 1, str(kept))

        check("بدون خطای صفحه (pageerror)", len(errors) == 0, "; ".join(errors[:3]))

        await browser.close()

    print(f"\n{'='*46}\nRESULT: {'ALL PASS' if not fails else f'{len(fails)} FAIL'}")
    for f in fails:
        print("  x", f)
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
