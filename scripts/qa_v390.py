# -*- coding: utf-8 -*-
"""QA V3.9.0 — دستهٔ دوم آرشیو رسمی (۶ آزمون جدید: عمران محاسبات/نظارت/گودبرداری،
معماری اجرا/نظارت، نقشه‌برداری) + رانر تایپی روی آزمون جدید.

بررسی‌ها: کارت ۱۶ آزمونی، دورهٔ خرداد با ۳ تاریخ برگزاری، رشتهٔ عمران با ۵ صلاحیت +
معماری + نقشه‌برداری، جزئیات گودبرداری (۳۰ سؤال/۱۲۰ دقیقه/سری F) و محاسبات (۲۲۰ دقیقه)
و نظارت عمران (۱۴۰۴/۰۳/۰۹) و نقشه‌برداری (۱۴۵ دقیقه)، سناریوی کامل E2E تایپی روی
معماری-اجرا (صورت رونویسی + ۴ گزینه، انتخاب/لغو، چیپ‌ها، نوار حذف، شکل→دفترچه،
پیش‌نویس/بازیابی، کارنامهٔ پویا با نمرهٔ خام ۱/۳، مرور تایپی، تاریخچه) و بدون خطای صفحه.
انتظارها از db/official-exams.json + db/exam-questions/<id>.json پویا محاسبه می‌شوند.
"""
import asyncio, sys, json, re
from decimal import Decimal
from pathlib import Path
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
FAN = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

ROOT = Path(__file__).resolve().parent.parent
EXAM_ID = "1404-khordad-arch-execution"
EXAM = next(e for e in json.loads((ROOT / "db" / "official-exams.json").read_text(encoding="utf-8"))["exams"] if e["id"] == EXAM_ID)
TYPED = json.loads((ROOT / "db" / "exam-questions" / f"{EXAM_ID}.json").read_text(encoding="utf-8"))

N = int(EXAM["questionCount"])
DUR = int(EXAM["durationMin"])
CANCELLED = EXAM["cancelled"]
KEY = {int(k): v for k, v in EXAM["answers"].items()}
STEMS = {q["n"]: q["stem"] for q in TYPED["questions"]}
OPTS = {q["n"]: q["opts"] for q in TYPED["questions"]}
FIGS = [q["n"] for q in TYPED["questions"] if q.get("fig")]
FIG_Q = FIGS[0]
FIG_PAGE = TYPED["qPage"][str(FIG_Q)]
TITLE = f"{EXAM['discipline']} — {EXAM['qualification']}"

def fa(x): return str(x).translate(FAN)

# سناریوی پاسخ‌ها: q1 درست، q2 نادرست، q3 درست، بقیه بی‌پاسخ
ANS = {1: KEY[1], 2: (KEY[2] % 4) + 1, 3: KEY[3]}
correct = sum(1 for q, c in ANS.items() if c == KEY[q])
wrong = sum(1 for q, c in ANS.items() if c != KEY[q])
valid_total = N - len(CANCELLED)
pct = round(correct / valid_total * 100)
raw = Decimal(correct) - Decimal(1) / Decimal(3)
raw_fmt = fa(int(raw)) if raw == raw.to_integral_value() else fa(f"{raw:.1f}").replace(".", "٫")
HIST = f"{fa(correct)} درست از {fa(valid_total)}"

SEED_V4 = {
    "state": {
        "theme": "light",
        "profile": {
            "onboarded": True, "name": "آزمون رسمی", "disciplineGroup": "ARCH",
            "disciplineTitle": "معماری", "competencies": ["arch-execution"],
            "competencyLabels": ["اجرا"], "activeCompetency": "arch-execution",
            "targetExam": None, "targetExamDate": None,
        },
        "answers": {}, "bookmarks": [], "notes": {}, "mistakes": [], "attempts": [],
        "lastStudy": None, "studiedBands": [], "officialSessionsSeen": [], "reported": [],
        "license": {"token": None, "activatedAt": None}, "examDraft": None, "wrongCounts": {},
        "pendingPracticeMabhas": None, "pendingBandJump": None, "recentStudies": [],
        "studyLog": [], "studiedBandsByMabhas": {},
    },
    "version": 4,
}


