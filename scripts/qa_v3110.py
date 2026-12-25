# -*- coding: utf-8 -*-
"""QA V3.11.0 — دستهٔ دوم آرشیو دی ۱۴۰۴: ۷ آزمون جدید (گودبرداری، معماری اجرا/نظارت،
مکانیکی اجرا/طراحی/نظارت، نقشه‌برداری) → کل دورهٔ دی ۱۶ آزمون می‌شود.

بررسی‌ها: کارت دورهٔ دی (۱۶ آزمون · دو تاریخ)، کارت رشته‌ها (عمران ۵، معماری ۲،
مکانیکی ۳، نقشه‌برداری ۱)، جزئیات ۷ آزمون جدید با مشخصات وریفای‌شدهٔ بصری و حذف‌های
کلید (گودبرداری ۳/۱۰/۲۸، معماری ۵۲ و ۴۳/۵۴، مکانیک طراحی ۳ و نظارت ۳۰، نقشه‌برداری ۸)،
مدت ۲۲۵ مکانیک‌طراحی و ۱۹۵ نقشه‌برداری، دفترچهٔ تصویری گودبرداری، دکمهٔ دقیق «شروع آزمون»،
E2E تطبیقی روی گودبرداری (تایپی وقتی رونویسی آماده است / فال‌بک دفترچه+پاسخ‌برگ تا آن‌هنگام)
با کارنامهٔ پویا ۲/۱ — خام ۱٫۷ از ۲۷ — ٪۷، مرور، نشان برگزارشده، تاریخچه، بدون pageerror.
"""
import asyncio, sys, json, re
from decimal import Decimal
from pathlib import Path
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
FAN = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

ROOT = Path(__file__).resolve().parent.parent
EXAM_ID = "1404-dey-civil-excavation"
EXAM = next(e for e in json.loads((ROOT / "db" / "official-exams.json").read_text(encoding="utf-8"))["exams"] if e["id"] == EXAM_ID)
TYPED = None
_tq = ROOT / "db" / "exam-questions" / f"{EXAM_ID}.json"
if _tq.exists():
    TYPED = json.loads(_tq.read_text(encoding="utf-8"))
TYPED_MODE = TYPED is not None and TYPED.get("schemaVersion") == 2

N = int(EXAM["questionCount"])
DUR = int(EXAM["durationMin"])
CANCELLED = EXAM["cancelled"]  # [3, 10, 28]
KEY = {int(k): v for k, v in EXAM["answers"].items()}
if TYPED_MODE:
    STEMS = {q["n"]: q["stem"] for q in TYPED["questions"]}
    OPTS = {q["n"]: q["opts"] for q in TYPED["questions"]}
    FIGS = [q["n"] for q in TYPED["questions"] if q.get("fig")]
    FIG_Q = FIGS[0] if FIGS else None
    FIG_PAGE = TYPED["qPage"][str(FIG_Q)] if FIG_Q else None
else:
    STEMS, OPTS, FIGS, FIG_Q, FIG_PAGE = {}, {}, [], None, None

def fa(x): return str(x).translate(FAN)

# سناریو: q1 درست، q2 نادرست، q4 درست (س۳ حذف است!) → ۲ درست / ۱ نادرست
ANS = {1: KEY[1], 2: (KEY[2] % 4) + 1, 4: KEY[4]}
correct = sum(1 for q, c in ANS.items() if c == KEY[q])
wrong = sum(1 for q, c in ANS.items() if c != KEY[q])
valid_total = N - len(CANCELLED)          # ۲۷
pct = round(correct / valid_total * 100)  # ۷
raw = Decimal(correct) - Decimal(1) / Decimal(3)
raw_fmt = fa(int(raw)) if raw == raw.to_integral_value() else fa(f"{raw:.1f}").replace(".", "٫")
HIST = f"{fa(correct)} درست از {fa(valid_total)}"

