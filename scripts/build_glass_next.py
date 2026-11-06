# -*- coding: utf-8 -*-
"""Glass 2.0 — next-generation interactive mockup (dual live phones + component kit).
Writes self-contained HTML into download/design-proposals/html/ and screenshots it."""
import pathlib, subprocess, sys

OUT_HTML = pathlib.Path("/home/z/my-project/download/design-proposals/html/glass-next.html")
OUT_PNG = pathlib.Path("/home/z/my-project/download/design-proposals/glass-next.png")

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

IC = {
 "home": '<path d="M3.5 10.5 12 3.5l8.5 7"/><path d="M5.5 9.5V20h13V9.5"/><path d="M10 20v-5h4v5"/>',
 "book": '<path d="M4.5 5A2.5 2.5 0 0 1 7 2.5h12.5V19H7a2.5 2.5 0 0 0-2.5 2.5z"/><path d="M4.5 19A2.5 2.5 0 0 0 7 21.5h12.5"/>',
 "exam": '<rect x="5" y="4" width="14" height="17" rx="2.5"/><path d="M9 4.5V3h6v1.5"/><path d="m9 13 2 2 4.5-4.5"/>',
 "chart": '<path d="M5.5 20v-7"/><path d="M12 20V5.5"/><path d="M18.5 20v-10"/>',
 "search": '<circle cx="11" cy="11" r="6.2"/><path d="m20 20-4.4-4.4"/>',
 "clock": '<circle cx="12" cy="12" r="8.2"/><path d="M12 7.5V12l2.8 2"/>',
 "flag": '<path d="M6.5 21V4.5H17l-2.2 3.8L17 12H6.5"/>',
 "x": '<path d="m6 6 12 12M18 6 6 18"/>',
 "chl": '<path d="m14 6-6 6 6 6"/>',
 "chr": '<path d="m10 6 6 6-6 6"/>',
 "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
 "play": '<path d="M8 5.5v13l10-6.5z"/>',
 "nut": '<path d="M12 2.8 20 7.4v9.2L12 21.2 4 16.6V7.4z"/><circle cx="12" cy="12" r="3.2"/>',
 "layers": '<path d="m12 3.5 8.5 4.7L12 12.9 3.5 8.2z"/><path d="m4.5 12.5 7.5 4.2 7.5-4.2"/><path d="m4.5 16.5 7.5 4.2 7.5-4.2"/>',
 "zap": '<path d="M13 2.5 4.5 13.5H11l-1 8 8.5-11H12z"/>',
}
def ic(n, w=18):
    return (f'<svg class="ic" style="width:{w}px;height:{w}px" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{IC[n]}</svg>')

