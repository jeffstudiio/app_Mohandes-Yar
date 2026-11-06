# -*- coding: utf-8 -*-
"""V2 base — glassy/3D/cinematic design system for Mahandesyar mockups.
Two flavors: body.f = شیشهٔ نیمه‌شب (dark) , body.g = شیشهٔ مهتابی (light).
Pages are assembled with token replacement (NO str.format — CSS braces).
"""
import math

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
def fa(n): return str(n).translate(FA)

# ------------------------------------------------------------------ icons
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
 "layers": '<path d="m12 3.5 8.5 4.7L12 12.9 3.5 8.2z"/><path d="m4.5 12.5 7.5 4.2 7.5-4.2"/><path d="m4.5 16.5 7.5 4.2 7.5-4.2"/>',
 "bell": '<path d="M6.2 9.5a5.8 5.8 0 0 1 11.6 0c0 4.6 1.9 5.9 1.9 5.9H4.3s1.9-1.3 1.9-5.9"/><path d="M10.3 19a1.9 1.9 0 0 0 3.4 0"/>',
 "bolt": '<path d="M13 2.5 4.5 14H11l-1 7.5L18.5 10H12z"/>',
 "flame": '<path d="M12 3c.8 2.8 3.9 4.3 3.9 8a3.9 3.9 0 0 1-7.8 0c0-1.5.6-2.6 1.4-3.7.5 1.1 1.2 1.7 2.1 2-.6-2.1-.4-4.2.4-6.3z"/><path d="M12 21a6.5 6.5 0 0 0 6.5-6.5c0-1.3-.3-2.5-.8-3.6"/>',
 "drop": '<path d="M12 3.2s6 6.3 6 10.1a6 6 0 0 1-12 0C6 9.5 12 3.2 12 3.2z"/>',
 "shield": '<path d="M12 3 19 5.8v5.4c0 4.6-3 7.6-7 9.3-4-1.7-7-4.7-7-9.3V5.8z"/><path d="m9 11.5 2.2 2.2L15.5 9"/>',
 "gauge": '<path d="M5.2 18.5a8.4 8.4 0 1 1 13.6 0"/><path d="M12 13.5 15.5 9"/><circle cx="12" cy="14" r="1.4"/>',
 "phone": '<rect x="7" y="2.5" width="10" height="19" rx="2.6"/><path d="M11 18.7h2"/>',
 "lock": '<rect x="5.5" y="10.5" width="13" height="9.5" rx="2.4"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/><path d="M12 14.5v2"/>',
 "grid": '<rect x="4" y="4" width="7" height="7" rx="1.8"/><rect x="13" y="4" width="7" height="7" rx="1.8"/><rect x="4" y="13" width="7" height="7" rx="1.8"/><rect x="13" y="13" width="7" height="7" rx="1.8"/>',
 "arrowl": '<path d="M14 6l-6 6 6 6"/>',
 "target": '<circle cx="12" cy="12" r="8.4"/><circle cx="12" cy="12" r="4.6"/><circle cx="12" cy="12" r="1.2" fill="currentColor" stroke="none"/>',
 "spark": '<path d="M12 3.5 13.8 9 19 11l-5.2 2L12 18.5 10.2 13 5 11l5.2-2z"/>',
 "crown": '<path d="M5 17 4 7.5l4.6 3L12 5l3.4 5.5 4.6-3L19 17z"/><path d="M5.5 20h13"/>',
}
def I(name, cls=""):
    return (f'<svg class="ic {cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')

def logo(sz=64, gid="lg1", stroke_w=2.4):
    return f'''<svg class="logo" width="{sz}" height="{sz}" viewBox="0 0 48 48" fill="none">
<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">
<style-a/><style-b/></linearGradient></defs>
<path d="M24 2.6 41.6 12.9v22.2L24 45.4 6.4 35.1V12.9z" stroke="url(#{gid})" stroke-width="{stroke_w}" stroke-linejoin="round"/>
<path d="M15.6 32.4 24 13.6l8.4 18.8" stroke="currentColor" stroke-width="{stroke_w-0.2}" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M19.6 27h8.8" stroke="currentColor" stroke-width="{stroke_w-0.2}" stroke-linecap="round"/>
<circle cx="24" cy="32.4" r="1.9" fill="currentColor"/>
</svg>'''

# LOGO_GRAD uses CSS vars via style attr (works in Chromium)
LOGO_GRAD_A = '<stop offset="0" style="stop-color:var(--pri)"/>'
LOGO_GRAD_B = '<stop offset="1" style="stop-color:var(--cy)"/>'
def logo_svg(sz=64, gid="lg1"):
    return logo(sz, gid).replace("<style-a/>", LOGO_GRAD_A).replace("<style-b/>", LOGO_GRAD_B)

