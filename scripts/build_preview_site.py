# -*- coding: utf-8 -*-
"""Build self-contained design-preview site into public/design-preview/
served by the running Next.js dev server."""
import pathlib, shutil, zipfile

ROOT = pathlib.Path("/home/z/my-project")
SRC = ROOT / "download" / "design-proposals"
DST = ROOT / "public" / "design-preview"

# fresh copy
if DST.exists():
    shutil.rmtree(DST)
(DST / "fonts").mkdir(parents=True)

# 1) fonts
for f in (SRC / "fonts").glob("*.ttf"):
    shutil.copy(f, DST / "fonts" / f.name)

# 2) interactive pages (rewrite font path ../fonts -> fonts)
for f in list((SRC / "html").glob("dir-?.html")) + [SRC / "html" / "glass-next.html"]:
    html = f.read_text(encoding="utf-8")
    html = html.replace("../fonts/", "fonts/")
    (DST / f.name).write_text(html, encoding="utf-8")

# 2b) PNGs + zip
for name in ["00-overview.png", "glass-next.png", "dir-a.png", "dir-b.png", "dir-c.png", "dir-d.png", "dir-e.png"]:
    shutil.copy(SRC / name, DST / name)
shutil.copy(ROOT / "download" / "design-proposals.zip", DST / "design-proposals.zip")

META = {
    "a": ("شبِ کارگاه", "تیرهٔ پریمیوم · زمرد + مسی · شیشهٔ محدود"),
    "b": ("کاغذ و مرکب", "روشنِ ادیتوریال · دفترچهٔ فنی با مُهر"),
    "c": ("بلوپرینت", "سرمه‌ای مهندسی · شبکهٔ نقشه‌کشی · خطوط dashed"),
    "d": ("کارگاه صنعتی", "گرافیت + مسی · نوار هشدار · تیز و مکانیکی"),
    "e": ("مهِ سبز", "روشن و شیشه‌ای · گرادیان نرم · کارت‌های شناور"),
}
cards = f"""
    <a class="card glow" href="glass-next.html">
      <img src="glass-next.png" alt="Glass 2.0">
      <div class="lab"><div class="row"><b>Glass 2.0 — نسل بعد (تیره + روشن) <span class="badge-n">جدید ⭐</span></b><span class="btn">نمایش تعاملی ↗</span></div><span class="sub">شیشهٔ چندلایه · ناوبری زنده · تایمر واقعی · نمودار واکنش‌گرا</span></div>
    </a>"""
for i, dk in enumerate("abcde", 1):
    n, s = META[dk]
    cards += f"""
    <a class="card" href="dir-{dk}.html">
      <img src="dir-{dk}.png" alt="{n}">
      <div class="lab"><div class="row"><b>گزینهٔ {i} — {n}</b><span class="btn">نمایش تعاملی ↗</span></div><span class="sub">{s}</span></div>
    </a>"""

index = f"""<!doctype html><html dir="rtl" lang="fa"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>مهندس‌یار — انتخاب جهت طراحی</title>
<style>
@font-face{{font-family:'Vazirmatn';src:url('fonts/Vazirmatn-Regular.ttf');font-weight:400}}
@font-face{{font-family:'Vazirmatn';src:url('fonts/Vazirmatn-Medium.ttf');font-weight:500}}
@font-face{{font-family:'Vazirmatn';src:url('fonts/Vazirmatn-Bold.ttf');font-weight:700}}
@font-face{{font-family:'Vazirmatn';src:url('fonts/Vazirmatn-ExtraBold.ttf');font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#0C0E11;color:#E7ECEF;font-family:'Vazirmatn';padding:28px 20px 40px;max-width:1100px;margin:0 auto}}
h1{{font-size:24px;font-weight:800}}
.sub{{color:#8B939E;font-size:13px;margin-top:8px;line-height:2}}
.hero{{margin-top:18px;border:1px solid #262B32;border-radius:16px;overflow:hidden}}
.hero img{{width:100%;display:block}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin-top:20px}}
.card{{background:#12151A;border:1px solid #262B32;border-radius:14px;overflow:hidden;text-decoration:none;color:inherit;transition:transform .15s,border-color .15s}}
.card:hover{{transform:translateY(-3px);border-color:#3A414B}}
.card img{{width:100%;display:block}}
.lab{{padding:12px 14px;border-top:1px solid #262B32;display:flex;flex-direction:column;gap:6px}}
.row{{display:flex;justify-content:space-between;align-items:center;gap:8px}}
.row b{{font-size:14px}} .sub{{font-size:11px;margin:0}}
.btn{{font-size:11px;color:#34D399;border:1px solid #1E3A2F;background:#0F1B15;border-radius:999px;padding:5px 10px;white-space:nowrap}}
.badge-n{{font-size:9px;color:#FBBF24;border:1px solid rgba(251,191,36,.4);background:rgba(251,191,36,.12);border-radius:99px;padding:2px 8px;margin-right:6px}}
.card.glow{{border-color:rgba(52,211,153,.45);box-shadow:0 0 30px rgba(52,211,153,.12)}}
.dl{{display:inline-flex;align-items:center;gap:8px;margin-top:22px;background:#34D399;color:#04160D;font-weight:800;font-size:13px;border-radius:12px;padding:11px 18px;text-decoration:none}}
.note{{margin-top:14px;font-size:11.5px;color:#7A828C;border:1px dashed #2A2F36;border-radius:10px;padding:10px 14px;line-height:2}}
</style></head><body>
<h1>🎨 پنج جهت پیشنهادی طراحی مهندس‌یار</h1>
<p class="sub">هر کارت را باز کنید — صفحات خانه، اجرای آزمون و کتابخانه با کلیک و لمس واقعی کار می‌کنند.<br>گزینهٔ موردعلاقه را در چت بگویید تا کل اپ با همان زبان بصری بازطراحی شود.</p>
<div class="hero"><img src="00-overview.png" alt="مقایسهٔ ۵ گزینه"></div>
<div class="grid">{cards}</div>
<a class="dl" href="design-proposals.zip" download>⬇ دانلود کامل (تصاویر + نسخه‌های تعاملی HTML)</a>
<div class="note">راهنما: در هر نسخهٔ تعاملی، منوی پایین، فیلترها و گزینه‌های آزمون قابل کلیک‌اند. در همهٔ گزینه‌ها برند سبز «دفتر فنیِ مهندس»، فونت وزیرمتن و ساختار فعلی اپ حفظ شده است.</div>
</body></html>"""
(DST / "index.html").write_text(index, encoding="utf-8")
print("site built:", DST)
