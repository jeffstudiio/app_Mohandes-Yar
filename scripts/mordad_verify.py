#!/usr/bin/env python3
"""زنجیرهٔ وریفای PDF رسمی مرداد ۱۴۰۳ در برابر متن تایپی کاربر.

حالت‌ها:
  transcribe  → رونویسی vision همهٔ صفحات باقی‌مانده (چک‌پوینت scripts/ocr-cache/<id>/idx-NN.json)
                فایل‌های تایپی کاربر دست‌نخورده می‌مانند (بدون merge).
  keys        → استخراج کلید رسمی از صفحهٔ کلید (آخرین صفحات) با پرامپت اختصاصی
                → scripts/ocr-cache/<id>/key.json
  verify      → مقایسهٔ کامل OCR ⇔ تایپی: تعداد، شماره‌ها، شباهت متن، گزینه‌ها، fig
                + کلید رسمی ⇔ official-exams.json + تکمیل qPage/fig در فایل تایپی
Usage:
  python3 scripts/mordad_verify.py transcribe --budget 540
  python3 scripts/mordad_verify.py keys
  python3 scripts/mordad_verify.py verify
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ocr_exam_questions import (  # noqa: E402
    EXAMS, UPLOAD, CACHE, call_vision, page_checkpoint, transcribe_page,
)

MORDAD_PDF_IDS = [
    "1403-mordad-elec-execution", "1403-mordad-elec-design", "1403-mordad-elec-supervision",
    "1403-mordad-traffic", "1403-mordad-urban",
    "1403-mordad-civil-execution", "1403-mordad-civil-rehab",
    "1403-mordad-civil-excavation", "1403-mordad-civil-design", "1403-mordad-civil-supervision",
]

KEY_PROMPT = """این صفحه از دفترچهٔ آزمون نظام مهندسی ایران است؛ اگر «جدول کلید سؤالات» (پاسخ‌های رسمی) در آن چاپ شده، کامل بخوان و فقط JSON برگردان:
{"keys": [{"n": 1, "a": 3}, {"n": 2, "a": 1}], "cancelled": [12, 30]}
قواعد سخت:
- n = شمارهٔ سؤال، a = پاسخ رسمی (۱ یا ۲ یا ۳ یا ۴؛ عدد لاتین در JSON).
- اگر پاسخِ سؤالی در جدول «حذف» درج شده، شماره‌اش را در cancelled بیاور و در keys نیاور.
- همهٔ سطرها و ستون‌های جدول را پوشش بده (دفترچه ۶۰ یا ۳۰ سؤال دارد).
- اگر در این صفحه جدول کلید نیست، خروجی فقط {"keys": [], "cancelled": []}
- هیچ توضیح اضافه ننویس؛ فقط JSON."""


def fa_to_int(s):
    FA = "۰۱۲۳۴۵۶۷۸۹"
    return int(str(s).translate(str.maketrans(FA, "0123456789")))


def parse_json_loose(content):
    c = content.strip()
    c = re.sub(r"^```(?:json)?\s*", "", c)
    c = re.sub(r"```\s*$", "", c).strip()
    c = re.sub(r'"n"\s*:\s*([۰-۹]+)', lambda m: '"n": %d' % fa_to_int(m.group(1)), c)
    c = re.sub(r'"a"\s*:\s*([۰-۹]+)', lambda m: '"a": %d' % fa_to_int(m.group(1)), c)
    c = re.sub(r'\[\s*([۰-۹][۰-۹،,\s]*)\]', lambda m: '[' + re.sub(r'[۰-۹]+', lambda x: str(fa_to_int(x.group())), m.group(1)) + ']', c)
    return json.loads(c)


def key_checkpoint(eid):
    return CACHE / eid / "key.json"


def extract_keys_for(eid, workers_max_pages=3):
    """کلید رسمی از آخرین صفحات دفترچه (حداکثر ۳ صفحهٔ آخر تا یافتن جدول کلید)."""
    ex = EXAMS[eid]
    n_pages = len(ex["paperPages"])
    if key_checkpoint(eid).exists():
        return json.loads(key_checkpoint(eid).read_text(encoding="utf-8")), True
    best = None
    for back in range(min(workers_max_pages, n_pages)):
        idx = n_pages - 1 - back
        img = Path("/home/z/my-project/scripts/ocr-pages") / eid / f"p{idx + 1:02d}.jpg"
        if not img.exists():
            continue
        tmp = img.with_suffix(".keyresp.json")
        for attempt in range(4):
            try:
                r = __import__("subprocess").run(
                    ["z-ai", "vision", "-p", KEY_PROMPT, "-i", str(img), "-o", str(tmp)],
                    capture_output=True, text=True, timeout=420)
                if r.returncode != 0 or not tmp.exists():
                    blob = (r.stderr or "")[-200:]
                    if "429" in blob:
                        time.sleep(30 * (attempt + 1)); continue
                    raise RuntimeError(f"rc={r.returncode} {blob}")
                d = json.loads(tmp.read_text(encoding="utf-8"))
                data = parse_json_loose(d["choices"][0]["message"]["content"])
                keys = {int(k["n"]): int(k["a"]) for k in data.get("keys", []) if 1 <= int(k["a"]) <= 4 and int(k["a"]) >= 1}
                cancelled = sorted({int(c) for c in data.get("cancelled", [])})
                if best is None or len(keys) > len(best.get("keys", {})):
                    best = {"keys": keys, "cancelled": cancelled, "keyPage": idx + 1}
                if len(keys) >= ex["questionCount"] - 3:
                    break
            except Exception as e:  # noqa: BLE001
                sys.stderr.write(f"[key retry {attempt + 1}] {eid} p{idx + 1}: {e}\n")
                time.sleep(8 * (attempt + 1))
        if best and len(best["keys"]) >= ex["questionCount"] - 3:
            break
    if best is None:
        return None, False
    ck = key_checkpoint(eid)
    tmp2 = ck.with_suffix(".tmp.json")
    tmp2.write_text(json.dumps(best, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp2.rename(ck)
    return best, False


def cmd_transcribe(budget):
    deadline = time.time() + budget
    for eid in MORDAD_PDF_IDS:
        ex = EXAMS[eid]
        pdf_path = UPLOAD / ex["sourceFile"]
        n = len(ex["paperPages"])
        pending = [i for i in range(n) if not page_checkpoint(eid, i).exists()]
        if not pending:
            continue
        print(f"== {eid}: {len(pending)}/{n} صفحه باقی", flush=True)
        for i in pending:
            if time.time() > deadline:
                print("BUDGET-UP"); return
            try:
                idx, qs, cached = transcribe_page(eid, pdf_path, i, deadline)
                ns = [q["n"] for q in qs]
                head = "cache" if cached else f"{len(qs)}سؤال"
                print(f"  p{idx + 1:02d}: {head} {ns if ns else ''}", flush=True)
            except Exception as e:  # noqa: BLE001
                sys.stderr.write(f"  FAIL p{i + 1:02d}: {e}\n")
    print("TRANSCRIBE-ROUND-DONE" if all(
        page_checkpoint(e, i).exists()
        for e in MORDAD_PDF_IDS for i in range(len(EXAMS[e]["paperPages"]))
    ) else "TRANSCRIBE-PARTIAL")


def cmd_keys():
    for eid in MORDAD_PDF_IDS:
        best, cached = extract_keys_for(eid)
        if best is None:
            print(f"{eid}: کلید یافت نشد!")
        else:
            print(f"{eid}: {len(best['keys'])} کلید از p{best['keyPage']} · حذف: {best['cancelled']} {'(cache)' if cached else ''}")


def cmd_verify():
    from difflib import SequenceMatcher

    def norm(t):
        t = re.sub(r"[۰-۹0-9]+", "N", t or "")
        t = re.sub(r"[\s‌\-–—:؛،.()«»؟?!\"'+/\\]+", "", t)
        return t

    report = {}
    for eid in MORDAD_PDF_IDS:
        ex = EXAMS[eid]
        N = ex["questionCount"]
        typed_path = Path(f"/home/z/my-project/db/exam-questions/{eid}.json")
        typed = json.loads(typed_path.read_text(encoding="utf-8"))
        tq = {q["n"]: q for q in typed["questions"]}
        # OCR از کش
        ocr = []
        for i in range(len(ex["paperPages"])):
            ck = page_checkpoint(eid, i)
            if ck.exists():
                for q in json.loads(ck.read_text(encoding="utf-8")):
                    ocr.append({**q, "page": i + 1})
        ocr_by_n = {}
        for q in ocr:
            if q["n"] not in ocr_by_n or len(q.get("stem") or "") > len(ocr_by_n[q["n"]].get("stem") or ""):
                ocr_by_n[q["n"]] = q
        issues, fixes = [], []
        # ۱) تعداد
        if len(typed["questions"]) != N:
            issues.append(f"typedCount={len(typed['questions'])}!={N}")
        printed = sorted(ocr_by_n)
        gaps = [n for n in range(1, N + 1) if n not in ocr_by_n]
        # ۲) مقایسهٔ سؤال‌به‌سؤال
        low_sim, opt_mismatch, fig_new = [], [], []
        qpage = {}
        for n in range(1, N + 1):
            t = tq.get(n)
            o = ocr_by_n.get(n)
            if t is None:
                issues.append(f"q{n}: در فایل تایپی نیست"); continue
            if o is None:
                continue
            qpage[str(n)] = o["page"] - 1
            s = SequenceMatcher(None, norm(t["stem"]), norm(o["stem"])).ratio()
            if s < 0.55:
                low_sim.append((n, round(s, 2)))
            if len(o.get("opts") or []) != 4 and not o.get("fig"):
                opt_mismatch.append((n, len(o.get("opts") or [])))
            if o.get("fig") and not t.get("fig"):
                fig_new.append(n)
        # ۳) کلید رسمی ⇔ answers
        kc = key_checkpoint(eid)
        key_diff, key_src = [], None
        if kc.exists():
            k = json.loads(kc.read_text(encoding="utf-8"))
            key_src = k.get("keyPage")
            official = {int(a): int(v) for a, v in (ex.get("answers") or {}).items()}
            for n, a in k["keys"].items():
                if n in official and official[n] != a:
                    key_diff.append((n, official[n], a))
            canc_pdf = set(k.get("cancelled") or [])
            canc_cur = set(ex.get("cancelled") or [])
            if canc_pdf != canc_cur:
                issues.append(f"cancelled: pdf={sorted(canc_pdf)} cur={sorted(canc_cur)}")
        else:
            issues.append("کلید PDF در کش نیست")
        report[eid] = dict(ocrQ=len(ocr_by_n), typedQ=len(typed["questions"]), N=N,
                           gaps=gaps[:8], lowSim=low_sim[:8], optMiss=opt_mismatch[:6],
                           figNew=fig_new[:10], keyDiff=key_diff[:10], keyPage=key_src,
                           qpage_filled=len(qpage), issues=issues)
        print(f"== {eid}: OCR {len(ocr_by_n)}/{N} · تایپی {len(typed['questions'])} · کلید p{key_src} · diff کلید {len(key_diff)} · شباهت‌کم {len(low_sim)} · fig جدید {len(fig_new)} · qPage {len(qpage)}")
        if issues:
            print(f"   issues: {issues}")
    Path("/home/z/my-project/scripts/mordad_verify_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n→ گزارش کامل: scripts/mordad_verify_report.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["transcribe", "keys", "verify"])
    ap.add_argument("--budget", type=int, default=540)
    a = ap.parse_args()
    if a.mode == "transcribe":
        cmd_transcribe(a.budget)
    elif a.mode == "keys":
        cmd_keys()
    else:
        cmd_verify()


if __name__ == "__main__":
    main()
