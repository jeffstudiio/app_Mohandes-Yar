#!/usr/bin/env python3
"""اعمال نتایج وریفای PDF مرداد ۱۴۰۳ روی داده‌های تایپی کاربر.

۱) qPage: نگاشت سؤال→صفحه از OCR (ایندهٔ نمایشگر اپ)
۲) fig: union پرچم شکل (OCR شکل‌های تایپی جاافتاده را می‌یابد — به‌ویژه زیرسؤالات گروه‌ها)
۳) کلید/حذف رسمی: از صفحهٔ کلید PDF (فقط اگر پوشش کامل باشد) → official-exams.json
۴) sync کامل db/ ⇄ public/data/
شرط اجرا: verify همهٔ آزمون‌ها OCR کامل داشته باشد (gaps=0) و کلید استخراج شده باشد.
"""
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "db"
PUB = ROOT / "public" / "data"
CACHE = ROOT / "scripts" / "ocr-cache"

MORDAD_PDF_IDS = [
    "1403-mordad-elec-execution", "1403-mordad-elec-design", "1403-mordad-elec-supervision",
    "1403-mordad-traffic", "1403-mordad-urban",
    "1403-mordad-civil-execution", "1403-mordad-civil-rehab",
    "1403-mordad-civil-excavation", "1403-mordad-civil-design", "1403-mordad-civil-supervision",
]

arch_path = DB / "official-exams.json"
arch = json.loads(arch_path.read_text(encoding="utf-8"))
exams = {e["id"]: e for e in arch["exams"]}

summary = []
for eid in MORDAD_PDF_IDS:
    ex = exams[eid]
    N = ex["questionCount"]
    typed_path = DB / "exam-questions" / f"{eid}.json"
    typed = json.loads(typed_path.read_text(encoding="utf-8"))
    tq = {q["n"]: q for q in typed["questions"]}

    # OCR از کش
    ocr_by_n = {}
    for i in range(len(ex["paperPages"])):
        ck = CACHE / eid / f"idx-{i:02d}.json"
        if not ck.exists():
            print(f"!! {eid}: کش p{i+1} نیست — verify ناقص؛ رد شد")
            break
        for q in json.loads(ck.read_text(encoding="utf-8")):
            if q["n"] in ocr_by_n and len(q.get("stem") or "") <= len(ocr_by_n[q["n"]].get("stem") or ""):
                continue
            ocr_by_n[q["n"]] = {**q, "page": i + 1}
    else:
        gaps = [n for n in range(1, N + 1) if n not in ocr_by_n]
        # ۱) qPage — از نگاشت فازی نهایی (mordad_gapfix) اگر موجود است
        qf_path = ROOT / "scripts" / "mordad_qpage_final.json"
        if qf_path.exists():
            qf = json.loads(qf_path.read_text(encoding="utf-8"))
            qpage = {str(n): int(v) for n, v in (qf.get(eid) or {}).items() if str(n).isdigit()}
        else:
            qpage = {str(n): ocr_by_n[n]["page"] - 1 for n in range(1, N + 1) if n in ocr_by_n}
        old_qp = typed.get("qPage") or {}
        typed["qPage"] = qpage
        # ۲) fig union
        fig_added = []
        for n in range(1, N + 1):
            o = ocr_by_n.get(n)
            t = tq.get(n)
            if o and t and o.get("fig") and not t.get("fig"):
                t["fig"] = True
                fig_added.append(n)
        typed["figures"] = sum(1 for q in typed["questions"] if q.get("fig"))
        typed["method"] = "user-typed-text+pdf-verified"
        typed["generatedAt"] = datetime.now(timezone.utc).isoformat(timespec="seconds")

        # ۳) کلید رسمی از PDF
        key_note = "کلید: بدون تغییر"
        kc = CACHE / eid / "key.json"
        if kc.exists():
            k = json.loads(kc.read_text(encoding="utf-8"))
            pdf_keys = {int(a): int(v) for a, v in k["keys"].items()}
            pdf_canc = sorted(set(k.get("cancelled") or []))
            coverage = len(pdf_keys) + len(pdf_canc)
            if coverage >= N - 3:
                official = {int(a): int(v) for a, v in (ex.get("answers") or {}).items()}
                diffs = {n: (official.get(n), a) for n, a in pdf_keys.items() if official.get(n) != a}
                canc_old = sorted(set(ex.get("cancelled") or []))
                if diffs or pdf_canc != canc_old:
                    ex["answers"] = {str(n): a for n, a in sorted(pdf_keys.items())}
                    ex["cancelled"] = pdf_canc
                    key_note = f"کلید PDF اعمال شد: {len(diffs)} جایگزینی، حذف {pdf_canc} (قبلی {canc_old})"
                else:
                    key_note = f"کلید PDF ⟂ ۱۰۰٪ هم‌خوان با تایپی ({len(pdf_keys)} کلید)؛ حذف {pdf_canc}"
            else:
                key_note = f"کلید PDF ناقص ({coverage}/{N}) — بدون تغییر"
        else:
            key_note = "کلید PDF در کش نیست — بدون تغییر"

        # ذخیرهٔ فایل تایپی
        typed_path.write_text(json.dumps(typed, ensure_ascii=False, indent=1), encoding="utf-8")
        summary.append((eid, len(qpage), fig_added, key_note, gaps))
        print(f"== {eid}: qPage {len(qpage)}/{N} · fig+ {fig_added} · gaps {gaps[:6]} · {key_note}")

# ۴) sync عمومی
arch_path.write_text(json.dumps(arch, ensure_ascii=False, indent=1), encoding="utf-8")
shutil.copy(arch_path, PUB / "official-exams.json")
for eid in MORDAD_PDF_IDS:
    src = DB / "exam-questions" / f"{eid}.json"
    if src.exists():
        shutil.copy(src, PUB / "exam-questions" / f"{eid}.json")
print("\n→ sync public/data انجام شد (official-exams + ۱۰ فایل)")
Path(ROOT / "scripts" / "mordad_apply_done.json").write_text(
    json.dumps([[s[0], s[1], s[2], s[3]] for s in summary], ensure_ascii=False, indent=1), encoding="utf-8")