async def img_ready(page, alt_part, timeout=20000):
    js = f"""() => {{
      const img = [...document.querySelectorAll('img')].find(i => (i.getAttribute('alt')||'').includes('{alt_part}'));
      return img ? img.naturalWidth : -1;
    }}"""
    try:
        await page.wait_for_function(js, timeout=timeout)
        return True
    except Exception:
        return False


async def seed_and_login(page):
    await page.goto(BASE)
    await page.evaluate("localStorage.clear()")
    await page.evaluate(f"localStorage.setItem('mhy-v2-state', JSON.stringify({json.dumps(SEED_V4, ensure_ascii=False)}))")
    await page.reload(wait_until="domcontentloaded")
    await page.wait_for_timeout(2400)
    arch_b = page.get_by_role("button", name="معماری", exact=True).first
    await arch_b.click()
    await page.wait_for_timeout(700)
    exec_b = page.get_by_role("button", name="اجرا", exact=True).first
    if await exec_b.get_attribute("aria-pressed") != "true":
        await exec_b.click()
        await page.wait_for_timeout(300)
    await page.fill("#onb-name-input", "آزمون رسمی")
    await page.get_by_role("button", name="ورود", exact=True).click()
    await page.wait_for_timeout(2400)


async def goto_official(page):
    await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("آزمون", exact=True).click()
    await page.wait_for_timeout(1200)
    await page.get_by_role("button", name="آزمون‌های رسمی").first.click()
    await page.wait_for_timeout(1200)
    await page.get_by_role("button", name="سال ۱۴۰۴").first.click()
    await page.wait_for_timeout(700)
    await page.get_by_role("button", name=re.compile("دورهٔ خرداد")).first.click()
    await page.wait_for_timeout(800)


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

        await seed_and_login(page)
        await goto_official(page)
        body = await page.inner_text("body")
        check("رشته‌ها: عمران ۵ صلاحیت + معماری ۲ + نقشه‌برداری",
              "۵ آزمون · اجرا، نظارت، محاسبات، گودبرداری، بهسازی و بازسازی" in body
              and "۲ آزمون · اجرا، نظارت" in body and "نقشه‌برداری" in body, body[:400])

        # ── عمران: گودبرداری (۳۰ سؤال / ۱۲۰ دقیقه / سری F) ──
        await page.get_by_role("button", name=re.compile("^عمران")).first.click()
        await page.wait_for_timeout(800)
        body = await page.inner_text("body")
        check("عمران: گودبرداری ۳۰ سؤال ۱۲۰ دقیقه سری F", "۳۰ سؤال · ۱۲۰ دقیقه · سری F" in body, body[:400])
        check("عمران: محاسبات ۲۲۰ دقیقه", "۲۲۰ دقیقه" in body)
        check("عمران: نظارت ۱۵۰ دقیقه سری A", "۶۰ سؤال · ۱۵۰ دقیقه · سری A" in body)
        await page.get_by_role("button", name=re.compile("^گودبرداری")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        spec_ok = ("عمران — گودبرداری (طرح و اجرای گود، بی و سازه نگهبان)" in body
                   and "۱۴۰۴/۰۳/۰۹" in body and "۳۰ سؤال" in body and "۱۲۰ دقیقه" in body and "سری F" in body)
        check("جزئیات گودبرداری: کارت مشخصات کامل", spec_ok, body[:300])
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(500)
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(600)

        # ── نقشه‌برداری: جزئیات (۱۴۵ دقیقه، حذف ۱۹/۳۳/۴۹) ──
        await page.get_by_role("button", name=re.compile("^نقشه‌برداری")).first.click()
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("نقشه‌برداری: ۶۰ سؤال · ۱۴۵ دقیقه · سری A", "۶۰ سؤال · ۱۴۵ دقیقه · سری A" in body, body[:300])
        await page.get_by_role("button", name=re.compile("^نقشه‌برداری")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        spec_ok = ("نقشه‌برداری" in body and "۱۴۰۴/۰۳/۰۸" in body and "۱۴۵ دقیقه" in body
                   and "۱۹، ۳۳، ۴۹" in body)
        check("جزئیات نقشه‌برداری: مشخصات + حذف ۱۹/۳۳/۴۹", spec_ok, body[:300])
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(500)
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(600)

        # ── معماری → اجرا: سناریوی کامل E2E تایپی ──
        await page.get_by_role("button", name=re.compile("^معماری")).first.click()
        await page.wait_for_timeout(700)
        await page.get_by_role("button", name=re.compile("^اجرا")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        spec_ok = ("معماری (اجرا)" in body and "۱۴۰۴/۰۳/۰۸" in body and "۶۰ سؤال" in body
                   and "۱۵۰ دقیقه" in body and "سری A" in body and "۱۴، ۲۴، ۲۶" in body)
        check("جزئیات معماری-اجرا: مشخصات + حذف ۱۴/۲۴/۲۶", spec_ok, body[:300])

        await page.get_by_role("button", name="دفترچهٔ سؤالات").first.click()
        await page.wait_for_timeout(600)
        check("دفترچهٔ تصویری معماری: شیت با تصویر اسکن", await img_ready(page, "دفترچهٔ معماری (اجرا)"))
        await page.locator('button[aria-label="بستن"]').last.click()
        await page.wait_for_timeout(500)

        # شروع آزمون → تایپی پیش‌فرض
        await page.get_by_role("button", name="شروع آزمون").click()
        await page.wait_for_timeout(1400)
        body = await page.inner_text("body")
        check(f"رانر: تایمر رسمی {fa(DUR)}", re.search(rf"{fa(DUR)}:۰۰|{fa(DUR-1)}:\d\d", body) is not None, body[:150])
        check("رانر: سوییچ «سؤالات تایپی» و «دفترچهٔ اصلی»", "سؤالات تایپی" in body and "دفترچهٔ اصلی" in body)
        stem1 = STEMS[1][:24]
        check("رانر تایپی: صورت سؤال ۱ عین رونویسی", stem1 in body, stem1)
        opts_visible = sum(1 for o in OPTS[1] if o[:20] in body)
        check("رانر تایپی: ۴ گزینهٔ متنی زیر سؤال", opts_visible == 4, f"{opts_visible}/4")
        check("کش آفلاین: localStorage mhy-examq-v1",
              await page.evaluate(f"localStorage.getItem('mhy-examq-v1:{EXAM_ID}') !== null"))

        # انتخاب + لغو
        await page.locator('button[aria-label="گزینه ۱"]').first.click()
        await page.wait_for_timeout(400)
        body = await page.inner_text("body")
        check("انتخاب گزینه: «۱ پاسخ داده شده»", "۱ پاسخ داده شده" in body)
        await page.locator('button[aria-label="گزینه ۱"]').first.click()
        await page.wait_for_timeout(400)
        body = await page.inner_text("body")
        check("لغو انتخاب: «۰ پاسخ داده شده»", "۰ پاسخ داده شده" in body)

        # پاسخ‌دادن q1/q2/q3
        for qn, c in ANS.items():
            await page.locator(f'button[aria-label^="سوال {fa(qn)}"]').first.click()
            await page.wait_for_timeout(300)
            await page.locator(f'button[aria-label="گزینه {fa(c)}"]').first.click()
            await page.wait_for_timeout(300)
        body = await page.inner_text("body")
        check(f"ناوبری چیپ‌ها + پاسخ‌ها: «{fa(len(ANS))} پاسخ داده شده»", f"{fa(len(ANS))} پاسخ داده شده" in body, body[:150])

        # سؤال حذف‌شده ۱۴
        await page.locator(f'button[aria-label^="سوال {fa(CANCELLED[0])}"]').first.click()
        await page.wait_for_timeout(400)
        body = await page.inner_text("body")
        check("سؤال حذف‌شده: نوار «حذف» کلید", "در کلید رسمی «حذف» شده است" in body)

        # سؤال شکل‌دار → دفترچهٔ اصلی
        if FIGS:
            await page.locator(f'button[aria-label^="سوال {fa(FIG_Q)}"]').first.click()
            await page.wait_for_timeout(400)
            body = await page.inner_text("body")
            check("سؤال شکل‌دار: دکمهٔ «مشاهدهٔ شکل سؤال در دفترچهٔ اصلی»", "مشاهدهٔ شکل سؤال در دفترچهٔ اصلی" in body, body[:200])
            await page.get_by_role("button", name="مشاهدهٔ شکل سؤال در دفترچهٔ اصلی").click()
            await page.wait_for_timeout(800)
            body = await page.inner_text("body")
            want = f"صفحهٔ {fa(FIG_PAGE + 1)} از"
            check("پرش به دفترچه: صفحهٔ درستِ سؤال شکل‌دار", want in body, f"want={want}")
            check("دفترچهٔ اصلی: تصویر لود شد", await img_ready(page, "دفترچهٔ معماری (اجرا)"))
            await page.get_by_role("button", name="سؤالات").first.click()
            await page.wait_for_timeout(700)
            body = await page.inner_text("body")
            check("برگشت به تایپی از دفترچه", STEMS[FIG_Q][:20] in body, STEMS[FIG_Q][:20])

        # خروج + پیش‌نویس + بازیابی
        await page.locator('button[aria-label="خروج از آزمون"]').first.click()
        await page.wait_for_timeout(500)
        await page.get_by_role("button", name="خروج و ذخیره").click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("پیش‌نویس: کارت آزمون ناتمام", "آزمون ناتمام شناسایی شد" in body and "معماری — اجرا" in body, body[:200])
        await page.get_by_role("button", name="ادامه آزمون").first.click()
        await page.wait_for_timeout(1400)
        body = await page.inner_text("body")
        check("بازیابی: «۳ پاسخ داده شده»", "۳ پاسخ داده شده" in body, body[:150])

        # تحویل + کارنامهٔ پویا
        await page.locator('button[aria-label="تحویل و مشاهدهٔ کارنامه"]').first.click()
        await page.wait_for_timeout(800)
        body = await page.inner_text("body")
        check("مرور نهایی: شمار حذف کلید", "مرور نهایی آزمون" in body and "حذف کلید" in body)
        await page.get_by_role("button", name="ادامه و ثبت و مشاهدهٔ کارنامه").click()
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name="ثبت نهایی و کارنامه").click()
        await page.wait_for_timeout(1600)
        body = await page.inner_text("body")
        result_ok = ("کارنامهٔ آزمون رسمی" in body and f"{fa(correct)}" in body and f"{fa(wrong)}" in body
                     and raw_fmt in body and f"از {fa(valid_total)}" in body and f"٪{fa(pct)}" in body)
        check(f"کارنامه: {fa(correct)} درست / {fa(wrong)} نادرست — خام {raw_fmt} از {fa(valid_total)} — ٪{fa(pct)}",
              result_ok, body[:300])

        # مرور تایپی
        await page.get_by_role("button", name="مرور برگه و کلید").click()
        await page.wait_for_timeout(1000)
        body = await page.inner_text("body")
        check("مرور تایپی: صورت سؤال ۱ + برچسب پاسخ صحیح",
              STEMS[1][:24] in body and "پاسخ صحیح کلید" in body, body[:200])
        await page.locator('button[aria-label="خروج از آزمون"]').first.click()
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("خروج از مرور → کارنامه", "کارنامهٔ آزمون رسمی" in body)

        # بازگشت آرشیو: نشان برگزار‌شده
        await page.get_by_role("button", name="بازگشت به آرشیو رسمی").click()
        await page.wait_for_timeout(900)
        await page.get_by_role("button", name="سال ۱۴۰۴").first.click()
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name=re.compile("دورهٔ خرداد")).first.click()
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name=re.compile("^معماری")).first.click()
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("آرشیو: نشان «برگزار‌شده»", "برگزار‌شده" in body, body[:200])

        # تاریخچه
        for _ in range(4):
            try:
                await page.locator('button[aria-label="بازگشت"]').first.click(timeout=2500)
                await page.wait_for_timeout(450)
            except Exception:
                break
        await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("آزمون", exact=True).click()
        await page.wait_for_timeout(1200)
        body = await page.inner_text("body")
        check(f"تاریخچه: «{HIST}»", HIST in body, body[-400:])

        check("بدون خطای صفحه (pageerror)", len(errors) == 0, "; ".join(errors[:3]))
        await browser.close()

    print(f"\n{'='*46}\nRESULT: {'ALL PASS' if not fails else f'{len(fails)} FAIL'}")
    for f in fails:
        print("  x", f)
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
