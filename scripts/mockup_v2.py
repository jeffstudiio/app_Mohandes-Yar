# -*- coding: utf-8 -*-
"""V2 pipeline — build 5 cinematic glass scenes x 2 flavors, render PNGs,
build gallery into public/design-preview/v2/, copy deliverables, make zip."""
import pathlib, shutil, subprocess, sys, zipfile, hashlib

ROOT = pathlib.Path("/home/z/my-project")
sys.path.insert(0, str(ROOT / "scripts"))
from v2_base import page, CSS
import v2_screens as S

FLAV = {"night": "f", "moon": "g"}
FLAV_NAME = {"night": "شیشهٔ نیمه‌شب", "moon": "شیشهٔ مهتابی"}
FLAV_SUB = {"night": "تیرهٔ سینمایی · زمرد نئونی", "moon": "روشنِ شیشه‌ای · مه‌آلود و لطیف"}

OUT = ROOT / "download" / "design-v2"
HTML = OUT / "html"
OUT.mkdir(parents=True, exist_ok=True)
HTML.mkdir(parents=True, exist_ok=True)
FDIR = HTML / "fonts"; FDIR.mkdir(exist_ok=True)
for f in (ROOT / "public" / "fonts").glob("Vazirmatn-*.ttf"):
    shutil.copy(f, FDIR / f.name)

# ---------------------------------------------------------------- 1) pages
written = []
for flav, cls in FLAV.items():
    for key, (title, fn) in S.SCREENS.items():
        body = fn()
        name = f"{flav}-{key}"
        (HTML / f"{name}.html").write_text(
            page(cls, f"مهندس‌یار — {FLAV_NAME[flav]} · {title}", body), encoding="utf-8")
        written.append(name)
    # combined page
    parts = ['<div class="pagehead"><div class="k">MAHANDES-YAR · GLASS 3D · 1405</div>'
             f'<h1>{FLAV_NAME[flav]} — نسل دوم رابط مهندس‌یار</h1>'
             '<p>شیشهٔ چندلایه، عمق سه‌بعدی، ورود سینماتیک، ثانیه‌شمار زنده، نمودارهای متحرک<br>'
             'و دسته‌بندی درست ۲۲ مبحث مقررات ملی — در پنج صحنه.</p><div class="divide"></div></div>']
    for key, (title, fn) in S.SCREENS.items():
        parts.append(fn())
    (HTML / f"{flav}-all.html").write_text(
        page(cls, f"مهندس‌یار — {FLAV_NAME[flav]} (کامل)", "".join(parts)), encoding="utf-8")
    written.append(f"{flav}-all")
print("HTML written:", len(written))

# ---------------------------------------------------------------- 2) render
from playwright.sync_api import sync_playwright
jobs = [(n, HTML / f"{n}.html") for n in written]
with sync_playwright() as p:
    try:
        browser = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none",
                                          "--enable-gpu-rasterization"])
    except Exception:
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
        browser = p.chromium.launch()
    pg = browser.new_page(viewport={"width": 1440, "height": 1072}, device_scale_factor=2)
    for name, path in jobs:
        pg.goto(path.as_uri())
        pg.wait_for_timeout(2700)
        pg.screenshot(path=str(OUT / f"{name}.png"), full_page=name.endswith("-all"))
        print("shot:", name)
    browser.close()

