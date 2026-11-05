# -*- coding: utf-8 -*-
"""QA — فلوی حساس نسخه نهایی Task 21-26: کتابخانه جدید (مبحث ۹ + کتاب تخصصی E2)،
محیط آزمون ایزوله + مرور نهایی دومرحله‌ای، تم ۳حالته، پرش ارجاع."""
import json
from playwright.sync_api import sync_playwright

BASE = "http://localhost:3000"
OUT = "/home/z/my-project/design-refs"
report = []

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="fa-IR")
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    pg.on("console", lambda m: errors.append("console-error: " + m.text) if m.type == "error" else None)
    pg.add_style_tag(content="nextjs-portal{display:none!important}")

    def onboard():
        pg.goto(BASE, wait_until="networkidle")
        pg.evaluate("() => document.querySelectorAll('nextjs-portal').forEach(e => e.remove())")
        pg.wait_for_timeout(900)
        # ۵ مرحله رویبردن — هرجا لازم است یک گزینه انتخاب می‌شود، فقط دکمه فعال کلیک می‌شود
        for _ in range(10):
            pg.evaluate("() => document.querySelectorAll('nextjs-portal').forEach(e => e.remove())")
            # اگر رشته/صلاحیتی لازم است، اولین کارت انتخابی را بزن
            cards = pg.locator("button[aria-pressed='false']:has(p)")
            step_done = False
            for label in ["ادامه", "شروع کنیم", "بعداً", "ورود به دفتر فنی", "فعال‌سازی و ورود", "ثبت"]:
                b2 = pg.get_by_role("button", name=label)
                if b2.count():
                    b2 = b2.first
                    if b2.is_enabled():
                        b2.click()
                        step_done = True
                        pg.wait_for_timeout(450)
                        break
            if not step_done:
                # هیچ دکمه فعال نبود → یک گزینه (رشته یا صلاحیت) انتخاب کن
                opt = pg.locator("button[aria-pressed='false']").first
                if opt.count():
                    opt.click()
                    pg.wait_for_timeout(350)
                    continue
                else:
                    break

    # ── 1) کتابخانه: مبحث ۹ با متن کامل جدید ──
    onboard()
    pg.locator("nav button[aria-label='مطالعه']").click()
    pg.wait_for_timeout(700)
    pg.get_by_role("button", name="مبحث ۹ — طرح و اجرای ساختمان‌های بتن آرمه").first.click()
    pg.wait_for_timeout(1400)
    body = pg.inner_text("body")
    ok9 = "فهرست کتاب" in body and "مطالعه‌شده" in body
    report.append(("reader mabhas 9 has chapters+bands", ok9))
    pg.screenshot(path=f"{OUT}/qa-final-reader-m9.png")

    # ── 2) کتاب تخصصی E2 با محتوای واقعی ──
    pg.go_back() if False else None
    pg.goto(BASE, wait_until="networkidle")
    pg.evaluate("() => document.querySelectorAll('nextjs-portal').forEach(e => e.remove())")
    pg.wait_for_timeout(700)
    pg.locator("nav button[aria-label='مطالعه']").click()
    pg.wait_for_timeout(600)
    pg.get_by_role("button", name="دستورالعمل طراحی و اجرای دیوارهای بنایی محوطه").first.click()
    pg.wait_for_timeout(1200)
    body2 = pg.inner_text("body")
    ok_e2 = "فهرست کتاب" in body2 and "بند" in body2
    report.append(("special book E2 reader with content", ok_e2))
    pg.screenshot(path=f"{OUT}/qa-final-special-book.png")

    # ── 3) محیط آزمون ایزوله + مرور نهایی + تایید دومرحله‌ای ──
    pg.locator("nav button[aria-label='آزمون']").click()
    pg.wait_for_timeout(500)
    pg.get_by_text("آزمون سریع", exact=False).first.click()
    pg.wait_for_timeout(300)
    pg.get_by_text("۱۰ سؤال", exact=False).first.click()
    pg.wait_for_timeout(1400)
    # ایزوله‌سازی: ناوبری پایین باید مخفی باشد
    nav_visible = pg.get_by_role("navigation", name="ناوبری اصلی").is_visible()
    report.append(("exam isolation: bottom nav hidden", not nav_visible))
    pg.screenshot(path=f"{OUT}/qa-final-exam-runner.png")
    # انتخاب پاسخ سؤال ۱ و ۲
    for _ in range(2):
        pg.locator("[role='group'][aria-label='گزینه‌های پاسخ'] button").first.click()
        pg.wait_for_timeout(250)
        pg.get_by_role("button", name="بعدی").click()
        pg.wait_for_timeout(300)
    # مرور نهایی
    pg.get_by_role("button", name="تحویل و مشاهده کارنامه").click()
    pg.wait_for_timeout(600)
    body3 = pg.inner_text("body")
    ok_review = "مرور نهایی آزمون" in body3 and "بی‌پاسخ" in body3
    report.append(("final review sheet with stats", ok_review))
    pg.screenshot(path=f"{OUT}/qa-final-review.png")
    # تایید دومرحله‌ای
    pg.get_by_role("button", name="ادامه و ثبت نهایی").click()
    pg.wait_for_timeout(500)
    body4 = pg.inner_text("body")
    ok_confirm = "ثبت نهایی آزمون؟" in body4
    report.append(("2-step confirm dialog", ok_confirm))
    pg.screenshot(path=f"{OUT}/qa-final-confirm.png")
    # ثبت نهایی واقعی → کارنامه با مرز قبولی ۵۰٪
    pg.get_by_role("button", name="ثبت نهایی و مشاهده کارنامه").click()
    pg.wait_for_timeout(1400)
    body5 = pg.inner_text("body")
    ok_result = "مرز قبولی" in body5 and "کارنامه آزمون" in body5
    report.append(("result with 50% pass mark", ok_result))
    pg.screenshot(path=f"{OUT}/qa-final-result.png")
    pg.get_by_role("button", name="بازگشت به آزمون‌ها").click()
    pg.wait_for_timeout(600)
    # پیش‌نویس باید پاک شده باشد (ثبت شد)
    ok_nodraft = "آزمون ناتمام شناسایی شد" not in pg.inner_text("body")
    report.append(("draft cleared after submit", ok_nodraft))

    # ── 3.5) فلوی پیش‌نویس: خروج وسط آزمون → بنر ادامه ──
    pg.get_by_text("آزمون سریع", exact=False).first.click()
    pg.wait_for_timeout(300)
    pg.get_by_text("۱۰ سؤال", exact=False).first.click()
    pg.wait_for_timeout(1300)
    pg.locator("[role='group'][aria-label='گزینه‌های پاسخ'] button").first.click()
    pg.wait_for_timeout(300)
    pg.get_by_role("button", name="خروج از آزمون").click()
    pg.wait_for_timeout(450)
    pg.get_by_role("button", name="خروج و ذخیره").click()
    pg.wait_for_timeout(700)
    ok_draft = "آزمون ناتمام شناسایی شد" in pg.inner_text("body")
    report.append(("draft resume banner after exit", ok_draft))
    pg.screenshot(path=f"{OUT}/qa-final-draft-banner.png")
    pg.get_by_role("button", name="ادامه آزمون").click()
    pg.wait_for_timeout(1300)
    ok_resumed = pg.locator("[role='group'][aria-label='گزینه‌های پاسخ']").count() > 0
    report.append(("resume reopens runner", ok_resumed))
    pg.get_by_role("button", name="خروج از آزمون").click()
    pg.wait_for_timeout(400)
    pg.get_by_role("button", name="خروج و ذخیره").click()
    pg.wait_for_timeout(700)
    pg.get_by_role("button", name="کنار گذاشتن").click()
    pg.wait_for_timeout(500)
    ok_discard = "آزمون ناتمام شناسایی شد" not in pg.inner_text("body")
    report.append(("discard clears draft banner", ok_discard))

    # ── 4) تنظیمات: تم ۳حالته ──
    pg.locator("nav button[aria-label='تنظیمات']").click()
    pg.wait_for_timeout(500)
    body6 = pg.inner_text("body")
    ok_theme = "حالت نمایش" in body6 and "سیستم" in body6 and "نسخه برنامه" in body6
    report.append(("3-state theme segment + version row", ok_theme))
    pg.screenshot(path=f"{OUT}/qa-final-settings.png")

    print("\n=== QA REPORT ===")
    for name, ok in report:
        print(("✅" if ok else "❌"), name)
    print("JS errors:", len(errors))
    for e in errors[:6]:
        print("  ", e[:160])