CSS = r"""
*{margin:0;padding:0;box-sizing:border-box}
html,body{background:#0A0D0F}
body{font-family:'Vazirmatn',sans-serif;color:#E7ECEF;-webkit-font-smoothing:antialiased;padding:40px 36px 34px}
.tnum{font-feature-settings:'tnum' 1;font-variant-numeric:tabular-nums}
.wrap{max-width:1180px;margin:0 auto}

/* ---------- header ---------- */
.kicker{font-size:12px;color:#6E7883;letter-spacing:.4px;margin-bottom:10px}
h1{font-size:38px;font-weight:800;letter-spacing:-.3px}
h1 em{font-style:normal;background:linear-gradient(90deg,#34D399,#2DD4BF 60%,#E8A24B);-webkit-background-clip:text;background-clip:text;color:transparent}
.lede{margin-top:10px;color:#9AA4AE;font-size:14px;line-height:2;max-width:640px}
.feat{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}
.feat span{font-size:11.5px;color:#A9F0D3;border:1px solid rgba(52,211,153,.3);background:rgba(52,211,153,.08);border-radius:999px;padding:6px 13px}

/* ---------- phone ---------- */
.duo{display:flex;gap:44px;justify-content:center;margin-top:34px;flex-wrap:wrap}
.phone{position:relative;width:382px;height:864px;border-radius:58px;padding:11px;background:#08090B;border:1px solid #262B32;box-shadow:0 40px 110px rgba(0,0,0,.65),inset 0 0 0 2px #000;overflow:hidden}
.screen{position:relative;width:100%;height:100%;border-radius:48px;overflow:hidden;display:flex;flex-direction:column;background:var(--bg);color:var(--txt)}
.orbs i{position:absolute;border-radius:50%;filter:blur(64px);pointer-events:none;animation:float 11s ease-in-out infinite alternate}
.orbs .o1{width:230px;height:230px;top:-60px;right:-40px;background:var(--orb1)}
.orbs .o2{width:190px;height:190px;bottom:120px;left:-70px;background:var(--orb2);animation-delay:-4s}
.orbs .o3{width:150px;height:150px;top:38%;right:-60px;background:var(--orb3);animation-delay:-7s}
@keyframes float{from{transform:translateY(0) scale(1)}to{transform:translateY(26px) scale(1.08)}}
.island{position:absolute;top:11px;left:50%;transform:translateX(-50%);width:108px;height:27px;border-radius:15px;background:#08090B;z-index:9}
.statusbar{display:flex;justify-content:space-between;align-items:center;padding:15px 26px 5px;font-size:13px;font-weight:700;color:var(--txt);z-index:2}
.sb-bat{width:21px;height:11px;border:1.4px solid currentColor;border-radius:3.5px;opacity:.8;position:relative}
.sb-bat::after{content:'';position:absolute;inset:1.6px;right:1.6px;width:56%;background:currentColor;border-radius:1.5px}
.sb-sig{width:17px;height:11px;opacity:.8;background:linear-gradient(to top,currentColor 0 0) 0 100%/3px 5px no-repeat,linear-gradient(to top,currentColor 0 0) 5px 100%/3px 8px no-repeat,linear-gradient(to top,currentColor 0 0) 10px 100%/3px 11px no-repeat}

/* glass primitives */
.gcard{position:relative;border-radius:var(--rc);background:var(--glass);backdrop-filter:blur(22px) saturate(1.6);-webkit-backdrop-filter:blur(22px) saturate(1.6);border:1px solid var(--gl);box-shadow:var(--gsh),inset 0 1px 0 var(--spec)}
.gline::before{content:'';position:absolute;inset:0;border-radius:inherit;padding:1px;background:linear-gradient(135deg,var(--spec) 0%,rgba(255,255,255,.02) 38%,var(--edge) 100%);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;pointer-events:none}
.ic{display:block}

/* views */
.views{position:relative;flex:1;z-index:1}
.view{position:absolute;inset:0;padding:12px 18px 10px;display:flex;flex-direction:column;gap:12px;opacity:0;transform:translateX(-22px) scale(.985);pointer-events:none;transition:opacity .34s ease,transform .38s cubic-bezier(.22,1,.36,1)}
.view.on{opacity:1;transform:none;pointer-events:auto}

/* app head */
.app-head{display:flex;justify-content:space-between;align-items:center}
.brand{display:flex;gap:10px;align-items:center}
.logo{width:40px;height:40px;border-radius:14px;display:flex;align-items:center;justify-content:center;color:var(--pri);background:var(--tint);border:1px solid var(--gl)}
.avatar{width:40px;height:40px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:14px;color:var(--pri);background:var(--tint);border:1px solid var(--gl)}
.b1{font-size:14px;font-weight:800}
.b2{font-size:10.5px;color:var(--dim)}

/* home */
.hero{padding:16px}
.kick{font-size:10.5px;color:var(--dim);display:flex;gap:6px;align-items:center;margin-bottom:8px}
.htitle{font-size:16.5px;font-weight:800;line-height:1.5}
.hmeta{font-size:11px;color:var(--dim);margin-top:5px}
.hfoot{display:flex;align-items:center;gap:12px;margin-top:14px}
.bar{flex:1;height:8px;border-radius:99px;background:var(--tint);overflow:hidden}
.bar>i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--pri),var(--pri2));box-shadow:0 0 12px var(--glow)}
.btn{display:inline-flex;align-items:center;gap:7px;border:none;cursor:pointer;font-family:inherit;font-size:12.5px;font-weight:800;border-radius:13px;padding:10px 16px;background:linear-gradient(135deg,var(--pri),var(--pri2));color:var(--on);box-shadow:0 8px 22px var(--glow);transition:transform .16s cubic-bezier(.34,1.56,.64,1),box-shadow .2s}
.btn:active{transform:scale(.94)}
.btn.ghost{background:var(--glass);color:var(--txt);border:1px solid var(--gl);box-shadow:none;backdrop-filter:blur(14px)}
.qa{display:flex;gap:10px}
.qa .btn{flex:1;justify-content:center}
.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.kpi{padding:12px 8px;text-align:center}
.kv{font-size:19px;font-weight:800;background:linear-gradient(180deg,var(--txt),color-mix(in srgb,var(--txt) 55%,transparent));-webkit-background-clip:text;background-clip:text;color:transparent}
.kl{font-size:9.5px;color:var(--dim);margin-top:4px}
.sec{display:flex;justify-content:space-between;align-items:center}
.sec b{font-size:13.5px}.sec a{font-size:11px;color:var(--pri);text-decoration:none;font-weight:700}
.mrow{display:flex;align-items:center;gap:12px;padding:11px 13px}
.mchip{width:42px;height:42px;border-radius:14px;flex:none;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:14.5px;color:var(--pri);background:var(--tint);border:1px solid var(--gl)}
.mt{font-size:12.5px;font-weight:700}
.mm{font-size:10px;color:var(--dim);margin-top:3px}
.mrow .bar{height:5px;margin-top:7px}

/* library */
.search{display:flex;gap:9px;align-items:center;color:var(--dim);font-size:12px;padding:11px 14px}
.chips{display:flex;gap:7px}
.chip{font-size:11px;padding:7px 14px;border-radius:999px;border:1px solid var(--gl);background:var(--glass);color:var(--dim);cursor:pointer;font-family:inherit;transition:.18s}
.chip.on{color:var(--on);background:linear-gradient(135deg,var(--pri),var(--pri2));border-color:transparent;box-shadow:0 5px 14px var(--glow);font-weight:700}
.lcard{display:flex;gap:12px;padding:11px 12px;align-items:center}
.cover{width:50px;height:60px;border-radius:12px;flex:none;display:flex;align-items:center;justify-content:center;color:var(--pri);background:var(--tint);border:1px solid var(--gl)}
.badge{font-size:8.8px;color:var(--acc);background:color-mix(in srgb,var(--acc) 14%,transparent);border:1px solid color-mix(in srgb,var(--acc) 35%,transparent);border-radius:99px;padding:2px 7px;font-weight:700}

/* exam */
.exam-top{display:flex;align-items:center;gap:10px}
.iconbtn{width:38px;height:38px;flex:none;border-radius:13px;border:1px solid var(--gl);background:var(--glass);backdrop-filter:blur(14px);color:var(--txt);display:flex;align-items:center;justify-content:center;cursor:pointer;transition:transform .15s}
.iconbtn:active{transform:scale(.9)}
.tchip{display:flex;align-items:center;gap:6px;padding:8px 14px;border-radius:999px;font-size:13px;font-weight:800;color:var(--pri);background:var(--tint);border:1px solid var(--gl);box-shadow:0 0 16px var(--glow)}
.flag-on{color:var(--acc)}
.qcount{margin-right:auto;font-size:11px;color:var(--dim);font-weight:600}
.qbar{height:7px;border-radius:99px;background:var(--tint);overflow:hidden}
.qbar>i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--pri),var(--pri2));box-shadow:0 0 10px var(--glow);transition:width .4s}
.qcard{padding:14px 15px}
.qmeta{font-size:10px;color:var(--dim);margin-bottom:8px}
.qtext{font-size:13.4px;font-weight:600;line-height:1.9}
.opt{display:flex;gap:10px;align-items:flex-start;padding:11px 13px;border-radius:15px;border:1px solid var(--gl);background:var(--glass);backdrop-filter:blur(16px);font-size:12px;line-height:1.7;cursor:pointer;font-weight:500;transition:border-color .18s,background .18s,transform .18s cubic-bezier(.34,1.56,.64,1)}
.opt:active{transform:scale(.98)}
.opt .k{width:23px;height:23px;flex:none;border-radius:8px;border:1px solid var(--gl);display:flex;align-items:center;justify-content:center;font-size:10.5px;font-weight:800;color:var(--dim)}
.opt.sel{border-color:color-mix(in srgb,var(--pri) 60%,transparent);background:color-mix(in srgb,var(--pri) 13%,var(--glass));box-shadow:0 6px 18px var(--glow)}
.opt.sel .k{background:linear-gradient(135deg,var(--pri),var(--pri2));color:var(--on);border-color:transparent}
.acts{display:flex;gap:10px}
.acts .btn{flex:1;justify-content:center}
.qnav{display:flex;gap:6px;justify-content:center}
.qd{width:24px;height:24px;border-radius:8px;font-size:9.5px;font-weight:700;display:flex;align-items:center;justify-content:center;border:1px solid var(--gl);color:var(--dim)}
.qd.done{background:var(--tint);color:var(--pri);border-color:transparent}
.qd.cur{border:2px solid var(--pri);color:var(--pri)}
.qd.fla{position:relative}
.qd.fla::after{content:'';position:absolute;top:-3px;left:-3px;width:7px;height:7px;border-radius:50%;background:var(--acc)}

/* analytics */
.ring-row{display:flex;align-items:center;gap:16px;padding:14px 16px}
.ring{position:relative;width:88px;height:88px;flex:none}
.ring svg{transform:rotate(-90deg)}
.ring .val{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:800;font-size:17px}
.ring .val small{font-size:8.5px;color:var(--dim);font-weight:600}
.rt b{font-size:14px;display:block}.rt span{font-size:10.5px;color:var(--dim);line-height:1.9;display:block;margin-top:4px}
.seg{display:flex;gap:5px;padding:5px;border-radius:999px;background:var(--tint);border:1px solid var(--gl)}
.seg button{flex:1;border:none;font-family:inherit;font-size:11px;font-weight:700;padding:8px;border-radius:999px;background:transparent;color:var(--dim);cursor:pointer;transition:.2s}
.seg button.on{background:linear-gradient(135deg,var(--pri),var(--pri2));color:var(--on);box-shadow:0 5px 14px var(--glow)}
.bars{display:flex;align-items:flex-end;gap:9px;height:132px;padding:12px 14px 6px}
.bw{flex:1;display:flex;flex-direction:column;align-items:center;gap:6px;height:100%;justify-content:flex-end}
.bi{width:100%;max-width:26px;border-radius:7px;background:linear-gradient(180deg,var(--pri),color-mix(in srgb,var(--pri) 30%,transparent));box-shadow:0 0 10px var(--glow);transition:height .55s cubic-bezier(.22,1,.36,1)}
.bw.top .bi{background:linear-gradient(180deg,var(--acc),color-mix(in srgb,var(--acc) 35%,transparent));box-shadow:0 0 12px color-mix(in srgb,var(--acc) 45%,transparent)}
.bl{font-size:9px;color:var(--dim)}
.tiles{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.tile{padding:11px 13px;display:flex;gap:10px;align-items:center}
.tile .ic{color:var(--pri)}
.tile b{font-size:11.5px;display:block}
.tile span{font-size:9.5px;color:var(--dim)}

/* nav */
.gnav{position:relative;z-index:5;margin:6px 16px 18px;display:flex;gap:4px;padding:8px;border-radius:26px;background:var(--glass);backdrop-filter:blur(24px) saturate(1.7);-webkit-backdrop-filter:blur(24px) saturate(1.7);border:1px solid var(--gl);box-shadow:0 18px 40px rgba(0,0,0,var(--navsh)),inset 0 1px 0 var(--spec)}
.g{flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;font-size:9.6px;font-family:inherit;color:var(--dim);background:none;border:none;cursor:pointer;padding:8px 2px;border-radius:18px;transition:color .2s,background .25s,transform .16s cubic-bezier(.34,1.56,.64,1)}
.g:active{transform:scale(.9)}
.g.on{color:var(--pri);background:var(--tint);font-weight:800;box-shadow:0 6px 18px var(--glow)}

/* ---------- component kit ---------- */
.kit{max-width:940px;margin:44px auto 0}
.kit h2{font-size:19px;font-weight:800;margin-bottom:6px}
.kit p{font-size:12px;color:#8B95A0;margin-bottom:16px}
.kitrow{display:grid;grid-template-columns:repeat(6,1fr);gap:14px}
.kcell{border-radius:18px;padding:18px 12px 14px;display:flex;flex-direction:column;align-items:center;gap:12px;background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.09);backdrop-filter:blur(18px);box-shadow:inset 0 1px 0 rgba(255,255,255,.08)}
.kdemo{min-height:52px;display:flex;align-items:center;justify-content:center;gap:8px;flex-wrap:wrap}
.klabel{font-size:10px;color:#77828D}
.sw{width:46px;height:27px;border-radius:99px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.14);position:relative;cursor:pointer;transition:.25s}
.sw i{position:absolute;top:2.5px;right:3px;width:20px;height:20px;border-radius:50%;background:#fff;transition:.28s cubic-bezier(.34,1.56,.64,1)}
.sw.on{background:linear-gradient(135deg,#34D399,#10B981);border-color:transparent;box-shadow:0 4px 14px rgba(52,211,153,.4)}
.sw.on i{right:21px}
footer{margin-top:34px;padding-top:14px;border-top:1px solid #1C2127;display:flex;justify-content:space-between;font-size:11px;color:#5F6771}

/* ---------- themes ---------- */
body{--txt:#ECF5F0;--dim:#8CA39A;--pri:#34D399;--pri2:#0EA371;--on:#04160D;--acc:#E8A24B;--glass:rgba(255,255,255,.055);--gl:rgba(255,255,255,.11);--spec:rgba(255,255,255,.22);--edge:rgba(52,211,153,.4);--tint:rgba(52,211,153,.13);--glow:rgba(52,211,153,.28);--rc:22px;--navsh:.55}
.phone.dark{--bg:radial-gradient(420px 300px at 85% -8%, #0E241C 0%, transparent 60%),#070B0A;--orb1:rgba(16,185,129,.5);--orb2:rgba(45,212,191,.3);--orb3:rgba(232,162,75,.26)}
.phone.light{--bg:radial-gradient(420px 300px at 85% -8%, #DFF3EA 0%, transparent 60%),#F1F8F4;--txt:#10241C;--dim:#5F7A6E;--pri:#0C9F6E;--pri2:#0A7D57;--on:#FFFFFF;--acc:#C2762A;--glass:rgba(255,255,255,.6);--gl:rgba(255,255,255,.85);--spec:rgba(255,255,255,.95);--edge:rgba(12,159,110,.35);--tint:rgba(12,159,110,.11);--glow:rgba(12,159,110,.2);--rc:22px;--navsh:.1;--orb1:rgba(52,211,153,.4);--orb2:rgba(125,211,252,.35);--orb3:rgba(251,191,36,.28)}
.phone.light .phone-frame-lift{color:#fff}
"""