# ---------------------------------------------------------------- 3) collage
try:
    from PIL import Image, ImageDraw
    scenes = ["login", "home", "exam", "library", "stats"]
    cellw = 560
    imgs = []
    for flav in FLAV:
        for s in scenes:
            im = Image.open(OUT / f"{flav}-{s}.png")
            r = cellw / im.width
            imgs.append((f"{flav}-{s}", im.resize((cellw, int(im.height * r)), Image.LANCZOS)))
    ch = max(im.height for _, im in imgs)
    pad = 14
    W = cellw * 5 + pad * 6
    H = ch * 2 + pad * 3 + 0
    canvas = Image.new("RGB", (W, H), (10, 13, 16))
    dr = ImageDraw.Draw(canvas)
    for i, (name, im) in enumerate(imgs):
        x = W - pad - (i % 5 + 1) * cellw - (i % 5) * pad  # rtl order
        y = pad + (i // 5) * (ch + pad)
        canvas.paste(im, (x, y))
    canvas.save(OUT / "v2-overview.png")
    print("collage saved")
except Exception as e:
    print("collage skipped:", e)

# ---------------------------------------------------------------- 4) gallery
PV = ROOT / "public" / "design-preview" / "v2"
PV.mkdir(parents=True, exist_ok=True)
for f in (ROOT / "public" / "fonts").glob("Vazirmatn-*.ttf"):
    shutil.copy(f, PV / "fonts" / f.name) if (PV / "fonts").exists() else None
(PV / "fonts").mkdir(exist_ok=True)
for f in (ROOT / "public" / "fonts").glob("Vazirmatn-*.ttf"):
    shutil.copy(f, PV / "fonts" / f.name)

SC_LABEL = {"login": "ورود سینماتیک", "home": "خانهٔ سه‌بعدی", "exam": "آزمون با تایمر زنده",
            "library": "کتاب مباحث — ۶ دسته", "stats": "کارنامهٔ زنده"}
SC_ENG = {"login": "LOGIN", "home": "HOME", "exam": "EXAM", "library": "LIBRARY", "stats": "STATS"}

cards = ""
for flav in FLAV:
    items = "".join(
        f'<a class="it" href="{flav}-{k}.html"><img src="{flav}-{k}.png" loading="lazy">'
        f'<div><b>{SC_LABEL[k]}</b><span>{SC_ENG[k]}</span><em>تعاملی ↗</em></div></a>'
        for k in S.SCREENS)
    cards += f'''<section class="flav">
<header><span class="sw"></span><div><h2>{FLAV_NAME[flav]}</h2><p>{FLAV_SUB[flav]}</p></div>
<a class="all" href="{flav}-all.html">نمای کامل (۵ صحنه پشت‌سرهم) ↗</a></header>
<div class="grid">{items}</div></section>'''

GAL_CSS = CSS.replace("__FONTDIR__", "fonts")
GAL = f"""<!doctype html><html dir="rtl" lang="fa"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>مهندس‌یار — نسل دوم: شیشهٔ سه‌بعدی</title>
<style>{GAL_CSS}
.pagehead{{max-width:860px}}
.wrapx{{max-width:1240px;margin:0 auto;padding:0 34px 80px}}
.flav{{margin-top:46px}}
.flav header{{display:flex;align-items:center;gap:14px;margin-bottom:18px}}
.flav .sw{{width:46px;height:46px;border-radius:15px;background:var(--selbg);border:1px solid var(--pri);display:grid;place-items:center}}
.flav h2{{font-size:21px;font-weight:800}}
.flav p{{font-size:11.5px;color:var(--mut);margin-top:3px}}
.flav .all{{margin-right:auto;font-size:12px;font-weight:800;color:var(--pri);text-decoration:none;
 background:var(--glass);border:1px solid var(--brd);border-radius:12px;padding:11px 16px;backdrop-filter:blur(12px)}}
.grid{{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}}
.it{{text-decoration:none;color:var(--txt);border-radius:18px;overflow:hidden;position:relative;
 background:var(--glass);border:1px solid var(--brd2);transition:.25s;display:block}}
.it:hover{{transform:translateY(-6px);box-shadow:0 24px 50px rgba(0,0,0,.35);border-color:var(--pri)}}
.it img{{width:100%;display:block}}
.it div{{padding:11px 13px;display:flex;flex-direction:column;gap:2px;border-top:1px solid var(--brd2)}}
.it b{{font-size:12.5px}} .it span{{font-size:9px;color:var(--faint);letter-spacing:.2em}}
.it em{{font-style:normal;font-size:10.5px;color:var(--pri);font-weight:800;margin-top:3px}}
.old{{margin-top:40px;text-align:center;font-size:12px;color:var(--mut)}}
.old a{{color:var(--pri);font-weight:800;text-decoration:none}}
</style></head><body class="f">
<div class="glow g1"></div><div class="glow g2"></div><div class="glow g3"></div><div class="gridbg"></div>
<div class="pagehead"><div class="k">نسل دوم — ۱۴۰۵</div>
<h1>شیشهٔ سه‌بعدی، سینمایی و <em class="grad-txt">کاملاً تعاملی</em></h1>
<p>دو حالت از یک سیستم: «شیشهٔ نیمه‌شب» تیرهٔ سینمایی و «شیشهٔ مهتابی» روشن و لطیف.<br>
هر تصویر یک صحنهٔ زنده است — روی تصویرها کلیک کنید و خودتان امتحان کنید: چرخش سه‌بعدی با ماوس، تایمر ثانیه‌شمار، آکاردئون مباحث، نمودارهای متحرک.</p>
</div>
<div class="wrapx">{cards}
<div class="old">نسل اول (۵ جهت قبلی) هم سر جایش است: <a href="../index.html">مقایسهٔ ۵ جهت اول ↗</a></div>
</div>
<script>{'document.querySelectorAll(".bnav").forEach(function(){});'}</script>
</body></html>"""
(PV / "index.html").write_text(GAL, encoding="utf-8")

# copy assets for preview (png + html already relative to fonts/)
for n in written:
    shutil.copy(HTML / f"{n}.html", PV / f"{n}.html")
for flav in FLAV:
    for s in S.SCREENS:
        shutil.copy(OUT / f"{flav}-{s}.png", PV / f"{flav}-{s}.png")

# banner into v1 index
idx = ROOT / "public" / "design-preview" / "index.html"
if idx.exists():
    t = idx.read_text(encoding="utf-8")
    if "v2banner" not in t:
        banner = ('<a class="v2banner" href="v2/index.html" style="display:block;margin:0 0 26px;'
                  'padding:18px 22px;border-radius:18px;text-decoration:none;font-weight:800;font-size:14.5px;'
                  'color:#04160D;background:linear-gradient(120deg,#34D399,#2DD4BF 55%,#FBBF24);'
                  'box-shadow:0 16px 40px rgba(52,211,153,.35)">'
                  '✨ نسخهٔ جدید رسید: «شیشهٔ سه‌بعدی سینمایی» — دو حالت شب/مهتاب، تایمر زنده، دسته‌بندی ۲۲ مبحث — ببینید ↗</a>')
        t = t.replace("<body>", "<body>" + banner, 1)
        idx.write_text(t, encoding="utf-8")

# ---------------------------------------------------------------- 5) zip
zp = ROOT / "download" / "design-v2-glass.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for n in written:
        z.write(HTML / f"{n}.html", f"design-v2/html/{n}.html")
    for f in FDIR.iterdir():
        z.write(f, f"design-v2/html/fonts/{f.name}")
    for flav in FLAV:
        for s in S.SCREENS:
            z.write(OUT / f"{flav}-{s}.png", f"design-v2/{flav}-{s}.png")
print("zip:", zp.name, round(zp.stat().st_size / 1e6, 1), "MB")
print("DONE")
