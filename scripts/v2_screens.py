# -*- coding: utf-8 -*-
"""V2 screens — 5 cinematic scenes: login / home / exam / library / stats."""
import math
from v2_base import (fa, I, logo_svg, ring, donut_svg, spark, phone, statusbar,
                     bnav, apphead, scene, note3d)

# =================================================================== 1 LOGIN
def sc_login():
    inner = f'''
<div class="scr login">
 <div class="l-orb"></div>
 <div class="l-orbits"><i></i><i></i></div>
 <div class="l-top">
  <div class="lgwrap">{logo_svg(52, "lgA")}</div>
  <h1 class="grad-txt">دفتر فنیِ مهندس</h1>
  <p>همراهِ هوشمند شما در مسیر نظام مهندسی<br>مقررات ملی · آزمون‌های زمان‌دار · کارنامهٔ زنده</p>
 </div>
 <div class="l-card gcard">
  <label>{I("phone")} شمارهٔ موبایل عضویت نظام مهندسی</label>
  <div class="field tnum"><span class="typed" data-type="۰۹۱۲ ۳۴۵ ۶۷۸۹"></span><span class="caret"></span></div>
  <button class="btn btn-pri">ورود به دفتر فنی {I("arrowl")}</button>
  <div class="l-alt">کد تأیید پیامکی می‌آید — بدون رمز عبور</div>
 </div>
 <div class="l-feat">
  <div class="chip">{I("book")} ۲۲ مبحث</div>
  <div class="chip">{I("clock")} آزمون زمان‌دار</div>
  <div class="chip">{I("chart")} کارنامهٔ زنده</div>
  <div class="chip">{I("bolt")} آفلاین</div>
 </div>
 <div class="l-foot">سازگار با ویرایش ۱۴۰۵ آیین‌نامهٔ آزمون صلاحیت حرفه‌ای</div>
</div>'''
    chips = (
        '<div class="fchip c1" data-para="26"><div class="bignum tnum">۲۲</div>'
        '<div><b>مبحث مقررات ملی</b><span>سازه · تأسیسات · ایمنی</span></div></div>'
        '<div class="fchip c2" data-para="18">' + I("target") +
        '<div><b>آمادگی شما</b><span class="tnum">۷۴٪ — رو به صعود</span></div></div>'
        '<div class="fchip c3" data-para="30">' + I("flame") +
        '<div><b>۱۲ روز پیوسته</b><span>رشتهٔ مطالعه گرم است</span></div></div>'
    )
    sc = (f'<div class="halo" data-para="10"></div><div class="oring" data-para="16"><i></i></div>'
          f'{phone(inner, ry=-9)}{chips}')
    return scene(1, "ورود سینماتیک", "CINEMATIC · LOGIN",
                 sc, hint="ماوس را روی گوشی بچرخانید — کاملاً سه‌بعدی است")

# =================================================================== 2 HOME
def sc_home():
    rows = (
        '<div class="mrow gcard"><div class="mc">م۲</div><div class="mx"><b>نظامات فنی و اجرایی</b>'
        '<div class="bar"><i style="--w:74"></i></div></div><span class="mm tnum">۷۴٪</span></div>'
        '<div class="mrow gcard"><div class="mc">م۶</div><div class="mx"><b>بارها و تنش‌ها</b>'
        '<div class="bar"><i style="--w:52"></i></div></div><span class="mm tnum">۵۲٪</span></div>'
    )
    inner = f'''
<div class="scr">
 {statusbar()}
 <div class="body">
  {apphead("مهندس‌یار", "دفتر فنیِ شما · آبان ۱۴۰۵")}
  <div class="hero gcard">
   <div class="hx">
    <div class="k">{I("play")} ادامهٔ مطالعه</div>
    <h3>مبحث ۹ — ساختمان‌های بتن‌آرمه</h3>
    <p>فصل ۳: جزئیات آرمه‌بندی تیر و ستون</p>
    <div class="bar"><i style="--w:68"></i></div>
    <div class="bmeta"><span class="tnum">۶۸٪ فصل</span><span class="tnum">۴۵ دقیقه مانده</span></div>
    <button class="btn btn-pri">ادامه بده {I("arrowl")}</button>
   </div>
   {ring(68, label=True, sub="فصل جاری", sz=104)}
  </div>
  <div class="qa">
   <div class="q hot">{I("bolt")}<span>آزمون سریع</span></div>
   <div class="q">{I("search")}<span>جست‌وجو در قوانین</span></div>
   <div class="q">{I("book")}<span>کتاب مباحث</span></div>
  </div>
  <div class="kpis">
   <div class="kpi gcard"><div class="kt">{I("target")} دقت پاسخ</div>
    <b class="tnum" data-count="82" data-suffix="٪">۰٪</b>{spark([30,42,38,55,60,58,74,82])}</div>
   <div class="kpi gcard"><div class="kt">{I("flame")} رشتهٔ مطالعه</div>
    <b class="tnum" data-count="12" data-suffix=" روز">۰</b>{spark([20,35,30,45,52,58,66,72])}</div>
   <div class="kpi gcard"><div class="kt">{I("exam")} آزمون‌ها</div>
    <b class="tnum" data-count="28" data-suffix="">۰</b>{spark([8,12,10,16,18,17,24,28])}</div>
  </div>
  <div class="streak gcard">
   {I("flame")}
   <div class="sx"><b>برنامهٔ امروز آماده است</b><span class="tnum">۳ کار باقی‌مانده · حدود ۲۰ دقیقه</span></div>
   <span class="pill">شروع کن</span>
  </div>
  <div class="sect"><b>در حال خواندن</b><span>همه ←</span></div>
  {rows}
 </div>
 {bnav("home")}
</div>'''
    sc = phone(inner, ry=-7) + note3d("spark", "کارت‌های سه‌بعدی", "ماوس را روی کارت‌ها بچرخانید — لایه‌ها با عمق حرکت می‌کنند.", "r1")
    return scene(2, "خانه — زنده و سه‌بعدی", "LIVE · 3D · GLASS",
                 sc, hint="اعداد واقعاً شمرده می‌شوند · حلقه‌ها انیمیشن دارند")

