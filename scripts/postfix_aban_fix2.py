#!/usr/bin/env python3
# postfix آبان — دستهٔ دوم: بازسازی q1 معماری-اجرا و q14 نظارت معماری بر اساس تصاویر دفترچه
import json
import pathlib

CACHE = pathlib.Path("scripts/ocr-cache")
PERSIAN_DIGITS = "\u06f1\u06f2\u06f3\u06f4"  # ۱۲۳۴


def load_page(eid: str, idx: int) -> list:
    return json.loads((CACHE / eid / f"idx-{idx:02d}.json").read_text(encoding="utf-8"))


def save_page(eid: str, idx: int, qs: list) -> None:
    (CACHE / eid / f"idx-{idx:02d}.json").write_text(
        json.dumps(qs, ensure_ascii=False, indent=1), encoding="utf-8")


def fix_arch_execution() -> None:
    """q1 (p02): ۸ گزینه → تعاریف A-D داخل صورت + ۴ گزینهٔ ترکیبی (تصویر صفحهٔ ۱ دفترچه)"""
    eid = "1403-aban-arch-execution"
    qs = load_page(eid, 1)
    q = next(x for x in qs if x["n"] == 1)
    assert len(q["opts"]) == 8, f"انتظار ۸ گزینه: {len(q['opts'])}"
    defs, combos = q["opts"][:4], q["opts"][4:]
    assert all(s[1:2] == "-" for s in defs), defs
    assert all(s[0] in PERSIAN_DIGITS and s[1] == ")" for s in combos), combos
    q["stem"] = q["stem"].strip() + "\n" + "\n".join(s.strip() for s in defs)
    q["opts"] = [s[2:].strip() for s in combos]
    q["fig"] = False
    save_page(eid, 1, qs)
    print(f"OK {eid}: q1 → صورت+تعاریف A-D + ۴ ترکیبی: {q['opts']}")


def fix_arch_supervision() -> None:
    """q14 (p05): ۵ گزینه → فهرست صنایع داخل صورت + ۴ ترتیب خطر (تصویر صفحهٔ ۲ دفترچه)"""
    eid = "1403-aban-arch-supervision"
    qs = load_page(eid, 4)
    q = next(x for x in qs if x["n"] == 14)
    assert len(q["opts"]) == 5, f"انتظار ۵ گزینه: {len(q['opts'])}"
    industries, orders = q["opts"][0], q["opts"][1:]
    q["stem"] = q["stem"].strip() + "\n- " + industries.strip()
    q["opts"] = [s.strip() for s in orders]
    q["fig"] = False
    save_page(eid, 4, qs)
    print(f"OK {eid}: q14 → صورت+فهرست صنایع + ۴ ترتیب خطر")


if __name__ == "__main__":
    fix_arch_execution()
    fix_arch_supervision()