def statusbar():
    return ('<div class="island"></div><div class="statusbar"><span class="tnum">۹:۴۱</span>'
            '<div style="display:flex;gap:6px;align-items:center"><span class="sb-sig"></span><span class="sb-bat"></span></div></div>')

def home_view():
    return f'''<div class="view on" data-v="home">
      <div class="app-head"><div class="brand"><div class="logo">{ic("nut",20)}</div>
        <div><div class="b1">دفتر فنیِ مهندس</div><div class="b2">سلام، مهندس</div></div></div><div class="avatar">م</div></div>
      <div class="hero gcard gline"><div class="kick">{ic("play",12)} ادامهٔ مطالعه</div>
        <div class="htitle">مبحث ششم — بارهای وارد بر ساختمان</div>
        <div class="hmeta">فصل ۴ از ۹ · بارهای مرده و زنده · ۱۲ دقیقه باقی‌مانده</div>
        <div class="hfoot"><div class="bar"><i style="width:46%"></i></div><button class="btn">ادامه {ic("chl",14)}</button></div></div>
      <div class="qa"><button class="btn">{ic("zap",14)} آزمون سریع</button><button class="btn ghost">{ic("search",14)} جست‌وجو در قوانین</button></div>
      <div class="kpis">
        <div class="kpi gcard"><div class="kv tnum">۱۲۶</div><div class="kl">دقیقهٔ امروز</div></div>
        <div class="kpi gcard"><div class="kv tnum">۴</div><div class="kl">آزمون هفته</div></div>
        <div class="kpi gcard"><div class="kv tnum">٪۷۸</div><div class="kl">دقت آخرین</div></div></div>
      <div class="sec"><b>مباحث پرتکرار آزمون</b><a href="#">همه</a></div>
      <div class="mrow gcard"><div class="mchip tnum">۶</div><div style="flex:1"><div class="mt">مبحث ششم — بارها</div><div class="mm">۹ فصل · ۱۲۸ بند</div><div class="bar"><i style="width:46%"></i></div></div></div>
      <div class="mrow gcard"><div class="mchip tnum">۹</div><div style="flex:1"><div class="mt">مبحث نهم — بتن‌آرمه</div><div class="mm">۱۲ فصل · ۲۴۰ بند</div><div class="bar"><i style="width:71%"></i></div></div></div>
      <div class="mrow gcard"><div class="mchip tnum">۱۰</div><div style="flex:1"><div class="mt">مبحث دهم — فولادی</div><div class="mm">۱۱ فصل · ۱۹۶ بند</div><div class="bar"><i style="width:12%"></i></div></div></div>
    </div>'''

