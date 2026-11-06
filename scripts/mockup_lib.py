# -*- coding: utf-8 -*-
"""Mockup generator — 5 design directions for Mahandesyar V2.
Each direction = 1 interactive HTML page with 3 phone screens (Home / Exam / Library).
"""
import pathlib

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
def fa(n): return str(n).translate(FA)

ICONS = {
 "home": '<path d="M3.5 10.5 12 3.5l8.5 7"/><path d="M5.5 9.5V20h13V9.5"/><path d="M10 20v-5h4v5"/>',
 "book": '<path d="M4.5 5A2.5 2.5 0 0 1 7 2.5h12.5V19H7a2.5 2.5 0 0 0-2.5 2.5z"/><path d="M4.5 19A2.5 2.5 0 0 0 7 21.5h12.5"/>',
 "exam": '<rect x="5" y="4" width="14" height="17" rx="2.5"/><path d="M9 4.5V3h6v1.5"/><path d="m9 13 2 2 4.5-4.5"/>',
 "chart": '<path d="M5.5 20v-7"/><path d="M12 20V5.5"/><path d="M18.5 20v-10"/>',
 "user": '<circle cx="12" cy="8" r="3.6"/><path d="M5 20c1.4-3.4 4-5.2 7-5.2s5.6 1.8 7 5.2"/>',
 "search": '<circle cx="11" cy="11" r="6.2"/><path d="m20 20-4.4-4.4"/>',
 "clock": '<circle cx="12" cy="12" r="8.2"/><path d="M12 7.5V12l2.8 2"/>',
 "flag": '<path d="M6.5 21V4.5H17l-2.2 3.8L17 12H6.5"/>',
 "x": '<path d="m6 6 12 12M18 6 6 18"/>',
 "chl": '<path d="m14 6-6 6 6 6"/>',
 "chr": '<path d="m10 6 6 6-6 6"/>',
 "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
 "play": '<path d="M8 5.5v13l10-6.5z"/>',
 "dl": '<path d="M12 4v10"/><path d="m7.5 10.5 4.5 4 4.5-4"/><path d="M5 19.5h14"/>',
 "layers": '<path d="m12 3.5 8.5 4.7L12 12.9 3.5 8.2z"/><path d="m4.5 12.5 7.5 4.2 7.5-4.2"/><path d="m4.5 16.5 7.5 4.2 7.5-4.2"/>',
 "nut": '<path d="M12 2.8 20 7.4v9.2L12 21.2 4 16.6V7.4z"/><circle cx="12" cy="12" r="3.2"/>',
}
def I(name, cls=""):
    return (f'<svg class="ic {cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')

