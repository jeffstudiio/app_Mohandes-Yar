#!/usr/bin/env python3
"""QA: onboarding renders with ZERO /data/* network requests (bundle-embedded snapshot).
Also full flow: discipline -> competencies -> submit -> dashboard (V3 checks)."""
from playwright.sync_api import sync_playwright
import subprocess, time, os, sys

OUT = "/tmp/render"
PORT = 8877
BASE = f"http://localhost:{PORT}/app_Mohandes-Yar/"

srv = subprocess.Popen(
    [sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
    cwd="/home/z/my-project/.next-static",
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
# بیلد static خروجی را از نو می‌سازد و symlink base-path را پاک می‌کند — خودترمیم
link = "/home/z/my-project/.next-static/app_Mohandes-Yar"
if not os.path.exists(link):
    os.symlink(".", link)
time.sleep(1.2)

fails = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)

def new_ctx(browser, block_data):
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    if block_data:
        ctx.route("**/data/*", lambda r: r.abort())
    return ctx

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--force-color-profile=srgb"])

        # ── Test A: /data/* fully blocked — onboarding must still work (bundle snapshot) ──
        ctx = new_ctx(browser, block_data=True)
        pg = ctx.new_page()
        aborted, errors = [], []
        pg.on("pageerror", lambda e: errors.append(str(e)[:200]))
        t0 = time.time()
        pg.goto(BASE, wait_until="domcontentloaded", timeout=20000)
        bubbles = []
        while time.time() - t0 < 10 and not bubbles:
            bubbles = pg.locator("button[aria-pressed]").all_text_contents()
            if not bubbles: pg.wait_for_timeout(250)
        dt = time.time() - t0
        check(f"A1 bubbles render with /data/* blocked ({dt:.1f}s)", len(bubbles) >= 7)
        check("A2 no page errors", not errors)
        groups = [b for b in bubbles if b in ("عمران","معماری","مکانیک","شهرسازی","نقشه\u200cبرداری","برق","ترافیک")]
        check(f"A3 all 7 discipline groups present: {groups}", len(groups) == 7)
        # click first discipline -> competencies appear
        pg.get_by_role("button", name=groups[0], exact=True).first.click(timeout=4000)
        pg.wait_for_timeout(700)
        comp = pg.locator('[data-testid="onb-comps"] button').all_text_contents()
        check(f"A4 competencies open after click: {comp[:4]}", len(comp) >= 2)
        pg.screenshot(path=f"{OUT}/qa-offline-onb.png")
        # select a comp + name + submit
        if comp:
            pg.locator('[data-testid="onb-comps"] button').first.click()
            pg.fill("#onb-name-input", "علی رضایی")
            pg.get_by_role("button", name="ورود", exact=True).click(timeout=4000)
            pg.wait_for_timeout(1500)
            dash = pg.locator("nav[aria-label='ناوبری اصلی']").count()
            check("A5 dashboard reached after submit (offline data)", dash == 1)
        ctx.close()

        # ── Test B: normal load — full flow + V3 checks ──
        ctx = new_ctx(browser, block_data=False)
        pg = ctx.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)[:200]))
        pg.goto(BASE, wait_until="domcontentloaded", timeout=20000)
        pg.wait_for_timeout(1500)
        bubbles = pg.locator("button[aria-pressed]").all_text_contents()
        check("B1 bubbles render normally", any("عمران" in b for b in bubbles))
        data_reqs = pg.evaluate("performance.getEntriesByType('resource').map(r=>r.name).filter(n=>n.includes('/data/'))")
        print("   data requests on onboarding:", [u.split('/data/')[-1] for u in data_reqs] or "NONE")
        check("B2 onboarding makes ZERO data requests (bundle)", len(data_reqs) == 0)
        # select عمران -> نظارت -> submit
        pg.get_by_role("button", name="عمران", exact=True).first.click()
        pg.wait_for_timeout(600)
        pg.locator('[data-testid="onb-comps"] button', has_text="نظارت").first.click()
        pg.fill("#onb-name-input", "مهندس تست")
        pg.get_by_role("button", name="ورود", exact=True).click(timeout=4000)
        pg.wait_for_timeout(1800)
        body = pg.locator("body").inner_text()
        check("B3 no فروشگاه on dashboard", "فروشگاه" not in body)
        check("B4 no در حال خواندن on dashboard", "در حال خواندن" not in body)
        check("B7 no برنامهٔ امروز/آماده است on dashboard", "آماده است" not in body and "برنامهٔ امروز" not in body)
        check("B8 راهنمای مسیر + به زودی present", "راهنمای مسیر" in body and "به زودی" in body)
        check("B5 V3 branding in HTML (desktop chrome)", "MHY V3" in pg.content())
        check("B6 no page errors (B)", not errors)
        pg.screenshot(path=f"{OUT}/qa-normal-dash.png")
        ctx.close()
        browser.close()
finally:
    srv.terminate()

print("\n== RESULT ==")
print("ALL PASS" if not fails else f"FAILURES: {fails}")