def lib_view():
    return f'''<div class="view" data-v="lib">
      <div class="app-head"><div><div style="font-size:16px;font-weight:800">کتابخانهٔ مباحث</div><div class="b2 tnum">۲۲ مبحث · ۳ کتاب ویژه</div></div>
        <button class="iconbtn">{ic("search")}</button></div>
      <div class="search gcard">{ic("search",15)} جست‌وجو در متن ۲۲ مبحث… (فصل، بند، جدول)</div>
      <div class="chips"><button class="chip on">همه</button><button class="chip">سازه</button><button class="chip">معماری</button><button class="chip">تأسیسات</button></div>
      <div class="mrow gcard"><div class="mchip tnum">۶</div><div style="flex:1"><div class="mt">مبحث ششم — بارها</div><div class="mm">۹ فصل · ۱۲۸ بند · در حال مطالعه</div><div class="bar"><i style="width:46%"></i></div></div></div>
      <div class="mrow gcard"><div class="mchip tnum">۹</div><div style="flex:1"><div class="mt">مبحث نهم — بتن‌آرمه</div><div class="mm">۱۲ فصل · تکمیل‌شده</div><div class="bar"><i style="width:100%"></i></div></div><span style="color:var(--pri)">{ic("check",17)}</span></div>
      <div class="mrow gcard"><div class="cover">{ic("layers",20)}</div><div style="flex:1"><div class="mt">راهنمای محاسبات و طراحی سازه‌ای <span class="badge">ویژه</span></div><div class="mm">کتاب ویژه · ۱۲ درسنامه</div></div></div>
    </div>'''

