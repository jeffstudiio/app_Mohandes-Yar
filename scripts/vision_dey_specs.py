#!/usr/bin/env python3
"""استخراج مشخصات جلد ۹ آزمون دی + کلید سه فایل برق با z-ai vision."""
import json
import re
import subprocess
import sys
from pathlib import Path

OUT = Path("/tmp/dey-verify")
RES = OUT / "vision-specs.json"

COVER_PROMPT = """این تصویر جلد یک دفترچهٔ آزمون ورود به حرفهٔ نظام مهندسی ایران است. فقط JSON برگردان با این فیلدها (عین چاپ، بدون حدس):
{"officialTitle": "عنوان دقیق رشته و صلاحیت روی جلد", "examDateJalali": "تاریخ برگزاری به قالب 1404/MM/DD", "durationMin": <مدت آزمون به دقیقه از روی جلد، عدد لاتین>, "questionCount": <تعداد سوال، عدد لاتین>, "series": "حرف سری دفترچه مثل A یا null اگر نیست", "bookletCode": "کد چاپی بالای جلد مثل 211A یا null"}
هیچ توضیحی ننویس؛ فقط JSON."""

KEY_PROMPT = """این تصویر صفحهٔ «کلید سوالات» دفترچهٔ آزمون نظام مهندسی است (جدول دو ستونه یا تک‌ستونه: شماره سوال و پاسخ). رونویسی کامل جدول را به JSON برگردان:
{"header": "متن سرصفحهٔ جدول", "rows": [{"q": <شماره سوال عدد لاتین>, "a": <پاسخ ۱ تا ۴ عدد لاتین>}, {"q": ..., "a": "حذف"}]}
قواعد سخت: عیناً از جدول بخوان؛ هر سطر جفت (شماره، پاسخ) است؛ اگر پاسخ کلمهٔ «حذف» بود مقدار a را "حذف" بگذار؛ هیچ سطری را جا نینداز؛ عددی وجود ندارد را حدس نزن. فقط JSON."""

def call_vision(img: Path, prompt: str, out: Path, thinking=False):
    for attempt in range(5):
        try:
            cmd = ["z-ai", "vision", "-p", prompt, "-i", str(img), "-o", str(out)]
            if thinking:
                cmd.append("-t")
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=420)
            if r.returncode != 0 or not out.exists():
                blob = (r.stderr or "")[-200:]
                raise RuntimeError("429" if "429" in blob else f"rc={r.returncode} {blob}")
            d = json.loads(out.read_text(encoding="utf-8"))
            c = d["choices"][0]["message"]["content"].strip()
            c = re.sub(r"^```(?:json)?\s*", "", c)
            c = re.sub(r"```\s*$", "", c)
            return json.loads(c)
        except Exception as e:  # noqa: BLE001
            import time
            time.sleep(20 * (attempt + 1))
            sys.stderr.write(f"[retry {attempt+1}] {img.name}: {e}\n")
    raise RuntimeError(f"vision failed: {img.name}")

FILES = ["ترافیک1.pdf", "شهرسازی1.pdf", "عمران-اجرا2.pdf", "عمران-بهسازی1.pdf",
         "عمران-محاسبات2.pdf", "عمران-نظارت2.pdf", "برق-اجرا1.pdf", "برق-طراحی1.pdf", "برق-نظارت1.pdf"]

specs = {}
for i, f in enumerate(FILES, 1):
    specs[f] = {"cover": call_vision(OUT / f"cover-{i:02d}.jpg", COVER_PROMPT, OUT / f"cover-{i:02d}.resp.json")}

# کلید سه فایل برق (فقط تصویری)
for i, f in [(7, "برق-اجرا1.pdf"), (8, "برق-طراحی1.pdf"), (9, "برق-نظارت1.pdf")]:
    specs[f]["key"] = call_vision(OUT / f"last-{i:02d}.jpg", KEY_PROMPT, OUT / f"last-{i:02d}.resp.json", thinking=True)

RES.write_text(json.dumps(specs, ensure_ascii=False, indent=1), encoding="utf-8")
for f, s in specs.items():
    print(f"\n== {f}\n  cover: {json.dumps(s['cover'], ensure_ascii=False)}")
    if "key" in s:
        k = s["key"]
        rows = k.get("rows", [])
        answered = [r for r in rows if r.get("a") != "حذف"]
        cancelled = [r["q"] for r in rows if r.get("a") == "حذف"]
        print(f"  key: {len(rows)} rows, header={k.get('header')!r}, cancelled={cancelled}")
        print(f"  answers: {[(r['q'], r['a']) for r in answered[:20]]} ...")
print("\nsaved", RES)