# ------------------------------------------------------------------ CSS
CSS = r"""
@font-face{font-family:'Vazirmatn';src:url('__FONTDIR__/Vazirmatn-Regular.ttf');font-weight:400}
@font-face{font-family:'Vazirmatn';src:url('__FONTDIR__/Vazirmatn-Medium.ttf');font-weight:500}
@font-face{font-family:'Vazirmatn';src:url('__FONTDIR__/Vazirmatn-Bold.ttf');font-weight:700}
@font-face{font-family:'Vazirmatn';src:url('__FONTDIR__/Vazirmatn-ExtraBold.ttf');font-weight:800}

*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:'Vazirmatn',sans-serif;color:var(--txt);-webkit-font-smoothing:antialiased;
  background:var(--bg0);overflow-x:hidden}
.tnum{font-feature-settings:'tnum' 1;font-variant-numeric:tabular-nums}
.ic{width:20px;height:20px;flex:none}

/* ============================== flavor tokens ============================== */
body.f{
 --bg0:#04070C;--bg1:#081218;
 --appbg:radial-gradient(130% 95% at 88% -12%, #0E2C23 0%, #081420 44%, #04070C 100%);
 --txt:#EAF6F0;--mut:#93AC9F;--faint:#61796C;
 --pri:#34D399;--pri2:#0BA678;--cy:#2DD4BF;--gold:#FBBF24;--rose:#FB7185;
 --on-pri:#04160D;
 --glass:rgba(14,25,23,.62);--glass2:rgba(255,255,255,.05);
 --brd:rgba(255,255,255,.16);--brd2:rgba(255,255,255,.07);
 --pshadow:0 70px 130px rgba(0,0,0,.62),0 22px 44px rgba(0,0,0,.5);
 --cardsh:0 16px 38px rgba(0,0,0,.36);
 --glow1:rgba(52,211,153,.55);--glow2:rgba(45,212,191,.34);--glow3:rgba(251,191,36,.20);
 --grid:rgba(140,235,195,.055);
 --phbez:linear-gradient(160deg,rgba(255,255,255,.26),rgba(255,255,255,.05) 32%,rgba(255,255,255,.13));
 --stgbg:radial-gradient(1100px 620px at 78% 8%, rgba(16,185,129,.14), transparent 60%),
        radial-gradient(900px 560px at 12% 88%, rgba(45,212,191,.10), transparent 60%), var(--bg0);
 --refc:rgba(52,211,153,.16);
 --selbg:rgba(52,211,153,.12);
}
body.g{
 --bg0:#E7F1EB;--bg1:#F5FAF7;
 --appbg:radial-gradient(130% 95% at 88% -12%, #D8F0E4 0%, #F0F9F4 46%, #E9F5EF 100%);
 --txt:#09241A;--mut:#4D6A5C;--faint:#7E978A;
 --pri:#0E9F6E;--pri2:#0B8A60;--cy:#0D9488;--gold:#D97706;--rose:#E11D48;
 --on-pri:#FFFFFF;
 --glass:rgba(255,255,255,.60);--glass2:rgba(255,255,255,.52);
 --brd:rgba(255,255,255,.95);--brd2:rgba(6,78,59,.10);
 --pshadow:0 60px 110px rgba(6,78,59,.30),0 18px 40px rgba(6,78,59,.16);
 --cardsh:0 14px 34px rgba(6,78,59,.12);
 --glow1:rgba(16,185,129,.45);--glow2:rgba(20,184,166,.30);--glow3:rgba(217,119,6,.22);
 --grid:rgba(6,95,70,.065);
 --phbez:linear-gradient(160deg,#FFFFFF,#E3ECE6 42%,#F7FBF8);
 --stgbg:radial-gradient(1100px 620px at 78% 8%, rgba(16,185,129,.20), transparent 60%),
        radial-gradient(900px 560px at 12% 88%, rgba(45,212,191,.14), transparent 60%), var(--bg0);
 --refc:rgba(6,95,70,.14);
 --selbg:rgba(16,185,129,.10);
}
.grad-txt{background:linear-gradient(100deg,var(--pri),var(--cy) 52%,var(--gold));-webkit-background-clip:text;background-clip:text;color:transparent}
body.g .grad-txt{background:linear-gradient(100deg,#065F46,#0E9F6E 55%,#D97706);-webkit-background-clip:text;background-clip:text}

/* ============================== stage ============================== */
.stage{position:relative;background:var(--stgbg);min-height:100vh}
.stage::after{content:'';position:fixed;inset:0;pointer-events:none;opacity:.5;
 background-image:radial-gradient(rgba(255,255,255,.028) 1px, transparent 1px);background-size:5px 5px}
.gridbg{position:fixed;inset:0;pointer-events:none;
 background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);
 background-size:46px 46px;
 -webkit-mask-image:radial-gradient(75% 62% at 50% 42%,#000 25%,transparent 100%);
 mask-image:radial-gradient(75% 62% at 50% 42%,#000 25%,transparent 100%)}
.glow{position:fixed;border-radius:50%;filter:blur(95px);pointer-events:none;will-change:transform}
.glow.g1{width:520px;height:520px;background:var(--glow1);top:-160px;right:-120px;opacity:.34;animation:drift 16s ease-in-out infinite alternate}
.glow.g2{width:420px;height:420px;background:var(--glow2);bottom:-140px;left:-110px;opacity:.26;animation:drift 19s 2s ease-in-out infinite alternate-reverse}
.glow.g3{width:260px;height:260px;background:var(--glow3);top:38%;left:22%;opacity:.16;animation:drift 14s 1s ease-in-out infinite alternate}
@keyframes drift{from{transform:translate(0,0) scale(1)}to{transform:translate(-46px,34px) scale(1.12)}}

.scene{position:relative;min-height:100vh;display:flex;align-items:center;justify-content:center;padding:84px 30px 96px}
.cap{position:absolute;top:36px;right:42px;display:flex;align-items:center;gap:13px;z-index:6;animation:fadeup .9s .1s both}
.cap .n{width:36px;height:36px;border-radius:12px;display:grid;place-items:center;font-weight:800;font-size:14px;
 background:var(--glass);border:1px solid var(--brd);color:var(--pri);backdrop-filter:blur(12px);
 box-shadow:0 8px 22px rgba(0,0,0,.18)}
.cap b{font-size:16px;font-weight:800;letter-spacing:-.2px}
.cap span{font-size:11px;color:var(--faint);letter-spacing:.18em;display:block;margin-top:2px}
.hintchip{position:absolute;bottom:34px;left:50%;transform:translateX(-50%);font-size:11.5px;color:var(--faint);
 background:var(--glass);border:1px solid var(--brd2);border-radius:999px;padding:9px 18px;backdrop-filter:blur(12px);z-index:6;animation:fadeup 1s .5s both}

/* side floating notes */
.note3d{position:absolute;display:flex;gap:11px;align-items:flex-start;padding:14px 16px;border-radius:18px;max-width:250px;
 background:var(--glass);backdrop-filter:blur(20px) saturate(1.5);box-shadow:var(--cardsh);z-index:5;
 animation:floaty 6s ease-in-out infinite alternate}
.note3d::before{content:'';position:absolute;inset:0;border-radius:inherit;padding:1px;
 background:linear-gradient(150deg,var(--brd),var(--brd2) 60%);
 -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);
 -webkit-mask-composite:xor;mask-composite:exclude;pointer-events:none}
.note3d .ic{color:var(--pri);margin-top:2px;width:19px;height:19px}
.note3d b{font-size:12.5px;display:block;margin-bottom:3px}
.note3d span{font-size:11px;color:var(--mut);line-height:1.8}
.note3d.r1{top:31%;right:4.5%;animation-delay:.8s}
.note3d.r2{bottom:15%;right:7%;animation-delay:2.2s}
@keyframes floaty{from{transform:translateY(-7px)}to{transform:translateY(9px)}}

/* ============================== phone ============================== */
.tilt-wrap{perspective:1700px;position:relative;z-index:4}
.phone{position:relative;width:394px;height:832px;border-radius:57px;padding:11px;background:var(--phbez);
 box-shadow:var(--pshadow),inset 0 0 0 1.2px var(--brd);
 transform:rotateY(var(--ryb,-8deg)) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg));
 transform-style:preserve-3d;transition:transform .22s ease-out;will-change:transform}
.phone.flat{transform:rotateY(var(--ryb,0deg)) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg))}
.p-screen{position:relative;height:100%;border-radius:47px;overflow:hidden;background:var(--appbg)}
.notch{position:absolute;top:12px;left:50%;transform:translateX(-50%);width:112px;height:25px;border-radius:14px;
 background:#000;z-index:40;box-shadow:inset 0 0 0 1px rgba(255,255,255,.07)}
.p-glare{position:absolute;inset:0;border-radius:inherit;pointer-events:none;z-index:30;
 background:linear-gradient(118deg,rgba(255,255,255,.13) 0%,rgba(255,255,255,.03) 22%,transparent 40%)}
.p-shadow{position:absolute;left:10%;right:10%;bottom:-40px;height:56px;border-radius:50%;
 background:radial-gradient(50% 100% at 50% 0,var(--refc),transparent 72%);filter:blur(16px);z-index:1}

/* ============================== glass primitives ============================== */
.gcard{position:relative;background:var(--glass);backdrop-filter:blur(24px) saturate(1.55);
 -webkit-backdrop-filter:blur(24px) saturate(1.55);border-radius:20px;box-shadow:var(--cardsh)}
.gcard::before{content:'';position:absolute;inset:0;border-radius:inherit;padding:1px;
 background:linear-gradient(150deg,var(--brd),var(--brd2) 55%);
 -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);
 -webkit-mask-composite:xor;mask-composite:exclude;pointer-events:none}
.btn{height:47px;border-radius:15px;display:flex;align-items:center;justify-content:center;gap:9px;
 font-family:inherit;font-weight:700;font-size:13.5px;cursor:pointer;user-select:none;border:none;color:var(--txt)}
.btn:active{transform:scale(.97)}
.btn-pri{background:linear-gradient(135deg,var(--pri2),var(--pri) 70%);color:var(--on-pri);
 box-shadow:0 12px 28px var(--glow1),inset 0 1px 0 rgba(255,255,255,.35);position:relative;overflow:hidden}
.btn-pri::after{content:'';position:absolute;top:0;bottom:0;width:44px;transform:skewX(-18deg);
 background:linear-gradient(90deg,transparent,rgba(255,255,255,.4),transparent);animation:sheen 3.4s 1.2s ease-in-out infinite}
@keyframes sheen{0%{right:-60px}55%{right:110%}100%{right:110%}}
.btn.ghost{background:var(--glass2);border:1px solid var(--brd2)}
.iconbtn{width:41px;height:41px;border-radius:14px;display:grid;place-items:center;cursor:pointer;
 background:var(--glass2);border:1px solid var(--brd2);color:var(--mut);position:relative}
.iconbtn:active{transform:scale(.93)}
.iconbtn .dot{position:absolute;top:9px;left:9px;width:7px;height:7px;border-radius:50%;background:var(--rose);
 box-shadow:0 0 0 3px var(--appbg),0 0 10px var(--rose)}
.chip{display:inline-flex;align-items:center;gap:7px;padding:8px 14px;border-radius:999px;font-size:11.5px;font-weight:600;
 background:var(--glass2);border:1px solid var(--brd2);color:var(--mut)}
.chip .ic{width:14px;height:14px}
.chip.on{color:var(--pri);border-color:var(--pri);background:var(--selbg)}

/* ============================== in-screen chrome ============================== */
.scr{position:absolute;inset:0;display:flex;flex-direction:column;border-radius:47px;color:var(--txt)}
.sbar{display:flex;align-items:center;justify-content:space-between;padding:17px 26px 8px;font-size:13px;font-weight:700}
.sbar .sig{display:flex;align-items:center;gap:6px;color:var(--txt)}
.sbar .sig svg{display:block}

.bnav{position:absolute;bottom:16px;right:16px;left:16px;height:66px;border-radius:23px;display:flex;
 background:var(--glass);backdrop-filter:blur(26px) saturate(1.6);-webkit-backdrop-filter:blur(26px) saturate(1.6);
 box-shadow:0 20px 44px rgba(0,0,0,.30),inset 0 1px 0 var(--brd);z-index:20}
.bnav::before{content:'';position:absolute;inset:0;border-radius:inherit;padding:1px;
 background:linear-gradient(150deg,var(--brd),var(--brd2) 60%);
 -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);
 -webkit-mask-composite:xor;mask-composite:exclude;pointer-events:none}
.bnav .t{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;
 font-size:10px;font-weight:600;color:var(--faint);cursor:pointer;transition:.2s}
.bnav .t .ic{width:21px;height:21px}
.bnav .t.on{color:var(--pri)}
.bnav .t.on .ic{filter:drop-shadow(0 0 9px var(--glow1))}
.bnav .t.on::after{content:'';width:4.5px;height:4.5px;border-radius:50%;background:var(--pri);box-shadow:0 0 8px var(--glow1)}
.body{flex:1;padding:10px 18px 100px;overflow:hidden;display:flex;flex-direction:column;gap:12px}
.body>*{flex:none}

.app-head{display:flex;align-items:center;gap:11px}
.app-head .lg{width:38px;height:38px;border-radius:13px;display:grid;place-items:center;color:var(--pri);
 background:var(--glass2);border:1px solid var(--brd2)}
.app-head .lg svg{width:22px;height:22px}
.app-head .tt{flex:1}
.app-head .tt b{font-size:15.5px;display:block}
.app-head .tt span{font-size:10.5px;color:var(--faint)}
.avatar{width:38px;height:38px;border-radius:13px;display:grid;place-items:center;font-weight:800;font-size:14px;
 color:var(--on-pri);background:linear-gradient(135deg,var(--pri2),var(--cy));box-shadow:0 8px 20px var(--glow1)}

/* ============================== ring / charts ============================== */
.ringbox{position:relative;display:grid;place-items:center;flex:none}
.ring{width:var(--sz,112px);height:var(--sz,112px);transform:rotate(0)}
.ring .rbg{fill:none;stroke:var(--brd2);stroke-width:10.5}
.ring .rfg{fill:none;stroke:var(--pri);stroke-width:10.5;stroke-linecap:round;
 stroke-dasharray:calc(var(--p)*3.2044) 321;transform:rotate(-90deg);transform-origin:60px 60px;
 animation:dashin 1.5s .35s cubic-bezier(.22,.9,.32,1) both;filter:drop-shadow(0 0 7px var(--glow1))}
.ring .rdot{fill:var(--gold);filter:drop-shadow(0 0 6px var(--glow3));
 transform:rotate(var(--a,0deg));transform-origin:60px 60px}
@keyframes dashin{from{stroke-dasharray:0 321}}
.rlab{position:absolute;text-align:center}
.rlab b{font-size:21px;font-weight:800;display:block;letter-spacing:-.4px}
.rlab span{font-size:9.5px;color:var(--faint);display:block;margin-top:1px}

.spark{overflow:visible}
.spark path{fill:none;stroke:var(--pri);stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round;
 filter:drop-shadow(0 0 5px var(--glow1));stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.6s .5s ease-out forwards}
.spark .fill{fill:url(#none);opacity:0}
@keyframes draw{to{stroke-dashoffset:0}}

.bar{height:7px;border-radius:99px;background:var(--glass2);border:1px solid var(--brd2);overflow:hidden;position:relative}
.bar>i{position:absolute;top:0;bottom:0;right:0;border-radius:inherit;
 background:linear-gradient(270deg,var(--pri2),var(--pri));width:calc(var(--w)*1%);
 animation:grow 1.4s .4s cubic-bezier(.25,.9,.3,1) both;box-shadow:0 0 12px var(--glow1)}
@keyframes grow{from{width:0}}

.wk{display:flex;align-items:flex-end;gap:9px;height:104px}
.wk .c{flex:1;display:flex;flex-direction:column;align-items:center;gap:7px;height:100%}
.wk .c i{width:100%;margin-top:auto;border-radius:9px 9px 5px 5px;background:linear-gradient(180deg,var(--pri),var(--pri2));
 transform-origin:bottom;animation:rise 1.1s cubic-bezier(.25,.9,.3,1) both;opacity:.42;box-shadow:0 0 14px var(--glow1)}
.wk .c.today i{opacity:1;box-shadow:0 0 22px var(--glow1)}
.wk .c em{font-style:normal;font-size:9.5px;color:var(--faint)}
.wk .c.today em{color:var(--pri);font-weight:800}
@keyframes rise{from{transform:scaleY(.05);opacity:.1}}

.heat{display:grid;grid-template-columns:repeat(14,1fr);gap:5px}
.heat i{aspect-ratio:1;border-radius:5px;background:color-mix(in srgb,var(--pri) calc(var(--v)*24%),var(--glass2));
 border:1px solid var(--brd2);animation:fadeup .7s both}
@keyframes fadeup{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}

.radar text{font-family:'Vazirmatn';font-size:8.6px;fill:var(--faint)}
.radar .rg{fill:none;stroke:var(--brd2)}
.radar .ax{stroke:var(--brd2);stroke-dasharray:2 4}
.radar .rv{fill:var(--selbg);stroke:var(--pri);stroke-width:1.8;stroke-linejoin:round;
 filter:drop-shadow(0 0 7px var(--glow1));transform-origin:70px 70px;animation:popin 1.2s .5s cubic-bezier(.3,1.4,.4,1) both}
@keyframes popin{from{transform:scale(.35);opacity:0}}

.donut .seg{fill:none;stroke-width:13;animation:dashin 1.3s cubic-bezier(.25,.9,.3,1) both;
 transform:rotate(-90deg);transform-origin:60px 60px}
.donut .segbg{fill:none;stroke:var(--glass2);stroke-width:13}

/* ============================== login screen ============================== */
.scr.login{align-items:center;justify-content:flex-end;padding:0 24px 30px;gap:0}
.l-orb{position:absolute;width:420px;height:420px;border-radius:50%;top:-90px;left:50%;transform:translateX(-50%);
 background:radial-gradient(circle,var(--glow1),transparent 62%);filter:blur(38px);opacity:.5;animation:pulse 5s ease-in-out infinite}
@keyframes pulse{0%,100%{transform:translateX(-50%) scale(1);opacity:.5}50%{transform:translateX(-50%) scale(1.14);opacity:.75}}
.l-orbits{position:absolute;top:36px;left:50%;transform:translateX(-50%);width:330px;height:330px}
.l-orbits i{position:absolute;inset:0;border-radius:50%;border:1.2px dashed var(--brd2);animation:spin 26s linear infinite}
.l-orbits i:nth-child(2){inset:34px;animation-duration:18s;animation-direction:reverse;border-style:solid;opacity:.5}
.l-orbits i::after{content:'';position:absolute;top:6px;right:10px;width:8px;height:8px;border-radius:50%;
 background:var(--pri);box-shadow:0 0 14px var(--glow1)}
.l-orbits i:nth-child(2)::after{background:var(--gold);box-shadow:0 0 12px var(--glow3)}
@keyframes spin{to{transform:rotate(360deg)}}
.l-top{position:relative;text-align:center;margin-bottom:26px;animation:fadeup 1s .2s both}
.l-top .lgwrap{display:inline-grid;place-items:center;width:92px;height:92px;border-radius:30px;color:var(--pri);
 background:var(--glass);backdrop-filter:blur(18px);border:1px solid var(--brd);margin-bottom:18px;
 box-shadow:0 24px 50px rgba(0,0,0,.35),0 0 46px var(--glow1);animation:floaty 5.5s ease-in-out infinite alternate}
.l-top .lgwrap svg{width:52px;height:52px}
.l-top h1{font-size:26px;font-weight:800;letter-spacing:-.4px}
.l-top p{font-size:12px;color:var(--mut);margin-top:8px;line-height:2}
.l-card{width:100%;border-radius:26px;padding:20px 18px 16px;display:flex;flex-direction:column;gap:12px;
 animation:fadeup 1s .45s both}
.l-card label{font-size:11.5px;color:var(--mut);font-weight:600;display:flex;align-items:center;gap:7px}
.l-card label .ic{width:15px;height:15px;color:var(--pri)}
.field{height:54px;border-radius:16px;display:flex;align-items:center;gap:11px;padding:0 15px;
 background:var(--glass2);border:1px solid var(--brd2);font-size:16.5px;font-weight:700;letter-spacing:1px}
.field .ic{width:19px;height:19px;color:var(--pri)}
.caret{width:1.6px;height:22px;background:var(--pri);margin-right:-3px;animation:blink 1s steps(1) infinite;
 box-shadow:0 0 8px var(--glow1)}
@keyframes blink{50%{opacity:0}}
.l-alt{text-align:center;font-size:11px;color:var(--faint)}
.l-feat{display:flex;gap:8px;width:100%;margin-top:14px;animation:fadeup 1s .7s both}
.l-feat .chip{flex:1;justify-content:center;padding:10px 6px;font-size:10.3px;border-radius:14px}
.l-foot{margin-top:20px;font-size:9.6px;color:var(--faint);letter-spacing:.06em;animation:fadeup 1s .9s both}

/* floating 3d chips around login phone */
.fchip{position:absolute;display:flex;align-items:center;gap:10px;padding:13px 16px;border-radius:18px;z-index:5;
 background:var(--glass);backdrop-filter:blur(20px) saturate(1.5);box-shadow:var(--cardsh);
 transform:rotateY(var(--fry,0deg)) rotateZ(var(--frz,0deg));animation:floaty 7s ease-in-out infinite alternate}
.fchip::before{content:'';position:absolute;inset:0;border-radius:inherit;padding:1px;
 background:linear-gradient(150deg,var(--brd),var(--brd2));
 -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);
 -webkit-mask-composite:xor;mask-composite:exclude;pointer-events:none}
.fchip .ic{color:var(--pri);width:21px;height:21px}
.fchip b{font-size:12.5px;display:block}
.fchip span{font-size:10px;color:var(--faint)}
.fchip .bignum{font-size:20px;font-weight:800;color:var(--pri);letter-spacing:-.5px}
.fchip.c1{top:22%;left:11%;--fry:16deg;--frz:-3deg}
.fchip.c2{bottom:24%;left:6%;--fry:14deg;--frz:2.5deg;animation-delay:1.6s}
.fchip.c3{top:31%;right:9%;--fry:-15deg;--frz:3deg;animation-delay:3s}

/* halo behind login phone */
.halo{position:absolute;width:660px;height:660px;border-radius:50%;z-index:1;
 background:conic-gradient(from 10deg,transparent 0 34%,var(--glow1) 47%,transparent 58% 100%);
 filter:blur(30px);opacity:.5;animation:spin 17s linear infinite}
.oring{position:absolute;width:580px;height:580px;border-radius:50%;border:1.4px dashed var(--brd2);z-index:1;
 animation:spin 44s linear infinite reverse}
.oring i{position:absolute;top:14px;right:34px;width:10px;height:10px;border-radius:50%;background:var(--gold);
 box-shadow:0 0 16px var(--glow3)}

/* ============================== home screen ============================== */
.hero{border-radius:24px;padding:17px;display:flex;align-items:center;gap:14px;overflow:hidden;position:relative}
.hero::after{content:'';position:absolute;width:190px;height:190px;border-radius:50%;left:-60px;top:-60px;
 background:radial-gradient(circle,var(--glow2),transparent 65%);filter:blur(24px);pointer-events:none}
.hero .hx{flex:1;min-width:0}
.hero .k{font-size:10px;color:var(--pri);font-weight:700;display:flex;align-items:center;gap:6px;letter-spacing:.04em}
.hero .k .ic{width:13px;height:13px}
.hero h3{font-size:16.5px;font-weight:800;margin-top:6px;line-height:1.55}
.hero p{font-size:10.5px;color:var(--mut);margin-top:3px}
.hero .bar{margin-top:10px}
.hero .bmeta{display:flex;justify-content:space-between;font-size:9.6px;color:var(--faint);margin-top:6px}
.hero .btn{margin-top:12px;height:40px;font-size:12.5px;border-radius:13px}
.qa{display:flex;gap:10px}
.qa .q{flex:1;display:flex;flex-direction:column;align-items:center;gap:8px;padding:13px 4px;border-radius:18px;cursor:pointer;
 background:var(--glass2);border:1px solid var(--brd2);font-size:10.6px;font-weight:700;color:var(--mut);transition:.2s}
.qa .q:active{transform:scale(.95)}
.qa .q .ic{width:20px;height:20px;color:var(--pri);filter:drop-shadow(0 0 8px var(--glow1))}
.qa .q.hot{background:var(--selbg);border-color:var(--pri);color:var(--txt)}
.kpis{display:flex;gap:10px}
.kpi{flex:1;border-radius:18px;padding:12px 10px 10px;display:flex;flex-direction:column;gap:6px}
.kpi .kt{font-size:9.8px;color:var(--faint);display:flex;align-items:center;gap:5px}
.kpi .kt .ic{width:13px;height:13px;color:var(--pri)}
.kpi b{font-size:19px;font-weight:800;letter-spacing:-.5px}
.kpi b small{font-size:10px;color:var(--mut);font-weight:600;margin-right:2px}
.kpi svg{width:100%;height:26px;margin-top:2px}
.streak{border-radius:18px;padding:13px 15px;display:flex;align-items:center;gap:12px}
.streak .ic{width:26px;height:26px;color:var(--gold);filter:drop-shadow(0 0 10px var(--glow3))}
.streak .sx{flex:1}
.streak b{font-size:13px}
.streak span{font-size:10px;color:var(--mut);display:block;margin-top:2px}
.streak .pill{font-size:10px;font-weight:800;color:var(--pri);background:var(--selbg);border:1px solid var(--pri);
 padding:5px 11px;border-radius:99px}
.mrow{display:flex;align-items:center;gap:11px;padding:11px 13px;border-radius:17px}
.mrow .mc{width:38px;height:38px;border-radius:12px;display:grid;place-items:center;font-size:12.5px;font-weight:800;
 color:var(--pri);background:var(--selbg);border:1px solid var(--brd2);flex:none}
.mrow .mx{flex:1;min-width:0}
.mrow b{font-size:12.3px;display:block}
.mrow .bar{margin-top:6px;height:5px}
.mrow .mm{font-size:10px;color:var(--faint);font-weight:700}
.sect{display:flex;align-items:center;justify-content:space-between;margin-top:2px}
.sect b{font-size:12.8px;font-weight:800}
.sect span{font-size:10.3px;color:var(--pri);font-weight:700;cursor:pointer}

/* ============================== exam screen ============================== */
.ex-head{display:flex;align-items:center;gap:10px}
.ex-head .tt{flex:1;text-align:center}
.ex-head .tt b{font-size:13px;display:block}
.ex-head .tt span{font-size:9.8px;color:var(--faint)}
.timerbox{border-radius:20px;padding:13px 16px;display:flex;align-items:center;gap:13px}
.timerbox .tg{flex:1}
.timerbox .tg span{font-size:9.8px;color:var(--faint);display:block;margin-bottom:2px}
.timerbox .tg b{font-size:31px;font-weight:800;letter-spacing:1px;line-height:1;
 background:linear-gradient(180deg,var(--txt),var(--pri));-webkit-background-clip:text;background-clip:text;color:transparent;
 filter:drop-shadow(0 0 14px var(--glow1))}
.timerbox .tg i{font-style:normal;font-size:9.4px;color:var(--faint);display:block;margin-top:5px}
.timerbox.live::after{content:'';position:absolute;top:14px;left:14px;width:8px;height:8px;border-radius:50%;
 background:var(--rose);box-shadow:0 0 0 0 rgba(251,113,133,.5);animation:beat 1.6s ease-out infinite}
@keyframes beat{70%{box-shadow:0 0 0 9px rgba(251,113,133,0)}100%{box-shadow:0 0 0 0 rgba(251,113,133,0)}}
.ex-prog{display:flex;align-items:center;gap:10px}
.ex-prog .bar{flex:1}
.ex-prog span{font-size:10.5px;color:var(--mut);font-weight:700;white-space:nowrap}
.qcard{border-radius:22px;padding:16px;display:flex;flex-direction:column;gap:13px}
.qmeta{display:flex;align-items:center;gap:7px}
.qmeta .chip{padding:5px 10px;font-size:9.6px}
.qcard p{font-size:13.8px;line-height:2.05;font-weight:600}
.opts{display:flex;flex-direction:column;gap:8px}
.opt{display:flex;align-items:center;gap:11px;padding:12px 13px;border-radius:15px;cursor:pointer;
 background:var(--glass2);border:1px solid var(--brd2);transition:.16s;font-size:12.4px;font-weight:600}
.opt .l{width:27px;height:27px;border-radius:10px;display:grid;place-items:center;font-size:11.5px;font-weight:800;
 color:var(--mut);background:var(--glass);border:1px solid var(--brd2);flex:none;transition:.16s}
.opt:active{transform:scale(.97)}
.opt.sel{border-color:var(--pri);background:var(--selbg);box-shadow:0 10px 24px var(--glow1)}
.opt.sel .l{background:var(--pri);color:var(--on-pri);border-color:var(--pri)}
.opt.sel .ok{margin-right:auto;color:var(--pri);width:18px;height:18px}
.ex-actions{display:flex;gap:9px}
.ex-actions .btn{height:46px}
.flagbtn.flaged{color:var(--gold);border-color:var(--gold);background:rgba(251,191,36,.10)}
.qdots{display:flex;gap:6px;justify-content:center}
.qd{width:25px;height:25px;border-radius:9px;display:grid;place-items:center;font-size:10px;font-weight:700;
 color:var(--faint);background:var(--glass2);border:1px solid var(--brd2)}
.qd.done{color:var(--pri);background:var(--selbg);border-color:var(--brd2)}
.qd.fla{color:var(--gold);border-color:var(--gold)}
.qd.cur{color:var(--on-pri);background:var(--pri);border-color:var(--pri);box-shadow:0 0 16px var(--glow1)}
.ex-note{font-size:9.8px;color:var(--faint);text-align:center;line-height:1.9}

/* ============================== library screen ============================== */
.search{height:46px;border-radius:16px;display:flex;align-items:center;gap:10px;padding:0 15px;
 background:var(--glass2);border:1px solid var(--brd2);color:var(--faint);font-size:12.3px}
.search .ic{width:18px;height:18px;color:var(--pri)}
.lstrip{border-radius:17px;padding:10px 14px;display:flex;align-items:center;gap:12px}
.lstrip .lx{flex:1}
.lstrip b{font-size:11.8px;display:block;margin-bottom:7px}
.lstrip .bar{height:6px}
.lstrip .pill{font-size:11px;font-weight:800;color:var(--pri);white-space:nowrap}
.grp{border-radius:19px;overflow:hidden;transition:.2s}
.grp-h{display:flex;align-items:center;gap:11px;padding:11px 13px;cursor:pointer;user-select:none}
.grp-h .gc{width:36px;height:36px;border-radius:12px;display:grid;place-items:center;color:var(--pri);
 background:var(--selbg);border:1px solid var(--brd2);flex:none}
.grp-h .gc .ic{width:19px;height:19px}
.grp-h .gx{flex:1;min-width:0}
.grp-h .gx b{font-size:13.2px;display:block}
.grp-h .gx span{font-size:10px;color:var(--faint)}
.grp-h .chev{color:var(--faint);width:18px;height:18px;transition:transform .3s}
.grp.open .grp-h .chev{transform:rotate(-90deg)}
.grp-b{max-height:0;overflow:hidden;transition:max-height .42s cubic-bezier(.3,.9,.3,1)}
.grp-b .in{padding:2px 11px 11px;display:grid;grid-template-columns:1fr 1fr;gap:7px}
.mpill{border-radius:12px;padding:8px 10px;background:var(--glass2);border:1px solid var(--brd2);cursor:pointer}
.mpill:active{transform:scale(.97)}
.mpill .mt{display:flex;align-items:center;gap:7px;font-size:10.6px;font-weight:700}
.mpill .mt i{font-style:normal;font-size:8.8px;font-weight:800;color:var(--pri);background:var(--selbg);
 border-radius:6px;padding:2px 5px;letter-spacing:.03em}
.mpill .mt b.done-ic{margin-right:auto;color:var(--pri);display:flex}
.mpill .mt .ic{width:13px;height:13px}
.mpill .bar{margin-top:5px;height:4px}
.mpill span{font-size:8.6px;color:var(--faint)}

/* ============================== stats screen ============================== */
.ready{border-radius:24px;padding:15px 16px;display:flex;align-items:center;gap:14px}
.ready .rx{flex:1}
.ready h4{font-size:14px;font-weight:800}
.ready .leg{display:flex;flex-direction:column;gap:8px;margin-top:11px}
.ready .leg .li{display:flex;align-items:center;gap:8px;font-size:10.6px;color:var(--mut)}
.ready .leg .li i{width:9px;height:9px;border-radius:3.5px;flex:none}
.ready .leg .li b{margin-right:auto;color:var(--txt);font-weight:800}
.stat-card{border-radius:21px;padding:13px 15px}
.stat-card .sh{display:flex;align-items:center;justify-content:space-between;margin-bottom:12px}
.stat-card .sh b{font-size:12.8px;font-weight:800}
.stat-card .sh span{font-size:10px;color:var(--pri);font-weight:700}
.radarbox{display:flex;align-items:center;gap:14px}
.radarbox .radar{width:154px;height:154px;flex:none}
.radarbox .rl2{flex:1;display:flex;flex-direction:column;gap:7px}
.radarbox .rl2 .ri{font-size:10.6px;color:var(--mut);display:flex;align-items:center;gap:8px}
.radarbox .rl2 .ri b{margin-right:auto;color:var(--txt);font-weight:800}
.radarbox .rl2 .ri i{width:7px;height:7px;border-radius:50%;background:var(--pri)}

/* ============================== combined page ============================== */
.pagehead{max-width:760px;margin:0 auto;padding:64px 30px 8px;text-align:center;position:relative;z-index:6}
.pagehead .k{font-size:11px;color:var(--pri);letter-spacing:.3em;font-weight:800}
.pagehead h1{font-size:34px;font-weight:800;letter-spacing:-.5px;margin-top:12px;line-height:1.5}
.pagehead p{font-size:13px;color:var(--mut);margin-top:12px;line-height:2.2}
.divide{height:1px;max-width:520px;margin:26px auto;background:linear-gradient(90deg,transparent,var(--brd),transparent)}
"""

