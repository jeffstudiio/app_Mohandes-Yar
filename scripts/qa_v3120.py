# -*- coding: utf-8 -*-
"""QA V3.12.0 — رونویسی تایپی کل دورهٔ دی ۱۴۰۴: هر ۱۶ آزمون مثل خرداد
(دفترچهٔ تصویری حفظ شده + «شروع آزمون» → سؤالات متنی با گزینه‌ها زیر سؤال).

بخش ۱ (داده): هر ۱۶ فایل db/exam-questions/1404-dey-*.json — schemaVersion 2،
تعداد سؤال = کلید، ۴ گزینهٔ پر، بدون تکرار، نگاشت سؤال↔صفحهٔ معتبر، شمار شکل‌دار.
بخش ۲ (UI E2E روی عمران-اجرا دی — شکل‌دار): صورت سؤال ۱ عین رونویسی، ۴ گزینهٔ متنی،
کش آفلاین، انتخاب/برچسب حذف ۲۷/۲۹/۵۶، دکمهٔ شکل + پرش به صفحهٔ درست دفترچه،
پیش‌نویس/بازیابی، کارنامهٔ پویا ۲ درست/۱ نادرست — خام ۱٫۷ از ۵۷ — ٪۴، مرور تایپی،
نشان برگزارشده، تاریخچه، بدون pageerror.
"""
import asyncio, sys, json, re
from decimal import Decimal
from pathlib import Path
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
FAN = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = json.loads((ROOT / "db" / "official-exams.json").read_text(encoding="utf-8"))
DEY = [e for e in ARCHIVE["exams"] if e.get("period") == "دی"]

EXAM_ID = "1404-dey-civil-execution"
EXAM = next(e for e in DEY if e["id"] == EXAM_ID)
TYPED = json.loads((ROOT / "db" / "exam-questions" / f"{EXAM_ID}.json").read_text(encoding="utf-8"))

N = int(EXAM["questionCount"])
DUR = int(EXAM["durationMin"])
CANCELLED = EXAM["cancelled"]  # [27, 29, 56]
KEY = {int(k): v for k, v in EXAM["answers"].items()}
STEMS = {q["n"]: q["stem"] for q in TYPED["questions"]}
OPTS = {q["n"]: q["opts"] for q in TYPED["questions"]}
FIGS = [q["n"] for q in TYPED["questions"] if q.get("fig")]
FIG_Q = FIGS[0] if FIGS else None
FIG_PAGE = TYPED["qPage"][str(FIG_Q)] if FIG_Q else None

def fa(x): return str(x).translate(FAN)

# سناریو: q1 درست، q2 نادرست، q3 درست → ۲ درست / ۱ نادرست
ANS = {1: KEY[1], 2: (KEY[2] % 4) + 1, 3: KEY[3]}
correct = sum(1 for q, c in ANS.items() if c == KEY[q])
wrong = sum(1 for q, c in ANS.items() if c != KEY[q])
valid_total = N - len(CANCELLED)          # ۵۷
pct = round(correct / valid_total * 100)  # ۴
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


