#!/usr/bin/env python3
"""دوباره‌خوانی مستقل ۴ خانهٔ اختلافی کلید مرداد با برش نوار ردیف‌های جدول کلید.

برای هر آزمون، صفحهٔ کلید را باز می‌کنیم، نوارهای افقی ردیف‌های جدول (شامل شمارهٔ
موردنظر) را برش می‌زنیم، بزرگ‌نمایی می‌کنیم و با پرامپت متمرکز دوباره می‌خوانیم.
خروجی: مقایسهٔ دوم vs اول + تصمیم نهایی.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "scripts" / "ocr-cache"
PAGES = ROOT / "scripts" / "ocr-pages"

DISPUTED = {
    "1403-mordad-elec-supervision": [59],
    "1403-mordad-urban": [43, 44, 48],
    "1403-mordad-civil-supervision": [31],
}

PROMPT2 = """این برش بزرگ‌نمایی‌شده‌ای از جدول «کلید سؤالات» دفترچهٔ آزمون نظام مهندسی است.
فقط سلول‌هایی را که شمارهٔ سؤالشان در فهرست زیر است بخوان و JSON برگردان:
{"answers": [{"n": 59, "a": 2}]}
- a فقط یکی از ۱،۲،۳،۴ یا واژهٔ «حذف» است.
- دقت کن: عددِ پاسخِ سلولِ همان شماره را بخوان، نه سلول مجاور.
- اگر شماره در تصویر نیست، آن را در خروجی نیاور. فقط JSON."""


def fa_to_int(s):
    FA = "۰۱۲۳۴۵۶۷۸۹"
    return int(str(s).translate(str.maketrans(FA, "0123456789")))


def read_crop(img_path, want):
    tmp = img_path.with_suffix(".recheck.json")
    for attempt in range(3):
        r = subprocess.run(["z-ai", "vision", "-p", PROMPT2, "-i", str(img_path), "-o", str(tmp)],
                           capture_output=True, text=True, timeout=420)
        if r.returncode == 0 and tmp.exists():
            try:
                d = json.loads(tmp.read_text(encoding="utf-8"))
                c = d["choices"][0]["message"]["content"]
                c = re.sub(r"^```(?:json)?\s*", "", c.strip())
                c = re.sub(r"```\s*$", "", c).strip()
                c = re.sub(r'"n"\s*:\s*([۰-۹]+)', lambda m: '"n": %d' % fa_to_int(m.group(1)), c)
                c = re.sub(r'"a"\s*:\s*([۰-۹]+)', lambda m: '"a": %d' % fa_to_int(m.group(1)), c)
                data = json.loads(c)
                return {int(x["n"]): str(x["a"]) for x in data.get("answers", []) if int(x["n"]) in want}
            except Exception as e:  # noqa: BLE001
                sys.stderr.write(f"parse retry {attempt + 1}: {e}\n")
        import time
        time.sleep(10 * (attempt + 1))
    return {}


def make_crops(eid, key_page, wants):
    """نوارهای ردیف جدول کلید: تقسیم عمودی صفحه به نوارهای 8-تایی سؤال، برش و 2x بزرگ‌نمایی."""
    src = PAGES / eid / f"p{key_page:02d}.jpg"
    im = Image.open(src)
    W, H = im.size
    # جدول کلید معمولاً در نیمهٔ تحتانی/میانی؛ کل صفحه را به نوارهای افقی تقسیم می‌کنیم
    bands = []
    n_bands = 6
    bh = H // n_bands
    outs = []
    for b in range(n_bands):
        y0, y1 = max(0, b * bh - 8), min(H, (b + 1) * bh + 8)
        crop = im.crop((0, y0, W, y1)).resize((W * 2, (y1 - y0) * 2), Image.LANCZOS)
        out = PAGES / eid / f"keyband-{key_page:02d}-{b + 1}.jpg"
        crop.save(out, "JPEG", quality=92)
        outs.append(out)
    return outs


for eid, wants in DISPUTED.items():
    k = json.loads((CACHE / eid / "key.json").read_text(encoding="utf-8"))
    kp = k["keyPage"]
    first = {w: k["keys"][str(w)] for w in wants if str(w) in k["keys"]}
    bands = make_crops(eid, kp, wants)
    found = {}
    for band in bands:
        r = read_crop(band, wants)
        for n, a in r.items():
            if n not in found:
                found[n] = a
    print(f"== {eid} (کلید p{kp}):")
    for w in wants:
        a1 = first.get(w)
        a2 = found.get(w)
        verdict = "تأیید PDF" if (a2 is not None and str(a1) == a2) else ("نامشخص" if a2 is None else ("PDF بد بود → تایپی درست" if str(a2) != str(a1) else "?"))
        print(f"  q{w}: خوانش اول (کل صفحه)={a1} · خوانش دوم (برش)={a2} → {verdict}")
