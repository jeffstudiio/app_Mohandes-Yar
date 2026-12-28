#!/usr/bin/env python3
# postfix آبان ۱۴۰۳: ترمیم چک‌پوینت‌های OCR چهار آزمون مشکل‌دار بر اساس تصاویر واقعی دفترچه
# الگوها: (۱) آیتم‌های «مسئله» بدون گزینه که OCR جدا کرده (ادغام در صورت سؤال بعدی)
#         (۲) آیتم‌های ساختگی OCR (صفحهٔ فقط-مسئله) (۳) گزینه‌های چسبیده در stem/opts
# مبنای شماره‌گذاری: ترتیب فیزیکی دفترچه (= شماره‌گذاری کلید رسمی؛ تصاویر p10-p19 تأیید کرد)
import json
import pathlib
import sys

CACHE = pathlib.Path("scripts/ocr-cache")
DB = pathlib.Path("db/official-exams.json")


def load_page(eid: str, idx: int) -> list:
    p = CACHE / eid / f"idx-{idx:02d}.json"
    return json.loads(p.read_text(encoding="utf-8"))


def save_page(eid: str, idx: int, qs: list) -> None:
    p = CACHE / eid / f"idx-{idx:02d}.json"
    p.write_text(json.dumps(qs, ensure_ascii=False, indent=1), encoding="utf-8")


def merge_preamble(page_qs: list, pre_item: dict, target_n: int) -> None:
    """پیش‌عبارت (مسئله) را در صورت سؤال هدف ادغام می‌کند و پرچم شکل را منتقل می‌کند."""
    tgt = next(q for q in page_qs if q["n"] == target_n)
    tgt["stem"] = pre_item["stem"].strip() + "\n" + tgt["stem"].strip()
    if pre_item.get("fig"):
        tgt["fig"] = True


def fix_elec_design() -> None:
    eid = "1403-aban-elec-design"
    # p06 (idx-05): مسئلهٔ ترانسفورماتور روغنی (opts=0) → ادغام در q13
    qs = load_page(eid, 5)
    pre = next(q for q in qs if q["n"] == 12 and len(q.get("opts") or []) == 0)
    qs.remove(pre)
    merge_preamble(qs, pre, 13)
    save_page(eid, 5, qs)

    # p07 (idx-06): مسئلهٔ فضای اداری (n=17, opts=0, fig) → ادغام در q17 واقعی
    qs = load_page(eid, 6)
    pre = next(q for q in qs if q["n"] == 17 and len(q.get("opts") or []) == 0)
    qs.remove(pre)
    merge_preamble(qs, pre, 17)
    save_page(eid, 6, qs)

    # p08 (idx-07): مسئلهٔ مسکونی ۵ طبقه (n=19, opts=0, fig) → ادغام در q20
    qs = load_page(eid, 7)
    pre = next(q for q in qs if q["n"] == 19 and len(q.get("opts") or []) == 0)
    qs.remove(pre)
    merge_preamble(qs, pre, 20)
    save_page(eid, 7, qs)

    # p09 (idx-08): مسئلهٔ P1 سه‌شکلی (n=31, opts=0, fig) → ادغام در q32
    qs = load_page(eid, 8)
    pre = next(q for q in qs if q["n"] == 31 and len(q.get("opts") or []) == 0)
    qs.remove(pre)
    merge_preamble(qs, pre, 32)
    save_page(eid, 8, qs)

    # p15 (idx-14): صفحهٔ فقط-مسئلهٔ Load Factor (سؤالات ۴۷-۵۰ در صفحهٔ بعدی‌اند)
    qs15 = load_page(eid, 14)
    pre = next(q for q in qs15 if q["n"] == 101)
    qs15.remove(pre)
    assert len(qs15) == 0, f"p15 باید خالی شود: {len(qs15)}"
    save_page(eid, 14, qs15)
    qs16 = load_page(eid, 15)
    merge_preamble(qs16, pre, 47)
    save_page(eid, 15, qs16)

    # p17 (idx-16): مسئلهٔ دیاگرام ۳ واحد (n=53 با opts ساختگی) → ادغام در q53 واقعی (n=54)
    qs = load_page(eid, 16)
    pre = next(q for q in qs if q["n"] == 53)
    qs.remove(pre)
    merge_preamble(qs, pre, 54)
    save_page(eid, 16, qs)
    print(f"OK {eid}: ۶ آیتم اضافی حذف/ادغام شد (۶۶ → ۶۰)")