# =================================================================== 3 EXAM
def sc_exam():
    opts = [
        ("الف", "۱٫۲", False),
        ("ب", "۱٫۴", True),
        ("ج", "۱٫۶", False),
        ("د", "۲٫۰", False),
    ]
    opt_html = "".join(
        f'<div class="opt{" sel" if s else ""}"><span class="l">{a}</span><span>{t}</span>'
        + (I("check", "ok") if s else "") + "</div>" for a, t, s in opts)
    dots = "".join(
        f'<span class="qd tnum {"done" if i<7 else "fla" if i==7 else "cur" if i==8 else ""}">{fa(i+1)}</span>'
        for i in range(10))
    inner = f'''
<div class="scr">
 {statusbar()}
 <div class="body">
  <div class="ex-head">
   <div class="iconbtn">{I("x")}</div>
   <div class="tt"><b>آزمون صلاحیت حرفه‌ای</b><span>ترکیب بارها — مبحث ۶</span></div>
   <div class="iconbtn flagbtn flaged">{I("flag")}</div>
  </div>
  <div class="timerbox gcard live">
   <div class="tg"><span>زمان باقی‌مانده — شمارش زنده</span>
    <b class="tnum" data-timer="2537" data-dir="down">۴۲:۱۷</b>
    <i>هر ثانیه واقعاً کم می‌شود</i></div>
   {ring(28, label=True, sub="از وقت کل", sz=76, count=False)}
  </div>
  <div class="ex-prog"><span class="tnum">پرسش ۱۷ از ۱۰۰</span><div class="bar"><i style="--w:17"></i></div></div>
  <div class="qcard gcard">
   <div class="qmeta"><span class="chip tnum">پرسش ۱۷</span><span class="chip">چهارگزینه‌ای</span><span class="chip">مبحث ۶</span></div>
   <p>در ترکیب بارهای اصلی برای طراحی سازه‌های بتن‌آرمه، ضریب بارگذاری مربوط به بار مرده (D) کدام است؟</p>
   <div class="opts">{opt_html}</div>
  </div>
  <div class="ex-actions">
   <button class="btn ghost" style="flex:.8">{I("chr")} قبلی</button>
   <button class="btn btn-pri" style="flex:1.4">بعدی {I("chl")}</button>
   <div class="iconbtn" style="height:46px;width:46px">{I("layers")}</div>
  </div>
  <div class="qdots">{dots}</div>
  <div class="ex-note">نشان‌گذاری با پرچم · پاسخ تشریحی بعد از اتمام آزمون · بدون اینترنت هم کار می‌کند</div>
 </div>
 {bnav("exam")}
</div>'''
    sc = phone(inner, ry=-7) + note3d("clock", "ثانیه‌شمار واقعی", "تایمر همین حالا زنده است — در نسخهٔ تعاملی منتظر بمانید و ببینید.", "r1")
    return scene(3, "آزمون — تایمر زنده", "LIVE TIMER · TOUCH",
                 sc, hint="گزینه‌ها را لمس کنید — انتخاب با موج سبز جابه‌جا می‌شود")