def exam_view():
    opts = [("الف", "کاهش بار زنده در صورت بزرگ بودن سطح اثر، مجاز است", True),
            ("ب", "کاهش بار زنده فقط برای بامِ غیرقابل دسترسی مجاز است", False),
            ("ج", "کاهش بار زنده به جنس سازه بستگی دارد، نه سطح اثر", False),
            ("د", "در هیچ شرایطی نمی‌توان بار زندهٔ کف را کاهش داد", False)]
    o = "".join(f'<div class="opt{" sel" if s else ""}"><span class="k">{k}</span><span>{t}</span></div>' for k, t, s in opts)
    qd = "".join(f'<span class="qd {"done" if i<6 else "cur fla" if i==6 else ""} tnum">{i+1}</span>'.translate(FA).replace(f">{i+1}<", f">{str(i+1).translate(FA)}<") for i in range(10))
    return f'''<div class="view" data-v="exam">
      <div class="exam-top"><button class="iconbtn">{ic("x")}</button>
        <div class="tchip tnum">{ic("clock",13)}<span data-timer>۴۲:۱۷</span></div>
        <button class="iconbtn flag-on">{ic("flag")}</button><div class="qcount">آزمون جامع · ۴۰ سؤال</div></div>
      <div class="qbar"><i style="width:17.5%"></i></div>
      <div class="qcard gcard"><div class="qmeta">مبحث ششم · فصل ۴ · بار زنده</div>
        <div class="qtext">کدام گزینه دربارهٔ کاهش بار زندهٔ کف در ساختمان‌های مسکونی، مطابق ضوابط بارگذاری صحیح است؟</div></div>
      <div style="display:flex;flex-direction:column;gap:9px">{o}</div>
      <div class="acts"><button class="btn ghost">{ic("chr",14)} قبلی</button><button class="btn">بعدی {ic("chl",14)}</button></div>
      <div class="qnav">{qd}</div>
    </div>'''