# ---------------------------------------------------------------- directions
DIRS = {
 "a": {
   "name": "شبِ کارگاه",
   "desc": "تیرهٔ پریمیوم با زمرد عمیق و لمسهٔ مسی؛ حس «دفتر فنی مدرن». سایهٔ نرم، شیشهٔ محدود، تایپ درشت.",
   "tags": ["تیره", "زمردی", "شیشهٔ محدود", "گرد و نرم"],
   "palette": ["#0B100E", "#121916", "#34D399", "#E8A24B"],
   "vars": "--bg:#0B100E;--surface:#121916;--surface2:#18211D;--line:rgba(255,255,255,.075);--txt:#E9F2EC;--dim:#8CA298;--pri:#34D399;--on-pri:#04160D;--acc:#E8A24B;--r-card:20px;--r-chip:999px;",
   "css": """
   .screen::before{content:'';position:absolute;inset:0;background:radial-gradient(560px 300px at 82% -70px, rgba(52,211,153,.16), transparent 62%);pointer-events:none}
   .hero{background:linear-gradient(140deg, rgba(52,211,153,.17), rgba(52,211,153,.04) 55%),var(--surface);border:1px solid rgba(52,211,153,.28)}
   .bar>i{background:linear-gradient(90deg,#10B981,#34D399)}
   .iconbtn,.opt,.chip{backdrop-filter:blur(2px)}
   .num{color:var(--pri)}
   """,
 },
 "b": {
   "name": "کاغذ و مرکب",
   "diff": None,
   "desc": "روشنِ ادیتوریال مثل یک دفترچهٔ فنی رسمی؛ کاغذ گرم، خطوط هیرلاین، مُهر زنگاری، شماره‌گذاری سند.",
   "tags": ["روشن", "کاغذی", "هیرلاین", "رسمی"],
   "palette": ["#F6F3EC", "#FFFFFF", "#1F5F3F", "#B3402A"],
   "vars": "--bg:#F6F3EC;--surface:#FFFFFF;--surface2:#FBF9F4;--line:#E5DFD0;--txt:#26221A;--dim:#847B69;--pri:#1F5F3F;--on-pri:#F6F3EC;--acc:#B3402A;--r-card:10px;--r-chip:8px;",
   "css": """
   .screen::before{content:'';position:absolute;inset:0;pointer-events:none;background:linear-gradient(rgba(38,34,26,.028) 1px, transparent 1px) 0 0/100% 26px}
   .app-head{border-bottom:1px solid var(--txt);padding-bottom:12px;margin-bottom:4px;position:relative}
   .app-head::after{content:'';position:absolute;left:0;right:0;bottom:3px;border-bottom:1px solid var(--txt)}
   .sec-t::before{content:attr(data-n);color:var(--acc);font-weight:800;margin-left:8px;font-size:12px}
   .hero{background:var(--surface2);box-shadow:0 1px 0 rgba(0,0,0,.03)}
   .hero .btn-pri{background:transparent;color:var(--pri);border:1px solid var(--pri)}
   .stamp{position:absolute;left:14px;top:14px;width:56px;height:56px;border:2px solid var(--acc);border-radius:50%;color:var(--acc);display:flex;align-items:center;justify-content:center;font-size:10.5px;font-weight:800;transform:rotate(-12deg);opacity:.85;text-align:center;line-height:1.25}
   .hero{padding-left:86px}
   .bar{background:rgba(38,34,26,.08)}
   .bar>i{background:var(--pri)}
   .t-chip{border:1px solid var(--line);color:var(--txt);background:var(--surface)}
   .bottomnav .item{border-radius:0;padding-bottom:4px}
   .bottomnav .item.on{color:var(--txt);box-shadow:inset 0 -2.5px 0 var(--txt)}
   """,
 },
 "c": {
   "name": "بلوپرینت",
   "desc": "کاغذ کپیهٔ مهندسی؛ شبکهٔ نقشه‌کشی، خطوط سایه‌دار (dashed)، زنجیره‌ای آبی و کپشن‌های لاتین فنی.",
   "tags": ["تیرهٔ سرمه‌ای", "شبکهٔ نقشه", "تیز و خطی", "فنی-مهندسی"],
   "palette": ["#0E1B2E", "#12233B", "#38BDF8", "#FBBF24"],
   "vars": "--bg:#0E1B2E;--surface:#12233B;--surface2:#16293F;--line:rgba(125,211,252,.16);--txt:#DCE9F7;--dim:#7E95B5;--pri:#38BDF8;--on-pri:#05202F;--acc:#FBBF24;--r-card:8px;--r-chip:6px;",
   "css": """
   .screen::before{content:'';position:absolute;inset:0;pointer-events:none;
     background:repeating-linear-gradient(0deg, rgba(125,211,252,.05) 0 1px, transparent 1px 26px),
                repeating-linear-gradient(90deg, rgba(125,211,252,.05) 0 1px, transparent 1px 26px)}
   .hero{position:relative;background:var(--surface2)}
   .hero::after{content:'FIG. 01 — CONTINUE';position:absolute;top:14px;left:14px;font-size:9px;letter-spacing:2px;color:var(--dim)}
   .dimline{border-top:1px dashed rgba(125,211,252,.35);position:relative;margin-top:12px}
   .dimline::before,.dimline::after{content:'';position:absolute;top:-4px;width:1px;height:9px;background:rgba(125,211,252,.5)}
   .dimline::before{right:0}.dimline::after{left:0}
   .num{color:var(--pri)}
   .cap{font-size:9px;letter-spacing:2px;color:var(--dim)}
   .bar>i{background:repeating-linear-gradient(90deg, var(--pri) 0 10px, transparent 10px 14px)}
   .q-bar>i{background:repeating-linear-gradient(90deg, var(--pri) 0 10px, transparent 10px 14px)}
   .iconbtn{border-radius:6px}
   """,
 },
 "d": {
   "name": "کارگاه صنعتی",
   "desc": "گرافیتِ صنعتی با مسیِ فلزی و نوار هشدار؛ تیز، مکانیکی، اعداد قوی — حس دستگاه اندازه‌گیری.",
   "tags": ["گرافیت", "مسی", "تیز", "اندستریال"],
   "palette": ["#16181B", "#1D2024", "#E1874B", "#F2C14E"],
   "vars": "--bg:#16181B;--surface:#1D2024;--surface2:#232629;--line:#2C3036;--txt:#E8EAED;--dim:#98A0AA;--pri:#E1874B;--on-pri:#1C1108;--acc:#F2C14E;--r-card:10px;--r-chip:8px;",
   "css": """
   .hazard{height:5px;border-radius:3px;background:repeating-linear-gradient(-45deg, var(--acc) 0 7px, rgba(0,0,0,.25) 7px 14px);opacity:.9}
   .hero{background:var(--surface2);border-left:3px solid var(--pri)}
   .bar>i{background:repeating-linear-gradient(90deg, var(--pri) 0 14px, var(--surface2) 14px 18px)}
   .t-chip{color:var(--acc);border:1px solid color-mix(in srgb, var(--acc) 40%, transparent)}
   .kpi-v{color:var(--pri)}
   .sec-t::after{content:'';flex:1;height:1px;background:var(--line)}
   .mrow{border-radius:8px}
   .iconbtn{border-radius:6px}
   """,
 },
 "e": {
   "name": "مهِ سبز",
   "desc": "روشن و سبک با گرادیان نرم و کارت‌های شیشه‌ای؛ مدرن و مصرف‌پسند، فضای زیاد، شعاع بزرگ.",
   "tags": ["روشن", "شیشه‌ای", "گرادیان نرم", "دوستانه"],
   "palette": ["#EFF8F2", "#FFFFFF", "#0E9F6E", "#14B8A6"],
   "vars": "--bg:#EFF8F2;--surface:rgba(255,255,255,.68);--surface2:rgba(255,255,255,.82);--line:rgba(255,255,255,.85);--txt:#0F2A20;--dim:#5F7A6E;--pri:#0E9F6E;--on-pri:#FFFFFF;--acc:#14B8A6;--r-card:24px;--r-chip:999px;",
   "css": """
   .screen::before{content:'';position:absolute;inset:0;pointer-events:none;background:
     radial-gradient(340px 260px at 88% -40px, rgba(16,185,129,.34), transparent 65%),
     radial-gradient(300px 240px at -30px 34%, rgba(20,184,166,.24), transparent 60%),
     radial-gradient(280px 220px at 50% 108%, rgba(251,191,36,.14), transparent 60%)}
   .card,.hero,.kpi,.mrow{backdrop-filter:blur(16px);box-shadow:0 10px 30px rgba(15,60,40,.08)}
   .hero{background:linear-gradient(135deg, rgba(255,255,255,.9), rgba(16,185,129,.14))}
   .bar>i{background:linear-gradient(90deg,#34D399,#0E9F6E)}
   .bottomnav{background:rgba(255,255,255,.72);backdrop-filter:blur(18px);border:1px solid rgba(255,255,255,.9)}
   .btn-pri{box-shadow:0 8px 20px rgba(14,159,110,.35)}
   """,
 },
}

