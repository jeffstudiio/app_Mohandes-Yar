# -*- coding: utf-8 -*-
"""QA V3.7.0 — آرشیو آزمون‌های رسمی (سال ← دوره ← رشته ← صلاحیت ← سوالات).

بررسی‌ها: کارت آرشیو، پیمایش سال ۱۴۰۴ ← دورهٔ خرداد ← رشته‌ها ← صلاحیت‌ها،
جزئیات برقی-اجرا (مشخصات جلد: ۶۰ سؤال/۱۵۰ دقیقه/سری A/حذف ۳۱/نمرهٔ منفی ۱/۳)،
کلید رسمی (سلول حذف)، دفترچهٔ اسکن‌شده (لود واقعی تصویر)، رانر رسمی
(دفترچه ↔ پاسخ‌برگ، تایمر رسمی، پاسخ‌دادن، مرور نهایی، ثبت)، کارنامهٔ دقیق
(۳ درست/۱ نادرست/۵۶ بی‌پاسخ/۱ حذف، نمرهٔ خام ۲٫۷ از ۵۹، ٪۵)، مرور برگه و کلید،
پیش‌نویس ناتمام، نشان «برگزار‌شده»، تاریخچه (۳ درست از ۵۹)، بهسازی ۳۰ سؤال،
و بدون خطای صفحه.
"""
import asyncio, sys, json, re
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
FAN = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

SEED_V4 = {
    "state": {
        "theme": "light",
        "profile": {
            "onboarded": True,
            "name": "آزمون رسمی",
            "disciplineGroup": "ELEC",
            "disciplineTitle": "تاسیسات برقی",
            "competencies": ["elec-design"],
            "competencyLabels": ["طراحی"],
            "activeCompetency": "elec-design",
            "targetExam": None,
            "targetExamDate": None,
        },
        "answers": {}, "bookmarks": [], "notes": {}, "mistakes": [], "attempts": [],
        "lastStudy": None, "studiedBands": [], "officialSessionsSeen": [], "reported": [],
        "license": {"token": None, "activatedAt": None}, "examDraft": None, "wrongCounts": {},
        "pendingPracticeMabhas": None, "pendingBandJump": None, "recentStudies": [],
        "studyLog": [], "studiedBandsByMabhas": {},
    },
    "version": 4,
}