def fix_elec_execution() -> None:
    """q10 (p04): ۶ گزینه → صورت + دو شرط + ۴ گزینهٔ عددی (مطابق تصویر صفحهٔ ۳ دفترچه)"""
    eid = "1403-aban-elec-execution"
    qs = load_page(eid, 3)
    q = next(x for x in qs if x["n"] == 10)
    assert len(q["opts"]) == 6, f"انتظار ۶ گزینه: {len(q['opts'])}"
    q["stem"] = (
        "حداقل ارتفاع نصب چراغ‌های دیواری در دیوارهای جداکننده ثابت (دیوارهای پیرامونی استخر) "
        "با توجه به شرایط زیر چند متر می‌باشد؟\n"
        "- چراغ‌ها از طریق منابع SELV با حداکثر ولتاژ متناسب ۱۲ ولت (AC) و یا ولتاژ مستقیم ۳۰ ولت "
        "(DC) بدون تموج، تغذیه می‌گردند.\n"
        "- ارتفاع نصب چراغ‌ها در چهار دیوار پیرامونی استخر یکسان می‌باشد."
    )
    q["opts"] = ["۲", "۳", "۲.۵", "محدودیتی در این خصوص وجود ندارد."]
    q["fig"] = True
    save_page(eid, 3, qs)
    print(f"OK {eid}: q10 بازسازی شد (۶ گزینه → صورت+شرایط+۴ گزینه)")


def fix_urban() -> None:
    """q31 (p11): stem-چسبیده → صورت (با فهرست موارد) + ۴ گزینهٔ شماره‌دار"""
    eid = "1403-aban-urban"
    qs = load_page(eid, 10)
    q = next(x for x in qs if x["n"] == 31)
    assert len(q.get("opts") or []) == 0, "q31 باید بدون گزینه باشد"
    lines = q["stem"].split("\n")
    stem_lines, opt_lines = [], []
    # تشخیص گزینهٔ شماره‌دار با منطق codepoint (مقاوم به به‌هم‌ریختگی RTL در سورس)
    PERSIAN_DIGITS = "\u06f1\u06f2\u06f3\u06f4"  # ۱۲۳۴
    for ln in lines:
        s = ln.strip()
        if len(s) >= 2 and s[0] in PERSIAN_DIGITS and s[1] == ")":
            opt_lines.append(s)
        else:
            stem_lines.append(ln)
    assert len(opt_lines) == 4, f"انتظار ۴ گزینهٔ شماره‌دار: {len(opt_lines)}"
    q["stem"] = "\n".join(stem_lines).strip()
    q["opts"] = [ln[2:].strip() for ln in opt_lines]
    save_page(eid, 10, qs)
    print(f"OK {eid}: q31 بازسازی شد (stem-چسبیده → صورت + ۴ گزینه)")


def fix_civil_excavation() -> None:
    """q20 (p07): ۸ گزینه → آیتم‌های الف/ب/ج/د داخل صورت + ۴ گزینهٔ ترکیبی (قرارداد خرداد)"""
    eid = "1403-aban-civil-excavation"
    qs = load_page(eid, 6)
    q = next(x for x in qs if x["n"] == 20)
    assert len(q["opts"]) == 8, f"انتظار ۸ گزینه: {len(q['opts'])}"
    items, combos = q["opts"][:4], q["opts"][4:]
    # حروف الف/ب/ج/د با codepoint: الف=\u0627\u0644\u0641، ب=\u0628، ج=\u062c، د=\u062f
    AR_PREFIX = ("\u0627\u0644\u0641", "\u0628", "\u062c", "\u062f")
    assert all(s.startswith(p + ")") for s, p in zip(items, AR_PREFIX)), items
    PERSIAN_DIGITS = "\u06f1\u06f2\u06f3\u06f4"
    assert all(s[0] in PERSIAN_DIGITS and s[1] == ")" for s in combos), combos
    q["stem"] = q["stem"].strip() + "\n" + "\n".join(s.strip() for s in items)
    q["opts"] = [s[2:].strip() for s in combos]
    save_page(eid, 6, qs)
    print(f"OK {eid}: q20 بازسازی شد (۸ گزینه → صورت+آیتم‌ها+۴ ترکیبی)")


def main() -> None:
    only = sys.argv[1] if len(sys.argv) > 1 else None
    jobs = {
        "elec-design": fix_elec_design,
        "elec-execution": fix_elec_execution,
        "urban": fix_urban,
        "civil-excavation": fix_civil_excavation,
    }
    for name, fn in jobs.items():
        if only and name != only:
            continue
        fn()


if __name__ == "__main__":
    main()
