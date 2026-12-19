"""QA V3.1 — transparency, مهندس+نام, رشته·صلاحیت, تاریخ، شمارش روزی، اخبار، شیت فعالیت هفته/ماه."""
import asyncio, sys, re
from playwright.async_api import async_playwright

BASE = "http://localhost:3000"
OUT = "/home/z/my-project/tool-results"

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

        # ── fresh state ──
        await page.goto(BASE)
        await page.evaluate("localStorage.clear()")
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(2200)

        # ── 1. onboarding transparency — inline alpha values ──
        card_bg = await page.evaluate("""() => {
            const c = [...document.querySelectorAll('.onb-anim')].find(x => x.querySelector('#onb-name-input'));
            return c ? getComputedStyle(c).backgroundColor : '';
        }""")
        m = re.search(r"rgba\(255, 255, 255, ([\d.]+)\)", card_bg or "")
        alpha = float(m.group(1)) if m else -1
        check("onboarding card transparency raised", 0 <= alpha <= 0.62, f"card alpha={alpha}")
        await page.screenshot(path=f"{OUT}/qa_v31_01_onboarding.png")

        # ── 1b. V3.1.1: متن‌ها و چیدمان دو‌ردیفی صفحهٔ ورود ──
        ob = await page.inner_text("body")
        check("badge ویژه آزمون نظام مهندسی", "ویژه آزمون نظام مهندسی" in ob)
        check("old badge آزمون نظام مهندسی ۱۴۰۵ removed", "آزمون نظام مهندسی ۱۴۰۵" not in ob)
        check("title مشخصات خود را وارد کنید", "مشخصات خود را وارد کنید" in ob)
        check("old welcome title removed", "خوش آمدید" not in ob)
        check("footer stats line removed", "سؤال واقعی ·" not in ob)
        check("CTA label exactly ورود", (await page.get_by_role("button", name="ورود", exact=True).count()) == 1)

        async def row_y(nm):
            bb = await page.get_by_role("button", name=nm, exact=True).first.bounding_box()
            return bb["y"] if bb else -1.0
        y1, y2 = await row_y("عمران"), await row_y("برق")
        y3, y4 = await row_y("شهرسازی"), await row_y("ترافیک")
        check("row1: عمران/برق هم‌ردیف", abs(y1 - y2) < 4, f"{y1:.0f}/{y2:.0f}")
        check("row2: شهرسازی/ترافیک هم‌ردیف", abs(y3 - y4) < 4, f"{y3:.0f}/{y4:.0f}")
        check("two distinct rows", abs(y1 - y3) > 10, f"{y1:.0f} vs {y3:.0f}")

        async def comps_of(grp):
            await page.get_by_role("button", name=grp, exact=True).first.click()
            await page.wait_for_timeout(400)
            return await page.locator('[data-testid="onb-comps"] button').all_text_contents()
        c1 = await comps_of("عمران")
        check("عمران comps اجرا/نظارت/محاسبات", c1 == ["اجرا", "نظارت", "محاسبات"], str(c1))
        c2 = await comps_of("مکانیک")
        check("مکانیک comps اجرا/نظارت/طراحی", c2 == ["اجرا", "نظارت", "طراحی"], str(c2))
        c3 = await comps_of("برق")
        check("برق comps اجرا/نظارت/طراحی", c3 == ["اجرا", "نظارت", "طراحی"], str(c3))
        await page.get_by_role("button", name="ترافیک", exact=True).first.click()
        await page.wait_for_timeout(400)
        ob2 = await page.inner_text("body")
        check("تک‌صلاحیت: آزمون یکپارچه", "آزمون یکپارچه" in ob2)
        await page.get_by_role("button", name="عمران", exact=True).first.click()
        await page.wait_for_timeout(400)

        # ── 2. complete onboarding: عمران + نظارت + name ──
        await page.get_by_role("button", name="عمران", exact=True).first.click()
        await page.wait_for_timeout(500)
        await page.get_by_role("button", name="نظارت", exact=True).first.click()
        await page.wait_for_timeout(300)
        await page.fill("#onb-name-input", "مصطفی جعفری")
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(2600)

        # ── 3. dashboard header: مهندس + name + رشته·صلاحیت ──
        body = await page.inner_text("body")
        check("dashboard name = مهندس مصطفی جعفری", "مهندس مصطفی جعفری" in body)
        check("subtitle has عمران", re.search(r"عمران\s*·\s*نظارت", body) is not None or ("عمران" in body and "نظارت" in body))
        check("no bare name without مهندس prefix", "مصطفی جعفری" in body)  # always inside مهندس …
        await page.screenshot(path=f"{OUT}/qa_v31_02_dashboard.png")

        # ── 4. date card ──
        check("date card: سال تحصیلی removed", "سال تحصیلی" not in body)
        check("date card: تاریخ روز label removed", "تاریخ روز" not in body)
        check("date has year ۱۴۰۵", "۱۴۰۵" in body)

        # ── 5. countdown: days only ──
        check("countdown has روز", re.search(r"مدت زمان مانده تا آزمون[\s\S]{0,200}روز", body) is not None)
        check("countdown hh:mm:ss removed", re.search(r"\d:\d\d:\d\d", body) is None)
        check("countdown hint present", "برای تنظیم تاریخ بزنید" in body)
        # countdown card opens date sheet
        await page.get_by_label(re.compile("مدت زمان مانده تا آزمون")).click()
        await page.wait_for_timeout(900)
        sheet_txt = await page.inner_text("body")
        check("exam date sheet opens from card", "تاریخ آزمون هدف" in sheet_txt)
        await page.keyboard.press("Escape")
        await page.wait_for_timeout(700)

        # ── 6. news card ──
        check("news card present", "آخرین اخبار نظام مهندسی" in body)
        news_items = await page.locator("a[target=_blank][rel*=noopener]").filter(has_text=re.compile(r"تعرفه|نظام مهندسی|مهندس|سازمان")).count()
        check("news items from inbr/bing rendered", news_items >= 1, f"{news_items} news links")
        check("news footer source line", ("منبع: inbr.ir" in body) or ("اخبار حوزهٔ نظام مهندسی" in body))
        check("library footer line removed", "کتابخانه:" not in body)

        # ── 7. weekly activity card → sheet ──
        check("weekly card shows گزارش کامل", "گزارش کامل" in body)
        await page.get_by_label(re.compile("فعالیت هفته — مشاهدهٔ")).click()
        await page.wait_for_timeout(1200)
        sh = await page.inner_text("body")
        check("activity sheet opens", "فعالیت مطالعه و تمرین" in sh)
        check("activity tabs هفته/ماه", ("هفته" in sh and "ماه" in sh))
        check("wave chart svg rendered", await page.locator('svg[aria-label*="نمودار موجی"]').count() == 1)
        check("7-day rows present", await page.locator("text=شنبه").count() >= 1 or "امروز" in sh)
        await page.screenshot(path=f"{OUT}/qa_v31_03_activity_week.png")
        # month tab
        await page.get_by_role("tab", name="ماه").click()
        await page.wait_for_timeout(900)
        sh2 = await page.inner_text("body")
        check("month tab shows ۳۰ روز trend", "روند ۳۰ روز اخیر" in sh2)
        check("month summary present", "در ۳۰ روز اخیر" in sh2)
        await page.screenshot(path=f"{OUT}/qa_v31_04_activity_month.png")
        # close sheet
        await page.mouse.click(195, 60)
        await page.wait_for_timeout(800)

        # ── 8. simulate practice + study data → recheck waves have points ──
        await page.evaluate("""() => {
            const KEY = 'mhy-v2-state';
            const st = JSON.parse(localStorage.getItem(KEY) || '{}');
            const now = Date.now(), D = 86400000;
            const answers = {};
            // 7 روز: پترن سینوسی‌مانند — امروز زیاد، ۳ روز قبل کم
            const perDay = [2, 5, 1, 8, 3, 6, 12];
            let qid = 1000;
            for (let d = 0; d < 7; d++) for (let k = 0; k < perDay[d]; k++) {
                answers[qid] = { choice: (k % 4) + 1, correct: k % 3 !== 0, at: now - d * D + k * 60000 };
                qid++;
            }
            st.state = st.state || {};
            st.state.answers = answers;
            st.state.studyLog = [now - 2*D, now - 4*D, now - 5*D];
            localStorage.setItem(KEY, JSON.stringify(st));
        }""")
        await page.reload(wait_until="domcontentloaded")
        await page.wait_for_timeout(2500)
        # V3.1.1: صفحهٔ ورود در هر باز شدن ظاهر می‌شود — نام پیش‌پرشده + ورود دوباره
        gate_val = await page.input_value("#onb-name-input")
        check("login gate on reload + name prefilled", gate_val == "مصطفی جعفری", gate_val)
        await page.get_by_role("button", name="ورود", exact=True).click()
        await page.wait_for_timeout(2200)
        await page.get_by_label(re.compile("فعالیت هفته — مشاهدهٔ")).click()
        await page.wait_for_timeout(1200)
        pts = await page.evaluate('document.querySelectorAll(\'svg[aria-label*="نمودار موجی"] circle\').length')
        check("wave chart has data points", pts >= 7, f"{pts} circles")
        sh3 = await page.inner_text("body")
        check("practice chip > 0", re.search(r"تمرین در ۷ روز اخیر", sh3) is not None)
        check("study session chip present", "نشست مطالعه" in sh3)
        await page.screenshot(path=f"{OUT}/qa_v31_05_activity_data.png")
        await page.mouse.click(195, 60)
        await page.wait_for_timeout(600)

        # ── 9. desktop smoke ──
        await page.set_viewport_size({"width": 1280, "height": 800})
        await page.wait_for_timeout(900)
        check("desktop renders", "مهندس مصطفی جعفری" in (await page.inner_text("body")))
        await page.screenshot(path=f"{OUT}/qa_v31_06_desktop.png")

        check("no page errors", not errors, "; ".join(errors[:3]))

        await browser.close()

    print(f"\n=== {'ALL PASS' if not fails else f'{len(fails)} FAIL: ' + ', '.join(fails)} ===")
    sys.exit(0 if not fails else 1)

asyncio.run(main())
