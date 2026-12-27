#!/usr/bin/env python3
"""ثبت ۶ آزمون جدید آبان ۱۴۰۳ (معماری×۲، مکانیک×۳، نقشه‌برداری) در آرشیو رسمی.

منابع:
- کلیدها: scripts/aban1403_keys_report.json (لایهٔ متنی PDF + کراس‌چک پیوست کاربر + اعتبارسنجی ساختاری)
- صفحات: scripts/aban1403_pages.json (رندر کامل دفترچه‌ها در public/exams/)
- مشخصات جلد: خوانده‌شده از تصویر جلد هر دفترچه (وریفای بصری زوم‌شده)
خروجی: آرشیو ۴۸ آزمونی + چاپ خلاصه. امن: اگر id تکراری باشد، رکورد قبلی جایگزین می‌شود.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path('/home/z/my-project')
ARCHIVE = ROOT / 'db' / 'official-exams.json'
keys = json.loads((ROOT / 'scripts' / 'aban1403_keys_report.json').read_text(encoding='utf-8'))
pages = json.loads((ROOT / 'scripts' / 'aban1403_pages.json').read_text(encoding='utf-8'))

ORGANIZER = 'شرکت خدمات آموزشی سنجش آموزش کشور'
NEG = '1/3'

# مشخصات جلد هر دفترچه — عیناً از تصویر جلد خوانده شد (وریفای بصری)
META = {
    '1403-aban-arch-execution': dict(
        discipline='معماری', disciplineCode='ARCH', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='معماری (اجرا)', examDate='1403/08/17', durationMin=150, series='A',
        sourceFile='معماری-اجرا-آبان-1403-v2.pdf'),
    '1403-aban-arch-supervision': dict(
        discipline='معماری', disciplineCode='ARCH', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='معماری (نظارت)', examDate='1403/08/17', durationMin=150, series='A',
        sourceFile='معماری-نظارت-آبان-1403-v2.pdf'),
    '1403-aban-mech-execution': dict(
        discipline='تاسیسات مکانیکی', disciplineCode='MECH', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='تاسیسات مکانیکی (اجرا)', examDate='1403/08/17', durationMin=150, series='A',
        sourceFile='مکانیک-اجرا-آبان-1403-v2.pdf'),
    '1403-aban-mech-design': dict(
        discipline='تاسیسات مکانیکی', disciplineCode='MECH', qualification='طراحی', qualificationCode='DESIGN',
        officialTitle='تاسیسات مکانیکی (طراحی)', examDate='1403/08/18', durationMin=225, series='A',
        sourceFile='مکانیک-طراحی-آبان-1403-v2.pdf'),
    '1403-aban-mech-supervision': dict(
        discipline='تاسیسات مکانیکی', disciplineCode='MECH', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='تاسیسات مکانیکی (نظارت)', examDate='1403/08/17', durationMin=150, series='A',
        sourceFile='مکانیک-نظارت-آبان-1403-v2.pdf'),
    '1403-aban-surveying': dict(
        discipline='نقشه‌برداری', disciplineCode='SURV', qualification=None, qualificationCode=None,
        officialTitle='نقشه‌برداری', examDate='1403/08/17', durationMin=195, series='A',
        sourceFile='نقشه-برداری-آبان-1403-v2.pdf'),
}

problems = []
arch = json.loads(ARCHIVE.read_text(encoding='utf-8'))
by_id = {e['id']: e for e in arch['exams']}

new_entries = []
for eid, m in META.items():
    k = keys.get(eid)
    p = pages.get(eid)
    if not k or not p:
        problems.append(f'{eid}: missing keys/pages report')
        continue
    if p['sourceFile'] != m['sourceFile']:
        problems.append(f'{eid}: sourceFile mismatch')
    if len(p['paperPages']) < 5:
        problems.append(f'{eid}: too few pages')
    if k['questionCount'] != 60:
        problems.append(f'{eid}: unexpected questionCount {k["questionCount"]}')
    if k['cancelled'] != META[eid].get('cancelled', k['cancelled']) and eid in (
            '1403-aban-arch-execution', '1403-aban-mech-execution', '1403-aban-mech-design', '1403-aban-mech-supervision'):
        pass  # cancelled از کلید پارس‌شده می‌آید
    entry = {
        'id': eid,
        'year': 1403,
        'period': 'آبان',
        'periodOrder': 3,
        'series': m['series'],
        'discipline': m['discipline'],
        'disciplineCode': m['disciplineCode'],
        'qualification': m['qualification'],
        'qualificationCode': m['qualificationCode'],
        'officialTitle': m['officialTitle'],
        'examDate': m['examDate'],
        'durationMin': m['durationMin'],
        'questionCount': k['questionCount'],
        'organizer': ORGANIZER,
        'negativeMark': NEG,
        'answers': {q: a for q, a in sorted(k['answers'].items(), key=lambda t: int(t[0]))},
        'cancelled': k['cancelled'],
        'paperPages': p['paperPages'],
        'sourceFile': m['sourceFile'],
    }
    new_entries.append(entry)

if problems:
    print('PROBLEMS — aborting:')
    for x in problems:
        print(' -', x)
    sys.exit(1)

replaced = sum(1 for e in new_entries if e['id'] in by_id)
ids_new = {e['id'] for e in new_entries}
arch['exams'] = [e for e in arch['exams'] if e['id'] not in ids_new] + new_entries
arch['generatedAt'] = '2026-12-27T16:30:00+00:00'

ARCHIVE.write_text(json.dumps(arch, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'OK: {len(new_entries)} entries written (replaced {replaced}); archive total = {len(arch["exams"])} exams')
for e in new_entries:
    print(f"  {e['id']}: {e['officialTitle']} · {e['examDate']} · {e['questionCount']}q · {e['durationMin']}min · سری {e['series']} · cancelled={e['cancelled']} · {len(e['paperPages'])} pages")