# ---------------------------------------------------------------- shared css
BASE_CSS = r"""
*{margin:0;padding:0;box-sizing:border-box}
html,body{background:#0C0E11;color:#E7ECEF}
body{font-family:'Vazirmatn',sans-serif;-webkit-font-smoothing:antialiased}
.sheet{max-width:1560px;margin:0 auto;padding:46px 44px 26px}
.tnum{font-feature-settings:'tnum' 1;font-variant-numeric:tabular-nums}
.ic{width:20px;height:20px;display:block}

/* ---- sheet header ---- */
.sheet-head{display:flex;justify-content:space-between;align-items:flex-start;gap:36px}
.kicker{font-size:12.5px;color:#8B939E;letter-spacing:.3px;margin-bottom:10px}
.dir-name{font-size:46px;font-weight:800;line-height:1.15;letter-spacing:-.4px}
.dir-name small{font-size:17px;font-weight:600;color:#5F6771;margin-right:12px}
.dir-desc{margin-top:12px;font-size:14.5px;color:#A6ADB6;max-width:560px;line-height:1.9}
.tagrow{display:flex;gap:8px;margin-top:16px;flex-wrap:wrap}
.tag{font-size:11.5px;color:#9AA2AC;border:1px solid #2A2F36;border-radius:999px;padding:5px 12px;background:#121519}
.side{min-width:270px}
.side-t{font-size:11px;color:#5F6771;letter-spacing:2px;margin-bottom:10px}
.pal{display:flex;gap:10px}
.sw{flex:1}
.sw b{display:block;height:52px;border-radius:12px;border:1px solid #2A2F36;margin-bottom:6px}
.sw span{font-size:10px;color:#7A828C;direction:ltr;unicode-bidi:isolate;display:block;text-align:center}
.side-note{margin-top:18px;font-size:12px;color:#7A828C;line-height:1.9;border:1px dashed #2A2F36;border-radius:12px;padding:12px 14px}

/* ---- phones ---- */
.phones{display:grid;grid-template-columns:repeat(3,1fr);gap:34px;margin-top:38px;justify-items:center}
.device{display:flex;flex-direction:column;align-items:center;gap:14px}
.phone{width:378px;height:852px;border-radius:56px;padding:11px;background:#08090B;border:1px solid #262B32;box-shadow:0 34px 90px rgba(0,0,0,.6), inset 0 0 0 2px #000}
.screen{position:relative;width:100%;height:100%;border-radius:46px;overflow:hidden;background:var(--bg);color:var(--txt);display:flex;flex-direction:column}
.island{position:absolute;top:11px;left:50%;transform:translateX(-50%);width:106px;height:26px;border-radius:14px;background:#08090B;z-index:9}
.statusbar{display:flex;justify-content:space-between;align-items:center;padding:15px 26px 6px;font-size:13px;font-weight:700;color:var(--txt);position:relative;z-index:2}
.sb-ic{display:flex;gap:6px;align-items:center}
.sb-bat{width:21px;height:11px;border:1.4px solid currentColor;border-radius:3.5px;opacity:.8;position:relative}
.sb-bat::after{content:'';position:absolute;inset:1.6px;right:1.6px;width:56%;background:currentColor;border-radius:1.5px}
.sb-sig{width:17px;height:11px;opacity:.8;background:
  linear-gradient(to top,currentColor 0 0) 0 100%/3px 5px no-repeat,
  linear-gradient(to top,currentColor 0 0) 5px 100%/3px 8px no-repeat,
  linear-gradient(to top,currentColor 0 0) 10px 100%/3px 11px no-repeat}
.appbody{flex:1;padding:14px 18px 12px;display:flex;flex-direction:column;gap:13px;position:relative;z-index:1;overflow:hidden}

/* ---- app header ---- */
.app-head{display:flex;justify-content:space-between;align-items:center}
.brand{display:flex;gap:10px;align-items:center}
.logo{width:38px;height:38px;border-radius:12px;display:flex;align-items:center;justify-content:center;background:color-mix(in srgb, var(--pri) 16%, transparent);color:var(--pri);border:1px solid color-mix(in srgb, var(--pri) 35%, transparent)}
.logo .ic{width:21px;height:21px}
.b1{font-size:13.5px;font-weight:800;line-height:1.3}
.b2{font-size:10.5px;color:var(--dim)}
.avatar{width:38px;height:38px;border-radius:12px;background:color-mix(in srgb, var(--pri) 20%, transparent);color:var(--pri);border:1px solid color-mix(in srgb, var(--pri) 40%, transparent);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:14px}

/* ---- generic pieces ---- */
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-card)}
.hero{padding:16px 16px 14px;position:relative}
.hero-kicker{font-size:10.5px;color:var(--dim);display:flex;align-items:center;gap:5px;margin-bottom:8px}
.hero-title{font-size:16.5px;font-weight:800;line-height:1.5}
.hero-meta{font-size:11px;color:var(--dim);margin-top:5px}
.hero-foot{display:flex;justify-content:space-between;align-items:center;margin-top:13px}
.bar{height:7px;border-radius:99px;background:color-mix(in srgb, var(--pri) 14%, transparent);overflow:hidden;flex:1;margin-left:12px}
.bar>i{display:block;height:100%;border-radius:99px}
.btn-pri{display:flex;align-items:center;gap:7px;background:var(--pri);color:var(--on-pri);border:none;border-radius:12px;padding:9px 16px;font-family:inherit;font-size:12.5px;font-weight:800;cursor:pointer}
.btn-pri .ic{width:15px;height:15px}
.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.kpi{padding:12px 10px;text-align:center}
.kpi-v{font-size:19px;font-weight:800;line-height:1.2}
.kpi-l{font-size:9.8px;color:var(--dim);margin-top:4px}
.sec-row{display:flex;justify-content:space-between;align-items:center;margin-top:2px}
.sec-t{font-size:13.5px;font-weight:800}
.sec-row a{font-size:11px;color:var(--pri);text-decoration:none;font-weight:600}
.mrow{display:flex;align-items:center;gap:12px;padding:12px 13px}
.mchip{width:42px;height:42px;border-radius:13px;flex:none;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:14.5px;background:color-mix(in srgb, var(--pri) 13%, transparent);color:var(--pri);border:1px solid color-mix(in srgb, var(--pri) 30%, transparent)}
.mtitle{font-size:12.8px;font-weight:700;line-height:1.4}
.mmeta{font-size:10px;color:var(--dim);margin-top:3px;display:flex;align-items:center;gap:7px}
.mrow .bar{height:5px;margin-top:6px;margin-left:0}
.mdone{margin-right:auto;color:var(--pri)}
.mrow .bar{width:92%}
.qabtn{flex:1;display:flex;align-items:center;justify-content:center;gap:8px;padding:11px;border-radius:14px;border:1px solid var(--line);background:var(--surface);color:var(--txt);font-family:inherit;font-size:12px;font-weight:700;cursor:pointer}
.qabtn .ic{width:16px;height:16px;color:var(--pri)}
.exam-note{display:flex;align-items:center;justify-content:center;gap:7px;font-size:10px;color:var(--dim);opacity:.9}
.exam-note .ic{width:13px;height:13px;flex:none}

/* ---- exam ---- */
.exam-top{display:flex;align-items:center;gap:10px}
.iconbtn{width:38px;height:38px;flex:none;border-radius:12px;border:1px solid var(--line);background:var(--surface);color:var(--txt);display:flex;align-items:center;justify-content:center;cursor:pointer}
.iconbtn.flag-on{color:var(--acc);border-color:color-mix(in srgb,var(--acc) 45%, transparent)}
.t-chip{display:flex;align-items:center;gap:6px;background:color-mix(in srgb, var(--pri) 14%, transparent);color:var(--pri);border-radius:999px;padding:7px 13px;font-size:13px;font-weight:800}
.t-chip .ic{width:14px;height:14px}
.q-count{margin-right:auto;font-size:11.5px;color:var(--dim);font-weight:600}
.q-bar{height:7px;border-radius:99px;background:color-mix(in srgb, var(--pri) 13%, transparent);overflow:hidden}
.q-bar>i{display:block;height:100%;background:var(--pri);border-radius:99px}
.q-card{padding:14px 15px}
.q-meta{font-size:10px;color:var(--dim);margin-bottom:8px;display:flex;gap:8px;align-items:center}
.q-text{font-size:13.6px;font-weight:600;line-height:1.95}
.opt{display:flex;align-items:flex-start;gap:10px;padding:11.5px 13px;border:1px solid var(--line);border-radius:14px;background:var(--surface);font-size:12.2px;line-height:1.7;cursor:pointer;font-weight:500}
.opt.sel{border-color:var(--pri);background:color-mix(in srgb, var(--pri) 11%, var(--surface))}
.opt-k{width:23px;height:23px;flex:none;border-radius:8px;border:1px solid var(--line);display:flex;align-items:center;justify-content:center;font-size:10.5px;font-weight:800;color:var(--dim)}
.opt.sel .opt-k{background:var(--pri);color:var(--on-pri);border-color:var(--pri)}
.exam-actions{display:flex;gap:10px;margin-top:2px}
.btn-ghost{flex:1;display:flex;align-items:center;justify-content:center;gap:6px;background:var(--surface);border:1px solid var(--line);color:var(--txt);border-radius:13px;padding:11px;font-family:inherit;font-size:12.5px;font-weight:700;cursor:pointer}
.exam-actions .btn-pri{flex:1.4;justify-content:center;border-radius:13px}
.btn-pri.wide{width:100%;justify-content:center;padding:11px}
.qnav{display:flex;gap:6px;justify-content:center}
.qd{width:24px;height:24px;border-radius:7px;font-size:9.5px;font-weight:700;display:flex;align-items:center;justify-content:center;border:1px solid var(--line);color:var(--dim)}
.qd.done{background:color-mix(in srgb, var(--pri) 16%, transparent);color:var(--pri);border-color:transparent}
.qd.cur{border:2px solid var(--pri);color:var(--pri)}
.qd.fla{position:relative}
.qd.fla::after{content:'';position:absolute;top:-3px;left:-3px;width:7px;height:7px;border-radius:50%;background:var(--acc)}

/* ---- library ---- */
.page-t{font-size:17px;font-weight:800}
.lib-sub{font-size:10.5px;color:var(--dim);margin-top:3px}
.search{display:flex;align-items:center;gap:9px;border:1px solid var(--line);background:var(--surface);border-radius:14px;padding:11px 14px;color:var(--dim);font-size:12px}
.chips{display:flex;gap:7px;overflow:hidden}
.chip{font-size:11px;padding:7px 14px;border-radius:var(--r-chip);border:1px solid var(--line);background:var(--surface);color:var(--dim);cursor:pointer;white-space:nowrap}
.chip.on{background:var(--pri);color:var(--on-pri);border-color:var(--pri);font-weight:700}
.lcard{display:flex;gap:12px;padding:11px 12px;align-items:center}
.cover{width:52px;height:62px;border-radius:10px;flex:none;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:17px;background:color-mix(in srgb, var(--pri) 13%, transparent);color:var(--pri);border:1px solid color-mix(in srgb, var(--pri) 28%, transparent)}
.badge{font-size:8.8px;background:color-mix(in srgb, var(--acc) 16%, transparent);color:var(--acc);border:1px solid color-mix(in srgb, var(--acc) 35%, transparent);border-radius:99px;padding:2px 7px;font-weight:700}

/* ---- bottom nav ---- */
.bottomnav{display:flex;justify-content:space-around;align-items:center;padding:10px 10px 22px;border-top:1px solid var(--line);background:color-mix(in srgb, var(--surface) 78%, transparent);position:relative;z-index:2}
.nitem{display:flex;flex-direction:column;align-items:center;gap:3.5px;font-size:9.6px;color:var(--dim);border:none;background:none;font-family:inherit;cursor:pointer;padding:6px 13px;border-radius:999px}
.nitem .ic{width:20px;height:20px}
.nitem.on{color:var(--pri);font-weight:700}
.d-a .nitem.on{background:color-mix(in srgb, var(--pri) 15%, transparent)}
.d-b .nitem{border-radius:0;padding:6px 14px 4px}
.d-b .nitem.on{color:var(--txt);box-shadow:inset 0 -2.5px 0 var(--txt);font-weight:800}
.d-c .bottomnav,.d-d .bottomnav{justify-content:space-between;padding:0 6px 0}
.d-c .nitem,.d-d .nitem{flex:1;border-radius:0;padding:9px 2px 18px;position:relative;gap:4px}
.d-c .nitem.on{color:var(--pri);background:color-mix(in srgb, var(--pri) 7%, transparent)}
.d-c .nitem.on::before{content:'';position:absolute;top:0;left:0;right:0;height:2.5px;background:var(--pri)}
.d-d .nitem.on{color:var(--pri)}
.d-d .nitem.on::before{content:'';position:absolute;top:0;left:0;right:0;height:2.5px;background:var(--pri)}
.d-e .bottomnav{margin:0 14px 20px;border:1px solid rgba(255,255,255,.9);border-radius:26px;padding:9px 12px 9px;box-shadow:0 12px 30px rgba(15,60,40,.14)}
.d-e .appbody{padding-bottom:4px}
.d-e .nitem.on{background:#fff;box-shadow:0 4px 12px rgba(15,60,40,.12)}

/* ---- footer ---- */
.sheet-foot{margin-top:34px;padding-top:16px;border-top:1px solid #1E232A;display:flex;justify-content:space-between;font-size:11.5px;color:#5F6771}
"""

