#!/usr/bin/env python3
"""Live Pages onboarding diagnosis — fast network vs throttled (weak Iran network).
Checks: bubbles appear? timing? console/page errors? network failures?"""
from playwright.sync_api import sync_playwright
import os, time

OUT = "/tmp/render"
LIVE = "https://jeffstudiio.github.io/app_Mohandes-Yar/"

def run(ctx_label, throttle=None, wait_ms=20000):
    print(f"\n===== {ctx_label} =====")
    errors, conerrs, failures = [], [], []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--force-color-profile=srgb"])
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        if throttle:
            cdp = ctx.new_cdp_session(ctx.pages[0] if ctx.pages else ctx.new_page())
            cdp.send("Network.enable")
            cdp.send("Network.emulateNetworkConditions", {
                "offline": False,
                "latency": throttle["latency"],
                "downloadThroughput": throttle["down"],
                "uploadThroughput": throttle["up"],
            })
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)[:200]))
        pg.on("console", lambda m: conerrs.append(m.text[:160]) if m.type == "error" else None)
        pg.on("requestfailed", lambda r: failures.append(f"{r.url[-60:]} :: {r.failure}"))
        t0 = time.time()
        try:
            pg.goto(LIVE, wait_until="commit", timeout=30000)
        except Exception as e:
            print("goto fail:", str(e)[:150])
        # poll for bubbles every 500ms up to wait_ms
        bubbles = []
        deadline = time.time() + wait_ms / 1000
        while time.time() < deadline:
            try:
                bubbles = pg.locator("button[aria-pressed]").all_text_contents()
            except Exception:
                bubbles = []
            if bubbles:
                break
            pg.wait_for_timeout(500)
        t1 = time.time()
        print(f"bubbles after {t1-t0:.1f}s:", bubbles[:10])
        spinner = pg.get_by_text("در حال بارگذاری رشته‌ها").count()
        print("loading-spinner visible:", bool(spinner))
        errcard = pg.get_by_text("بارگذاری فهرست رشته‌ها ناموفق بود").count()
        print("error-card visible:", bool(errcard))
        name_v = pg.locator("#onb-name-input").count()
        print("name-input:", name_v)
        if bubbles:
            try:
                pg.get_by_role("button", name=bubbles[0], exact=True).first.click(timeout=3000)
                pg.wait_for_timeout(800)
                comp = pg.locator("[data-testid="onb-comps"] button").all_text_contents()
                print("competencies after click:", comp[:8])
            except Exception as e:
                print("click fail:", str(e)[:120])
        if errors: print("PAGE-ERRORS:", errors[:4])
        if conerrs: print("CONSOLE-ERRS:", conerrs[:6])
        if failures: print("REQ-FAILURES:", failures[:8])
        pg.screenshot(path=f"{OUT}/live-{ctx_label}.png")
        ctx.close(); browser.close()
    print("shot:", f"{OUT}/live-{ctx_label}.png", os.path.getsize(f"{OUT}/live-{ctx_label}.png")//1024, "KB")

run("fast", wait_ms=15000)
run("slow3g", throttle={"latency": 800, "down": 50 * 1024, "up": 30 * 1024}, wait_ms=25000)
