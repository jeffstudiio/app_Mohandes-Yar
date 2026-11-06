# -*- coding: utf-8 -*-
"""Render design-direction mockups to PNGs + build an overview comparison sheet."""
import pathlib, shutil, subprocess, sys

ROOT = pathlib.Path("/home/z/my-project")
sys.path.insert(0, str(ROOT / "scripts"))
import mockup_lib as M

OUT = ROOT / "download" / "design-proposals"
HTML = OUT / "html"
OUT.mkdir(parents=True, exist_ok=True)
HTML.mkdir(parents=True, exist_ok=True)

# fonts
FDIR = OUT / "fonts"; FDIR.mkdir(exist_ok=True)
for f in (ROOT / "public" / "fonts").glob("Vazirmatn-*.ttf"):
    shutil.copy(f, FDIR / f.name)

# 1) write direction pages
paths = M.write_all(HTML)
print("HTML written:", [p.name for p in paths.values()])

# 2) overview page
cells = ""
names = {"a": ("شبِ کارگاه", "تیرهٔ پریمیوم · زمرد + مسی"),
         "b": ("کاغذ و مرکب", "روشنِ ادیتوریال · دفترچهٔ فنی"),
         "c": ("بلوپرینت", "سرمه‌ای مهندسی · شبکهٔ نقشه‌کشی"),
         "d": ("کارگاه صنعتی", "گرافیت + مسی · تیز و مکانیکی"),
         "e": ("مهِ سبز", "روشن و شیشه‌ای · گرادیان نرم")}
idx = 0
for dk in M.DIRS:
    idx += 1
    n, s = names[dk]
    cells += (f'<div class="cell"><img src="../dir-{dk}.png"><div class="lab">'
              f'<b>گزینهٔ {M.fa(idx)} — {n}</b><span>{s}</span></div></div>')
note = ('<div class="cell note"><b>در همهٔ گزینه‌ها ثابت است:</b>'
        '<ul><li>برند سبز «دفتر فنیِ مهندس» و فونت وزیرمتن</li>'
        '<li>ساختار فعلی صفحات و همان معماری اپ</li>'
        '<li>موبایل‌اول، لمس‌محور، آفلاین</li></ul>'
        '<span class="hint">نسخهٔ تعاملی هر گزینه در پوشهٔ html/ — در مرورگر باز کنید و کلیک کنید.</span></div>')
OVER = f"""<!doctype html><html dir="rtl" lang="fa"><head><meta charset="utf-8"><title>مقایسهٔ ۵ جهت طراحی</title>
<style>
@font-face{{font-family:'Vazirmatn';src:url('fonts/Vazirmatn-Regular.ttf');font-weight:400}}
@font-face{{font-family:'Vazirmatn';src:url('fonts/Vazirmatn-Medium.ttf');font-weight:500}}
@font-face{{font-family:'Vazirmatn';src:url('fonts/Vazirmatn-Bold.ttf');font-weight:700}}
@font-face{{font-family:'Vazirmatn';src:url('fonts/Vazirmatn-ExtraBold.ttf');font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#0C0E11;color:#E7ECEF;font-family:'Vazirmatn';padding:40px 40px 30px}}
h1{{font-size:30px;font-weight:800}} .sub{{color:#8B939E;font-size:13.5px;margin-top:8px;line-height:1.9}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:26px;margin-top:30px}}
.cell{{background:#12151A;border:1px solid #262B32;border-radius:18px;overflow:hidden}}
.cell img{{width:100%;display:block}}
.lab{{padding:13px 18px;display:flex;flex-direction:column;gap:3px;border-top:1px solid #262B32}}
.lab b{{font-size:15.5px}} .lab span{{font-size:11.5px;color:#8B939E}}
.note{{padding:22px;background:linear-gradient(140deg,#101511,#12151A);display:flex;flex-direction:column;gap:12px}}
.note b{{font-size:15.5px;color:#34D399}} .note ul{{padding-right:18px;font-size:13px;color:#A6ADB6;line-height:2.2}}
.hint{{font-size:11.5px;color:#7A828C;border:1px dashed #2A2F36;border-radius:10px;padding:10px 12px;line-height:1.9}}
</style></head><body>
<h1>۵ جهت پیشنهادی برای مهندس‌یار</h1>
<p class="sub">از بین گزینه‌ها یک جهت را انتخاب کنید تا کل اپ با همان زبان بصری بازطراحی و پیاده‌سازی شود.<br>تصویر هر گزینه بزرگ‌تر و جزئیات بیشتر در فایل جداگانهٔ همان گزینه است.</p>
<div class="grid">{cells}{note}</div>
</body></html>"""
(HTML / "00-overview.html").write_text(OVER, encoding="utf-8")

# 3) screenshot
from playwright.sync_api import sync_playwright
pages = [(f"dir-{dk}", paths[dk]) for dk in paths] + [("00-overview", HTML / "00-overview.html")]
with sync_playwright() as p:
    try:
        browser = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
    except Exception as e:
        print("chromium missing → install:", e)
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
        browser = p.chromium.launch()
    pg = browser.new_page(viewport={"width": 1560, "height": 1300}, device_scale_factor=2)
    for name, path in pages:
        pg.goto(path.as_uri())
        pg.wait_for_timeout(700)
        pg.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
        print("shot:", name)
    browser.close()
print("DONE")
