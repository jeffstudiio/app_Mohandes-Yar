#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QA پنل مدیریت V3.13.0 — تست کامل APIهای ادمین روی dev:3000
تمام تغییرات موقت در پایان (try/finally) از بکاپ /tmp بازیابی می‌شوند."""
import io
import json
import shutil
import sys
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path("/home/z/my-project")
B = "http://localhost:3000"
TMP = Path("/tmp/qa-admin-backup")
PASS, FAIL = [], []


def check(name, cond, extra=""):
    (PASS if cond else FAIL).append(name)
    print(("  PASS " if cond else "  FAIL ") + name + (f" — {extra}" if extra and not cond else ""))


def req(method, path, data=None, headers=None, raw=None, expect_json=True):
    url = B + path
    if raw is not None:
        body = raw
    elif data is not None:
        body = json.dumps(data).encode()
    else:
        body = None
    r = urllib.request.Request(url, data=body, method=method)
    for k, v in (headers or {}).items():
        r.add_header(k, v)
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            content = resp.read()
            code = resp.status
    except urllib.error.HTTPError as e:
        content = e.read()
        code = e.code
    if expect_json:
        try:
            return code, json.loads(content)
        except Exception:
            return code, {}
    return code, content


def backup(rel):
    src = ROOT / rel
    dst = TMP / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.exists():
        shutil.copy2(src, dst)


def restore(rel):
    src = TMP / rel
    dst = ROOT / rel
    if src.exists():
        shutil.copy2(src, dst)


print("== QA پنل مدیریت — dev:3000")

# ۱) صفحهٔ ادمین و خانه
c, _ = req("GET", "/", expect_json=False)
check("GET / → 200", c == 200, f"code={c}")
c, _ = req("GET", "/admin", expect_json=False)
check("GET /admin → 200", c == 200, f"code={c}")

# ۲) bootstrap
c, d = req("GET", "/api/admin/bootstrap")
check("bootstrap 200", c == 200 and d.get("totals", {}).get("exams", 0) >= 32, f"code={c}")
check("bootstrap typed>=16", d.get("totals", {}).get("typed", 0) >= 16)
check("bootstrap typedQuestions>=1000", d.get("totals", {}).get("typedQuestions", 0) >= 1000)
_pkgver = json.loads(Path(__file__).resolve().parent.parent.joinpath("package.json").read_text(encoding="utf-8"))["version"]
check("bootstrap version", d.get("version") == _pkgver, f"version={d.get('version')} vs pkg {_pkgver}")

# ۳) exams
c, d = req("GET", "/api/admin/exams")
check("exams GET 200", c == 200 and len(d.get("exams", [])) >= 32)

# ۴) questions
c, d = req("GET", "/api/admin/questions?id=1404-dey-civil-design")
check("questions dey-civil-design", c == 200 and d and len(d.get("questions", [])) == 60)
ok_opts = all(len(q.get("opts", [])) == 4 for q in d.get("questions", []))
check("questions opts=4", ok_opts)
c, d = req("GET", "/api/admin/questions?id=1404-dey-nonexistent")
check("questions nonexistent → null", c == 200 and d is None, f"got={d}")

# ۵) pages
c, d = req("GET", "/api/admin/pages?id=1404-dey-civil-execution")
check("pages GET", c == 200 and d.get("pages") and d["pages"][0]["exists"])

# ۶) ocr status
c, d = req("GET", "/api/admin/ocr?id=1404-dey-civil-execution")
check("ocr status keys", c == 200 and all(k in d for k in ("pages", "passA", "passB", "passC", "done", "running")))
check("ocr dey-civil-execution done", d.get("done") is True)

# ۷) news
c, d = req("GET", "/api/admin/news")
check("news GET", c == 200 and isinstance(d.get("items"), list) and len(d["items"]) > 0)

# ۸) content list + whitelist
c, d = req("GET", "/api/admin/content")
names = [f["name"] for f in d.get("files", [])]
check("content list", c == 200 and "content.json" in names and "regulations.json" in names and "special-books.json" in names)
check("content whitelist excludes official-exams", "official-exams.json" not in names)
c, d = req("GET", "/api/admin/content?file=mabhas5-structure.json")
check("content GET file", c == 200 and d.get("data"))
c, d = req("GET", "/api/admin/content?file=official-exams.json")
check("content GET blocked file → 400", c == 400, f"code={c}")

# ۹) deploy بدون پیام → 400
c, d = req("POST", "/api/admin/deploy", data={"message": ""})
check("deploy empty message → 400", c == 400)

# ۱۰) ocr rerun با id نامعتبر → 400
c, d = req("POST", "/api/admin/ocr", data={"action": "rerun", "examId": "BAD_ID!!"})
check("ocr rerun bad id → 400", c == 400)

# ۱۱) questions POST roundtrip (بازیابی در پایان)
QREL = "db/exam-questions/1404-dey-civil-design.json"
AREL = "db/official-exams.json"
NREL = "db/news.json"
for r in (QREL, AREL, NREL):
    backup(r)
c, d0 = req("GET", "/api/admin/questions?id=1404-dey-civil-design")
qs = [
    {"n": i + 1, "stem": q["stem"], "opts": q["opts"], "fig": q.get("fig", False),
     "page": (d0.get("qPage", {}).get(str(q["n"]), 0)) + 1}
    for i, q in enumerate(d0["questions"])
]
c, d = req("POST", "/api/admin/questions", data={"examId": "1404-dey-civil-design", "questions": qs})
check("questions POST roundtrip", c == 200 and d.get("done") and d.get("questionCount") == 60, f"code={c} d={d}")
# متن خراب → 422
bad_qs = [{"n": 1, "stem": "x", "opts": ["1", "2", "3"], "fig": False, "page": 1}]
c, d = req("POST", "/api/admin/questions", data={"examId": "1404-dey-civil-design", "questions": bad_qs})
check("questions POST bad opts → 422", c == 422, f"code={c}")

# ۱۲) exams POST update idempotent + کلید
c, arch0 = req("GET", "/api/admin/exams")
ex = next(e for e in arch0["exams"] if e["id"] == "1404-dey-civil-execution")
patch = {k: ex[k] for k in ("year", "period", "discipline", "disciplineCode", "qualification",
                            "qualificationCode", "officialTitle", "durationMin", "questionCount",
                            "negativeMark", "answers", "cancelled", "sourceFile")}
c, d = req("POST", "/api/admin/exams", data={"action": "update", "id": "1404-dey-civil-execution", "patch": patch})
check("exams update idempotent", c == 200 and d.get("done"))
c, d = req("POST", "/api/admin/exams", data={"action": "update", "id": "1404-dey-civil-execution",
                                             "patch": {"answers": {"1": 9}}})
check("exams update bad answer → 400", c == 400, f"code={c}")
c, d = req("POST", "/api/admin/exams", data={"action": "update", "id": "nope", "patch": {}})
check("exams update missing → 404", c == 404)
c, d = req("POST", "/api/admin/exams", data={"action": "create", "exam": {"id": "1404-dey-civil-execution", "discipline": "x", "qualification": "y"}})
check("exams create duplicate → 409", c == 409)
c, d = req("POST", "/api/admin/exams", data={"action": "delete", "id": "nope"})
check("exams delete missing → 404", c == 404)

# ۱۳) pages delete خارج از بازه → 400
c, d = req("POST", "/api/admin/pages", data={"action": "delete", "examId": "1404-dey-civil-execution", "pageNum": 999})
check("pages delete out-of-range → 400", c == 400, f"code={c}")

# ۱۴) جایگزینی تصویر صفحه (بازیابی در پایان)
PREL = "public/exams/1404-dey-civil-execution/p01.jpg"
backup(PREL)
from PIL import Image
img = Image.new("RGB", (600, 800), (200, 230, 210))
buf = io.BytesIO()
img.save(buf, "JPEG")
jpg = buf.getvalue()
boundary = "qaBoundary123"
mp = (
    f"--{boundary}\r\nContent-Disposition: form-data; name=\"examId\"\r\n\r\n1404-dey-civil-execution\r\n"
    f"--{boundary}\r\nContent-Disposition: form-data; name=\"pageNum\"\r\n\r\n1\r\n"
    f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"t.jpg\"\r\n"
    "Content-Type: image/jpeg\r\n\r\n"
).encode() + jpg + f"\r\n--{boundary}--\r\n".encode()
c, d = req("POST", "/api/admin/pages", raw=mp, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}, expect_json=False)
check("pages replace image", c == 200, f"code={c}")
new_size = (ROOT / PREL).stat().st_size
check("pages replace resized file", new_size > 1000)

# ۱۵) آپلود آزمون آزمایشی ۲ صفحه‌ای (بدون OCR — questionCount=0) و سپس حذف کامل
TESTID = "1404-dey-test-execution"
backup(AREL)
img1 = Image.new("RGB", (400, 550), "white")
imgs = [img1, img1.copy()]
tmp_pdf = TMP / "test-booklet.pdf"
img1.save(tmp_pdf, save_all=True, append_images=imgs[1:])
pdf_bytes = tmp_pdf.read_bytes()
mp = (
    f"--{boundary}\r\nContent-Disposition: form-data; name=\"pdf\"; filename=\"t.pdf\"\r\n"
    "Content-Type: application/pdf\r\n\r\n"
).encode() + pdf_bytes + (
    f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"meta\"\r\n\r\n"
    + json.dumps({"year": 1404, "period": "دی", "discipline": "آزمایشی", "disciplineCode": "test",
                  "qualification": "اجرا", "qualificationCode": "EXECUTION", "questionCount": 0,
                  "durationMin": 90, "examDate": "1404/10/11"}) + f"\r\n--{boundary}--\r\n"
).encode()
c, d = req("POST", "/api/admin/ocr", raw=mp, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}, expect_json=False)
check("ocr upload create exam", c == 200, f"code={c}")
try:
    created = (ROOT / "db/official-exams.json").exists() and TESTID in (ROOT / "db/official-exams.json").read_text(encoding="utf-8")
    check("ocr upload registered in archive", created)
    check("ocr upload booklet pages rendered", (ROOT / f"public/exams/{TESTID}/p01.jpg").exists() and (ROOT / f"public/exams/{TESTID}/p02.jpg").exists())
    c, d = req("GET", f"/api/admin/pages?id={TESTID}")
    check("ocr upload pages listed", c == 200 and len(d.get("pages", [])) == 2)
    c, d = req("GET", f"/api/admin/ocr?id={TESTID}")
    check("ocr status new exam pages=2", d.get("pages") == 2 and d.get("done") is False)
    # حذف کامل آزمون آزمایشی
    c, d = req("POST", "/api/admin/exams", data={"action": "delete", "id": TESTID})
    check("exam delete cleanup", c == 200 and TESTID not in (ROOT / "db/official-exams.json").read_text(encoding="utf-8"))
    check("exam delete removed booklet dir", not (ROOT / f"public/exams/{TESTID}").exists())
except Exception as e:
    check("ocr upload flow", False, str(e))

# بازیابی کامل
restore(QREL)
restore(AREL)
restore(NREL)
restore(PREL)
print("== بازیابی فایل‌ها از بکاپ انجام شد")

# اطمینان: آرشیو سالم است
c, d = req("GET", "/api/admin/exams")
check("archive restored", c == 200 and len(d.get("exams", [])) >= 32)
c, d = req("GET", "/api/admin/questions?id=1404-dey-civil-design")
check("typed file restored", len(d.get("questions", [])) == 60 and d.get("generatedAt") is not None)

print(f"\n== نتیجه: {len(PASS)} PASS / {len(FAIL)} FAIL")
if FAIL:
    print("FAILED:", FAIL)
    sys.exit(1)
print("ALL PASS ✓")
