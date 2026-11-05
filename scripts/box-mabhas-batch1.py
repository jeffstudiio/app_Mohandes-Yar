#!/usr/bin/env python3
"""Box uploaded mabhas docx files into data/mabhas-batch1 with clean names + manifest."""
import json, re, shutil
from pathlib import Path

SRC = Path("/home/z/my-project/upload/folder")
DST = Path("/home/z/my-project/data/mabhas-batch1")
DST.mkdir(parents=True, exist_ok=True)

items = []
for d in sorted(SRC.iterdir()):
    if not d.is_dir():
        continue
    for f in d.glob("*.docx"):
        m = re.match(r"^(\d+)-(.+)\.docx$", f.name)
        if not m:
            continue
        num, title = m.group(1), m.group(2)
        target = DST / f"mabhas-{num} — {title}.docx"
        shutil.copy2(f, target)
        size_mb = round(target.stat().st_size / 1e6, 2)
        items.append({"num": int(num), "title": title, "src": str(f),
                      "boxed": str(target), "size_mb": size_mb})

items.sort(key=lambda x: x["num"])
manifest = {
    "batch": 1,
    "received": "1404/08/15 (session)",
    "count": len(items),
    "total_mb": round(sum(i["size_mb"] for i in items), 1),
    "items": items,
}
(DST / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"boxed {len(items)} files, total {manifest['total_mb']} MB")
for i in items:
    print(f"  مبحث {i['num']:>2}  {i['title']}  ({i['size_mb']} MB)")