SHELL = """<!doctype html><html dir="rtl" lang="fa" class="d-{dk}"><head><meta charset="utf-8">
<title>مهندس‌یار — گزینهٔ {idx}: {name}</title>
<style>
@font-face{{font-family:'Vazirmatn';src:url('../fonts/Vazirmatn-Regular.ttf');font-weight:400}}
@font-face{{font-family:'Vazirmatn';src:url('../fonts/Vazirmatn-Medium.ttf');font-weight:500}}
@font-face{{font-family:'Vazirmatn';src:url('../fonts/Vazirmatn-Medium.ttf');font-weight:600}}
@font-face{{font-family:'Vazirmatn';src:url('../fonts/Vazirmatn-Bold.ttf');font-weight:700}}
@font-face{{font-family:'Vazirmatn';src:url('../fonts/Vazirmatn-ExtraBold.ttf');font-weight:800}}
{base}
:root{{{vars}}}
{dircss}
</style></head><body>
<div class="sheet">
  <header class="sheet-head">
    <div>
      <div class="kicker">مهندس‌یار · نسخهٔ ۲ — پیشنهاد جهت بصری {idx} از ۵</div>
      <h1 class="dir-name">{name}<small>گزینهٔ {fidx}</small></h1>
      <p class="dir-desc">{desc}</p>
      <div class="tagrow">{tags}</div>
    </div>
    <aside class="side">
      <div class="side-t">پالت رنگ</div>
      <div class="pal">{sw}</div>
      <div class="side-note">همهٔ گزینه‌ها با برند سبزِ «دفتر فنیِ مهندس»، فونت وزیرمتن، راست‌چین و آمادهٔ پیاده‌سازی در همان ساختار فعلی اپ هستند.</div>
    </aside>
  </header>
  <main class="phones">
    {home_dev}
    {exam_dev}
    {lib_dev}
  </main>
  <footer class="sheet-foot">
    <span>داده‌های نمایش‌داده‌شده نمونه‌اند · طراحی موبایل‌اول و لمس‌محور</span>
    <span>فایل تعاملی: این صفحه را در مرورگر باز کنید — گزینه‌ها و منوها قابل کلیک‌اند</span>
  </footer>
</div>
{js}
</body></html>"""