# =================================================================== 4 LIBRARY
GRPS = [
    ("layers", "سازه و پی", "۵ مبحث · قلب آزمون عمران", 68, True,
     [("۶", "بارها و تنش‌ها", 52, True), ("۷", "پی و فونداسیون", 61, False),
      ("۸", "مصالح بنی", 38, False), ("۹", "بتن‌آرمه", 81, True), ("۱۰", "فولاد", 44, False)]),
    ("grid", "عمومی و نظامات", "۴ مبحث · مباحث پایه", 57, False,
     [("۱", "اصول و مقررات عمومی", 66, False), ("۲", "نظامات فنی و اجرایی", 74, True),
      ("۴", "الزامات عمومی ساختمان", 48, False), ("۵", "مصالح و محصولات", 39, False)]),
    ("shield", "ایمنی و حفاظت", "۳ مبحث · حریق و پدافند", 41, False,
     [("۳", "حفاظت در برابر حریق", 52, False), ("۲۱", "پدافند غیرعامل", 28, False),
      ("۲۲", "مراقبت و نگهداری", 41, False)]),
    ("bolt", "برق و بالابر", "۳ مبحث · تأسیسات برقی", 30, False,
     [("۱۱", "تأسیسات برقی", 36, False), ("۱۵", "آسانسور و پلهٔ برقی", 22, False),
      ("۱۶", "برق اضطراری", 31, False)]),
    ("drop", "تأسیسات و آب", "۵ مبحث · مکانیک و بهداشت", 24, False,
     [("۱۲", "تأسیسات مکانیکی", 31, False), ("۱۳", "گاز طبیعی و LPG", 18, False),
      ("۱۴", "تأسیسات بهداشتی", 29, False), ("۱۷", "لوله‌کشی گاز", 15, False),
      ("۱۹", "صرفه‌جویی در آب", 26, False)]),
    ("gauge", "انرژی و علائم", "۲ مبحث · بهره‌وری", 18, False,
     [("۱۸", "بهره‌وری انرژی", 24, False), ("۲۰", "علائم و تابلوها", 12, False)]),
]

def sc_library():
    g_html = ""
    for ico, name, sub, prog, pre, pills in GRPS:
        pl = ""
        for num, title, p, done in pills:
            doneic = I("check", ) .replace('class="ic "', 'class="ic "') if False else ""
            doneic = '<b class="done-ic">' + I("check") + "</b>" if done else ""
            pl += (f'<div class="mpill"><div class="mt"><i>م{num}</i><span style="flex:1">{title}</span>{doneic}</div>'
                   f'<div class="bar"><i style="--w:{p}"></i></div><span class="tnum">{fa(p)}٪</span></div>')
        g_html += f'''<div class="grp gcard{" pre" if pre else ""}">
<div class="grp-h"><div class="gc">{I(ico)}</div>
<div class="gx"><b>{name}</b><span>{sub}</span></div>{ring(prog, sub="", sz=34, count=False)}
{I("chl", "chev")}</div>
<div class="grp-b"><div class="in">{pl}</div></div></div>'''
    inner = f'''
<div class="scr">
 {statusbar()}
 <div class="body">
  {apphead("کتاب مباحث", "مقررات ملی ساختمان — ۲۲ مبحث")}
  <div class="search">{I("search")}<span>جست‌وجو در ۲۲ مبحث و کلیهٔ فصل‌ها…</span></div>
  <div class="lstrip gcard">
   <div class="lx"><b>مسیر شما در کتاب مباحث</b><div class="bar"><i style="--w:64"></i></div></div>
   <span class="pill tnum">۱۴ از ۲۲</span>
  </div>
  {g_html}
 </div>
 {bnav("library")}
</div>'''
    sc = phone(inner, ry=-7) + note3d("grid", "دسته‌بندی حرفه‌ای", "۲۲ مبحث در ۶ دستهٔ استاندارد — هر دسته باز و بسته می‌شود.", "r1")
    return scene(4, "کتاب مباحث — دسته‌بندی درست", "22 MABHAS · 6 GROUPS",
                 sc, hint="روی دسته‌ها بزنید تا باز شوند — نوارها درصد واقعی شما")