def stats_view():
    return f'''<div class="view" data-v="stats">
      <div class="app-head"><div><div style="font-size:16px;font-weight:800">تحلیل عملکرد</div><div class="b2">نگاه دقیق به مسیر آمادگی</div></div>
        <button class="iconbtn">{ic("chart")}</button></div>
      <div class="ring-row gcard gline">
        <div class="ring"><svg width="88" height="88"><circle cx="44" cy="44" r="36" fill="none" stroke="var(--tint)" stroke-width="9"/>
          <circle class="arc" cx="44" cy="44" r="36" fill="none" stroke="url(#gr)" stroke-width="9" stroke-linecap="round" stroke-dasharray="226.2" stroke-dashoffset="226.2" style="transition:stroke-dashoffset 1.1s cubic-bezier(.22,1,.36,1)"/>
          <defs><linearGradient id="gr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#34D399"/><stop offset="1" stop-color="#2DD4BF"/></linearGradient></defs></svg>
          <div class="val"><span class="tnum" data-acc>٪۷۸</span><small>دقت کل</small></div></div>
        <div class="rt"><b>روند صعودی</b><span>۱۲٪ رشد نسبت به هفتهٔ گذشته · قوی‌ترین مبحث: بارها (م۶)</span></div></div>
      <div class="seg" data-seg><button class="on" data-k="day">روزانه</button><button data-k="week">هفتگی</button><button data-k="month">ماهانه</button></div>
      <div class="bars gcard" data-bars></div>
      <div class="tiles">
        <div class="tile gcard">{ic("check",16)}<div><b>بهترین مبحث</b><span>م۶ — بارها · ٪۹۲</span></div></div>
        <div class="tile gcard">{ic("flag",16)}<div><b>نیاز به مرور</b><span>تأسیسات · ٪۵۴</span></div></div></div>
    </div>'''