JS = """<script>
document.querySelectorAll('.opt').forEach(o=>o.addEventListener('click',()=>{o.parentElement.querySelectorAll('.opt').forEach(x=>x.classList.remove('sel'));o.classList.add('sel')}));
document.querySelectorAll('.bottomnav').forEach(n=>n.querySelectorAll('.nitem').forEach(it=>it.addEventListener('click',()=>{n.querySelectorAll('.nitem').forEach(x=>x.classList.remove('on'));it.classList.add('on')})));
document.querySelectorAll('.chips').forEach(c=>c.querySelectorAll('.chip').forEach(it=>it.addEventListener('click',()=>{c.querySelectorAll('.chip').forEach(x=>x.classList.remove('on'));it.classList.add('on')})));
</script>"""

# ---------------------------------------------------------------- screens
def statusbar():
    return ('<div class="island"></div><div class="statusbar"><span class="tnum">۹:۴۱</span>'
            '<div class="sb-ic"><span class="sb-sig"></span><span class="sb-bat"></span></div></div>')

def nav(active):
    items = [("home", "خانه"), ("book", "کتابخانه"), ("exam", "آزمون"), ("chart", "تحلیل")]
    h = '<nav class="bottomnav">'
    for k, lb in items:
        on = " on" if k == active else ""
        h += f'<button class="nitem{on}">{I(k)}<span>{lb}</span></button>'
    return h + "</nav>"

