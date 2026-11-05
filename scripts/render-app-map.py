import asyncio
import os
from playwright.async_api import async_playwright

HTML = "/home/z/my-project/scripts/app-map-chart.html"
PNG = "/home/z/my-project/download/نقشه-بخش‌های-مهندسیار-V2.png"


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1900, "height": 1400}, device_scale_factor=2)
        page.on("console", lambda m: print("[console]", m.text))
        await page.goto(f"file://{HTML}", wait_until="networkidle")
        await page.wait_for_timeout(600)

        el = page.locator("#mindmap")
        bbox = await el.bounding_box()
        expand_w = max(1900, int(bbox["width"] + 100))
        expand_h = int(bbox["height"] + 100)
        await page.set_viewport_size({"width": expand_w, "height": expand_h})
        await page.wait_for_timeout(200)

        await page.evaluate('if(typeof drawAllLines==="function") drawAllLines()')
        await page.wait_for_timeout(200)

        # trim to content (include header + queue band, not just tree nodes)
        trim = await page.evaluate(
            """() => {
            const map = document.getElementById('mindmap');
            const nodes = map.querySelectorAll('.root-node,.branch-node,.leaf,.map-title,.q-card,.map-foot,.legend');
            const mapRect = map.getBoundingClientRect();
            let maxR = 0, maxB = 0;
            nodes.forEach(n => {
                const r = n.getBoundingClientRect();
                maxR = Math.max(maxR, r.right - mapRect.left);
                maxB = Math.max(maxB, r.bottom - mapRect.top);
            });
            return { contentW: Math.ceil(maxR) + 70, contentH: Math.ceil(maxB) + 50 };
        }"""
        )
        await page.set_viewport_size({"width": trim["contentW"], "height": trim["contentH"]})
        await page.wait_for_timeout(200)
        await page.evaluate('if(typeof drawAllLines==="function") drawAllLines()')
        await page.wait_for_timeout(250)

        await el.screenshot(path=PNG)
        await browser.close()

    size = os.path.getsize(PNG) / 1024
    print(f"OK {PNG} ({size:.0f} KB)")


asyncio.run(main())