async def img_ready(page, alt_part, timeout=15000):
    """poll until the paper image is actually decoded (naturalWidth > 0)"""
    js = f"""() => {{
      const img = [...document.querySelectorAll('img')].find(i => (i.getAttribute('alt')||'').includes('{alt_part}'));
      return img ? img.naturalWidth : -1;
    }}"""
    try:
        await page.wait_for_function(js, timeout=timeout)
        return True
    except Exception:
        return False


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
        await page.evaluate(f"localStorage.setItem('mhy-v2-state', JSON.stringify({json.dumps(SEED_V4, ensure_ascii=False)}))")
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(2400)
        # onboarding (per-session) → ورود — با بذر پروفایل، «طراحی» ممکن است از قبل انتخاب باشد
        await page.get_by_role("button", name="برق", exact=True).first.click()
        await page.wait_for_timeout(700)
        design = page.get_by_role("button", name="طراحی", exact=True).first
        if await design.get_attribute("aria-pressed") != "true":
            await design.click()
            await page.wait_for_timeout(300)
        await page.fill("#onb-name-input", "آزمون رسمی")
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(2400)

        # ── تب آزمون: کارت آرشیو ──
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("آزمون", exact=True).click()
        await page.wait_for_timeout(1400)
        body = await page.inner_text("body")
        check("کارت رسمی: «۱۰ آزمون رسمی · به تفکیک سال، دوره، رشته و صلاحیت»",
              "۱۰ آزمون رسمی · به تفکیک سال، دوره، رشته و صلاحیت" in body, body[:200])

        # ── سال ۱۴۰۴ ──
        await page.get_by_role("button", name="آزمون‌های رسمی").first.click()
        await page.wait_for_timeout(1400)
        body = await page.inner_text("body")
        check("آرشیو: عنوان + سال ۱۴۰۴ + «۱ دورهٔ برگزاری · ۱۰ آزمون رسمی»",
              "آرشیو آزمون‌های رسمی" in body and "سال ۱۴۰۴" in body and "۱ دورهٔ برگزاری · ۱۰ آزمون رسمی" in body, body[:200])

        # ── دورهٔ خرداد ──
        await page.get_by_role("button", name="سال ۱۴۰۴").first.click()
        await page.wait_for_timeout(800)
        body = await page.inner_text("body")
        check("دورهٔ خرداد: «۱۰ آزمون · تاریخ برگزاری ۱۴۰۴/۰۳/۱۶»",
              "دورهٔ خرداد ۱۴۰۴" in body and "۱۰ آزمون · تاریخ برگزاری ۱۴۰۴/۰۳/۱۶" in body, body[:200])

        # ── رشته‌ها ──
        await page.get_by_role("button", name=re.compile("دورهٔ خرداد")).first.click()
        await page.wait_for_timeout(800)
        body = await page.inner_text("body")
        check("رشته‌ها: تاسیسات برقی با ۳ صلاحیت", "۳ آزمون · اجرا، نظارت، طراحی" in body and "تاسیسات برقی" in body, body[:300])
        check("رشته‌ها: عمران با بهسازی و بازسازی", "عمران" in body and "بهسازی و بازسازی" in body)
        check("رشته‌ها: ترافیک و شهرسازی تک‌آزمون", "ترافیک" in body and "شهرسازی" in body)

        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(500)
        body = await page.inner_text("body")
        check("breadcrumb: بازگشت به دوره‌ها", "دورهٔ خرداد ۱۴۰۴" in body)
        await page.get_by_role("button", name=re.compile("دورهٔ خرداد")).first.click()
        await page.wait_for_timeout(700)

        await page.get_by_role("button", name=re.compile("تاسیسات برقی")).first.click()
        await page.wait_for_timeout(800)
        body = await page.inner_text("body")
        check("صلاحیت‌ها: اجرا ۶۰ سؤال ۱۵۰ دقیقه سری A", "۶۰ سؤال · ۱۵۰ دقیقه · سری A · کلید رسمی" in body, body[:300])
        check("صلاحیت‌ها: طراحی ۲۲۵ دقیقه", "۶۰ سؤال · ۲۲۵ دقیقه · سری A · کلید رسمی" in body)

        # ── جزئیات برقی-اجرا ──
        await page.get_by_role("button", name=re.compile("^اجرا")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        spec_ok = ("مشخصات آزمون" in body and "۱۴۰۴/۰۳/۱۶" in body and "۶۰ سؤال" in body
                   and "۱۵۰ دقیقه" in body and "سری A" in body and "تاسیسات برقی (اجرا)" in body
                   and "۳۱" in body and "۱/۳ نمرهٔ منفی" in body)
        check("جزئیات: کارت مشخصات کامل (جلد رسمی)", spec_ok, body[:300])

        # کلید رسمی sheet
        await page.get_by_role("button", name=re.compile("کلید رسمی")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("کلید رسمی: شیت با سلول «حذف»", "کلید رسمی آزمون" in body and "حذف" in body)
        await page.locator('button[aria-label="بستن"]').last.click()
        await page.wait_for_timeout(500)

        # دفترچهٔ سؤالات sheet — تصویر واقعی لود شود
        await page.get_by_role("button", name="دفترچهٔ سؤالات").first.click()
        await page.wait_for_timeout(600)
        paper_loaded = await img_ready(page, "دفترچهٔ تاسیسات برقی (اجرا)", timeout=20000)
        check("دفترچهٔ سؤالات: تصویر اسکن لود شد", paper_loaded)
        await page.locator('button[aria-label="بستن"]').last.click()
        await page.wait_for_timeout(500)

        # ── شروع آزمون ──
        await page.get_by_role("button", name="شروع آزمون با دفترچهٔ اصلی").click()
        await page.wait_for_timeout(1200)
        body = await page.inner_text("body")
        check("رانر: عنوان + تایمر رسمی", "تاسیسات برقی — اجرا · خرداد ۱۴۰۴" in body and re.search(r"۱۵۰:۰۰|۱۴۹:\d\d", body) is not None, body[:200])
        runner_paper = await img_ready(page, "دفترچهٔ تاسیسات برقی (اجرا)", timeout=20000)
        check("رانر: دفترچه به‌صورت پیش‌فرض باز است", runner_paper)

        # سوییچ به پاسخ‌برگ + پاسخ‌دادن (Q1=3 درست، Q2=4 درست، Q3=3 درست، Q4=1 نادرست)
        await page.get_by_role("button", name="پاسخ‌برگ").first.click()
        await page.wait_for_timeout(700)
        for qnum, opt in (("۱", "3"), ("۲", "4"), ("۳", "3"), ("۴", "1")):
            await page.locator(f'button[aria-label^="سوال {qnum}"]').first.click()
            await page.wait_for_timeout(250)
            await page.locator(f'button[aria-label="گزینه {opt.translate(FAN)}"]').first.click()
            await page.wait_for_timeout(250)
        body = await page.inner_text("body")
        check("پاسخ‌برگ: ۴ پاسخ ثبت شد", "۴ پاسخ داده شده" in body, body[:200])

        # سؤال حذف‌شده ۳۱ — نوار هشدار
        await page.locator('button[aria-label^="سوال ۳۱"]').first.click()
        await page.wait_for_timeout(400)
        body = await page.inner_text("body")
        check("سؤال ۳۱: نوار «حذف» کلید نمایش داده شد", "در کلید رسمی «حذف» شده است" in body)

        # خروج — پیش‌نویس بماند
        await page.locator('button[aria-label="خروج از آزمون"]').first.click()
        await page.wait_for_timeout(500)
        await page.get_by_role("button", name="خروج و ذخیره").click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("پیش‌نویس: کارت آزمون ناتمام در تب آزمون", "آزمون ناتمام شناسایی شد" in body and "تاسیسات برقی — اجرا" in body, body[:200])

        # ادامهٔ آزمون از پیش‌نویس — پاسخ‌ها حفظ شده‌اند (بررسی روی سؤال ۱)
        await page.get_by_role("button", name="ادامه آزمون").first.click()
        await page.wait_for_timeout(1200)
        await page.get_by_role("button", name="پاسخ‌برگ").first.click()
        await page.wait_for_timeout(700)
        await page.locator('button[aria-label^="سوال ۱"]').first.click()
        await page.wait_for_timeout(500)
        pressed = await page.locator('button[aria-pressed="true"]').count()
        check("بازیابی پیش‌نویس: گزینهٔ انتخاب‌شده برجاست", pressed >= 1, str(pressed))

        # ── تحویل + کارنامه ──
        await page.locator('button[aria-label="تحویل و مشاهدهٔ کارنامه"]').first.click()
        await page.wait_for_timeout(800)
        body = await page.inner_text("body")
        check("مرور نهایی: ۴ پاسخ‌داده + حذف کلید ۱", "مرور نهایی آزمون" in body and "حذف کلید" in body)
        await page.get_by_role("button", name="ادامه و ثبت و مشاهدهٔ کارنامه").click()
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name="ثبت نهایی و کارنامه").click()
        await page.wait_for_timeout(1600)
        body = await page.inner_text("body")
        result_ok = ("کارنامهٔ آزمون رسمی" in body and "حذف کلید" in body
                     and "۲٫۷" in body and "از ۵۹" in body and "٪۵" in body)
        check("کارنامه: درصد ۵ + نمرهٔ خام ۲٫۷ از ۵۹", result_ok, body[:300])

        # مرور برگه و کلید → حالت مرور
        await page.get_by_role("button", name="مرور برگه و کلید").click()
        await page.wait_for_timeout(1000)
        await page.get_by_role("button", name="پاسخ‌برگ").first.click()
        await page.wait_for_timeout(600)
        body = await page.inner_text("body")
        check("مرور برگه: عنوان + پاسخ صحیح کلید", "مرور برگه و کلید رسمی" in body and "پاسخ صحیح کلید" in body, body[:200])
        await page.locator('button[aria-label="خروج از آزمون"]').first.click()
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("خروج از مرور → کارنامه", "کارنامهٔ آزمون رسمی" in body)

        # ── بازگشت به آرشیو: نشان برگزار‌شده + بهسازی ──
        await page.get_by_role("button", name="بازگشت به آرشیو رسمی").click()
        await page.wait_for_timeout(900)
        await page.get_by_role("button", name="سال ۱۴۰۴").first.click()
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name=re.compile("دورهٔ خرداد")).first.click()
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name=re.compile("تاسیسات برقی")).first.click()
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("آرشیو: نشان «برگزار‌شده» روی اجرا", "برگزار‌شده" in body, body[:200])

        # بهسازی — ۳۰ سؤال
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(400)
        await page.get_by_role("button", name=re.compile("^عمران")).first.click()
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("عمران: بهسازی ۳۰ سؤال ۱۲۰ دقیقه بدون سری", "۳۰ سؤال · ۱۲۰ دقیقه" in body and "بهسازی و بازسازی" in body, body[:200])

        # ── تاریخچهٔ آزمون‌ها (بازگشت گام‌به‌گام به ریشهٔ آزمون) ──
        for _ in range(4):
            try:
                await page.locator('button[aria-label="بازگشت"]').first.click(timeout=2500)
                await page.wait_for_timeout(450)
            except Exception:
                break
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("آزمون", exact=True).click()
        await page.wait_for_timeout(1200)
        body = await page.inner_text("body")
        tail = body[-600:].replace("\n", " | ")
        check("تاریخچه: «۳ درست از ۵۹» ثبت شد", "۳ درست از ۵۹" in body, tail)

        check("بدون خطای صفحه (pageerror)", len(errors) == 0, "; ".join(errors[:3]))

        await browser.close()

    print(f"\n{'='*46}\nRESULT: {'ALL PASS' if not fails else f'{len(fails)} FAIL'}")
    for f in fails:
        print("  x", f)
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