def nav(active):
    items = [("home", "home", "خانه"), ("lib", "book", "کتابخانه"), ("exam", "exam", "آزمون"), ("stats", "chart", "تحلیل")]
    h = '<nav class="gnav">'
    for k, ik, lb in items:
        h += f'<button class="g{" on" if k == active else ""}" data-go="{k}">{ic(ik,19)}<span>{lb}</span></button>'
    return h + "</nav>"

def phone(theme):
    return (f'<section class="phone {theme}"><div class="orbs"><i class="o1"></i><i class="o2"></i><i class="o3"></i></div>'
            f'<div class="screen">{statusbar()}<div class="views">{home_view()}{lib_view()}{exam_view()}{stats_view()}</div>{nav("home")}</div></section>')

KIT = '''
<div class="kit">
  <h2>جعبه‌ابزار شیشه‌ای — زبان تعامل</h2>
  <p>همهٔ اجزا زنده‌اند: کلیک کنید، فشار دهید، سوییچ کنید — حرکت‌ها فنری و ۱۶۰ میلی‌ثانیه‌ای‌اند.</p>
  <div class="kitrow">
    <div class="kcell"><div class="kdemo"><button class="btn" style="font-size:11.5px">شروع آزمون</button></div><div class="klabel">دکمهٔ اصلی · فنری</div></div>
    <div class="kcell"><div class="kdemo"><button class="btn ghost" style="font-size:11.5px;color:#E7ECEF">مرور سؤال‌ها</button></div><div class="klabel">دکمهٔ شیشه‌ای</div></div>
    <div class="kcell"><div class="kdemo"><button class="chip on">سازه</button><button class="chip" style="color:#8CA39A">معماری</button></div><div class="klabel">چیپ انتخابی</div></div>
    <div class="kcell"><div class="kdemo"><div class="sw on" role="switch"><i></i></div></div><div class="klabel">سوییچ — کلیک کنید</div></div>
    <div class="kcell"><div class="kdemo"><div class="seg" data-seg style="width:100%"><button class="on" data-k="day">روز</button><button data-k="week">هفته</button></div></div><div class="klabel">سگمنت</div></div>
    <div class="kcell"><div class="kdemo" style="gap:4px"><div class="bars" data-bars style="height:44px;border:none;background:none;padding:0;box-shadow:none;backdrop-filter:none"></div></div><div class="klabel">نمودار زنده</div></div>
  </div>
</div>'''