# ------------------------------------------------------------------ JS
JS = r"""
<script>
(function(){
"use strict";
var FD='۰۱۲۳۴۵۶۷۸۹';
function fa(s){return String(s).replace(/\d/g,function(d){return FD[+d]});}
function pad(n){return (n<10?'0':'')+n;}

/* ---- 1) 3D tilt ---- */
document.querySelectorAll('[data-tilt]').forEach(function(el){
  var mx=parseFloat(el.getAttribute('data-tiltmax')||'9');
  el.addEventListener('pointermove',function(e){
    var r=el.getBoundingClientRect();
    var x=(e.clientX-r.left)/r.width-.5, y=(e.clientY-r.top)/r.height-.5;
    el.style.setProperty('--rx',(-y*mx).toFixed(2)+'deg');
    el.style.setProperty('--ry',(x*mx).toFixed(2)+'deg');
  });
  el.addEventListener('pointerleave',function(){
    el.style.setProperty('--rx','0deg');el.style.setProperty('--ry','0deg');
  });
});

/* ---- 2) pointer parallax ---- */
var para=document.querySelectorAll('[data-para]');
if(para.length){
  window.addEventListener('pointermove',function(e){
    var x=e.clientX/window.innerWidth-.5, y=e.clientY/window.innerHeight-.5;
    para.forEach(function(el){
      var d=parseFloat(el.getAttribute('data-para'))||10;
      el.style.marginLeft=(-x*d)+'px'; el.style.marginTop=(-y*d)+'px';
    });
  });
}

/* ---- 3) live seconds timer ---- */
document.querySelectorAll('[data-timer]').forEach(function(el){
  var t=parseInt(el.getAttribute('data-timer'),10);
  var dir=el.getAttribute('data-dir')==='up'?1:-1;
  function render(){
    var m=Math.floor(t/60), s=t%60;
    el.textContent=fa(pad(m))+':'+fa(pad(s));
  }
  render();
  setInterval(function(){ t=Math.max(0,t+dir); render(); },1000);
});

/* ---- 4) typing demo ---- */
document.querySelectorAll('[data-type]').forEach(function(el){
  var txt=el.getAttribute('data-type'); var i=0;
  setTimeout(function typ(){
    i++; el.textContent=txt.slice(0,i);
    if(i<txt.length) setTimeout(typ,150);
  },1100);
});

/* ---- 5) accordion ---- */
document.querySelectorAll('.grp-h').forEach(function(h){
  h.addEventListener('click',function(){
    var g=h.parentElement, b=g.querySelector('.grp-b'), open=g.classList.toggle('open');
    b.style.maxHeight=open?(b.scrollHeight+24)+'px':'0px';
  });
});
/* open the pre-marked group */
document.querySelectorAll('.grp.pre').forEach(function(g){
  var b=g.querySelector('.grp-b'); b.style.maxHeight=(b.scrollHeight+24)+'px';
});

/* ---- 6) option select ---- */
document.querySelectorAll('.opts').forEach(function(w){
  w.addEventListener('click',function(e){
    var o=e.target.closest('.opt'); if(!o) return;
    w.querySelectorAll('.opt').forEach(function(x){x.classList.remove('sel')});
    o.classList.add('sel');
  });
});

/* ---- 7) bottom nav visual ---- */
document.querySelectorAll('.bnav').forEach(function(n){
  n.addEventListener('click',function(e){
    var t=e.target.closest('.t'); if(!t) return;
    n.querySelectorAll('.t').forEach(function(x){x.classList.remove('on')});
    t.classList.add('on');
  });
});

/* ---- 8) flag toggle ---- */
document.querySelectorAll('.flagbtn').forEach(function(b){
  b.addEventListener('click',function(){b.classList.toggle('flaged')});
});

/* ---- 9) count-up numbers ---- */
document.querySelectorAll('[data-count]').forEach(function(el){
  var target=parseFloat(el.getAttribute('data-count'));
  var suf=el.getAttribute('data-suffix')||'';
  var t0=null, dur=1400, delay=parseFloat(el.getAttribute('data-delay')||'350');
  function step(ts){
    if(!t0)t0=ts;
    var k=Math.min(1,(ts-t0)/dur); k=1-Math.pow(1-k,3);
    el.textContent=fa(Math.round(target*k))+suf;
    if(k<1) requestAnimationFrame(step);
  }
  setTimeout(function(){requestAnimationFrame(step)},delay);
});
})();
</script>
"""