async def goto_dey_list(page):
    await page.locator('nav[aria-label="ناوبری اصلی"]').get_by_text("آزمون", exact=True).click()
    await page.wait_for_timeout(1200)
    await page.get_by_role("button", name="آزمون‌های رسمی").first.click()
    await page.wait_for_timeout(1200)
    await page.get_by_role("button", name="سال ۱۴۰۴").first.click()
    await page.wait_for_timeout(700)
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

    # ── بخش ۱: صحت دادهٔ هر ۱۶ فایل تایپی دی ──
    total_q = total_fig = 0
    missing = []
    for e in DEY:
        eid = e["id"]; n = int(e["questionCount"])
        f = ROOT / "db" / "exam-questions" / f"{eid}.json"
        if not f.exists():
            missing.append(eid); continue
        d = json.loads(f.read_text(encoding="utf-8"))
        qs = d.get("questions", [])
        probs = []
        if d.get("schemaVersion") != 2: probs.append(f"schema={d.get('schemaVersion')}")
        if d.get("examId") != eid: probs.append("examId")
        if len(qs) != n: probs.append(f"count={len(qs)}!={n}")
        bad_opts = [q["n"] for q in qs if len([o for o in q["opts"] if str(o).strip()]) != 4]
        if bad_opts: probs.append(f"opt4={bad_opts[:4]}")
        seen = {}
        dups = []
        for idx, q in enumerate(qs):
            k = (q["stem"], tuple(q["opts"]))
            if k in seen and q["stem"]: dups.append(idx + 1)
            seen[k] = idx
        if dups: probs.append(f"dup={dups[:4]}")
        bad_page = [q["n"] for q in qs if not (0 <= d.get("qPage", {}).get(str(q["n"]), -1) < len(e["paperPages"]))]
        if bad_page: probs.append(f"qPage={bad_page[:4]}")
        nums = [q["n"] for q in qs]
        if nums != list(range(1, len(qs) + 1)): probs.append("numbering")
        total_q += len(qs); total_fig += d.get("figures", 0)
        check(f"داده: {eid} — {n} سؤال، ۴ گزینه، بدون تکرار، qPage معتبر", not probs, "; ".join(probs))
    check(f"فایل تایپی هر {fa(len(DEY))} آزمون دی موجود", not missing, "; ".join(missing))
    check(f"مجموع سؤالات تایپی دی: {fa(total_q)}", total_q == sum(int(e["questionCount"]) for e in DEY), str(total_q))
    print(f"  (سؤالات شکل‌دار دی: {fa(total_fig)})")

    # ── بخش ۲: UI E2E تایپی روی عمران-اجرا دی ──
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        await seed_and_login(page)
        await goto_dey_list(page)
        body = await page.inner_text("body")
        check("کارت دورهٔ دی: ۱۶ آزمون · دو تاریخ",
              "۱۶ آزمون · تاریخ برگزاری ۱۴۰۴/۱۰/۰۴ و ۱۴۰۴/۱۰/۰۵" in body, body[:200])

        await page.get_by_role("button", name=re.compile("^عمران")).first.click()
        await page.wait_for_timeout(800)
        await page.get_by_role("button", name=re.compile("^اجرا")).first.click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        spec_ok = ("عمران (اجرا)" in body and "۱۴۰۴/۱۰/۰۴" in body and "۶۰ سؤال" in body
                   and "۱۵۰ دقیقه" in body and "۲۷، ۲۹، ۵۶" in body)
        check("جزئیات عمران-اجرا دی: مشخصات + حذف ۲۷/۲۹/۵۶", spec_ok, body[:250])

        # دفترچهٔ تصویری حفظ شده (جزئیات)
        await page.get_by_role("button", name="دفترچهٔ سؤالات").first.click()
        await page.wait_for_timeout(700)
        check("دفترچهٔ تصویری در جزئیات: تصویر اسکن لود شد", await img_ready(page, "عمران (اجرا)"))
        await page.locator('button[aria-label="بستن"]').last.click()
        await page.wait_for_timeout(500)

        check("برچسب دقیق دکمهٔ شروع: «شروع آزمون»",
              await page.get_by_role("button", name="شروع آزمون", exact=True).count() >= 1)
        await page.get_by_role("button", name="شروع آزمون", exact=True).first.click()
        await page.wait_for_timeout(1800)
        body = await page.inner_text("body")
        check(f"رانر: تایمر رسمی {fa(DUR)}", re.search(rf"{fa(DUR)}:۰۰|{fa(DUR-1)}:\d\d", body) is not None, body[:150])
        check("رانر تایپی: سوییچ «سؤالات تایپی» و «دفترچهٔ اصلی»", "سؤالات تایپی" in body and "دفترچهٔ اصلی" in body)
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
            check(f"سؤال شکل‌دار {fa(FIG_Q)}: دکمهٔ مشاهدهٔ شکل", "مشاهدهٔ شکل سؤال در دفترچهٔ اصلی" in body)
            await page.get_by_role("button", name="مشاهدهٔ شکل سؤال در دفترچهٔ اصلی").first.click()
            await page.wait_for_timeout(900)
            body = await page.inner_text("body")
            check(f"پرش به دفترچهٔ اصلی روی صفحهٔ {fa(FIG_PAGE + 1)} سؤال {fa(FIG_Q)}",
                  f"صفحهٔ {fa(FIG_PAGE + 1)}" in body, body[:150])
            check("تصویر صفحهٔ شکل لود شد", await img_ready(page, "عمران (اجرا)"))
            await page.get_by_role("button", name="سؤالات تایپی").first.click()
            await page.wait_for_timeout(600)

        # خروج + پیش‌نویس + بازیابی
        await page.locator('button[aria-label="خروج از آزمون"]').first.click()
        await page.wait_for_timeout(500)
        await page.get_by_role("button", name="خروج و ذخیره").click()
        await page.wait_for_timeout(900)
        body = await page.inner_text("body")
        check("پیش‌نویس: کارت آزمون ناتمام", "آزمون ناتمام شناسایی شد" in body and "عمران (اجرا)" in body, body[:200])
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

        await page.get_by_role("button", name="مرور برگه و کلید").click()
        await page.wait_for_timeout(1000)
        body = await page.inner_text("body")
        check("مرور تایپی: صورت سؤال + برچسب پاسخ صحیح",
              STEMS[1][:24] in body and "پاسخ صحیح کلید" in body, body[:200])
        await page.locator('button[aria-label="خروج از آزمون"]').first.click()
        await page.wait_for_timeout(700)
        body = await page.inner_text("body")
        check("خروج از مرور → کارنامه", "کارنامهٔ آزمون رسمی" in body)

        # نشان برگزارشده در فهرست عمران دی
        await page.get_by_role("button", name="بازگشت به آرشیو رسمی").click()
        await page.wait_for_timeout(900)
        await page.get_by_role("button", name="سال ۱۴۰۴").first.click()
        await page.wait_for_timeout(600)
        await page.get_by_role("button", name=re.compile("دورهٔ دی")).first.click()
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