JS = r"""
const F='۰۱۲۳۴۵۶۷۸۹', fa=n=>String(n).replace(/\d/g,d=>F[d]);
// nav switching
document.querySelectorAll('.phone').forEach(ph=>{
  const views=[...ph.querySelectorAll('.view')], bs=[...ph.querySelectorAll('.gnav .g')];
  bs.forEach(b=>b.addEventListener('click',()=>{
    bs.forEach(x=>x.classList.remove('on')); b.classList.add('on');
    views.forEach(v=>v.classList.toggle('on', v.dataset.v===b.dataset.go));
    if(b.dataset.go==='stats') ph.querySelectorAll('.arc').forEach(a=>a.style.strokeDashoffset=226.2*(1-.78));
  }));
});
// options
document.querySelectorAll('.opt').forEach(o=>o.addEventListener('click',()=>{
  o.parentElement.querySelectorAll('.opt').forEach(x=>x.classList.remove('sel')); o.classList.add('sel');}));
// chips
document.querySelectorAll('.chips,.kcell .kdemo').forEach(c=>c.querySelectorAll('.chip').forEach(it=>it.addEventListener('click',()=>{
  c.querySelectorAll('.chip').forEach(x=>x.classList.remove('on')); it.classList.add('on');})));
// switches
document.querySelectorAll('.sw').forEach(s=>s.addEventListener('click',()=>s.classList.toggle('on')));
// segmented + bars
const DATA={day:{v:'٪۶۵',b:[62,48,80,55,90,40,70]},week:{v:'٪۷۲',b:[55,60,72,66,78,70,84]},month:{v:'٪۸۰',b:[45,52,61,68,74,80,88]}};
const LB=['ش','ی','د','س','چ','پ','ج'];
function renderBars(el,key){const d=DATA[key].b,max=Math.max(...d);
  el.innerHTML=d.map((h,i)=>`<div class="bw${h===max?' top':''}"><div class="bi" style="height:${h}%"></div><div class="bl">${LB[i]}</div></div>`).join('');}
document.querySelectorAll('[data-bars]').forEach(el=>renderBars(el,'day'));
document.querySelectorAll('[data-seg]').forEach(sg=>sg.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{
  sg.querySelectorAll('button').forEach(x=>x.classList.remove('on')); b.classList.add('on');
  document.querySelectorAll('[data-bars]').forEach(el=>renderBars(el,b.dataset.k));
  document.querySelectorAll('[data-acc]').forEach(a=>a.textContent=DATA[b.dataset.k].v);})));
// countdown 42:17
let t=42*60+17; const tick=()=>{t=Math.max(0,t-1);const m=String(Math.floor(t/60)).padStart(2,'0'),s=String(t%60).padStart(2,'0');
  document.querySelectorAll('[data-timer]').forEach(e=>e.textContent=fa(m)+':'+fa(s));};
setInterval(tick,1000);
// ring entrance
setTimeout(()=>document.querySelectorAll('.arc').forEach(a=>a.style.strokeDashoffset=226.2*(1-.78)),400);
"""

HTML = f"""<!doctype html><html dir="rtl" lang="fa"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>مهندس‌یار — Glass 2.0</title>
<style>
@font-face{{font-family:'Vazirmatn';src:url('../fonts/Vazirmatn-Regular.ttf');font-weight:400}}
@font-face{{font-family:'Vazirmatn';src:url('../fonts/Vazirmatn-Medium.ttf');font-weight:500}}
@font-face{{font-family:'Vazirmatn';src:url('../fonts/Vazirmatn-Bold.ttf');font-weight:700}}
@font-face{{font-family:'Vazirmatn';src:url('../fonts/Vazirmatn-ExtraBold.ttf');font-weight:800}}
{CSS}
</style></head><body><div class="wrap">
<header>
  <div class="kicker">مهندس‌یار · نسخهٔ ۲ — نسل بعدی زبان بصری</div>
  <h1>Glass 2.0 — شیشه‌ای، مدرن، <em>زنده</em></h1>
  <p class="lede">هر دو گوشی کاملاً تعاملی‌اند: منوی پایین را بزنید تا صفحه عوض شود، در آزمون گزینه انتخاب کنید و تایمر را زنده ببینید، در تحلیل سگمنت را عوض کنید تا نمودار جهش کند. تیره و روشن هر دو از یک سیستم توکن ساخته شده‌اند.</p>
  <div class="feat"><span>شیشهٔ چندلایه blur 22</span><span>بوردر گرادیانی نورانی</span><span>هاله‌های شناور</span><span>حرکت فنری 160ms</span><span>ناوبری زنده</span><span>تایمر واقعی</span><span>نمودار واکنش‌گرا</span></div>
</header>
<main class="duo">
{phone("dark")}
{phone("light")}
</main>
{KIT}
<footer><span>داده‌ها نمونه‌اند · موبایل‌اول، لمس‌محور، آفلاین</span><span>برای تجربهٔ کامل، همین فایل را در مرورگر باز کنید</span></footer>
</div>
<script>{JS}</script>
</body></html>"""

def main():
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(HTML, encoding="utf-8")
    print("html:", OUT_HTML)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
        pg = b.new_page(viewport={"width": 1280, "height": 1400}, device_scale_factor=2)
        pg.goto(OUT_HTML.as_uri()); pg.wait_for_timeout(1400)
        pg.screenshot(path=str(OUT_PNG), full_page=True)
        b.close()
    print("png:", OUT_PNG)

if __name__ == "__main__":
    main()
