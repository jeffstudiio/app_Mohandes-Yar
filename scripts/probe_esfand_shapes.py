#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""پروب: فهرست خطوط [شکل…] که بعد از تکمیل ۴ گزینه می‌آیند (مبهم در انتساب) + دو خط بعدی."""
import pathlib
import re

ROOT = pathlib.Path('/home/z/my-project')
UP = ROOT / 'upload'
FA = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')
Q_RE = re.compile(r'^\s*([۰-۹0-9]{1,2})\s*[-–]\s*(.*)$')
OPT_RE = re.compile(r'^\s*([۱-۴1-4])\)\s*(.*)$')
SHAPE_RE = re.compile(r'^\s*\[شکل')

FILES = ['برق-اجرا.txt', 'برق-طراحی.txt', 'برق-نظارت.txt', 'ترافیک.txt', 'شهرسازی.txt',
         'عمران-اجرا.txt', 'omran-behsazi.txt', 'عمران-گودبرداری.txt', 'عمران-محاسبات.txt', 'عمران-نظارت.txt']

for fname in FILES:
    lines = (UP / fname).read_text(encoding='utf-8').replace('\r\n', '\n').split('\n')
    cur_q = None
    opts_seen = set()
    for i, raw in enumerate(lines):
        s = raw.strip()
        if not s:
            continue
        if 'کلید سوالات' in s:
            break
        m = Q_RE.match(s)
        if m:
            cur_q = int(fa2en := s.translate(FA) and 0 or 0)  # placeholder
            num = int(m.group(1).translate(FA))
            cur_q = num
            opts_seen = set()
            continue
        m = OPT_RE.match(s)
        if m:
            opts_seen.add(int(m.group(1).translate(FA)))
            continue
        if SHAPE_RE.match(s) and cur_q is not None and len(opts_seen) >= 4:
            nxt = [lines[j].strip() for j in range(i + 1, min(i + 3, len(lines))) if lines[j].strip()]
            print(f'{fname} | q{cur_q} | {s[:70]}')
            for n in nxt:
                print(f'    next> {n[:80]}')