# =================================================================== 5 STATS
def sc_stats():
    segs = [("#34D399", 32), ("#2DD4BF", 18), ("#FBBF24", 14), ("#FB7185", 10)]
    leg = [("سازه و پی", "#34D399", "۳۲٪"), ("عمومی و نظامات", "#2DD4BF", "۱۸٪"),
           ("تأسیسات", "#FBBF24", "۱۴٪"), ("ایمنی", "#FB7185", "۱۰٪")]
    leg_html = "".join(f'<div class="li"><i style="background:{c}"></i>{n}<b class="tnum">{v}</b></div>'
                       for n, c, v in leg)
    center = ('<b class="tnum" data-count="74" data-suffix="٪">۰٪</b><span>آمادگی آزمون</span>')
    days = [("ش", 25), ("ی", 42), ("د", 18), ("س", 52), ("چ", 35), ("پ", 9), ("ج", 64)]
    mx = max(v for _, v in days)
    bars = "".join(
        f'<div class="c{" today" if d == "ج" else ""}"><i style="height:{v/mx*100:.0f}%;animation-delay:{.3+i*.08:.2f}s"></i>'
        f'<em class="tnum">{d}</em></div>' for i, (d, v) in enumerate(days))
    heat_vals = [2,3,4,1,0,2,3,4,4,2,1,3,4,2,0,1,2,4,3,3,2,4,3,2,4,4,3,4]
    heat = "".join(f'<i style="--v:{v};animation-delay:{i*22}ms"></i>' for i, v in enumerate(heat_vals))

    # radar — 6 axes
    axes = ["قوانین", "محاسبات", "اجرا", "تأسیسات", "حریق", "نظامات"]
    vals = [.82, .64, .74, .5, .6, .7]
    cx = cy = 70.0
    R = 48.0
    def pt(i, r):
        ang = math.radians(-90 + i * 60)
        return (cx + r * math.cos(ang), cy + r * math.sin(ang))
    grid = ""
    for frac in (1.0, .66, .33):
        pp = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R*frac) for i in range(6)))
        grid += f'<polygon class="rg" points="{pp}"/>'
    axl = "".join(f'<line class="ax" x1="{cx}" y1="{cy}" x2="{pt(i,R)[0]:.1f}" y2="{pt(i,R)[1]:.1f}"/>' for i in range(6))
    vp = " ".join(f"{pt(i, R*v)[0]:.1f},{pt(i, R*v)[1]:.1f}" for i, v in enumerate(vals))
    labels = ""
    for i, a in enumerate(axes):
        x, y = pt(i, R + 15)
        anchor = "middle"
        if x > cx + 14: anchor = "start"
        elif x < cx - 14: anchor = "end"
        labels += f'<text x="{x:.1f}" y="{y+2.5:.1f}" text-anchor="{anchor}">{a}</text>'
    radar = (f'<svg class="radar" viewBox="0 0 140 140">{grid}{axl}'
             f'<polygon class="rv" points="{vp}"/>{labels}</svg>')
    rl2 = "".join(f'<div class="ri"><i></i>{a}<b class="tnum">{fa(int(v*100))}٪</b></div>'
                  for a, v in zip(axes, vals))

    inner = f'''
<div class="scr">
 {statusbar()}
 <div class="body">
  {apphead("کارنامهٔ زنده", "پیشرفت شما — لحظه‌به‌لحظه")}
  <div class="ready gcard">
   {donut_svg(segs, center, 136)}
   <div class="rx"><h4>ترکیب آمادگی</h4><div class="leg">{leg_html}</div></div>
  </div>
  <div class="stat-card gcard">
   <div class="sh"><b>مطالعهٔ این هفته</b><span class="tnum">۴ ساعت و ۵ دقیقه</span></div>
   <div class="wk">{bars}</div>
   <div class="heat" style="margin-top:12px">{heat}</div>
   <div style="font-size:9.6px;color:var(--faint);margin-top:9px">۲۸ روز گذشته — هر خانه یک روز مطالعه</div>
  </div>
  <div class="stat-card gcard radarbox">
   {radar}
   <div class="rl2"><b style="font-size:12.8px">تسلط بر حوزه‌ها</b>{rl2}</div>
  </div> </div>
 {bnav("stats")}
</div>'''
    sc = phone(inner, ry=-7) + note3d("chart", "نمودارهای زنده", "دوناتِ آمادگی، میله‌های هفته، رادار تسلط و نقشهٔ حرارتی — همه با انیمیشن.", "r1")
    return scene(5, "کارنامه — نمودارهای خاص", "LIVE CHARTS · RADAR · HEAT",
                 sc, hint="نمودارها با ورود صفحه انیمیت می‌شوند")

# =================================================================== build
SCREENS = {
    "login": ("ورود سینماتیک", sc_login),
    "home": ("خانه", sc_home),
    "exam": ("آزمون زنده", sc_exam),
    "library": ("کتاب مباحث", sc_library),
    "stats": ("کارنامه", sc_stats),
}