# ------------------------------------------------------------------ shell
SHELL = """<!doctype html><html dir="rtl" lang="fa"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>__TITLE__</title>
<style>__CSS__</style></head>
<body class="__FLAVOR__">
<div class="glow g1" data-para="14"></div><div class="glow g2" data-para="-10"></div><div class="glow g3" data-para="22"></div>
<div class="gridbg"></div>
__BODY__
__JS__
</body></html>"""

def page(flavor, title, body, fontdir="fonts"):
    html = SHELL
    html = html.replace("__CSS__", CSS.replace("__FONTDIR__", fontdir))
    html = html.replace("__TITLE__", title)
    html = html.replace("__FLAVOR__", flavor)
    html = html.replace("__BODY__", body)
    html = html.replace("__JS__", JS)
    return html

# ------------------------------------------------------------------ helpers
def ring(p, label=None, sub="پیشرفت", sz=112, gid=None, count=True):
    """circular progress ring, p in percent (0-100)"""
    a = -90 + 3.6 * p
    if label is None:
        lab = ""
    else:
        dc = f' data-count="{p:g}" data-suffix="٪"' if count else ""
        lab = (f'<div class="rlab"><b class="tnum"{dc}>{fa(int(p))}٪</b>'
               f'<span>{sub}</span></div>')
    return f'''<div class="ringbox" style="--sz:{sz}px">
<svg class="ring" viewBox="0 0 120 120">
<circle class="rbg" cx="60" cy="60" r="51"/>
<circle class="rfg" cx="60" cy="60" r="51" style="--p:{p}"/>
<circle class="rdot" cx="60" cy="9" r="4.6" style="--a:{a}deg"/>
</svg>{lab}</div>'''