def device(inner, label):
    return (f'<section class="device"><div class="phone">'
            f'<div class="screen">{inner}</div></div><div class="device-label tnum" '
            f'style="color:#A8B0BA;font-size:13px;margin-top:2px">{label}</div></section>')

def screen_home2(dk):
    extra = '<div class="stamp">هفتهٔ<br>سوم</div>' if dk == "b" else ""
    sec_label = "مباحث پرتکرار آزمون"
    sec_n = ' data-n="۰۱"' if dk == "b" else ""
    hero = f"""
    <div class="hero card">{extra}
      <div class="hero-kicker">ادامهٔ مطالعه</div>
      <div class="hero-title">مبحث ششم — بارهای وارد بر ساختمان</div>
      <div class="hero-meta">فصل ۴ از ۹ · بارهای مرده و زنده · ۱۲ دقیقه باقی‌مانده</div>
      <div class="hero-foot"><div class="bar"><i style="width:46%"></i></div>
      <button class="btn-pri">ادامه{I("chl")}</button></div>
    </div>"""
    kpis = """
    <div class="kpis">
      <div class="kpi card"><div class="kpi-v tnum">۱۲۶</div><div class="kpi-l">دقیقهٔ مطالعهٔ امروز</div></div>
      <div class="kpi card"><div class="kpi-v tnum">۴</div><div class="kpi-l">آزمون این هفته</div></div>
      <div class="kpi card"><div class="kpi-v tnum">٪۷۸</div><div class="kpi-l">دقت آخرین آزمون</div></div>
    </div>"""
    def row(n, t, m, w, done=False):
        d = f'<span class="mdone">{I("check")}</span>' if done else ""
        return (f'<div class="mrow card"><div class="mchip tnum">{n}</div>'
                f'<div style="flex:1"><div class="mtitle">{t}</div><div class="mmeta">{m}</div>'
                f'<div class="bar"><i style="width:{w}%"></i></div></div>{d}</div>')
    rows = (row("۶", "مبحث ششم — بارهای وارد بر ساختمان", "۹ فصل · ۱۲۸ بند", 46)
          + row("۹", "مبحث نهم — ساختمان‌های بتن‌آرمه", "۱۲ فصل · ۲۴۰ بند", 71)
          + row("۱۰", "مبحث دهم — ساختمان‌های فولادی", "۱۱ فصل · ۱۹۶ بند", 12))
    sec = f'<div class="sec-row"><div class="sec-t"{sec_n}>{sec_label}</div><a href="#">مشاهدهٔ همه</a></div>'
    head = ('<div class="app-head"><div class="brand"><div class="logo">' + I("nut") + '</div>'
            '<div><div class="b1">دفتر فنیِ مهندس</div><div class="b2">سلام، مهندس</div></div></div>'
            '<div class="avatar">م</div></div>')
    hazard = '<div class="hazard"></div>' if dk == "d" else ""
    return (statusbar() + '<div class="appbody">' + head + hazard + hero
            + '<div style="display:flex;gap:10px"><button class="qabtn">' + I("exam") + 'آزمون سریع</button>'
            + '<button class="qabtn">' + I("search") + 'جست‌وجو در قوانین</button></div>'
            + kpis + sec + rows + "</div>" + nav("home"))

