# -*- coding: utf-8 -*-
"""Screenshot the live app at localhost:3000 to see what the user sees."""
import sys
from playwright.sync_api import sync_playwright

outdir = "/tmp/render"
import pathlib
pathlib.Path(outdir).mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-color-profile=srgb"])
    # phone-ish viewport
    pg = b.new_page(viewport={"width": 430, "height": 900}, device_scale_factor=2)
    errors = []
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto("http://localhost:3000/", wait_until="networkidle", timeout=45000)
    pg.wait_for_timeout(2500)
    pg.screenshot(path=f"{outdir}/app-now.png", full_page=False)
    print("title:", pg.title())
    # check if onboarding gate
    body = pg.inner_text("body")[:400]
    print("BODY[:400]:", body.replace("\n", " | "))
    print("JS errors:", errors[:8] if errors else "none")
    b.close()
print("OK")