def donut_svg(segs, center_html="", sz=150):
    """segs = [(color, percent)] — full circle = 100"""
    C = 320.44
    cum = 0.0
    out = [f'<div class="ringbox" style="--sz:{sz}px"><svg class="ring donut" viewBox="0 0 120 120">',
           f'<circle class="segbg" cx="60" cy="60" r="51"/>']
    for i, (col, val) in enumerate(segs):
        ln = val / 100 * C
        off = -cum / 100 * C
        out.append(f'<circle class="seg" cx="60" cy="60" r="51" stroke="{col}" '
                   f'stroke-dasharray="{ln - 2.2:.1f} {C:.1f}" stroke-dashoffset="{off:.1f}" '
                   f'style="animation-delay:{0.35 + i*0.18:.2f}s"/>')
        cum += val
    out.append('</svg>')
    if center_html:
        out.append(f'<div class="rlab">{center_html}</div>')
    out.append('</div>')
    return "".join(out)

def spark(pts, w=90, h=28, delay=.5):
    mx, mn = max(pts), min(pts)
    rng = (mx - mn) or 1
    n = len(pts)
    pp = " ".join(f"{w - i*(w/(n-1)):.1f},{h - 3 - (v-mn)/rng*(h-7):.1f}" for i, v in enumerate(pts))
    return (f'<svg class="spark" viewBox="0 0 {w} {h}" style="animation-delay:{delay}s" '
            f'preserveAspectRatio="none"><path pathLength="1" d="M{pp}"/></svg>')