def screen_exam(dk):
    opts = [
        ("الف", "کاهش بار زنده در صورت بزرگ بودن سطح اثر، مجاز است", True),
        ("ب", "کاهش بار زنده فقط برای بامِ غیرقابل دسترسی مجاز است", False),
        ("ج", "کاهش بار زنده به جنس سازه بستگی دارد، نه سطح اثر", False),
        ("د", "در هیچ شرایطی نمی‌توان بار زندهٔ کف را کاهش داد", False),
    ]
    opts_html = ""
    for k, t, sel in opts:
        s = " sel" if sel else ""
        opts_html += f'<div class="opt{s}"><span class="opt-k">{k}</span><span>{t}</span></div>'
    qnav = '<div class="qnav">'
    states = ["done", "done", "done", "done", "done", "done", "cur fla", "", "", ""]
    for i, st in enumerate(states):
        qnav += f'<span class="qd {st} tnum">{fa(i+1)}</span>'
    qnav += "</div>"
    hazard = '<div class="hazard"></div>' if dk == "d" else ""
    return (statusbar() + '<div class="appbody">'
        + '<div class="exam-top"><button class="iconbtn">' + I("x") + '</button>'
        + '<div class="t-chip tnum">' + I("clock") + "۴۲:۱۷</div>"
        + '<button class="iconbtn flag-on">' + I("flag") + '</button>'
        + '<div class="q-count">آزمون جامع · ۴۰ سؤال</div></div>'
        + hazard
        + '<div class="q-bar"><i style="width:17.5%"></i></div>'
        + '<div class="q-card card"><div class="q-meta"><span class="cap">MBH-06 / LIVE LOADS</span><span>مبحث ششم · فصل ۴ · بار زنده</span></div>'
        + '<div class="q-text">کدام گزینه دربارهٔ کاهش بار زندهٔ کف در ساختمان‌های مسکونی، مطابق ضوابط بارگذاری صحیح است؟</div></div>'
        + f'<div style="display:flex;flex-direction:column;gap:9px">{opts_html}</div>'
        + '<div class="exam-actions"><button class="btn-ghost">' + I("chr") + 'قبلی</button>'
        + '<button class="btn-pri">بعدی' + I("chl") + '</button></div>'
        + qnav + '<div class="exam-note">' + I("flag") + 'سؤال علامت‌خورده فقط در مرور نهایی نشان داده می‌شود · پاسخ‌ها خودکار ذخیره می‌شود</div>'
        + "</div>" + nav("exam"))