SEED_V4 = {
    "state": {
        "theme": "light",
        "profile": {
            "onboarded": True, "name": "آزمون رسمی", "disciplineGroup": "CIVIL",
            "disciplineTitle": "عمران", "competencies": ["civil-execution"],
            "competencyLabels": ["اجرا"], "activeCompetency": "civil-execution",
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
    await page.get_by_role("button", name="عمران", exact=True).first.click()
    await page.wait_for_timeout(700)
    exec_b = page.get_by_role("button", name="اجرا", exact=True).first
    if await exec_b.get_attribute("aria-pressed") != "true":
        await exec_b.click()
        await page.wait_for_timeout(300)
    await page.fill("#onb-name-input", "آزمون رسمی")
    await page.get_by_role("button", name="ورود", exact=True).click()
    await page.wait_for_timeout(2400)


async def goto_year(page):
    await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("آزمون", exact=True).click()
    await page.wait_for_timeout(1200)
    await page.get_by_role("button", name="آزمون‌های رسمی").first.click()
    await page.wait_for_timeout(1200)
    await page.get_by_role("button", name="سال ۱۴۰۴").first.click()
    await page.wait_for_timeout(700)


async def goto_dey(page):
    # از فهرست دوره‌ها (بعد از goto_year) مستقیم به دی می‌رود
    await page.get_by_role("button", name=re.compile("دورهٔ دی")).first.click()
    await page.wait_for_timeout(800)


async def back(page, times=1):
    for _ in range(times):
        await page.locator('button[aria-label="بازگشت"]').first.click()
        await page.wait_for_timeout(500)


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
        await goto_year(page)
        body = await page.inner_text("body")
        check("کارت دورهٔ دی: ۱۶ آزمون · دو تاریخ",
              "۱۶ آزمون · تاریخ برگزاری ۱۴۰۴/۱۰/۰۴ و ۱۴۰۴/۱۰/۰۵" in body, body[:300])
        await goto_dey(page)
        body = await page.inner_text("body")
        check("رشته‌های دی: عمران ۵ / معماری ۲ / مکانیکی ۳ / نقشه‌برداری ۱",
              "۵ آزمون · اجرا، نظارت، محاسبات، گودبرداری، بهسازی و بازسازی" in body
              and "۲ آزمون · اجرا، نظارت" in body
              and "۳ آزمون · اجرا، نظارت، طراحی" in body
              and re.search(r"۱ آزمون", body) is not None, body[:500])

        # ── گودبرداری: جزئیات + حذف ۳/۱۰/۲۸ ──
        await page.get_by_role("button", name=re.compile("^عمران")).first.click()
        await page.wait_for_timeout(800)
        body = await page.inner_text("body")
        check("عمران دی: گودبرداری ۳۰ سؤال · ۱۲۰ دقیقه · سری F", "۳۰ سؤال · ۱۲۰ دقیقه · سری F" in body, body[:300])
        await page.get_by_role("button", name=re.compile("^گودبرداری")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        spec_ok = ("گودبرداری" in body and "۱۴۰۴/۱۰/۰۵" in body and "۳۰ سؤال" in body
                   and "۱۲۰ دقیقه" in body and "سری F" in body and "۳، ۱۰، ۲۸" in body)
        check("جزئیات گودبرداری دی: کارت مشخصات + حذف ۳/۱۰/۲۸", spec_ok, body[:300])
        check("دورهٔ دی در breadcrumb", "دورهٔ دی ۱۴۰۴" in body)

        # دفترچهٔ تصویری گودبرداری (۸ صفحهٔ اسکن)
        await page.get_by_role("button", name="دفترچهٔ سؤالات").first.click()
        await page.wait_for_timeout(700)
        check("دفترچهٔ تصویری گودبرداری: تصویر اسکن لود شد", await img_ready(page, "گودبرداری"))
        await page.locator('button[aria-label="بستن"]').last.click()
        await page.wait_for_timeout(500)

        # دکمهٔ دقیق «شروع آزمون» (بدون پسوند)
        check("برچسب دقیق دکمهٔ شروع: «شروع آزمون»",
              await page.get_by_role("button", name="شروع آزمون", exact=True).count() >= 1)
        await page.get_by_role("button", name="شروع آزمون", exact=True).first.click()
        await page.wait_for_timeout(1600)
        body = await page.inner_text("body")
        check(f"رانر: تایمر رسمی {fa(DUR)}", re.search(rf"{fa(DUR)}:۰۰|{fa(DUR-1)}:\d\d", body) is not None, body[:150])

        if TYPED_MODE:
            check("رانر: سوییچ «سؤالات تایپی» و «دفترچهٔ اصلی»", "سؤالات تایپی" in body and "دفترچهٔ اصلی" in body)
            stem1 = STEMS[1][:24]
            check("رانر تایپی: صورت سؤال ۱ عین رونویسی", stem1 in body, stem1)
            opts_visible = sum(1 for o in OPTS[1] if o[:20] in body)
            check("رانر تایپی: ۴ گزینهٔ متنی زیر سؤال", opts_visible == 4, f"{opts_visible}/4")
            check("کش آفلاین: localStorage mhy-examq-v1",
                  await page.evaluate(f"localStorage.getItem('mhy-examq-v1:{EXAM_ID}') !== null"))
            for qn, c in ANS.items():
                await page.locator(f'button[aria-label^="سوال {fa(qn)}"]').first.click()
                await page.wait_for_timeout(300)
                await page.locator(f'button[aria-label="گزینه {fa(c)}"]').first.click()
                await page.wait_for_timeout(300)
            body = await page.inner_text("body")
            check(f"تایپی: «{fa(len(ANS))} پاسخ داده شده»", f"{fa(len(ANS))} پاسخ داده شده" in body, body[:150])
            await page.locator(f'button[aria-label^="سوال {fa(CANCELLED[0])}"]').first.click()
            await page.wait_for_timeout(400)
            body = await page.inner_text("body")
            check("سؤال حذف‌شده: نوار «حذف» کلید", "در کلید رسمی «حذف» شده است" in body)
            if FIG_Q:
                await page.locator(f'button[aria-label^="سوال {fa(FIG_Q)}"]').first.click()
                await page.wait_for_timeout(400)
                body = await page.inner_text("body")
                check("سؤال شکل‌دار: دکمهٔ مشاهدهٔ شکل", "مشاهدهٔ شکل سؤال در دفترچهٔ اصلی" in body)
        else:
            check("fallback: سوییچ «دفترچهٔ سؤالات» و «پاسخ‌برگ»", "دفترچهٔ سؤالات" in body and "پاسخ‌برگ" in body, body[:200])
            check("fallback: دفترچهٔ اسکن رندر شد", await img_ready(page, "گودبرداری"))
            await page.get_by_role("button", name="پاسخ‌برگ").first.click()
            await page.wait_for_timeout(700)
            for qn, c in ANS.items():
                await page.locator(f'button[aria-label^="سوال {fa(qn)}"]').first.click()
                await page.wait_for_timeout(250)
                await page.locator(f'button[aria-label="گزینه {fa(c)}"]').first.click()
                await page.wait_for_timeout(250)
            body = await page.inner_text("body")
            check(f"پاسخ‌برگ عمومی: «{fa(len(ANS))} پاسخ داده شده»", f"{fa(len(ANS))} پاسخ داده شده" in body, body[:150])
            await page.locator(f'button[aria-label^="سوال {fa(CANCELLED[0])}"]').first.click()
            await page.wait_for_timeout(400)
            body = await page.inner_text("body")
            check("fallback: سؤال حذف‌شده نوار «حذف»", "در کلید رسمی «حذف» شده است" in body)

        # خروج + پیش‌نویس + بازیابی
        await page.locator('button[aria-label="خروج از آزمون"]').first.click()
        await page.wait_for_timeout(500)
        await page.get_by_role("button", name="خروج و ذخیره").click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("پیش‌نویس: کارت آزمون ناتمام", "آزمون ناتمام شناسایی شد" in body and "عمران — گودبرداری" in body, body[:200])
        await page.get_by_role("button", name="ادامه آزمون").first.click()
        await page.wait_for_timeout(1400)
        body = await page.inner_text("body")
        check("بازیابی: «۳ پاسخ داده شده»", "۳ پاسخ داده شده" in body, body[:150])
        if not TYPED_MODE:
            await page.get_by_role("button", name="پاسخ‌برگ").first.click()
            await page.wait_for_timeout(700)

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

        await page.get_by_role("button", name="مرور برگه و کلید").click()
        await page.wait_for_timeout(1000)
        body = await page.inner_text("body")
        if TYPED_MODE:
            check("مرور تایپی: صورت سؤال + برچسب پاسخ صحیح",
                  STEMS[1][:24] in body and "پاسخ صحیح کلید" in body, body[:200])
        else:
            check("مرور برگه: عنوان + پاسخ صحیح کلید",
                  "مرور برگه و کلید رسمی" in body and "پاسخ صحیح کلید" in body, body[:200])
        await page.locator('button[aria-label="خروج از آزمون"]').first.click()
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("خروج از مرور → کارنامه", "کارنامهٔ آزمون رسمی" in body)

        # ── جزئیات بقیهٔ آزمون‌های جدید ──
        await page.get_by_role("button", name="بازگشت به آرشیو رسمی").click()
        await page.wait_for_timeout(900)
        await page.get_by_role("button", name="سال ۱۴۰۴").first.click()
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name=re.compile("دورهٔ دی")).first.click()
        await page.wait_for_timeout(600)

        # معماری: اجرا (حذف ۵۲) + نظارت (حذف ۴۳/۵۴)
        await page.get_by_role("button", name=re.compile("^معماری")).first.click()
        await page.wait_for_timeout(800)
        body = await page.inner_text("body")
        check("معماری دی: اجرا و نظارت ۱۵۰ دقیقه سری A", body.count("۶۰ سؤال · ۱۵۰ دقیقه · سری A") >= 2, body[:300])
        await page.get_by_role("button", name=re.compile("^اجرا")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("معماری-اجرا دی: حذف ۵۲", "معماری (اجرا)" in body and "۱۴۰۴/۱۰/۰۴" in body and "۵۲" in body, body[:300])
        await back(page, 1)
        await page.wait_for_timeout(500)
        await page.get_by_role("button", name=re.compile("^نظارت")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("معماری-نظارت دی: حذف ۴۳ و ۵۴", "معماری (نظارت)" in body and "۴۳، ۵۴" in body, body[:300])
        await back(page, 2)
        await page.wait_for_timeout(600)

        # مکانیکی: طراحی ۲۲۵ دقیقه + حذف ۳، نظارت حذف ۳۰
        await page.get_by_role("button", name=re.compile("^تاسیسات مکانیکی")).first.click()
        await page.wait_for_timeout(800)
        body = await page.inner_text("body")
        check("مکانیکی دی: طراحی ۲۲۵ دقیقه", "۲۲۵ دقیقه" in body, body[:300])
        await page.get_by_role("button", name=re.compile("^طراحی")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("مکانیک-طراحی دی: حذف ۳ + ۱۴۰۴/۱۰/۰۵", "تاسیسات مکانیکی (طراحی)" in body and "۲۲۵ دقیقه" in body and "۱۴۰۴/۱۰/۰۵" in body and "۳" in body, body[:300])
        await back(page, 1)
        await page.wait_for_timeout(500)
        await page.get_by_role("button", name=re.compile("^نظارت")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("مکانیک-نظارت دی: حذف ۳۰", "تاسیسات مکانیکی (نظارت)" in body and "۳۰" in body and "۱۴۰۴/۱۰/۰۴" in body, body[:300])
        await back(page, 2)
        await page.wait_for_timeout(600)

        # نقشه‌برداری: بدون صلاحیت — کارت مستقیم + ۱۹۵ دقیقه + حذف ۸
        await page.get_by_role("button", name=re.compile("^نقشه‌برداری")).first.click()
        await page.wait_for_timeout(800)
        await page.get_by_role("button", name=re.compile("^نقشه‌برداری")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        spec_ok = ("نقشه‌برداری" in body and "۱۹۵ دقیقه" in body and "۸" in body and "سری A" in body)
        check("نقشه‌برداری دی: ۱۹۵ دقیقه + حذف ۸", spec_ok, body[:300])

        # نشان برگزارشده در فهرست گودبرداری
        await back(page, 2)
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name=re.compile("^عمران")).first.click()
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("آرشیو دی: نشان «برگزار‌شده»", "برگزار‌شده" in body, body[:200])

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