def phone(inner, ry=-8, flat=False, tiltmax=9):
    cls = "phone flat" if flat else "phone"
    tb = f' data-tilt data-tiltmax="{tiltmax}"' if not flat else ""
    return f'''<div class="tilt-wrap"><div class="{cls}" style="--ryb:{ry}deg"{tb}>
<div class="p-screen">{inner}</div><div class="notch"></div><div class="p-glare"></div>
</div><div class="p-shadow"></div></div>'''

def statusbar():
    return '''<div class="sbar"><span class="tnum">۹:۴۱</span>
<div class="sig">
<svg width="17" height="11" viewBox="0 0 17 11" fill="currentColor"><rect x="0" y="7" width="3" height="4" rx="1"/><rect x="4.5" y="4.5" width="3" height="6.5" rx="1"/><rect x="9" y="2" width="3" height="9" rx="1"/><rect x="13.5" y="0" width="3" height="11" rx="1" opacity=".35"/></svg>
<svg width="15" height="11" viewBox="0 0 15 11" fill="none"><path d="M1 3.6C3 1.6 5.2.6 7.5.6S12 1.6 14 3.6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><path d="M3.4 6.1c1.2-1.2 2.6-1.8 4.1-1.8s2.9.6 4.1 1.8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><circle cx="7.5" cy="9.4" r="1.4" fill="currentColor"/></svg>
<svg width="25" height="12" viewBox="0 0 25 12"><rect x=".7" y=".7" width="20" height="10.6" rx="3" fill="none" stroke="currentColor" opacity=".4" stroke-width="1.2"/><rect x="2.5" y="2.5" width="13" height="7" rx="1.6" fill="currentColor"/><path d="M22.7 4v4c1.3-.3 2-1 2-2s-.7-1.7-2-2z" fill="currentColor" opacity=".4"/></svg>
</div></div>'''

def bnav(active):
    items = [("home", "خانه", "home"), ("book", "مباحث", "library"),
             ("exam", "آزمون", "exam"), ("chart", "کارنامه", "stats")]
    out = ['<nav class="bnav">']
    for key, label, act in items:
        out.append(f'<div class="t{" on" if act == active else ""}">{I(key)}<span>{label}</span></div>')
    out.append("</nav>")
    return "".join(out)

def apphead(title, sub):
    return f'''<div class="app-head">
<div class="lg">{logo_svg(22, "lg2")}</div>
<div class="tt"><b>{title}</b><span>{sub}</span></div>
<div class="iconbtn">{I("bell")}<i class="dot"></i></div>
<div class="avatar">م</div></div>'''

def scene(num, title, sub, inner, hint=None, note_css=""):
    h = f'<div class="hintchip">{hint}</div>' if hint else ""
    return f'''<section class="scene">
<div class="cap"><div class="n">{fa(num)}</div><div><b>{title}</b><span>{sub}</span></div></div>
{inner}{h}</section>'''

def note3d(icon, title, txt, cls=""):
    return f'<div class="note3d {cls}" data-para="12">{I(icon)}<div><b>{title}</b><span>{txt}</span></div></div>'
