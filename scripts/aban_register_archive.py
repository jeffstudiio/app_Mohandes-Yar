#!/usr/bin/env python3
"""ثبت ۱۰ آزمون آبان ۱۴۰۳ در آرشیو رسمی (db/official-exams.json).

منابع:
- کلیدها: scripts/aban1403_keys_report.json (پارس + اعتبارسنجی ساختاری + وریفای بصری)
- صفحات: scripts/aban1403_pages.json (رندر کامل دفترچه‌ها در public/exams/)
- مشخصات جلد: خوانده‌شده از تصویر جلد هر دفترچه (تاریخ/مدت/تعداد/سری/عنوان رسمی)
خروجی: آرشیو به‌روزشده + چاپ خلاصه. امن: اگر id تکراری باشد، رکورد قبلی جایگزین می‌شود.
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

# مشخصات جلد هر دفترچه — عیناً از تصویر جلد خوانده شد
META = {
    '1403-aban-elec-execution': dict(
        discipline='تاسیسات برقی', disciplineCode='ELEC', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='تاسیسات برقی (اجرا)', examDate='1403/08/14', durationMin=150, series='A',
        sourceFile='برق-اجرا-آبان-1403-v2.pdf'),
    '1403-aban-elec-design': dict(
        discipline='تاسیسات برقی', disciplineCode='ELEC', qualification='طراحی', qualificationCode='DESIGN',
        officialTitle='تاسیسات برقی (طراحی)', examDate='1403/08/18', durationMin=225, series='A',
        sourceFile='برق-طراحی-آبان-1403-v2.pdf'),
    '1403-aban-elec-supervision': dict(
        discipline='تاسیسات برقی', disciplineCode='ELEC', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='تاسیسات برقی (نظارت)', examDate='1403/08/17', durationMin=150, series='A',
        sourceFile='برق-نظارت-آبان-1403-v2.pdf'),
    '1403-aban-traffic': dict(
        discipline='ترافیک', disciplineCode='TRAFFIC', qualification=None, qualificationCode=None,
        officialTitle='ترافیک', examDate='1403/08/17', durationMin=165, series='E',
        sourceFile='ترافیک-آبان-1403-v2.pdf'),
    '1403-aban-urban': dict(
        discipline='شهرسازی', disciplineCode='URBAN', qualification=None, qualificationCode=None,
        officialTitle='شهرسازی', examDate='1403/08/17', durationMin=150, series='E',
        sourceFile='شهرسازی-آبان-1403-v2.pdf'),
    '1403-aban-civil-execution': dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='اجرا', qualificationCode='EXECUTION',
        officialTitle='عمران (اجرا)', examDate='1403/08/17', durationMin=150, series='A',
        sourceFile='عمران-اجرا-آبان-1403-v2.pdf'),
    '1403-aban-civil-rehab': dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='بهسازی و بازسازی', qualificationCode='REHAB',
        officialTitle='عمران — بهسازی (ارزیابی، طرح و اجرا)', examDate='1403/08/18', durationMin=120, series='F',
        sourceFile='عمران-بهسازی-آبان-1403-v2.pdf'),
    '1403-aban-civil-excavation': dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='گودبرداری', qualificationCode='EXCAVATION',
        officialTitle='عمران (طرح و اجرای گود، بی و سازه نگهبان)', examDate='1403/08/18', durationMin=120, series='F',
        sourceFile='عمران-گودبرداری-آبان-1403-v2.pdf'),
    '1403-aban-civil-design': dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='محاسبات', qualificationCode='CALC',
        officialTitle='عمران (محاسبات)', examDate='1403/08/17', durationMin=220, series='A',
        sourceFile='عمران-محاسبات-آبان-1403-v2.pdf'),
    '1403-aban-civil-supervision': dict(
        discipline='عمران', disciplineCode='CIVIL', qualification='نظارت', qualificationCode='SUPERVISION',
        officialTitle='عمران (نظارت)', examDate='1403/08/18', durationMin=150, series='A',
        sourceFile='عمران-نظارت-آبان-1403-v2.pdf'),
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
    if k['questionCount'] != (30 if eid in ('1403-aban-civil-rehab', '1403-aban-civil-excavation') else 60):
        problems.append(f'{eid}: unexpected questionCount {k["questionCount"]}')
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
# جایگزینی رکوردهای تکراری (در صورت اجرای مجدد) و الحاق در پایان
ids_new = {e['id'] for e in new_entries}
arch['exams'] = [e for e in arch['exams'] if e['id'] not in ids_new] + new_entries
arch['generatedAt'] = '2026-12-27T00:00:00+00:00'

ARCHIVE.write_text(json.dumps(arch, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'OK: {len(new_entries)} entries written (replaced {replaced}); archive total = {len(arch["exams"])} exams')
for e in new_entries:
    print(f"  {e['id']}: {e['officialTitle']} · {e['examDate']} · {e['questionCount']}q · {e['durationMin']}min · سری {e['series']} · cancelled={e['cancelled']} · {len(e['paperPages'])} pages")
