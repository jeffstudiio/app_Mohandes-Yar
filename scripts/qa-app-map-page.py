# QA Task 19 — صفحه /app-map + ورودی تنظیمات
from playwright.sync_api import sync_playwright

BASE = "http://localhost:3000"
OUT = "/home/z/my-project/scripts"

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="fa-IR")
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    pg.on("console", lambda m: errors.append("console-error: " + m.text) if m.type == "error" else None)
    # dev-overlay indicator روی تب تنظیمات (گوشه چپ) پوینتر را می‌دزدد — فقط در QA
    pg.add_style_tag(content="nextjs-portal{display:none!important}")

    # 1) مسیر مستقیم /app-map
    pg.goto(f"{BASE}/app-map", wait_until="networkidle")
    pg.wait_for_timeout(700)
    pg.screenshot(path=f"{OUT}/qa-appmap-1-fit.png")

    # 2) زوم ×۲
    zin = pg.get_by_role("button", name="بزرگ‌نمایی")
    zin.click(); zin.click()
    pg.wait_for_timeout(400)
    pg.screenshot(path=f"{OUT}/qa-appmap-2-zoom.png")

    # 3) ریست + بررسی دکمه دانلود و تصویر
    pg.get_by_role("button", name="اندازهٔ متناسب").click()
    dl = pg.get_by_role("link", name="دانلود تصویر چارت")
    print("download attr:", dl.get_attribute("download"))
    print("img natural/complete:", pg.evaluate("() => { const i = document.querySelector('img'); return [i.naturalWidth, i.naturalHeight, i.complete]; }"))

    # 4) ورودی داخل اپ: ریشه → رد کردن رویبردن → تب تنظیمات → ردیف نقشه
    pg.goto(f"{BASE}/", wait_until="networkidle")
    pg.evaluate("() => document.querySelectorAll('nextjs-portal').forEach(e => e.remove())")
    pg.wait_for_timeout(900)
    if pg.get_by_text("شروع کنیم").count():
        pg.get_by_text("شروع کنیم").first.click()
        pg.wait_for_timeout(400)
    if pg.get_by_text("رد کردن").count():
        pg.get_by_text("رد کردن").first.click()
        pg.wait_for_timeout(500)
    pg.get_by_role("button", name="تنظیمات").click()
    pg.wait_for_timeout(600)
    row = pg.get_by_text("نقشهٔ بخش‌های نرم‌افزار")
    print("settings row found:", row.count() > 0)
    pg.screenshot(path=f"{OUT}/qa-appmap-3-settings.png")
    row.first.click()
    pg.wait_for_timeout(1000)
    print("url after click:", pg.url)
    pg.screenshot(path=f"{OUT}/qa-appmap-4-from-settings.png")

    print("JS errors:", errors if errors else "none")
    b.close()
print("QA DONE")