def screen_library(dk):
    def lcard(n, t, m, bar_w=None, done=False, badge="", is_special=False):
        ic = I("layers") if is_special else f'<span class="tnum">{n}</span>'
        cov = f'<div class="cover">{ic}</div>'
        if is_special:
            cov = f'<div class="cover">{I("layers")}</div>'
        st = ""
        if done:
            st = f'<span class="mdone" style="margin-right:auto;color:var(--pri)">{I("check")}</span>'
        b = f'<span class="badge">{badge}</span>' if badge else ""
        bar = f'<div class="bar"><i style="width:{bar_w}%"></i></div>' if bar_w is not None else ""
        return (f'<div class="lcard card">{cov}<div style="flex:1"><div class="mtitle">{t} {b}</div>'
                f'<div class="mmeta">{m}</div>{bar}</div>{st}</div>')
    cards = (
        lcard("۶", "مبحث ششم — بارهای وارد بر ساختمان", "۹ فصل · ۱۲۸ بند · در حال مطالعه", 46)
      + lcard("۹", "مبحث نهم — ساختمان‌های بتن‌آرمه", "۱۲ فصل · ۲۴۰ بند", 100, done=True)
      + lcard("۱۰", "مبحث دهم — ساختمان‌های فولادی", "۱۱ فصل · ۱۹۶ بند · شروع نشده", None)
      + lcard("", "راهنمای محاسبات و طراحی سازه‌ای", "کتاب ویژه · ۱۲ درسنامه", None, badge="ویژه", is_special=True)
      + lcard("", "دستورالعمل طراحی و اجرای دیوارهای بنایی محوطه", "کتاب ویژه · ۸ درسنامه", None, badge="ویژه", is_special=True)
    )
    return (statusbar() + '<div class="appbody">'
        + '<div class="app-head"><div><div class="page-t">کتابخانهٔ مباحث</div>'
        + '<div class="lib-sub tnum">۲۲ مبحث نظام مهندسی · ۳ کتاب ویژه</div></div>'
        + '<button class="iconbtn">' + I("dl") + '</button></div>'
        + '<div class="search">' + I("search") + 'جست‌وجو در متن ۲۲ مبحث… (فصل، بند، جدول)</div>'
        + '<div class="chips"><button class="chip on">همه</button><button class="chip">سازه</button>'
        + '<button class="chip">معماری</button><button class="chip">تأسیسات</button><button class="chip">اجرایی</button></div>'
        + cards + "</div>" + nav("book"))

# ---------------------------------------------------------------- page
def swatches(palette):
    h = ""
    for c in palette:
        h += f'<div class="sw"><b style="background:{c}"></b><span>{c}</span></div>'
    return h

def build_page(dk):
    d = DIRS[dk]
    idx = list(DIRS).index(dk) + 1
    tags = "".join(f'<span class="tag">{t}</span>' for t in d["tags"])
    return SHELL.format(
        dk=dk, idx=fa(idx), fidx=fa(idx), name=d["name"], desc=d["desc"], tags=tags,
        base=BASE_CSS, vars=d["vars"], dircss=d["css"], sw=swatches(d["palette"]), js=JS,
        home_dev=device(screen_home2(dk), f"۱ — خانه"),
        exam_dev=device(screen_exam(dk), f"۲ — اجرای آزمون"),
        lib_dev=device(screen_library(dk), f"۳ — کتابخانهٔ مباحث"),
    )

def write_all(outdir):
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    paths = {}
    for i, dk in enumerate(DIRS, 1):
        p = out / f"dir-{dk}.html"
        p.write_text(build_page(dk), encoding="utf-8")
        paths[dk] = p
    return paths
