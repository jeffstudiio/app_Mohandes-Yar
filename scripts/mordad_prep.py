#!/usr/bin/env python3
"""آماده‌سازی زنجیرهٔ وریفای PDF مرداد ۱۴۰۳ (۱۰ آزمون رسیده از کاربر).

۱) نگاشت PDF→examId مطابق قرارداد آبان (عمران-محاسبات → civil-design)
۲) به‌روزرسانی db/official-exams.json: sourceFile → PDF رسمی، paperPages → /exams/<id>/pNN.jpg
۳) رندر ۳۰۰DPI همهٔ صفحات → scripts/ocr-pages/<id>/ (ورودی OCR) + public/exams/<id>/ (نمایشگر اپ)
"""
import json
import shutil
import subprocess
from pathlib import Path

import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parent.parent
UPLOAD = ROOT / "upload"
PUB = ROOT / "public" / "exams"
RENDER = ROOT / "scripts" / "ocr-pages"

PDF_MAP = {
    "1403-mordad-elec-execution": "برق-اجرا-مرداد-1403.pdf",
    "1403-mordad-elec-design": "برق-طراحی-مرداد-1403.pdf",
    "1403-mordad-elec-supervision": "برق-نظارت-مرداد-1403.pdf",
    "1403-mordad-traffic": "ترافیک-مرداد-1403.pdf",
    "1403-mordad-urban": "شهرسازی-مرداد-1403.pdf",
    "1403-mordad-civil-execution": "عمران-اجرا-مرداد-1403.pdf",
    "1403-mordad-civil-rehab": "عمران-بهسازی-مرداد-1403.pdf",
    "1403-mordad-civil-excavation": "عمران-گودبرداری-مرداد-1403.pdf",
    "1403-mordad-civil-design": "عمران-محاسبات-مرداد-1403.pdf",
    "1403-mordad-civil-supervision": "عمران-نظارت-مرداد-1403.pdf",
}

arch_path = ROOT / "db" / "official-exams.json"
arch = json.loads(arch_path.read_text(encoding="utf-8"))
exams = {e["id"]: e for e in arch["exams"]}

total_pages = 0
for eid, pdf_name in PDF_MAP.items():
    pdf_path = UPLOAD / pdf_name
    assert pdf_path.exists(), f"PDF یافت نشد: {pdf_path}"
    info = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True).stdout
    n = int([l.split()[1] for l in info.splitlines() if l.startswith("Pages")][0])
    ex = exams[eid]
    old_txt = ex["sourceFile"]
    ex["sourceFile"] = pdf_name
    ex["paperPages"] = [f"/exams/{eid}/p{i:02d}.jpg" for i in range(1, n + 1)]
    total_pages += n

    # رندر برای OCR و نمایشگر اپ
    pdf = pdfium.PdfDocument(str(pdf_path))
    for i in range(n):
        for dest in (RENDER / eid, PUB / eid):
            out = dest / f"p{i + 1:02d}.jpg"
            if out.exists() and out.stat().st_size > 20_000:
                continue
            dest.mkdir(parents=True, exist_ok=True)
            img = pdf[i].render(scale=300 / 72).to_pil()
            img.convert("RGB").save(out, "JPEG", quality=82)
    print(f"{eid}: {pdf_name} → {n} صفحه (قبلاً متن: {old_txt})")

arch_path.write_text(json.dumps(arch, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"\nOK — {len(PDF_MAP)} آزمون، {total_pages} صفحه؛ paperPages/sourceFile ثبت شد؛ رندر کامل.")
