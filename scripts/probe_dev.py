import asyncio, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        pg.on("console", lambda m: errs.append("console:" + m.text[:150]) if m.type == "error" else None)
        await pg.goto(BASE, wait_until="networkidle", timeout=45000)
        await pg.wait_for_timeout(2500)
        # تب آزمون‌ها
        for name in ["آزمون‌ها", "آزمون"]:
            try:
                await pg.get_by_role("button", name=name).first.click(timeout=4000)
                break
            except Exception:
                continue
        await pg.wait_for_timeout(2500)
        btns = await pg.locator("button").all_inner_texts()
        year = [t for t in btns if "۱۴۰۴" in t]
        print("year-buttons:", year[:5])
        body = (await pg.inner_text("body"))[:400]
        print("body-head:", body.replace("\n", " | ")[:300])
        print("errors:", errs[:6])
        await b.close()

asyncio.run(main())
