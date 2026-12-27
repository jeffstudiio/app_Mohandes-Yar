# -*- coding: utf-8 -*-
"""پست‌فیکس نهایی آزمون‌های دی ۱۴۰۴ — هم‌ترازی با فرمت خرداد:
۱) حذف پیشوند شمارهٔ چاپی از ابتدای صورت سؤال‌ها (خرداد این پیشوند را ندارد؛
   سه مورد غلط شناخته‌شده: civil-execution ۱۱۱-۱۱۷، mech-execution ۳۳-۳۵،
   mech-supervision ۳۱-۳۲ — بقیهٔ پیشوندها هم برای یک‌دستی حذف می‌شوند).
۲) بازسازی q23/q24 نظارت مکانیک از روی تصویر صفحهٔ ۵ دفترچه (متن‌های ادغام‌شدهٔ خراب).
۳) اصلاح غلط‌های تایپی تأییدشدهٔ q22 نظارت مکانیک (تولت→توالت، نسب/نسبت→نصب).
هر دو نسخهٔ db/exam-questions و public/data/exam-questions به‌روز می‌شوند.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "db" / "exam-questions"
PUB = ROOT / "public" / "data" / "exam-questions"

PREFIX = re.compile(r"^\s*\d{1,3}\s*[-–]\s*")

MS_STEM23 = "برای اجرای لوله فاضلاب کدام‌یک از موارد زیر نصب سیفون لازم است؟ الف) توالت غربی ب) علم فاضلاب پ) کفشوی"
MS_OPTS23 = ["ب و پ", "الف و ب", "فقط ب", "الف، ب و پ"]
MS_STEM24 = ("کدام روش جلوگیری از برگشت جریان امکان محافظت در برابر آلودگی ظاهری و غیربهداشتی "
             "را برای فشار معکوس و مکش سیفونی فراهم می‌کند؟ الف) فاصله هوایی ب) شیر یکطرفهٔ دو تایی "
             "پ) خلاشکن آتمسفری ت) خلاشکن فشاری")
MS_OPTS24 = ["پ و ت", "فقط ب", "فقط الف", "الف، ب، پ و ت"]


def fix_questions(exam_id: str, questions):
    n_prefix = 0
    n_ms = 0
    for q in questions:
        # ۱) حذف پیشوند شمارهٔ چاپی
        new_stem = PREFIX.sub("", q["stem"])
        if new_stem != q["stem"]:
            q["stem"] = new_stem
            n_prefix += 1
        # ۲و۳) fixes ویژهٔ نظارت مکانیک — فقط همین آزمون (متن خراب ادغام اکثریت)
        if exam_id != "1404-dey-mech-supervision":
            continue
        if q["n"] == 22:
            if "تولت" in q["stem"]:
                q["stem"] = q["stem"].replace("تولت", "توالت")
                n_ms += 1
            for k, o in enumerate(q["opts"]):
                o2 = o.replace("نسبت هواکش", "نصب هواکش").replace("نسب هواکش", "نصب هواکش")
                if o2 != o:
                    q["opts"][k] = o2
                    n_ms += 1
        elif q["n"] == 23 and q["opts"] != MS_OPTS23:
            q["stem"] = MS_STEM23
            q["opts"] = list(MS_OPTS23)
            n_ms += 1
        elif q["n"] == 24 and q["opts"] != MS_OPTS24:
            q["stem"] = MS_STEM24
            q["opts"] = list(MS_OPTS24)
            n_ms += 1
    return n_prefix, n_ms


def main():
    files = sorted(DB.glob("1404-dey-*.json"))
    tot_p = tot_m = 0
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        np_, nm = fix_questions(f.stem, data["questions"])
        if np_ or nm:
            f.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            pub = PUB / f.name
            if pub.exists():
                pub.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"FIXED {f.name}: prefix-stripped={np_}, ms-fixes={nm}")
            tot_p += np_
            tot_m += nm
    print(f"=== total prefix-stripped: {tot_p} | mech-supervision fixes: {tot_m}")


if __name__ == "__main__":
    main()
